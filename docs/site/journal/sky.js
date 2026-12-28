'use strict';

function createSky({ $, $$, main, ico, topics, itemsOf, fieldName, ordering, titleOf, go, summaries }) {
  // Procedural illustration. The field labels select topics, not sky coordinates.
  let sky;
  function galaxy(node) {
    const W = 1600,
      H = 950;
    node.width = W;
    node.height = H;
    const ctx = node.getContext('2d');
    if (sky) {
      ctx.drawImage(sky, 0, 0);
      return;
    }
    let seed = 553;
    const rand = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
    const g = () => rand() + rand() + rand() + rand() - 2;
    const tau = 2 * Math.PI,
      cx = W * 0.5,
      cy = H * 0.5;
    const cloud = new Float32Array(W * H),
      dust = new Float32Array(W * H);
    const grain = Array.from({ length: 8 }, (_, i) =>
      Float32Array.from({ length: 65536 }, () => rand() - 0.5)
    );
    function noise(x, y, n) {
      const u = Math.floor(x),
        v = Math.floor(y),
        t = x - u,
        f = y - v;
      const a = (v * 256 + u) & 65535,
        p = grain[n];
      return (
        ((1 - t) * p[a] + t * p[(a + 1) & 65535]) * (1 - f) +
        ((1 - t) * p[(a + 256) & 65535] + t * p[(a + 257) & 65535]) * f
      );
    }
    const px = ctx.createImageData(W, H),
      rgb = px.data;
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < W; x++) {
        const i = y * W + x,
          dx = x - cx,
          dy = y - cy;
        const X = dx * 0.928 - dy * 0.373,
          Y = (dy * 0.928 + dx * 0.373) * 2.23;
        const rad = Math.sqrt(X * X + Y * Y);
        if (rad > 1060) {
          rgb[4 * i + 3] = 255;
          continue;
        }
        const t = Math.atan2(Y, X) + 3.8 * Math.log(1 + rad / 133) + 0.00038 * Y;
        let d = 0;
        for (let n = 0, f = 1 / 128; n < 8; n++, f *= 2)
          d += noise((X + 1250) * f, (Y + 1250) * f, n) / (1 + n * 0.19);
        const arms =
          Math.sin(t * 2 + 0.8 * d - 0.8) +
          0.52 * Math.cos(t * 4 + rad / 250 + d) +
          0.27 * Math.sin(t * 7 + 3 * d) +
          0.25 * Math.cos(11 * t + rad / 120);
        const r = rad / 450;
        const mist = Math.exp(-r * r * 1.23);
        const c = Math.exp(-rad / 88);
        const fade = Math.exp(-(dx * dx + dy * dy) / 186000);
        const ripple = Math.exp((arms * 0.86 + d * 1.35) * Math.min(1, rad / 160));
        const fall = Math.max(0, Math.min(1, (H * 0.5 - Math.abs(dy)) / 135, (W * 0.5 - Math.abs(dx)) / 200));
        const density = fall * mist * (0.22 + ripple * 0.57);
        cloud[i] = density;
        dust[i] = Math.max(0, 0.75 + d * 1.1);
        const dustlane = 1 - 0.7 * Math.max(0, Math.sin(t * 2 + 1.05 * d + 0.07)) * Math.min(1, rad / 110);
        const fl = density * (0.64 + rand() * 0.74) * dustlane;
        const warm = fall * (c * (0.93 + 0.35 * d) + 0.85 * Math.exp((-rad * rad) / 850));
        const shine = fall * fade;
        rgb[4 * i] = Math.min(245, fl * 24 + shine * 6 + warm * 210);
        rgb[4 * i + 1] = Math.min(248, fl * 60 + shine * 28 + warm * 191);
        rgb[4 * i + 2] = Math.min(255, fl * 109 + shine * 66 + warm * 173);
        rgb[4 * i + 3] = 255;
      }
    }
    ctx.putImageData(px, 0, 0);
    ctx.globalCompositeOperation = 'lighter';
    const colors = ['#93c6ff', '#f7ebd1', '#55baff', '#c1ecff', '#a297ff', '#258fff'];
    for (let k = 0; k < 6; k++) {
      ctx.fillStyle = colors[k];
      for (let i = 0; i < 39000; i++) {
        const x = rand() * W,
          y = rand() * H,
          j = (y | 0) * W + (x | 0),
          d = cloud[j];
        if (rand() > d * 0.64 + 0.075) continue;
        const z = rand();
        const size = 0.55 + 1.15 * z ** 3 + rand() ** 16 * 1.9;
        ctx.globalAlpha = Math.min(0.95, (0.27 + 0.72 * rand()) * (0.2 + d * 0.96) * (0.7 + 0.26 * dust[j]));
        ctx.fillRect(x, y, size, size);
      }
    }
    function glow(x, y, r, color, strength) {
      const gr = ctx.createRadialGradient(x, y, 0, x, y, r);
      gr.addColorStop(0, color);
      gr.addColorStop(0.17, color + '66');
      gr.addColorStop(0.48, color + '20');
      gr.addColorStop(1, color + '00');
      ctx.fillStyle = gr;
      ctx.globalAlpha = strength;
      ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
    }
    for (let k = 0; k < 3700; k++) {
      let x = rand() * W,
        y = rand() * H,
        d = cloud[(y | 0) * W + (x | 0)];
      if (rand() > d * 0.86 + 0.032) continue;
      const r = 1 + rand() ** 6 * 8.2,
        col = colors[(rand() * 6) | 0];
      glow(x, y, r * 3.7, col, 0.27);
      glow(x, y, r, '#dbfaff', 0.97);
      if (r > 7.6) {
        ctx.fillStyle = col;
        ctx.globalAlpha = 0.4;
        ctx.fillRect(x - r * 1.45, y - 0.5, r * 2.9, 1);
        ctx.fillRect(x - 0.5, y - r * 1.8, 1, r * 3.6);
      }
    }
    glow(cx, cy, 110, '#fff7de', 0.9);
    glow(cx, cy, 42, '#fff3ea', 0.9);
    ctx.globalAlpha = 1;
    const pixels = ctx.getImageData(0, 0, W, H),
      a = pixels.data;
    for (let i = 0; i < a.length; i += 4) {
      const max = Math.max(a[i], a[i + 1], a[i + 2]);
      a[i + 3] = max;
      if (max > 0) {
        const s = 255 / max;
        a[i] *= s;
        a[i + 1] *= s;
        a[i + 2] *= s;
      }
    }
    ctx.putImageData(pixels, 0, 0);
    sky = node;
  }
  function skyView(all = false) {
    return `<div class="skyView ${all ? 'large' : ''}"><canvas aria-hidden="true"></canvas>
    <svg class="orbits" viewBox="0 0 800 475" aria-hidden="true"><g fill="none" stroke-width=".72" transform="rotate(-22 400 237)" stroke="#93caff">
      <ellipse cx="400" cy="237" rx="332" ry="139" opacity=".38"/>
      <ellipse cx="400" cy="237" rx="343" ry="144" opacity=".55" stroke-dasharray="1 6"/>
      <ellipse cx="400" cy="237" rx="230" ry="98" opacity=".46"/>
      <ellipse cx="400" cy="237" rx="430" ry="181" opacity=".27" stroke-dasharray="3 8"/>
    </g></svg>
    ${[
      [26, 39, 'wide-binaries', '宽双星'],
      [69, 22, 'ice', '冰核形成'],
      [71, 62, 'oracle-bones', '甲骨文'],
      [37, 76, 'crystals', '晶体结构'],
      [54, 33, 'deep-mantle'],
      [17, 66, 'paper-check'],
      [61, 71, 'ai-collaboration'],
      [48, 17, 'turbulence-limit'],
      [51, 60, 'kelvin-foam'],
      [83, 37, 'plane-coloring'],
      [29, 56, 'public-data-errors'],
      [57, 82, 'qbo-disruptions'],
      [41, 43, 'color-categories'],
      [63, 46, 'quantum-spin-liquid'],
      [46, 68, 'bronze-age-tin'],
    ]
      .map(([x, y, t, label], i) =>
        !topics.includes(t) || (!all && i >= 4)
          ? ''
          : `<a class="pin ${label ? 'named' : ''}" style="left:${x}%;top:${y}%" aria-label="${ESC(titleOf(t))}" data-sky="${t}" href="#topic/${t}"><i></i>${label ? `<span>${label}</span>` : ''}</a>`
      )
      .join('')}</div>`;
  }
  function atlas() {
    main.innerHTML = `<div class="atlas"><div class="wrap page"><div class="row between"><h1 class="pageTitle">研究星图</h1>${go('#topics', '切换到课题列表')}</div><p>点选星标，浏览 ${topics.length} 个开放课题。星标的位置仅作导航。</p>
    <div class="astroGrid"><div class="skyBox">${skyView(true)}</div><div id="starInfo"></div></div><div class="choices skyNames">${ordering.map((t) => `<button data-point="${t}">${ESC(fieldName(t))}</button>`).join('')}</div></div></div>`;
    galaxy($('.skyView canvas'));
    function show(t) {
      $('#starInfo').innerHTML =
        `<div class="subject">${fieldName(t)}　/　${itemsOf(t).length} 条记录</div><h2>${ESC(titleOf(t))}</h2><p>${ESC(summaries[t])}</p><a class="btn" href="#topic/${t}">进入课题 ${ico('arrow')}</a>`;
      $$('[data-point]').forEach((b) => {
        b.classList.toggle('active', b.dataset.point === t);
        b.setAttribute('aria-pressed', b.dataset.point === t);
      });
      $$('[data-sky]').forEach((a) => a.classList.toggle('selected', a.dataset.sky === t));
    }
    $$('[data-point]').forEach((b) => (b.onclick = () => show(b.dataset.point)));
    $$('[data-sky]').forEach(
      (a) =>
        (a.onclick = (e) => {
          e.preventDefault();
          show(a.dataset.sky);
        })
    );
    if (ordering.length) show(ordering[0]);
  }

  return { skyView, galaxy, atlas };
}
