(() => {
  'use strict';
  const sanjakStyle = {color:'#285778', stroke:false};
  const files = new Map();
  const kazaAliases = {boyabad:'boyabat', milasmesudiye:'milas', vezirkopru:'kopru'};
  function kazaKey(value) {
    const key = String(value ?? '').toLocaleLowerCase('tr').replace(/ı/g, 'i')
      .normalize('NFKD').replace(/[^a-z0-9]/g, '');
    return kazaAliases[key] || key;
  }

  function load(name) {
    if (files.has(name)) return files.get(name);
    const pending = fetch('./historical/nfs/' + name + '.txt')
      .then(async res => {
        if (!res.ok) throw Error('HTTP ' + res.status);
        const encoded = (await res.text()).trim();
        const bytes = Uint8Array.from(atob(encoded), char => char.charCodeAt(0));
        return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
      }).catch(error => {files.delete(name);throw error;});
    files.set(name, pending);
    return pending;
  }

  function interiorLabelPoint(type, coordinates) {
    const polygons=type==='MultiPolygon'?coordinates:[coordinates];
    let best=null;
    for(const polygon of polygons){
      const outer=polygon[0];
      if(!outer?.length)continue;
      const lats=outer.map(point=>point[1]);
      const south=Math.min(...lats), height=Math.max(...lats)-south;
      for(const fraction of [.5,.3,.7,.15,.85]){
        const lat=south+height*fraction, edges=[];
        for(const ring of polygon){
          for(let i=1;i<ring.length;i++){
            const [x1,y1]=ring[i-1], [x2,y2]=ring[i];
            if((y1>lat)===(y2>lat))continue;
            edges.push(x1+(x2-x1)*(lat-y1)/(y2-y1));
          }
        }
        edges.sort((a,b)=>a-b);
        for(let i=0;i+1<edges.length;i+=2){
          const score=(edges[i+1]-edges[i])*height*(1-Math.abs(fraction-.5));
          if(!best||score>best.score)best={lat,lng:(edges[i]+edges[i+1])/2,score};
        }
      }
    }
    return best;
  }

  function draw(layer, areas, {onSelect, pane, kazaNames} = {}) {
    for (const area of areas) {
      const [level, , sancak, , , type, coordinates] = area;
      if (level !== 1) continue;
      const outline = L.geoJSON({type, coordinates}, {
        pane, interactive:!!onSelect, style:{...sanjakStyle, fillOpacity:onSelect ? .035 : .025}
      });
      if (onSelect) outline.on('click', () => onSelect(area));
      outline.addTo(layer);
      const center = interiorLabelPoint(type, coordinates);
      if (!center) continue;
      const label = document.createElement('span');
      label.textContent = sancak;
      const kind = document.createElement('small');
      kind.textContent = 'SANCAK';
      label.append(kind);
      L.tooltip({permanent:true, direction:'center', interactive:false,
        className:'period-admin-name sancak', offset:[0,4]})
        .setLatLng([center.lat,center.lng]).setContent(label).addTo(layer);
    }
    void drawKaza(layer,{pane,kazaNames}).catch(e=>console.warn('NFS kaza alanları yüklenemedi',e));
  }

  const kazaState = new WeakMap();
  let kazaData;
  function loadKaza() {
    if (!kazaData) {
      kazaData = load('kaza-ortak-sinirlar-1831-1850').catch(error => {
        console.warn('Ortak kaza sınırları yüklenemedi, önceki katman gösteriliyor.', error);
        return loadPreviousKaza();
      }).catch(error => {
        kazaData = null;
        throw error;
      });
    }
    return kazaData;
  }

  function loadPreviousKaza() {
    return Promise.all([
        load('kaza-koy-havzalari-birlesik'),
        fetch('./historical/nfs/aglasun-1831-1847-sinir-taslak.json?v=20261206').then(r=>r.ok?r.json():[]).catch(e=>{console.warn('Ağlasun tarihî sınırı yüklenemedi',e);return[]}),
        fetch('./historical/nfs/corum-fihrist-sinirlari.json?v=20261206')
          .then(response => {
            if (!response.ok) throw Error('Çorum kaza sınırları: HTTP ' + response.status);
            return response.json();
          })
          .catch(error => {
            console.warn(error);
            return [];
          })
      ]).then(([data, aglasunBoundaries, corrections]) => {
        const areas = new Map(data.areas.map(area => [area.kaza, area]));
        for (const area of corrections) areas.set(area.kaza, area);
        for (const area of aglasunBoundaries) areas.set(area.kaza, area);
        return {...data, areas: [...areas.values()]};
      });
  }

  function drawKaza(layer,{pane,kazaNames}={}){
    const previous=kazaState.get(layer);
    if(previous){
      if(previous.map&&previous.refresh)previous.map.off('zoomend moveend',previous.refresh);
      if(previous.map&&previous.coverageRefresh)previous.map.off('zoomend moveend',previous.coverageRefresh);
      if(previous.coverageLayer)layer.removeLayer(previous.coverageLayer);
      if(previous.yilanlicaLayer)layer.removeLayer(previous.yilanlicaLayer);
      if(previous.map&&previous.yilanlicaRefresh)previous.map.off('zoomend moveend',previous.yilanlicaRefresh);
      if(previous.map&&previous.comparisonRefresh)previous.map.off('zoomend moveend',previous.comparisonRefresh);
      if(previous.comparisonLabels)layer.removeLayer(previous.comparisonLabels);
      if(previous.modern1936Layer)layer.removeLayer(previous.modern1936Layer);
      if(previous.map&&previous.modern1936Refresh)previous.map.off('zoomend moveend',previous.modern1936Refresh);
      layer.removeLayer(previous.labels);
      layer.removeLayer(previous.outlines);
    }
    const state={token:(previous?.token||0)+1,labels:L.layerGroup().addTo(layer),outlines:L.layerGroup().addTo(layer),map:layer._map,refresh:null};
    kazaState.set(layer,state);
    // Yılanlıca 1831–1841: 13 tarihî divana bağlı 24 GÜNCEL köy alanı.
    // Sınırları 1831 kazası gibi birleştirme; karşılaştırma katmanı.
    void fetch('./historical/nfs/yilanlica_1831_1841_divan_guncel_koy_alanlari.geojson?v=20261208',{cache:'no-cache'})
      .then(r=>{if(!r.ok)throw Error('Yılanlıca köy kapsamı HTTP '+r.status);return r.json()})
      .then(fc=>{
        if(kazaState.get(layer)!==state)return;
        const coverage=L.geoJSON(fc,{pane,interactive:false,style:{
          color:'#3567b5',weight:2,dashArray:'5 5',opacity:.9,
          fill:true,fillColor:'#83a8e3',fillOpacity:.09,smoothFactor:0
        }});
        const refresh=()=>{
          if(kazaState.get(layer)!==state)return;
          const m=layer._map;if(!m)return;
          const show=m.getZoom()>=9&&m.getBounds().intersects([[41.19,31.8],[41.42,32.18]]);
          if(show&&!layer.hasLayer(coverage))coverage.addTo(layer);
          else if(!show&&layer.hasLayer(coverage))layer.removeLayer(coverage);
        };
        state.yilanlicaLayer=coverage;state.yilanlicaRefresh=refresh;state.map=layer._map;
        if(state.map)state.map.on('zoomend moveend',refresh);refresh();
      }).catch(e=>console.warn('Yılanlıca tarihî divan/köy kapsam alanı:',e));

    // BOA 1840 NFS fihristindeki KAZA ÜYELİĞİ doğrulanan köylerin yalnız
    // güncel yerleşim geometrileri: gerçek 1840 KAZA SINIRI OLARAK ÇİZİLMEZ.
    // Tek ana haritada, belirgin kısmi kapsama katmanı.
    void fetch('./historical/nfs/duzce_kocaeli_1840_nfs_belgeli_koy_alanlari.geojson?v=20261208',{cache:'no-cache'})
      .then(r=>{if(!r.ok)throw Error('1840 NFS köy alanları HTTP '+r.status);return r.json()})
      .then(fc=>{
        if(kazaState.get(layer)!==state)return;
        const coverage=L.geoJSON(fc,{pane,interactive:false,style:{
          color:'#bd5b11',weight:2.4,dashArray:'5 3',opacity:1,
          fill:true,fillColor:'#f5b45d',fillOpacity:.17,smoothFactor:0
        }});
        const labels=L.layerGroup();
        const groups=new Map();
        for(const feature of fc.features||[]){
          const k=feature.properties?.tarihi_kaza;
          if(!k)continue;
          const center=interiorLabelPoint(feature.geometry.type,feature.geometry.coordinates);
          if(!center)continue;
          if(!groups.has(k))groups.set(k,[]);
          groups.get(k).push(center);
        }
        for(const [k,pts] of groups){
          const lat=pts.reduce((n,p)=>n+p.lat,0)/pts.length;
          const lng=pts.reduce((n,p)=>n+p.lng,0)/pts.length;
          const el=document.createElement('span');
          el.textContent=k+' 1840 · '+pts.length+' KÖY';
          el.title='NFS defterine göre kaza üyeliği bulunan köy alanları; tam tarihî kaza sınırı değildir';
          L.tooltip({permanent:true,interactive:false,direction:'center',
            className:'period-admin-name kaza',offset:[0,0]})
            .setLatLng([lat,lng]).setContent(el).addTo(labels);
        }
        const both=L.layerGroup([coverage,labels]);
        const refresh=()=>{
          if(kazaState.get(layer)!==state)return;
          const m=layer._map;if(!m)return;
          const show=m.getZoom()>=6&&m.getBounds().intersects([[40.45,29.35],[41.15,31.95]]);
          if(m.getZoom()>=9&&!both.hasLayer(labels))both.addLayer(labels);
          if(m.getZoom()<9&&both.hasLayer(labels))both.removeLayer(labels);
          if(show&&!layer.hasLayer(both))both.addTo(layer);
          if(!show&&layer.hasLayer(both))layer.removeLayer(both);
        };
        state.coverageLayer=both;state.coverageRefresh=refresh;state.map=layer._map;
        if(state.map)state.map.on('zoomend moveend',refresh);
        refresh();
      }).catch(e=>console.warn('1840 belge destekli kaza köy alanları:',e));

    return loadKaza().then(data=>{
      if(kazaState.get(layer)!==state)return 0;
      const selected=kazaNames?new Set(kazaNames.map(kazaKey)):null;
      const areas=(data.areas||[]).filter(area=>!selected||selected.has(area.key||kazaKey(area.kaza)));
      if (data.edges) {
        const visible = new Set(areas.map(area=>area.key).filter(Boolean));
        for (const edge of data.edges) {
          const shown = edge.kazas.filter(key=>visible.has(key)).length;
          if (!shown) continue;
          const shared = edge.kazas.length===2;
          L.geoJSON(edge.geometry, {
            pane, interactive:false, style:{color:'#181818',weight:shared?2.3:1.55,
              dashArray:shared?null:'5 4',opacity:.9,smoothFactor:0}
          }).addTo(state.outlines);
        }
        const names = new Map(areas.map(area=>[area.key,area.kaza]));
        for (const gap of data.uncertain || []) {
          const neighbors = gap.kazas.map(key=>names.get(key)).filter(Boolean);
          if (!neighbors.length) continue;
          const note = document.createElement('span');
          note.textContent = neighbors.join(' / ')+' · Kaza bağlılığı belirsiz';
          L.geoJSON(gap.geometry, {
            pane, interactive:true, style:{color:'#67615a',weight:1,dashArray:'2 4',
              fillColor:'#938c81',fillOpacity:.2,smoothFactor:0}
          }).bindTooltip(note).addTo(state.outlines);
        }
      }
      const centers=[];
      for(const a of areas){
        if(!['Polygon','MultiPolygon'].includes(a.geometry?.type)||!Array.isArray(a.geometry.coordinates))continue;
        if (!data.edges || !a.key) {
          L.geoJSON(a.geometry, {
            pane,interactive:false,style:{color:'#181818',weight:1.4,
              dashArray:'4 4',opacity:.85,fill:false,smoothFactor:0}
          }).addTo(state.outlines);
        }
        const center=interiorLabelPoint(a.geometry.type,a.geometry.coordinates);
        if(center)centers.push({center,area:a});
      }
      const map=layer._map;
      state.map=map;
      if(!map)return areas.length;
      const fihristPoints = data.points.filter(p =>
        !selected || selected.has(kazaKey(p.kaza)));
      const refresh=()=>{
        if(kazaState.get(layer)!==state)return;
        state.labels.clearLayers();
        if(map.getZoom()<9)return;
        const bounds=map.getBounds();
        if (map.getZoom() >= 9) {
          const visible = fihristPoints.filter(p => (map.getZoom() >= 11 || p.kaza === 'ŞARKİPARE') && bounds.contains([p.coordinates[1],p.coordinates[0]]));
          for (const point of visible.slice(0,150)) {
            const [lng,lat] = point.coordinates;
            const detail = document.createElement('div');
            const title = document.createElement('strong');
            title.textContent = point.name + ' · ' + (point.research ? 'Yerleşim eşleşmesi araştırılıyor' : point.kaza);
            detail.append(title);
            const references = [
              ...(point.nfs || []).map(record => ['NFS.d.',record]),
              ...(point.tmt || []).map(record => ['ML.VRD.TMT.d.',record])
            ];
            for (const [code,record] of references) {
              const line = document.createElement('div');
              line.textContent = 'BOA ' + code + ' ' + record.no + ' · ' + record.historic +
                (record.year ? ' · ' + record.year : '') +
                (record.kaza ? ' · ' + record.kaza + ' kazası' : '') +
                (Number.isInteger(record.hane) ? ' · ' + record.hane + ' hane' : '') +
                (record.varak ? ' · Varak ' + record.varak : record.page ? ' · Varak/sayfa ' + record.page : '') +
                (Number.isInteger(record.erkek) ? ' · ' + record.erkek + ' erkek' : '') +
                (record.note ? ' · ' + record.note : '');
              detail.append(line);
            }
            L.circleMarker([lat,lng],{radius:3.5,color:point.research?'#9b6508':'#a73322',weight:1,
              fillColor:point.research?'#fff4d8':'#a73322',fillOpacity:.9,bubblingMouseEvents:false})
              .bindTooltip(detail,{direction:'top'})
              .bindPopup(detail.cloneNode(true)).addTo(state.labels);
          }
        }
        let count=0;
        for(const {center,area} of centers){
          if(!bounds.contains([center.lat,center.lng])||count>=80)continue;
          const el=document.createElement('span');
          el.textContent=area.display_name||area.kaza;
          if(area.evidence){
            el.title='Fihriste dayalı yaklaşık kaza alanı · '+area.evidence.inside+'/'+area.evidence.points+' eşleşen köy noktası alan içinde';
          }else if(String(area.method||'').toLowerCase().includes('taslak')){
            el.title='Yaklaşık tarihî kapsam';
          }
          const small=document.createElement('small');
          small.textContent=(area.kind||'KAZA')+(area.nfs?.length?' · NFS.d. '+area.nfs.join(', '):'');
          el.append(small);
          L.tooltip({permanent:true,direction:'center',interactive:false,
            className:'period-admin-name kaza',offset:[0,0]})
            .setLatLng([center.lat,center.lng]).setContent(el).addTo(state.labels);
          count++;
        }
      };
      state.refresh=refresh;
      map.on('zoomend moveend',refresh);
      refresh();
      return areas.length;
    });
  }

  window.ArchivePeriodMap = {load, draw, loadKaza, drawKaza};
})();
