(() => {
  'use strict';
  const settlementCount = document.getElementById('mappedStat') || document.getElementById('placeStat');
  const pdfCount = document.getElementById('pdfStat');
  const salesCount = document.getElementById('pageStat');

  function show(element, value) {
    if (element && Number.isSafeInteger(value) && value >= 0) {
      element.textContent = value.toLocaleString('tr-TR');
    }
  }

  async function read(path) {
    const response = await fetch(path, {cache: 'no-cache'});
    if (!response.ok) throw new Error(path + ' HTTP ' + response.status);
    return response.json();
  }

  // Tek sayaç kaynağı: arşiv metrikleri. Yüklü canlı yerleşim sayısını
  // eski snapshot ile sonradan ezme; yalnız boş bırakılan alana yedek sayı yaz.
  const metrics = window.ArchiveMetrics?.load();
  (metrics || read('./catalog/settlement-totals.json').then(settlement => ({settlement})))
    .then(({settlement}) => {
      if (settlementCount && (!settlementCount.textContent.trim() || settlementCount.textContent.trim() === '—')) {
        show(settlementCount, settlement.settlement_cards);
        settlementCount.title='SON DERLENEN YERLEŞİM KARTI RAPORU; canlı tekil kart sayısı yüklenince yenilenir.';
      }
      show(pdfCount, settlement.archive_pdfs);
      if (pdfCount) pdfCount.title='SON DERLENEN ARŞİV / ÇALIŞMA DOSYASI RAPORU';
    }).catch(error => console.warn('Arşiv sayaçları yüklenemedi:', error));

  read('./sales_catalog.json').then(catalog => {
    if (Array.isArray(catalog.items)) show(salesCount, catalog.items.length);
  }).catch(error => console.warn('E-satış sayacı yüklenemedi:', error));
})();
