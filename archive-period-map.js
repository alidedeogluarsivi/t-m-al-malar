(() => {
  'use strict';
  const sanjakStyle = {color:'#285778', stroke:false};
  const files = new Map();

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
      kazaData = Promise.all([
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
      }).catch(error => {
        kazaData = null;
        throw error;
      });
    }
    return kazaData;
  }

  function drawKaza(layer,{pane,kazaNames}={}){
    const previous=kazaState.get(layer);
    if(previous){
      if(previous.map&&previous.refresh)previous.map.off('zoomend moveend',previous.refresh);
      if(previous.map&&previous.comparisonRefresh)previous.map.off('zoomend moveend',previous.comparisonRefresh);
      if(previous.comparisonLabels)layer.removeLayer(previous.comparisonLabels);
      if(previous.modern1936Layer)layer.removeLayer(previous.modern1936Layer);
      if(previous.map&&previous.modern1936Refresh)previous.map.off('zoomend moveend',previous.modern1936Refresh);
      layer.removeLayer(previous.labels);
      layer.removeLayer(previous.outlines);
    }
    const state={token:(previous?.token||0)+1,labels:L.layerGroup().addTo(layer),outlines:L.layerGroup().addTo(layer),map:layer._map,refresh:null};
    kazaState.set(layer,state);
    // Taşköprü: gerçek GÜNCEL mahalle geometrileriyle 1936 idarî köy listesi
    // karşılaştırması. 1840 kaza sınırı değildir. Yakınlaştırmadan çizilmez.
    void fetch('./historical/nfs/taskopru_1936_koy_guncel_geometri_karsilastirma.geojson?v=20261207')
      .then(r=>{if(!r.ok)throw Error('Taşköprü 1936 geometri HTTP '+r.status);return r.json()})
      .then(fc=>{
        if(kazaState.get(layer)!==state)return;
        const modern=L.geoJSON(fc,{
          pane,interactive:false,
          style:f=>({color:'#a85e15',weight:1.65,dashArray:'3 4',
            fillColor:'#e7a84d',fillOpacity:.10,opacity:.87,smoothFactor:0})
        });
        const refreshModern=()=>{
          if(kazaState.get(layer)!==state)return;
          const map=layer._map;if(!map)return;
          const shouldShow=map.getZoom()>=9&&map.getBounds().intersects([[40.73,29.48],[41.00,29.94]]);
          if(shouldShow&&!layer.hasLayer(modern))modern.addTo(layer);
          else if(!shouldShow&&layer.hasLayer(modern))layer.removeLayer(modern);
        };
        state.modern1936Layer=modern;
        state.modern1936Refresh=refreshModern;
        state.map=layer._map;
        if(state.map)state.map.on('zoomend moveend',refreshModern);
        refreshModern();
      })
      .catch(e=>console.warn('Taşköprü 1936 köy-geometri karşılaştırması:',e));

    // 1899 tarihli İzmit/Bolu sınırları, 1840–1842 NFS kazası sanılmasın.
    // Tek ana haritada yalnız karşılaştırma katmanı; ayrı il menüsü açılmaz.
    void fetch('./historical/nfs/izmit_bolu_1899_kaza_karsilastirma.geojson?v=20261207')
      .then(r=>{if(!r.ok)throw Error('1899 sınırı HTTP '+r.status);return r.json()})
      .then(fc=>{
        if(kazaState.get(layer)!==state)return;
        const comparisonLabels=L.layerGroup().addTo(layer);
        state.comparisonLabels=comparisonLabels;
        const views=[];
        for(const feature of fc.features||[]){
          if(!feature.geometry||!['Polygon','MultiPolygon'].includes(feature.geometry.type))continue;
          const line=L.geoJSON(feature,{pane,interactive:false,style:{
            color:'#554e92',weight:2.7,dashArray:'8 5',opacity:0.9,fill:false,smoothFactor:0
          }}).addTo(state.outlines);
          const center=interiorLabelPoint(feature.geometry.type,feature.geometry.coordinates);
          if(center)views.push({center,name:String(feature.properties?.name||'')});
        }
        const refresh1899=()=>{
          if(kazaState.get(layer)!==state)return;
          comparisonLabels.clearLayers();
          const map=layer._map;
          if(!map||map.getZoom()<9)return;
          const bounds=map.getBounds();
          for(const item of views){
            if(!bounds.contains([item.center.lat,item.center.lng]))continue;
            const label=document.createElement('span');
            label.textContent=item.name+' · 1899';
            label.title='1899 tarihli idarî karşılaştırma sınırı; 1840 NFS kazası değildir';
            L.tooltip({permanent:true,direction:'center',interactive:false,
              className:'period-admin-name kaza',offset:[0,0]})
              .setLatLng([item.center.lat,item.center.lng]).setContent(label).addTo(comparisonLabels);
          }
        };
        state.comparisonRefresh=refresh1899;
        state.map=layer._map;
        if(state.map)state.map.on('zoomend moveend',refresh1899);
        refresh1899();
      })
      .catch(error=>console.warn('1899 İzmit/Bolu karşılaştırma sınırları:',error));
    return loadKaza().then(data=>{
      if(kazaState.get(layer)!==state)return 0;
      const selected=kazaNames?new Set(kazaNames.map(v=>String(v||'').trim().toLocaleUpperCase('tr-TR'))):null;
      const areas=(data.areas||[]).filter(a=>
        (!selected||selected.has(String(a.kaza||'').toLocaleUpperCase('tr-TR'))));
      const centers=[];
      for(const a of areas){
        if(!['Polygon','MultiPolygon'].includes(a.geometry?.type)||!Array.isArray(a.geometry.coordinates))continue;
        const outline=L.geoJSON({type:'Feature',geometry:a.geometry,properties:{}},{
          pane,interactive:false,style:{color:'#000',weight:a.kind&&a.kind!=='KAZA'?1.4:3.5,
            dashArray:a.method?.includes('taslak')?'6 5':(a.kind&&a.kind!=='KAZA'?'3 5':null),opacity:1,fill:false,smoothFactor:0}
        });
        outline.addTo(state.outlines);
        const center=interiorLabelPoint(a.geometry.type,a.geometry.coordinates);
        if(center)centers.push({center,area:a});
      }
      const map=layer._map;
      state.map=map;
      if(!map)return areas.length;
      const fihristPoints = data.points.filter(p =>
        !selected || selected.has(p.kaza.toLocaleUpperCase('tr-TR')));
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
          if(String(area.method||'').toLowerCase().includes('taslak')){el.title='Kaynak haritadan sayısallaştırılmış yaklaşık sınır; kesin idarî sınır değildir.';}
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
