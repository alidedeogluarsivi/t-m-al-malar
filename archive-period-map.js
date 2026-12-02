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

  function draw(layer, areas, {onSelect, pane} = {}) {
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
    void drawKaza(layer,{pane,kazaNames:arguments[2]?.kazaNames}).catch(e=>console.warn('NFS kaza alanları yüklenemedi',e));
  }

  const kazaState=new WeakMap();
  function loadKaza(){
    return load('kaza-mahalle-alanlari').then(async data => {
      try{
        const response=await fetch('./historical/nfs/kastamonu-havza-sinirlari.json');
        if(!response.ok)throw Error('Kastamonu sınırları HTTP '+response.status);
        const regional=await response.json();
        const edits=new Map(regional.clip.map(area=>[area.kaza+'|'+area.method,area.geometry]));
        const areas=data.areas.map(area=>{
          const key=area.kaza+'|'+area.method;
          return edits.has(key)?{...area,geometry:edits.get(key)}:area;
        }).filter(area=>area.geometry);
        return {...data,areas:[...regional.areas,...areas]};
      }catch(error){console.warn('Kastamonu havza sınırları:',error);return data;}
    }).catch(async () => {
      const response=await fetch('./historical/nfs/kaza-nfs-yaklasik-20261201.json?v=20261202-kazalar-genel');
      if(!response.ok)throw Error('Kaza verisi HTTP '+response.status);
      const data=await response.json();
      return {...data,areas:data.areas.map(area=>({...area,method:'koy_konumu'}))};
    });
  }
  function drawKaza(layer,{pane,kazaNames,showEstimates=true}={}){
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
        (showEstimates||a.method!=='koy_konumu')&&
        (!selected||selected.has(String(a.kaza||'').toLocaleUpperCase('tr-TR'))));
      const centers=[];
      for(const a of areas){
        if(!['Polygon','MultiPolygon'].includes(a.geometry?.type)||!Array.isArray(a.geometry.coordinates))continue;
        const outline=L.geoJSON({type:'Feature',geometry:a.geometry,properties:{}},{
          pane,interactive:false,style:{color:a.method==='koy_konumu'?'#777':'#151515',weight:2,opacity:1,fillColor:'#e4d5bd',fillOpacity:.025}
        });
        outline.addTo(state.outlines);
        const center=interiorLabelPoint(a.geometry.type,a.geometry.coordinates);
        if(center)centers.push({center,area:a});
      }
      const map=layer._map;
      state.map=map;
      if(!map)return areas.length;
      const refresh=()=>{
        if(kazaState.get(layer)!==state)return;
        state.labels.clearLayers();
        if(map.getZoom()<9)return;
        const bounds=map.getBounds();
        let count=0;
        for(const {center,area} of centers){
          if(!bounds.contains([center.lat,center.lng])||count>=80)continue;
          const el=document.createElement('span');
          el.textContent=area.display_name||area.kaza;
          const small=document.createElement('small');
          small.textContent=(area.kind||'KAZA')+(area.candidate?' · ADAY':'')+(area.method==='koy_konumu'?' · NOKTA TAHMİNİ':'')+(area.nfs?.length?' · NFS.d. '+area.nfs.join(', '):'');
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
