/* ÇANKIRI 1836–1837 · BOA NFS.d.1833 · mevcut harita üstünde şematik gösterim */
(function(){
'use strict';
if(!window.L)return;
const URL='./data/cankiri-merkez-nfs1833-mahalleler.json?v=20261204-11-mahalle';
function clean(v){return String(v||'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function point(lat,lon,meters,bearing){
 const rad=Math.PI/180;
 const north=meters*Math.cos(bearing*rad)/111320;
 const east=meters*Math.sin(bearing*rad)/(111320*Math.cos(lat*rad));
 return [lat+north,lon+east];
}
function sector(lat,lon,r,start,stop){
 const steps=16,coords=[[lat,lon]];
 for(let i=0;i<=steps;i++)coords.push(point(lat,lon,r,start+(stop-start)*i/steps));
 return coords;
}
let activeMap=null, allRows=[], sectorLayers=new Map();
function norm(v){return String(v||'').toLocaleLowerCase('tr-TR').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ı/g,'i').replace(/ğ/g,'g').replace(/ş/g,'s').replace(/ö/g,'o').replace(/ü/g,'u').replace(/ç/g,'c').replace(/[^a-z0-9]+/g,' ').trim();}
function lookup(query){
 const q=norm(String(query||'').replace(/^s[üu]lale\s*:/i,''));
 if(!q||q.length<2)return [];
 const isRegister=/^(?:boa\s*)?(?:nfs\s*d\s*)?1833$/.test(q);
 const found=[];
 for(const row of allRows){
  const names=(row.sulaleler||[]);
  const matched=names.filter(f=>norm(f.ad).includes(q)||norm(f.ozgun).includes(q));
  if(isRegister||norm(row.mahalle).includes(q)||matched.length) found.push({
   mahalle:row.mahalle, matched:matched.map(f=>f.ad), count:names.length,
   guncel:row.guncel_mahalle_karsiligi||''
  });
 }
 return found;
}
function open(mahalle){
 if(!activeMap)return false;
 const entry=sectorLayers.get(mahalle);
 if(!entry)return false;
 activeMap.setView(entry.location,15,{animate:false});
 requestAnimationFrame(()=>entry.poly.openPopup());
 return true;
}
function install(map){
 activeMap=map;
 const group=L.layerGroup().addTo(map);
 const labels=L.layerGroup().addTo(group);
 const css=document.createElement('style');
 css.textContent='.cankiri1833-tip{font:700 10px system-ui,sans-serif;color:#1e303c;border:1px solid #444;background:#fffffff0;padding:2px 4px;border-radius:4px;white-space:nowrap}.cankiri1833-tip:before{display:none}.cankiri1833-popup{font:12px/1.55 system-ui,sans-serif;min-width:210px;max-width:315px}.cankiri1833-popup h3{font-size:15px;margin:0 0 5px}.cankiri1833-popup p{margin:4px 0}.cankiri1833-popup ul{columns:2;column-gap:13px;max-height:255px;overflow:auto;padding-left:16px;margin:6px 0}.cankiri1833-popup li{break-inside:avoid;margin-bottom:2px}.cankiri1833-popup small{color:#555}';
 document.head.append(css);
 fetch(URL,{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('HTTP '+r.status);return r.json()}).then(data=>{
  const [lat,lon]=data.merkez, radius=1150, list=data.mahalleler||[];
  allRows=list;
  // Küçük ekranları yormamak için tüm dilimler bir kere üretilir; uzak ölçekte gizlenir.
  for(let i=0;i<list.length;i++){
   const entry=list[i],a=i*360/11,b=(i+1)*360/11;
   const poly=L.polygon(sector(lat,lon,radius,a,b),{
    color:'#171717',weight:1.5,opacity:.8,
    fillColor:i%2?'#b8d6c6':'#e6dac4',fillOpacity:.25,
    bubblingMouseEvents:false
   });
   const unique=[...new Set((entry.sulaleler||[]).map(f=>f.ad))];
   const panel='<div class="cankiri1833-popup"><h3>'+clean(entry.mahalle)+'</h3><p><b>1836–1837 · '+unique.length+' sülale kaydı</b></p>'+
     (entry.guncel_mahalle_karsiligi?'<p>GÜNCEL YERLEŞİM: '+clean(entry.guncel_mahalle_karsiligi)+'</p>':'')+
     '<p><small>ŞEMATİK DİLİM: GERÇEK MAHALLE SINIRI DEĞİLDİR.</small></p>'+
     '<ul>'+unique.map(name=>'<li>'+clean(name)+'</li>').join('')+'</ul>'+
     '<p><b>KAYNAK: BOA NFS.d.1833</b></p></div>';
   poly.bindPopup(panel,{maxWidth:340,maxHeight:410});
   poly.bindTooltip(entry.mahalle,{sticky:true});
   poly.addTo(group);
   const mid=(a+b)/2,loc=point(lat,lon,radius*.70,mid);
   sectorLayers.set(entry.mahalle,{poly,location:loc});
   L.marker(loc,{interactive:true,keyboard:true,
     icon:L.divIcon({className:'',html:'<span class="cankiri1833-tip">'+clean(entry.mahalle)+'</span>',iconSize:[1,1],iconAnchor:[0,0]})
   }).on('click',()=>poly.openPopup()).addTo(labels);
  }
  const outer=L.circle([lat,lon],{radius,color:'#151515',weight:2,fill:false,interactive:false}).addTo(group);
  const center=L.circleMarker([lat,lon],{radius:3,color:'#161616',weight:1,fillColor:'#161616',fillOpacity:1})
    .bindTooltip('ÇANKIRI MERKEZ · 11 TARİHÎ MAHALLE · BOA NFS.d.1833').addTo(group);
  const summary=L.circleMarker([lat,lon],{radius:6,color:'#111',fillColor:'#111',fillOpacity:.85,weight:1})
    .bindPopup('<b>ÇANKIRI MERKEZ · 1836–1837</b><p>11 tarihî mahalle, '+list.reduce((a,m)=>a+(m.sulaleler||[]).length,0)+' sülale kaydı.</p><p>Yakınlaşarak 11 bölümlü şematik daireyi açın.</p><b>BOA NFS.d.1833</b>');
  const update=()=>{
   const z=map.getZoom();
   if(z>=12){if(!map.hasLayer(group))map.addLayer(group);if(map.hasLayer(summary))map.removeLayer(summary);}
   else{if(map.hasLayer(group))map.removeLayer(group);if(z>=8){if(!map.hasLayer(summary))summary.addTo(map);}else if(map.hasLayer(summary))map.removeLayer(summary);}
  };
  map.on('zoomend',update);update();
 }).catch(e=>console.warn('Çankırı 1833 tarihî mahalle katmanı yüklenemedi',e));
}
window.Cankiri1833Overlay={install,lookup,open};
})();
