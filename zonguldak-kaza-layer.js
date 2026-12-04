/* Zonguldak tarihî NFS kaza sınırları — 1831–1850 dönem katmanı.
   Harita kaynağı: historical/nfs/kaza-sinirlari-1831-1850.txt
   Yalnız harita üzerinde açılır; il / ilçe / köy menüsü oluşturmaz. */
(function () {
  'use strict';
  const url = './historical/nfs/kaza-sinirlari-1831-1850.txt?v=20261204';
  const west = [30.75, 40.55, 33.35, 42.25]; // Zonguldak, Bartın, çevresindeki tarihî kazalar
  const supported = /bendereg|eregl|devrek|yilanl|hisaron|carsamba|bartin|amasra|zonguldak|maden|yenice|safran|eflan|kuruca|ulus|akca|gokcebey|caycuma|karabuk/i;
  let layer = null, pending = null, button = null;

  const normalize = s => String(s || '').toLocaleLowerCase('tr-TR')
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '')
    .replace(/[ıİ]/g, 'i').replace(/[şŞ]/g, 's')
    .replace(/[ğĞ]/g, 'g').replace(/[üÜ]/g, 'u')
    .replace(/[öÖ]/g, 'o').replace(/[çÇ]/g, 'c');

  function bounds(coords, minmax) {
    if (!Array.isArray(coords)) return;
    if (typeof coords[0] === 'number' && typeof coords[1] === 'number') {
      minmax[0] = Math.min(minmax[0], coords[0]);
      minmax[1] = Math.min(minmax[1], coords[1]);
      minmax[2] = Math.max(minmax[2], coords[0]);
      minmax[3] = Math.max(minmax[3], coords[1]);
    } else coords.forEach(item => bounds(item, minmax));
  }
  function intersects(area) {
    if (!area.geometry || !area.geometry.coordinates) return false;
    const b = [Infinity, Infinity, -Infinity, -Infinity];
    bounds(area.geometry.coordinates, b);
    return b[0] <= west[2] && b[2] >= west[0] &&
           b[1] <= west[3] && b[3] >= west[1];
  }
  async function data() {
    if (!pending) pending = (async () => {
      const response = await fetch(url);
      if (!response.ok) throw Error('Sınır kaynağı: HTTP ' + response.status);
      const encoded = (await response.text()).trim();
      const binary = Uint8Array.from(atob(encoded), char => char.charCodeAt(0));
      const stream = new Blob([binary]).stream().pipeThrough(new DecompressionStream('gzip'));
      const payload = await new Response(stream).json();
      return (payload.areas || []).filter(area => {
        if (!area.kaza || !intersects(area)) return false;
        // Orijinal dönem poligonlarını değiştirmeden bölge içinde tut.
        return supported.test(normalize(area.kaza)) ||
          (area.kind !== 'NAHİYE' && (() => {
            const b = [Infinity, Infinity, -Infinity, -Infinity];
            bounds(area.geometry.coordinates, b);
            const centerX = (b[0] + b[2]) / 2, centerY = (b[1] + b[3]) / 2;
            return centerX >= 31.05 && centerX <= 33.0 &&
                   centerY >= 40.8 && centerY <= 42.05;
          })());
      });
    })().catch(error => { pending = null; throw error; });
    return pending;
  }
  function mapInstance() {
    if (typeof initBaseMap === 'function') initBaseMap();
    return typeof baseMap !== 'undefined' ? baseMap : null;
  }
  function remove() {
    const map = mapInstance();
    if (layer && map) map.removeLayer(layer);
    layer = null;
    if (button) { button.classList.remove('active'); button.setAttribute('aria-pressed', 'false'); }
  }
  async function toggle() {
    if (layer) { remove(); return; }
    const map = mapInstance();
    if (!map || !window.L) return;
    if (button) { button.disabled = true; button.textContent = 'SINIR YÜKLENİYOR…'; }
    let visibleYear = '1831–1850';
    try {
      let areas = await data();
      let sourceYear = '1831–1850';
      if (!areas.length) {
        // Yalnız karşılaştırma katmanı: 1899 sınırını 1845 sınırı gibi sunma.
        const older = await fetch('./historical/kazas_boundaries_1899.geojson?v=20261105');
        if (!older.ok) throw Error('1899 harita kaynağı bulunamadı');
        const fc = await older.json();
        areas = (fc.features || []).filter(f => {
          const p = f.properties || {};
          return p.Vilayet === 'Kastamonu' && p.Sanjak === 'Bolu' &&
            /Eregli \(Karadeniz\)|Bartin|Hamidiye \(Bolu\)/i.test(p.KazaName || '');
        }).map(f => ({kaza:f.properties.KazaName, geometry:f.geometry,
                      method:'1899 haritası, 1845 sınırı değildir', nfs:[]}));
        sourceYear = '1899';
        visibleYear = '1899';
      }
      if (!areas.length) throw Error('Bu bölgede kaynaklı kaza sınırı bulunamadı');
      layer = L.geoJSON({
        type: 'FeatureCollection',
        features: areas.map(area => ({
          type: 'Feature',
          geometry: area.geometry,
          properties: {kaza: area.kaza, nfs: area.nfs || [], method: area.method || ''}
        }))
      }, {
        style: {color: '#161616', weight: 2.6, opacity: .95,
                fillColor: '#e5be6c', fillOpacity: .075},
        onEachFeature: function(feature, leafletLayer) {
          const p = feature.properties;
          const names = (p.nfs || []).map(n => 'NFS.d.' + n).join(' · ');
          leafletLayer.bindPopup('<b>' + String(p.kaza).replace(/[&<>]/g, '') +
            ' KAZASI</b><br>' + sourceYear + ' TARİHÎ KAZA SINIRI' +
            (names ? '<br>' + names : '') +
            '<br><small>' + (sourceYear === '1899' ? '1899 Huber/Amasyalı HGIS çizimidir; 1845 sınırı değildir.' : 'Yerleşim / defter kanıtlarından türetilen çalışma katmanı; kesin kadastro sınırı değildir.') + '</small>');
        }
      }).addTo(map);
      if (button) { button.classList.add('active'); button.setAttribute('aria-pressed', 'true'); button.title = sourceYear === '1899' ? '1840 kaza poligonları bulunamadı: 1899 tarihî sınır karşılaştırması gösteriliyor' : '1831–1850 dönemi kaynaklı yaklaşık kaza sınırları'; }
    } catch (err) {
      console.warn('Zonguldak tarihî sınır katmanı yüklenemedi', err);
      if (button) button.title = String(err.message || err);
    } finally {
      if (button) { button.disabled = false; button.textContent = visibleYear === '1899' ? '1899 KAZA SINIRLARI (KARŞILAŞTIRMA)' : '1831–1850 KAZA SINIRLARI'; }
    }
  }
  function install() {
    if (button) return;
    const anchor = document.getElementById('sancakLayerBtn') ||
                   document.getElementById('eyaletLayerBtn');
    if (!anchor || !anchor.parentElement) return;
    button = document.createElement('button');
    button.id = 'zonguldakKazaLayerBtn';
    button.type = 'button';
    button.className = anchor.className;
    button.textContent = '1831–1850 KAZA SINIRLARI';
    button.title = 'Zonguldak ve çevresinde 1831–1850 NFS kaynaklarına dayalı yaklaşık kaza poligonları';
    button.setAttribute('aria-pressed', 'false');
    button.addEventListener('click', toggle);
    anchor.insertAdjacentElement('afterend', button);
    const other = document.getElementById('modernLayerBtn');
    if (other) other.addEventListener('click', remove);
  }
  if (document.readyState === 'loading')
    document.addEventListener('DOMContentLoaded', install, {once:true});
  else install();
})();
