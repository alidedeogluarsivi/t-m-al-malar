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

  // A competing inland kaza must never overprint Gerze's verified mapped outline.
  // Clip only the displayed border segments, preserving original source geometries.
  function outsideBorder(geometry, blocker) {
    const ring=blocker.coordinates[0];
    function inside(p) {
      let hit=false;
      for(let i=0,j=ring.length-1;i<ring.length;j=i++){
        const a=ring[i],b=ring[j];
        if((a[1]>p[1])!==(b[1]>p[1]) &&
            p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])hit=!hit;
      }
      return hit;
    }
    function crossings(a,b){
      const ts=[0,1],dx=b[0]-a[0],dy=b[1]-a[1];
      for(let i=0;i<ring.length-1;i++){
        const p=ring[i],q=ring[i+1],ex=q[0]-p[0],ey=q[1]-p[1];
        const d=dx*ey-dy*ex;
        if(Math.abs(d)<1e-12)continue;
        const t=((p[0]-a[0])*ey-(p[1]-a[1])*ex)/d;
        const u=((p[0]-a[0])*dy-(p[1]-a[1])*dx)/d;
        if(t>1e-8&&t<1-1e-8&&u>=0&&u<=1)ts.push(t);
      }
      return [...new Set(ts)].sort((x,y)=>x-y);
    }
    const polys=geometry.type==='MultiPolygon'?geometry.coordinates:[geometry.coordinates];
    const lines=[];
    for(const poly of polys)for(const path of poly){
      for(let i=1;i<path.length;i++){
        const a=path[i-1],b=path[i],ts=crossings(a,b);
        for(let j=1;j<ts.length;j++){
          const t0=ts[j-1],t1=ts[j],tm=(t0+t1)/2;
          if(inside([a[0]+(b[0]-a[0])*tm,a[1]+(b[1]-a[1])*tm]))continue;
          lines.push([[a[0]+(b[0]-a[0])*t0,a[1]+(b[1]-a[1])*t0],
                      [a[0]+(b[0]-a[0])*t1,a[1]+(b[1]-a[1])*t1]]);
        }
      }
    }
    return {type:'MultiLineString',coordinates:lines};
  }

  const kazaState=new WeakMap();
  let kazaData;
  function loadKaza(){
    if (!kazaData) {
      const sources = Array.from({length:8}, (_, index) =>
        'kaza-koy-havzalari-1831-1850-' + (index + 1) + '.json');
      sources.push('sinop-kaza-havzalari.json','bati-fihrist-havzalari.json','bolvadin-fihrist-havzasi.json','dazkiri-aky-fihristi.json','sarkipare-kaza-taslak-1839-1845.json','hafik-tonus-nfs-havzasi.json','zonguldak-carsamba-kaza.json','aky-gokceagac-boyabat-kaza.json');
      kazaData = Promise.all(sources.map(source =>
        fetch('./historical/nfs/' + source + '?v=20261205-yakakent-alacam')
          .then(response => {
            if (!response.ok) throw Error('Kaza sınırları HTTP ' + response.status);
            return response.json();
          })
      )).then(parts => {
        const areas = new Map();
        for (const part of parts) for (const area of part.areas) areas.set(area.kaza, area);
        const points = new Map();
        for (const part of parts) {
          for (const point of part.points || []) points.set(JSON.stringify([point.kaza,point.coordinates]),point);
        }
        return {areas:[...areas.values()],points:[...points.values()]};
      })
        .catch(error => {kazaData = null; throw error;});
    }
    return kazaData;
  }
  function drawKaza(layer,{pane,kazaNames}={}){
    const previous=kazaState.get(layer);
    if(previous){
      if(previous.map&&previous.refresh)previous.map.off('zoomend moveend',previous.refresh);
      layer.removeLayer(previous.labels);
      layer.removeLayer(previous.outlines);
    }
    const state={token:(previous?.token||0)+1,labels:L.layerGroup().addTo(layer),outlines:L.layerGroup().addTo(layer),map:layer._map,refresh:null};
    kazaState.set(layer,state);
    return loadKaza().then(data=>{
      if(kazaState.get(layer)!==state)return 0;
      const selected=kazaNames?new Set(kazaNames.map(v=>String(v||'').trim().toLocaleUpperCase('tr-TR'))):null;
      const areas=(data.areas||[]).filter(a=>
        (!selected||selected.has(String(a.kaza||'').toLocaleUpperCase('tr-TR'))));
      const centers=[];
      const gerze=(data.areas||[]).find(a=>String(a.kaza).toLocaleUpperCase('tr-TR')==='GERZE');
      const hacihamza=(data.areas||[]).find(a=>String(a.kaza).toLocaleUpperCase('tr-TR')==='HACIHAMZA');
      for(const a of areas){
        if(!['Polygon','MultiPolygon'].includes(a.geometry?.type)||!Array.isArray(a.geometry.coordinates))continue;
        let borderGeometry=a.geometry;
        if(gerze && /^SARAY\s*\(DİKMEN\)$/i.test(a.kaza) && gerze.geometry?.type==='Polygon')
          borderGeometry=outsideBorder(borderGeometry,gerze.geometry);
        if(hacihamza && a.kaza==='Kargı' && hacihamza.geometry?.type==='Polygon')
          borderGeometry=outsideBorder(borderGeometry,hacihamza.geometry);
        const outline=L.geoJSON({type:'Feature',geometry:borderGeometry,properties:{}},{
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
