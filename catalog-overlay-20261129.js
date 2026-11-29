/* Alidedeoglu arsivi: 28 PDF kaynak satirlarini mevcut koy kartlarina temkinli baglayan on-demand gorunum. */
(function(){
"use strict";
const files=[1,2,3,4,5].map(n=>"./catalog/20261129_ana_kart_ek_enventer_"+n+".ndjson");
let promise=null,serial=0;
const $=id=>document.getElementById(id);
function norm(v){return String(v==null?"":v).trim().toLocaleLowerCase("tr-TR").normalize("NFD").replace(/[\u0300-\u036f]/g,"").replace(/[\s\-_.()\/]+/g,"").replace(/[^a-z0-9ıüşöçğ]/g,"");}
function locationMatch(a,b){const x=norm(a),y=norm(b);return x===y || (x.startsWith("merkez")&&y==="merkez") || (y.startsWith("merkez")&&x==="merkez");}
function loadAll(){
 if(!promise)promise=Promise.all(files.map(async function(url){
   const response=await fetch(url,{cache:"force-cache"});
   if(!response.ok)throw Error("KAYNAK DOSYASI "+response.status);
   const txt=await response.text();
   return txt.split(/\r?\n/).filter(Boolean).map(JSON.parse);
 })).then(function(arr){const rows=arr.flat();const el=$("sourceLineStat");if(el)el.textContent=rows.length.toLocaleString("tr-TR");return rows;}).catch(function(e){promise=null;throw e});
 return promise;
}
function aliasesFor(record,name){
 const result=new Set([norm(name),norm(record&&record.tarihi_karye)]);
 for(const d of (record&&record.defterler||[]))for(const v of [d.tarihi_ad,d.kayit_adi,d.tarihi_karye])if(v)result.add(norm(v));
 result.delete("");return result;
}
function matching(rows,il,ilce,name,record){
 const a=aliasesFor(record,name),n=norm(name);
 return rows.map(function(r){
  if(!r.il||!locationMatch(r.il,il) || !r.ilce || !locationMatch(r.ilce,ilce))return null;
  const modern=norm(r.koy);
  const sourceModern=norm(String(r.koy||"").replace(/\s*\([^)]*\)\s*$/,""));
  const direct=modern && (modern===n || (sourceModern===n&&n.length>3));
  if(direct)return {r,method:"modern"};
  // Modern koye kasten farkli bir ad verilmisse tarihî ada dayanarak otomatik aktarma yapma.
  if(modern)return null;
  const historic=norm(r.tarihi_karye);
  if(historic&&a.has(historic))return {r,method:"historical"};
  return null;
 }).filter(Boolean);
}
function make(tag,cls,txt){const n=document.createElement(tag);if(cls)n.className=cls;if(txt!=null)n.textContent=String(txt);return n;}
function sourceDetails(it){
 const r=it.r;
 const type=String(r.tur||"").toLocaleUpperCase("tr-TR");
 const candidate=it.method==="historical" || r.eslesme_kesin!==true || /LAKAP|SÜLALE|ADAY/.test(type);
 const f=make("div","record sourceInventoryRow");
 const head=make("b",null,(candidate?"KONTROL / ADAY — ":"KAYNAK EŞLEŞMESİ — ")+(r.tarihi_karye||r.koy||"YERLEŞİM"));
 f.appendChild(head);
 const archive=String(r.fon_defter||r.defter||"");
 const detail=[archive,r.yil&&"MİLADÎ "+r.yil,r.hane!=null&&"HANE "+r.hane,r.erkek!=null&&"ERKEK "+r.erkek,r.varak&&"VARAK "+r.varak,r.page&&"PDF SAYFASI "+r.page].filter(Boolean).join(" · ");
 if(detail)f.appendChild(make("div",null,detail));
 if(r.sulale||r.orijinal_lakap)f.appendChild(make("div",null,"AİLE LAKABI: "+[r.sulale,r.orijinal_lakap].filter(Boolean).join(" / ")));
 if(it.method==="historical")f.appendChild(make("small",null,"YALNIZ TARİHÎ AD BAĞLANTISI. GÜNCEL KÖY EŞLEŞMESİ KESİNLEŞMEDİ."));
 else if(candidate)f.appendChild(make("small",null,"KAYNAK KAYDI / HANE VEYA SOY BAĞI KONTROL BEKLİYOR."));
 return f;
}
function appendToCard(){
 const root=$("vbody"),name=$("vtitle")?.textContent,loc=$("vloc")?.textContent||"";
 if(!root||!name||!loc.includes("/")||root.querySelector("[data-arsiv-source-panel]"))return;
 const title=String(name).trim();
 const fields=loc.split("/").map(s=>s.trim());
 const il=fields[fields.length-1],ilce=fields[fields.length-2];
 if(!il||!ilce||!title || /İL BİLGİSİ|İLÇE BİLGİSİ/.test(title))return;
 const panel=make("div","section");
 panel.setAttribute("data-arsiv-source-panel","1");
 const h=make("h3",null,"28 PDF — YERLEŞİM KAYNAK ENVANTERİ");
 panel.appendChild(h);
 const status=make("div","notice","İLGİLİ KAYNAK SATIRLARI KONTROL EDİLİYOR…");
 panel.appendChild(status);
 root.appendChild(panel);
 const token=++serial;
 loadAll().then(function(rows){
   if(token!==serial||!root.contains(panel))return;
   const rec=(window.__arsivSelectedVillageRecord)||null;
   const found=matching(rows,il,ilce,title,rec);
   status.textContent=found.length?found.length+" KAYNAK SATIRI · ŞAHSÎ HANE VE GÜNCEL YER EŞLEŞMESİ AYRICA BELİRTİLİR.":"BU KARTLA DOĞRUDAN EŞLEŞEN KAYNAK SATIRI YOK. TARİHÎ ADLAR KONTROL ENVANTERİNDE ARANABİLİR.";
   found.sort((a,b)=>Number(b.r.eslesme_kesin===true)-Number(a.r.eslesme_kesin===true));
   const frag=document.createDocumentFragment();
   for(const row of found.slice(0,240))frag.appendChild(sourceDetails(row));
   panel.appendChild(frag);
   if(found.length>240)panel.appendChild(make("p",null,"İLK 240 SATIR GÖSTERİLİYOR. TAM DÖKÜMÜ ENVANTERDE AÇIN."));
   const link=make("a","buyBtn","TÜM 2.103 KAYDI ENVANTERDE ARA");
   link.href="./envanter-28-pdf-20261128.html?q="+encodeURIComponent(title);
   link.style.cssText="display:block;text-decoration:none;text-align:center;margin-top:10px";
   panel.appendChild(link);
 }).catch(function(error){if(root.contains(panel))status.textContent="KAYNAK VERİSİ YÜKLENEMEDİ: "+error.message;});
}
function install(){
 const v=$("vbody");if(!v)return;
 const watcher=new MutationObserver(function(){if(v.querySelector("[data-arsiv-source-panel]"))return;appendToCard();});
 watcher.observe(v,{childList:true});
 appendToCard();
}
if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",install,{once:true});else install();
})();