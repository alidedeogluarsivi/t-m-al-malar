/* Shared source and definitions for homepage, map and family dictionary.
   This module never fabricates geocodes or promotes candidate family records. */
(function(g){
"use strict";
const VERSION="20261130-unified-01";
let promise;
const fmt=n=>Number(n).toLocaleString("tr-TR");
const id=x=>document.getElementById(x);
const ok=n=>Number.isSafeInteger(n)&&n>=0;
const stamp="SON DERLENMİŞ ARŞİV RAPORU · EK KAYNAKLAR AYRI DENETLENİR";
async function read(path){
 const res=await fetch("./"+path+"?v="+VERSION,{cache:"no-cache",signal:AbortSignal.timeout(18000)});
 if(!res.ok)throw Error("Sayaç kaynağı açılamadı: "+path+" "+res.status);
 return res.json();
}
function load(){
 if(!promise)promise=Promise.all([
  read("catalog/settlement-totals.json"),
  read("catalog/sulale_tum_arsiv_rapor.json")
 ]).then(([settlement,report])=>{
  const family=report.family_stats||{};
  if(!ok(settlement.settlement_cards)||!ok(settlement.archive_pdfs)||!ok(family.records)||!ok(family.unique_names))throw Error("Sayaç raporunda eksik/geçersiz değer var");
  return {settlement,family,report,version:VERSION};
 }).catch(error=>{promise=null;throw error});
 return promise;
}
function set(el,value,title){const target=id(el);if(!target)return;target.textContent=fmt(value);if(title)target.title=title;}
async function home(){
 try{
  const {settlement,family,report}=await load();
  set("familyUniqueStat",family.unique_names,"SON DERLENMİŞ KATALOG: "+family.name_definition+" Yeni ekler tekrar sayımına ayrıca alınır.");
  set("familyStat",family.records,"SON DERLENMİŞ KATALOG: "+family.record_definition+" Yeni ekler tekrar sayımına ayrıca alınır.");
  // This static PDF count is a snapshot; never conflate PDFs with NFS sources.
  set("pdfStat",settlement.archive_pdfs,"ARŞİV / ÇALIŞMA DOSYALARI RAPORU; yeni eklenen dosyaların birleşik sayımı ayrı güncellenmelidir.");
  const src=id("sourceLineStat");
  if(src&&ok(report.export_rows)&&ok(report.source_rows)) {
   set("sourceLineStat",report.export_rows,"SÜLALE SÖZLÜĞÜNÜN TEKRAR AYIKLAMA ÖNCESİ SATIRLARI: "+fmt(report.source_rows)+" HAM KAYNAK GİRİŞİNDEN "+fmt(report.export_rows)+" SÖZLÜK SATIRI. TEKİL HANE VEYA HARİTA NOKTASI SAYISI DEĞİLDİR.");
  }
 }catch(error){console.warn("Ortak arşiv sayaçları",error)}
}
async function dictionary(){
 try{
  const {family}=await load(),target=id("familyTotals");
  if(target){
   target.textContent=fmt(family.records)+" DERLENMİŞ SÜLALE KAYDI · "+fmt(family.unique_names)+" FARKLI AD";
   target.title=stamp+" · "+family.record_definition;
  }
 }catch(error){console.warn("Ortak sözlük sayacı",error)}
}
function uniquePlaces(items){
 const keys=new Set();
 for(const r of items||[]){
  if(!r?.il||!r?.ilce||!r?.koy)continue;
  keys.add([r.il,r.ilce,r.koy].map(x=>String(x).trim().toLocaleUpperCase("tr-TR").normalize("NFC")).join("|"));
 }
 return keys.size;
}
function homePlaces(records,complete){
 const target=id("mappedStat");if(!target)return;
 const count=uniquePlaces(records);
 if(complete){set("mappedStat",count,"YÜKLENEN KAYITLARIN TEKİL GÜNCEL İL / İLÇE / YERLEŞİM ANAHTARI. HARİTA NOKTASI VE KAYNAK SATIRI SAYISI DEĞİLDİR.");}
 else target.title="BAZI KAYNAKLAR YÜKLENEMEDİ; EKSİK TOPLAM KESİN SAYI OLARAK GÖSTERİLMİYOR.";
 return count;
}
function mapPins(points,kindOf){
 let nfs=0,family=0,other=0,unpositioned=0;
 const seen=new Set();
 for(const p of points||[]){
  if(!p||!Number.isFinite(p.lat)||!Number.isFinite(p.lng)){unpositioned++;continue;}
  const key=[p.il,p.ilce,p.name].map(x=>String(x||"").trim().toLocaleUpperCase("tr-TR")).join("|");
  if(seen.has(key))continue;
  seen.add(key);
  const k=kindOf(p);
  if(k==="family")family++;else if(k==="nfs")nfs++;else other++;
 }
 set("nfsCount",nfs,"KONUMU BULUNAN, SÜLALESİ HENÜZ YÜKLÜ OLMAYAN NFS İŞARETİ. GENEL ARŞİV KARTI SAYISI DEĞİLDİR.");
 set("familyCount",family,"KONUMU BULUNAN VE EN AZ BİR DOĞRULANMIŞ SÜLALE ADI İŞARETİ. NFS KAYDI DA OLABİLİR.");
 const legend=id("mapScopeNote");
 if(legend){legend.textContent="HARİTADA "+fmt(nfs+family+other)+" NOKTA · "+fmt(other)+" DİĞER ARŞİV KARTI";legend.title="HARİTA İŞARETLERİ KOORDİNATI OLAN YERLERDİR. GENEL SİTE KARTLARI, DEFTER SATIRLARI VE SÜLALE KAYITLARI AYRI ÖLÇÜLÜR.";}
 return {nfs,family,other,unpositioned,total:nfs+family+other};
}
g.ArchiveMetrics={load,home,dictionary,homePlaces,mapPins,uniquePlaces,format:fmt,version:VERSION};
function start(){if(id("sourceLineStat"))void home();}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",start,{once:true});
else start();
})(globalThis);
