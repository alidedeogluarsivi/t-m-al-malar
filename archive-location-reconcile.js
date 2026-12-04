/* Arşiv sülaleleri için yalnız kaynak destekli il/ilçe tamamlama.
   Tarihî kaza = otomatik güncel köy/ilçe sınırı değildir. */
(function(){
 'use strict';
 const maps=[
  {source:'sinop_sulale_kaynak_satirlari.ndjson',il:'SİNOP',districts:['BOYABAT','DURAĞAN','SARAYDÜZÜ']},
  {source:'alacam_1834_1837_40_tarihi_yerlesim_tekil_sulale',il:'SAMSUN',ilce:'ALAÇAM',historic:true},
  {source:'eldivan_1845_',il:'ÇANKIRI',ilce:'ELDİVAN',historic:true},
  {source:'gerede_1840_nfs707_708_fihristi',il:'BOLU',ilce:'TARİHÎ GEREDE KAZASI',historic:true},
  {source:'ginolu_zaviye_1840_nfs890',il:'KASTAMONU',ilce:'TARİHÎ GİNOLU KAZASI',historic:true},
  {source:'of_1834_nfs1139_1140',il:'TRABZON',ilce:'TARİHÎ OF KAZASI',historic:true},
  {source:'20261129_ana_kart_ek_enventer_2.ndjson',kaza:'AYAZMEND',il:'BALIKESİR',ilce:'TARİHÎ AYAZMEND KAZASI',historic:true},
  {source:'akkus_tuzak_1840_nfs2351',il:'ORDU',ilce:'AKKUŞ',historic:true},
  {source:'sabanozu_1895_1845_9yerlesim',il:'ÇANKIRI',ilce:'ŞABANÖZÜ',historic:true}
 ];
 const clean=s=>String(s||'').trim().toLocaleUpperCase('tr-TR');
 const missing=v=>!v||/^(?:BELİRTİLMEMİŞ|BELİRSİZ|BİLİNMİYOR|İLİ TESPİT EDİLMEMİŞ)$/i.test(String(v).trim());
 const count={matched:0,sourceCounts:Object.create(null),skipped:0};
 function reconcile(row,path){
  if(!row||typeof row!=='object'||row._summary||row._archive_location_checked)return row;
  const original=row['KAYNAK DOSYA']||path||row.kaynak_dosya||'';
  const kaza=clean(row['TARİHÎ KAZA']||row.tarihi_kaza);
  const modernIl=row['İL']!==undefined?'İL':'il';
  const modernDistrict=row['İLÇE']!==undefined?'İLÇE':'ilce';
  const modernVillage=row['KÖY']!==undefined?'KÖY':'koy';
  if(!missing(row[modernIl]))return row;
  let rule=maps.find(m=>String(original).includes(m.source)&&(!m.kaza||m.kaza===kaza));
  if(!rule){
   // Sadece özgün veri bir ilçe adı ve doğrulanmış güncel il içeriyorsa tekil il tespiti.
   const places={'BOYABAT':'SİNOP','DURAĞAN':'SİNOP','SARAYDÜZÜ':'SİNOP',
     'BALA':'ANKARA','VEZİRKÖPRÜ':'SAMSUN','ALAÇAM':'SAMSUN',
     'ŞABANÖZÜ':'ÇANKIRI','ELDİVAN':'ÇANKIRI','AKKUŞ':'ORDU',
     'GEREDE':'BOLU','DÖRTDİVAN':'BOLU','MERZİFON':'AMASYA'};
   const city=places[clean(row[modernDistrict])];
   if(city)rule={il:city};
  }
  if(!rule){count.skipped++;return row;}
  row[modernIl]=rule.il;
  // Do not convert a historic administrative unit to the present-day district.
  const originalDistrict=clean(row[modernDistrict]);
  if(rule.districts){
   if(!rule.districts.includes(originalDistrict)){row[modernIl]='';count.skipped++;return row;}
  }else if(rule.ilce && missing(row[modernDistrict]))row[modernDistrict]=rule.ilce;
  if(rule.historic){
   row.yerlesim_eslesme_durumu=row.yerlesim_eslesme_durumu||
     'TARİHÎ KAZA / YERLEŞİM: GÜNCEL KÖY SINIRI AYRICA DOĞRULANMALI';
   if(row['EŞLEŞME DURUMU']!==undefined)row['EŞLEŞME DURUMU']='ADAY — TARİHÎ YERLEŞİM; GÜNCEL KÖY EŞLEŞMESİ TEYİTSİZ';
   // No fictitious modern village is generated when none is supplied.
   if(missing(row[modernVillage]))row[modernVillage]='TARİHÎ KAZA KAYDI — KÖY TESPİT EDİLMEDİ';
  }
  count.matched++;count.sourceCounts[rule.source||'modern-district']=(count.sourceCounts[rule.source||'modern-district']||0)+1;
  return row;
 }
 window.ArchiveLocationReconcile={reconcile,diagnostics:count};
})();
