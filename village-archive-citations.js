(() => {
  'use strict';

  const normalize = value => String(value ?? '').trim().toLocaleLowerCase('tr')
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/ı/g, 'i');

  function references(value) {
    const text = String(value ?? '');
    const pattern = /\b(?:BOA[\s,]+)?(NFS\s*\.\s*d\s*\.|(?:ML\s*\.\s*VRD\s*\.\s*)?TMT\s*\.\s*d\s*\.|TT(?:\s*\.\s*d\s*\.|\s+))\s*(\d+(?:\/\d+)?)(?![\w/])/gi;
    const unique = new Map();
    for (const match of text.matchAll(pattern)) {
      const before = text.slice(0, match.index);
      if (/\bKAYTAM[\s,.:]*$/i.test(before)) continue;
      if (/(?:https?:\/\/|www\.)\S*$/i.test(before)) continue;
      const prefix = /^NFS/i.test(match[1]) ? 'NFS.d.' :
        /^TT/i.test(match[1]) ? 'TT.d.' : 'ML.VRD.TMT.d.';
      const number = match[2].replace(/\s/g, '');
      const key = prefix + number.replace(/^0+(?=\d)/, '');
      if (!unique.has(key)) unique.set(key, 'BOA ' + prefix + number);
    }
    return [...unique.values()];
  }

  function location(value) {
    const text = String(value ?? '').trim();
    const item = '[0-9]+[a-fvrs]?(?:\\s*[/–—-]\\s*[0-9]*[a-fvrs])?';
    const range = new RegExp('^' + item + '(?:\\s*(?:[,;/–—-]|ve)\\s*' + item + ')*$', 'i');
    return range.test(text) ? text : '';
  }

  function format(record) {
    if (!record || typeof record !== 'object') return references(record).join(' / ');
    const refs = references(record.defter || record.defter_no || record['DEFTER NO'] || record.kaynak);
    if (!refs.length) return '';
    // Free-text citations are valid register clues, not proof that a page or
    // folio belongs to that register. Use locators from the defter field only.
    const direct = references(record.defter || record.defter_no || record['DEFTER NO']);
    const folio = direct.length === 1 ? location(record.varak) : '';
    const page = direct.length === 1 ? location(record.sayfa) : '';
    const house = direct.length === 1 ? location(record.hane ?? record.hane_no ?? record.haneler) : '';
    const start = record.varak_turu === 'KÖYÜN FİHRİSTTEKİ BAŞLANGIÇ VARAĞI';
    return [refs.join(' / '), folio && (start ? 'KÖY BAŞLANGIÇ VARAĞI ' : 'VARAK ') + folio,
      page && 'SAYFA ' + page, house && 'HANE ' + house].filter(Boolean).join(' · ');
  }

  // Keep publication abbreviations with their citation instead of rendering
  // page-number fragments after the author and title have been omitted.
  const noteBoundary = /(?<!\b(?:s|ss|sf|p|pp|c|d|v|vr|no|h|m|dr|prof|do[çc]|haz|ed|vd|bkz|vol|nr)\.)(?<=[.!?])\s+|\n+/iu;
  const externalSource = /https?:\/\/|www\.|\.(?:pdf|docx?|xlsx?|epub)\b|\b(?:pdf|e[ -]?kitap|kita[bp]\w*|akademik|makale\w*|tez(?:i|in|inde|inden|inin|leri|lerine)?|gazete\w*|excel|drive|web\s*site\w*|shopier|facebook|instagram|yazar\w*|hazirlayan\w*|yayinevi|blog\w*|telif\w*|yayim\w*|yayin\w*|nisanyan|nufus\s+kutugu|tipki\s*basim\w*|ceviri\s*yazi\w*|lisans\s+calismasi|tercume\s+taslag\w*|universitesi|enstitusu|dergisi|sempozyum\w*)\b|\b(?:kaynak|atif)\s*:|\b(?:kaynagi|atif)\s+olarak\b|\b(?:calismasina|eserine|derlemesine)\s+gore\b/;
  const pageMarker = /(?:^|[,(:;·]\s*)(?:s|ss|sf|p|pp|c|vol)\.\s*\d/;
  const bibliography = /(?:^|\s)[a-z]+(?:\s+[a-z]+){1,5},\s*[a-z][^,]+,\s*(?:\d{4}\b|s(?:s|f)?\.\s*\d)|\b[a-z][a-z' -]+\s*\((?:18|19|20)\d{2}\s*[:,]\s*(?:s\.\s*)?\d+/;

  function note(value) {
    if (typeof value !== 'string') return '';
    return value.split(noteBoundary).map(part => part.trim()).filter(part => {
      const text = normalize(part);
      return text && !externalSource.test(text) && !bibliography.test(text) &&
        (!pageMarker.test(text) || references(part).length);
    }).join(' ');
  }

  function familyName(value) {
    return typeof value === 'string' ? note(value) :
      note(value?.ad || value?.sulale || value?.name || value?.orijinal_lakap);
  }

  function staffNote(value) {
    if (!value || typeof value !== 'object') return note(value);
    return [
      note(value.gorev || value.gorevi || value.unvan),
      note(value.kisi || value.ad || value.adi || value.isim || value.hane_reisi),
      note(value.not || value.aciklama),
      format(value),
    ].filter(Boolean).join(' · ');
  }

  window.ArchiveRegisterCitations = {references, location, format, note, familyName, staffNote};
})();
