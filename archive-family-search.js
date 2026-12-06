(() => {
  'use strict';
  let index;
  const fold = name => name.toLocaleLowerCase('tr').normalize('NFD')
    .replace(/[\u0300-\u036f]/g,'').replace(/ı/g,'i').replace(/[^a-z0-9]/g,'');
  const normalize = name => fold(String(name ?? '')).replace(/[^a-z0-9]/g,'').replace(/(?:ogullari|ogullary|oglu)$/,'');
  let mapIndex;
  let historicIndex;
  function loadHistoricIndex() {
    if (!historicIndex) {
      const sources = [
        {il:'Samsun',ilce:'Bafra',url:'./catalog/bafra_1834_nfs972_94_tarihi_karye_birlesik_sulale_20261202.ndjson'},
        {il:'Samsun',ilce:'Alaçam',url:'./catalog/alacam_1834_1837_40_tarihi_yerlesim_tekil_sulale_20261202.ndjson'},
        {il:'Burdur',ilce:'Ağlasun / tarihî konumu belirsiz',url:'./catalog/burdur_aglasun_1831_nfs3237_yerlesimler_20261206.ndjson',aglasun:true},
        // Karahisar NFS.d.1692: preserve all unlocated mahalle/family pairs in map search, never invent pins.
        {il:'Afyonkarahisar',ilce:'Merkez',url:'./catalog/afyon_karahisar_nfs1692_alti_mahalle_sulaleleri_20261207.ndjson',unlocated:true},
        {il:'Afyonkarahisar',ilce:'Merkez',url:'./catalog/afyon_karahisar_nfs1692_diger_mahalle_sulaleleri_a_20261207.ndjson',unlocated:true},
        {il:'Afyonkarahisar',ilce:'Merkez',url:'./catalog/afyon_karahisar_nfs1692_diger_mahalle_sulaleleri_b_20261207.ndjson',unlocated:true}
      ];
      historicIndex = Promise.allSettled(sources.map(async source => {
        const response = await fetch(source.url, {cache:'no-cache'});
        if (!response.ok) throw Error('Tarihî sülale kaynağı HTTP '+response.status);
        const text = await response.text();
        return text.split(/\r?\n/).filter(Boolean).map(line => JSON.parse(line))
          .filter(row => source.unlocated ? (row.eslesme_kesin===false && row.tarihi_yerlesim_kaydi===true && Array.isArray(row.sulaleler)) : source.aglasun ? (row.eslesme_kesin===false && Array.isArray(row.sulaleler)) : (row.tarihi_karye && Array.isArray(row.sulaleler)))
          .map(row => ({
            il:source.il, ilce:(source.aglasun || source.unlocated) ? (row.ilce || source.ilce) : source.ilce, name:(source.aglasun || source.unlocated) ? row.koy : row.tarihi_karye,
            lat:null, lng:null, historical:true,
            // Ağlasun'da konum bulunmasa bile NFS kaynak kartı aramadan doğrudan açılır.
            archiveRecord:source.aglasun?row:null,
            families:ArchiveFamilyAudit.filterNames(row.sulaleler)
              .map(name=>[name,normalize(name)])
          }));
      })).then(results => {
        const rows=[];
        for (const result of results) {
          if (result.status==='fulfilled') rows.push(...result.value);
          else console.warn('Bir tarihî sülale kaynağı okunamadı',result.reason);
        }
        return rows;
      }).catch(error => {
        historicIndex=null;
        console.warn('Tarihî sülale dizini alınamadı',error);
        return [];
      });
    }
    return historicIndex;
  }
  function loadMapIndex() {
    if (!mapIndex) {
      mapIndex = fetch('./geo/archive-map-index.json.gz?v=20261206-besni').then(async response => {
        if (!response.ok || !response.body) throw Error('Ortak harita dizini açılamadı');
        const bytes = new Uint8Array(await response.arrayBuffer());
        if (bytes[0] !== 0x1f || bytes[1] !== 0x8b) return JSON.parse(new TextDecoder().decode(bytes));
        return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
      }).catch(error => { mapIndex=null; throw error; });
    }
    return mapIndex;
  }
  async function find(query) {
    const needle=normalize(query);
    if(needle.length<3)return [];
    if(!index) {
      const base=loadMapIndex().catch(error=>{console.warn('Harita dizini okunamadı, tarihî sülale araması korunacak',error);return {districts:{},districtLabels:{},rodos:[]};});
      const additions=(window.EmlakCensus?.loadAdditions()||Promise.resolve([])).catch(error=>{console.warn('Ek kataloglar olmadan sülale harita araması çalışıyor',error);return []});
      index=Promise.all([base,additions]).then(([data,rows])=>{
        const placeKey = (il,ilce,name) => [il,ilce,name.replace(/\s+(?:mahallesi|köyü)$/iu,'')].map(fold).join('|');
        const places=new Map();
        const add=(il,ilce,name,lat,lng,families)=>{
          const id=placeKey(il,ilce,name),existing=places.get(id);
          const accepted=ArchiveFamilyAudit.filterNames(families);
          if(!accepted.length)return;
          if(existing)for(const family of accepted)existing.families.set(normalize(family),family);
          else places.set(id,{name,lat,lng,il,ilce,families:new Map(accepted.map(family=>[normalize(family),family]))});
        };
        for (const [district, villages] of Object.entries(data.districts)) {
          const [il,ilce] = data.districtLabels[district];
          for (const [name,lat,lng,,families] of villages) add(il,ilce,name,lat,lng,families);
        }
        for (const row of data.rodos || []) {
          const [lat,lng] = String(row.koordinat_durumu).includes('ADAY') ? [] : row.guncel_koordinat || [];
          add(row.il,row.ilce,row.koy,lat,lng,row.sulaleler || []);
        }
        for(const {il,ilce,koy,konum,sulaleler,eslesme_kesin,tarihi_yerlesim_kaydi} of rows){
          if(!il||!ilce||!koy||eslesme_kesin===false||tarihi_yerlesim_kaydi)continue;
          const [lng,lat]=konum||[null,null];
          add(il,ilce,koy,lat,lng,sulaleler||[]);
        }
        return [...places.values()].map(place=>({...place,families:[...place.families].map(([key,name])=>[name,key])}));
      }).catch(error=>{index=null;throw error});
    }
    const [locatedPlaces,historicPlaces]=await Promise.all([index,loadHistoricIndex()]);
    const found=locatedPlaces.flatMap(({families,...place})=>{
      const matches=families.filter(([,key])=>key.includes(needle)).map(([name])=>name);
      return matches.length?[{...place,matches}]:[];
    });
    for (const {families,...place} of historicPlaces) {
      const matches=families.filter(([,key])=>key.includes(needle)).map(([name])=>name);
      if(!matches.length)continue;
      // Preserve archival evidence even if a current map point has the same village name.
      // The historic result has no verified coordinates and opens its own NFS source.
      found.push({...place,matches});
    }
    if(normalize(ArchiveFamilyAudit.name).includes(needle)){
      for(const {il,ilce,koy,coords} of ArchiveFamilyAudit.records){
        if(!coords)continue;
        const [lat,lng]=coords;
        const existing=found.find(place=>Math.abs(place.lat-lat)<.0001 && Math.abs(place.lng-lng)<.0001 &&
          normalize(place.il)===normalize(il) && normalize(place.ilce)===normalize(ilce));
        if(existing)existing.matches.push(ArchiveFamilyAudit.name);
        else found.push({il,ilce,name:koy,lat,lng,matches:[ArchiveFamilyAudit.name]});
      }
    }
    return found;
  }
  function createLayer(map) {
    map.createPane('archiveFamilyMatches').style.zIndex='550';
    return L.layerGroup().addTo(map);
  }
  function show(layer, matches, select) {
    layer.clearLayers();
    for(const place of matches){
      if(!Number.isFinite(place.lat)||!Number.isFinite(place.lng))continue;
      const label=document.createElement('span');
      label.textContent=[place.name,...(place.matches||[])].join(' · ');
      L.circleMarker([place.lat,place.lng],{pane:'archiveFamilyMatches',radius:10,weight:2,color:'#fff',
        fillColor:'#1769ce',fillOpacity:1,bubblingMouseEvents:false})
        .bindTooltip(label).on('click',()=>select(place)).addTo(layer);
    }
  }
  function fit(map, matches) {
    const located=matches.filter(place=>Number.isFinite(place.lat)&&Number.isFinite(place.lng));
    if(located.length)map.fitBounds(L.latLngBounds(located.map(place=>[place.lat,place.lng])),
      {padding:[32,32],maxZoom:11,animate:false});
  }
  window.ArchiveFamilySearch = {createLayer,find,show,fit,loadMapIndex};
})();
