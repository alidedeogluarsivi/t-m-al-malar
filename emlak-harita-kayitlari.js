(() => {
  'use strict';
  const additions = [
   './catalog/arabsun_1836_nfs1758_fihristi.ndjson',
   './catalog/nigde_edikli_1836_nfs1758.ndjson',
    './catalog/son_ay_koy_aile_okumalari_20261224.ndjson',
    './catalog/nfs_tmt_yedi_bolge_son29_20261220.ndjson',
    './catalog/nfs_tmt_yedi_bolge_1831_1846_guncel_eslesmeler_20261220.ndjson?v=20261220-yerlesim-teyit3',
    './catalog/bozok_1831_nfs2051_2052_2053_guclu_yerlesimler_20261220.ndjson?v=20261220-yerlesim-teyit3',
    './catalog/besni_dogrulanmis_yerlesim_kartlari_20261206.ndjson',
    './catalog/sivas_hafik_1841_1845_nfs2321_90karye_hane_erkek_20261125.ndjson?v=20261204-hafik2321',
    './catalog/kargi_1840_nfs1865_236_hane_sulale_20261202.ndjson?v=20261202-kargi-hane',
    './catalog/eldivan_1845_okunmus_5koy_sulale_20261118.ndjson?v=20261202-saray-kanogullari',
    './catalog/atkaracalar_1845_nfs1885_1879_sulale_fihristi.ndjson',
    './catalog/aksaray_gulagac_kizilkaya_nfs3489_3490.ndjson',
    './catalog/izmir_odemis_1831_nfs3039_guncel.ndjson?v=20261128-yeni-eslesmeler',
    './catalog/eskisehir_1841_1842_nfs1533_guncel.ndjson?v=20261128-yeni-eslesmeler',
    './catalog/nigde_ulukisla_1838_1839_nfs3626_21_yerlesim_20261125.ndjson?v=20261128-yeni-eslesmeler',
    './catalog/kirsehir_1845_tmt798_27koy_6mahalle_20261125.ndjson?v=20261128-yeni-eslesmeler',
    './catalog/kayit_taramasi_akdag_guncel.ndjson',
    './catalog/kayit_taramasi_ayas_guncel.ndjson',
    './catalog/kayit_taramasi_gediz_guncel.ndjson',
    './catalog/kayit_taramasi_kesap_guncel.ndjson',
    './catalog/kayit_taramasi_sincanli_guncel.ndjson',
    './catalog/kayit_taramasi_surmene_guncel.ndjson',
    './catalog/konya_beysehir_kurucuova_1835_1840_nfs.ndjson?v=20261128-kayitlar',
    './catalog/sivas_emlak_1834_nfs2075_guncel.ndjson?v=20261128-kayitlar',
    './catalog/konya_1831_nfs3463_1_75_guncel.ndjson?v=20261128-kayitlar',
    './catalog/nfs_yeni_belgeler_kart_20261128.ndjson?v=20261128-278-tarama',
    './catalog/cubuk_kirsehir_1774_3537_koy_sulale_20261127.ndjson?v=20261127-cubuk-kirsehir',
    './catalog/excel_arsiv_son_kontrol_20261127.ndjson?v=20261127-arsiv-son-kontrol',
    './catalog/excel_sulale_son_kontrol_20261127.ndjson?v=20261127-arsiv-son-kontrol',
    './catalog/excel_ceviriyazi_sulale_ekleri_20261127.ndjson?v=20261127-ceviriyazi-sulale',
    './catalog/saray_finike_nfs_20261127.ndjson?v=20261127-saray-finike',
    './catalog/tamamlanan_excel_fihristleri_20261127.ndjson?v=20261127-son-excel',
    './catalog/kaza_yerlesim_eslesmeleri_20261127.ndjson?v=20261127-idari2',
    './catalog/excel_fihrist_ekleri_20261127.ndjson',
    './catalog/eksik_yerlesim_ekleri_20261127.ndjson',
    './catalog/karabuk_eflani_mulayim_asagi_mulayim_nfs_758_760_20261122.ndjson',
    './catalog/denizli_cal_isabey_hacibekirogullari_1832_1855_20261126.ndjson',
  ];
  const paths = [
    ...additions,
    './catalog/oncelikli_ceviriyazi_hane_den_20261126.ndjson?v=kaza-20261126',
    './catalog/ankara_hasanoglan_tarihi_nfs_20261126.ndjson',
    './catalog/oncelikli_kaynak_kontrolu_20261126.ndjson',
    './catalog/emlak_gedik_cubuk_sarioglan_1831_1846.ndjson',
    './catalog/ankara_nfs_eslesmeleri.ndjson',
    './catalog/gerede_1840_nfs707_708_fihristi.ndjson',
    './catalog/kirsehir_1830_1831_nfs3526_122_tarihi_yerlesim_20261125.ndjson?v=site-denetimi-20261125-1',
    './catalog/panli_agacoren_1831_1834_nfs3518_3520_hane_sulale_20261125.ndjson',
    './catalog/karabuk_nfs_full.ndjson?v=site-denetimi-20261125-2',
  ];
  const legacy = /^(?:sivas-ek-2084-|kayseri\|kayse20261119\|)/;
  const key = value => String(value ?? '').toLocaleLowerCase('tr').normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '').replace(/ı/g, 'i').replace(/[^a-z0-9]/g, '');
  const stamp = (row, document) => JSON.stringify([
    key(row.il), key(row.ilce), key(document.defter),
    String(document.sayfa ?? document.varak ?? ''), String(document.hane ?? ''),
    String(document.erkek ?? ''),
  ]);
  const pending = new Map();
  function loadCatalog(path) {
    if (!pending.has(path)) {
      pending.set(path, fetch(path, {signal: AbortSignal.timeout(10000)})
        .then(response => {
          if (!response.ok) throw Error('Harita kayıtları HTTP ' + response.status);
          return response.text();
        })
        .then(text => text.split(/\r?\n/).filter(line => line.trim()).map(line => JSON.parse(line)))
        .catch(error => {
          pending.delete(path);
          console.warn('Yerleşim kayıtları yüklenemedi:', path, error);
          return [];
        }));
    }
    return pending.get(path);
  }
  async function load() {
    const catalogs = await Promise.all(paths.map(loadCatalog));
    return catalogs.flat();
  }
  function withoutDuplicates(approved) {
    const publishedIds = new Set(approved.map(row => row.id).filter(Boolean));
    const covered = new Set(approved.filter(row => row.id?.startsWith('harita-1831-1846|')).flatMap(row => (row.defterler || [])
      .filter(document => document.hane != null || document.erkek != null)
      .map(document => stamp(row, document))));
    return row => {
      if (publishedIds.has(row.id)) return null;
      if (!legacy.test(row.id || '') || !row.defterler?.length) return row;
      const unique = row.defterler.filter(document => !covered.has(stamp(row, document)));
      if (unique.length === row.defterler.length) return row;
      if (!unique.length && !['sulaleler', 'sulale_kayitlari', 'haneler',
        'gorevli_notlari', 'taramalar', 'yerel_kaynaklar'].some(field => row[field]?.length)) return null;
      return {...row, defterler:unique};
    };
  }
  window.EmlakCensus = {load, loadAdditions: () => Promise.all(additions.map(loadCatalog)).then(rows => rows.flat()), withoutDuplicates};
})();
