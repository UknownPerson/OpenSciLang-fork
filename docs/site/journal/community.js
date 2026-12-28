'use strict';

// Use the same UTC calendar for the weekly permalink, seven-day window and offline edition.
const calendarDay = 86400000;
const isoDay = ms => new Date(ms).toISOString().slice(0, 10);
const stampDay = r => r.at.slice(0, 8);
const stampKey = ms => isoDay(ms).replaceAll('-', '');
const directionOf = r => r.displayTopic || r.problem;
const hasRisk = r => r.withdrawnEvidence || /分歧|不一致|待复查/.test(r.status);
const objection = r => ['check', 'correction'].includes(r.publication) && ['partly', 'fails'].includes(r.result);
function monday(ms) {
  return (Math.floor(ms / calendarDay) - (new Date(ms).getUTCDay() + 6) % 7) * calendarDay;
}

// A weekly issue is a view over the current public evidence, not a frozen copy of withdrawn work.
function weeklyIssue(events, map, start) {
  const from = stampKey(start), until = stampKey(start + 7 * calendarDay);
  const week = events.filter(r => stampDay(r) >= from && stampDay(r) < until);
  const mentions = new Map();
  for (const r of week) {
    for (const id of new Set(r.uses || [])) {
      if (id !== r.about && map.has(id)) mentions.set(id, (mentions.get(id) || 0) + 1);
    }
  }
  const agreed = r => r.status === '已验证，结果一致';
  const rank = (a, b) => Number(agreed(b)) - Number(agreed(a)) ||
    (mentions.get(b.id) || 0) - (mentions.get(a.id) || 0);
  const candidates = week.filter(r => r.publication === 'result' && !hasRisk(r)).sort(rank);
  const first = [], extra = [], seen = new Set();
  for (const r of candidates) {
    (seen.has(directionOf(r)) ? extra : first).push(r);
    seen.add(directionOf(r));
  }
  const overturned = [], disputes = [];
  for (const r of week.filter(objection)) {
    const refuted = r.result === 'fails' && map.get(r.about)?.status.startsWith('已验证，结果不一致');
    (refuted ? overturned : disputes).push(r);
  }
  const attempts = week.filter(r => r.publication === 'attempt' && !hasRisk(r))
    .sort((a, b) => Number(Boolean(b.retry)) - Number(Boolean(a.retry)) || rank(a, b));
  return {
    week, picks: first.concat(extra).slice(0, 5), attempts, overturned, disputes,
    topics: week.filter(r => r.publication === 'topic'),
  };
}

function createOutreach({ D, edition, map, key, main, $, crumb, link, date, titleOf, badge, by, go, notify, topics }) {
  const events = D.records.filter(r => r.publication).reverse();
  const records = D.records.filter(r => r.id !== r.problem && r.up !== 'pool' && r.status !== '已有更新版本');
  const checked = events.filter(r => r.publication === 'check').length;
  const authors = new Set(events.map(key)).size;
  const kinds = { result: '研究结果', check: '跨账号核验', correction: '作者更正', topic: '开设课题',
    question: '提出问题', attempt: '受阻尝试' };
  const base = 'https://ai-native-research.github.io/OpenSciLang/';
  const now = () => (edition && D.built ? Date.parse(D.built) : Date.now());
  const asOf = () => D.built ? D.built.slice(0, 16).replace('T', ' ') + ' UTC' : '当前版本';
  const field = r => directionOf(r) === 'pool' ? '待验证题库' : titleOf(directionOf(r));
  const shareLink = r => r?.publication ? `<a class="link shareEntry" href="#card/${ESC(r.id)}">分享贡献卡 ↗</a>` : '';
  const refresh = () => `<span class="pulseStamp">更新于 ${ESC(asOf())}</span><button class="link" hidden id="newEdition">加载新进展 ↻</button>`;

  function homeStrip() {
    const today = now();
    const recent = events.filter(r => stampDay(r) >= stampKey(today - 6 * calendarDay) && stampDay(r) <= stampKey(today));
    const active = new Set(recent.map(directionOf).filter(t => topics.includes(t))).size;
    return `<section class="pulseStrip" aria-label="社区动态"><div class="wrap">
      <div><b>近 7 天</b>　${active} 个课题有新动态　·　${recent.filter(r => r.publication === 'check' && objection(r)).length} 次核验指出分歧　·　${recent.filter(r => r.publication === 'correction').length} 次作者更正　·　${recent.filter(r => r.publication === 'attempt').length} 次受阻尝试</div>
      <div class="flow">${refresh()}${go('#weekly', '读科学周报')}</div></div></section>`;
  }

  // Poll only the small build marker, never a full index. Keep drafts and scroll position intact.
  let watching = false;
  function watch() {
    if (watching || !D.built) return;
    watching = true;
    setInterval(async () => {
      const button = $('#newEdition');
      if (document.hidden || !button || !button.hidden) return;
      try {
        const res = await fetch('./version.json', { cache: 'no-store' });
        if (!res.ok) return;
        const marker = await res.json();
        if (marker.built > D.built || (marker.built === D.built && marker.sha !== D.sha)) {
          button.hidden = false;
          button.onclick = () => location.reload();
        }
      } catch { /* Keep the last working snapshot when offline. */ }
    }, 120000);
  }

  const recordLink = r => `<a class="reportTitle" href="${ESC(link(r))}">${ESC(r.title)}</a>`;
  function item(r) {
    const target = map.get(r.about);
    return `<article class="reportItem"><div class="flow"><span class="subject">${ESC(field(r))}</span>${badge(r)}</div>
      ${target && objection(r) ? `<div>原结论${recordLink(target)}${badge(target)}</div><div class="small">本次核验</div>` : ''}
      ${recordLink(r)}
      <div class="flow small">${by(r)} · ${date(r.at)}
      ${target && objection(r) ? go('#compare/' + r.id, '对照原文与复核') : ''}</div></article>`;
  }

  function copyLink(hash) {
    const button = $('#copyPublic');
    button.onclick = async () => {
      const href = base + hash;
      try {
        await navigator.clipboard.writeText(href);
        notify('已复制公开链接');
      } catch {
        const input = $('#publicLink');
        input.hidden = false;
        input.value = href;
        input.select();
        notify('请手动复制链接');
      }
    };
  }

  const copyButton = label => `<button class="btn light" id="copyPublic">${label}</button>
    <input hidden id="publicLink" readonly aria-label="公开链接">`;

  function weekly(id) {
    const current = monday(now());
    const last = current - 7 * calendarDay;
    const wanted = /^\d{4}-\d\d-\d\d$/.test(id || '') ? Date.parse(id) : NaN;
    const oldest = events[events.length - 1];
    const earliest = oldest ? Math.min(last, monday(Date.parse(date(oldest.at).replaceAll('.', '-')))) : last;
    const start = wanted >= earliest && wanted <= current && wanted === monday(wanted) ? wanted : last;
    const report = weeklyIssue(events, map, start);
    const previous = start - 7 * calendarDay, next = start + 7 * calendarDay;
    const section = (heading, rows, empty) => `<section class="reportBlock"><h2>${heading}</h2>
      ${rows.length ? rows.map(item).join('') : `<p class="muted">${empty}</p>`}</section>`;
    const stop = report.attempts[0];
    const needs = topics.map(t => map.get(t)?.synthesis).filter(s => s && map.has(s.focus))
      .filter(s => s.focus !== s.topic || !map.get(s.topic).synthesis.rows.length)
      .sort((a, b) => b.counts.risk - a.counts.risk || b.counts.partial - a.counts.partial)
      .slice(0, 3);
    const archive = start !== current;
    main.innerHTML = `<div class="wrap page communityReport">
      <div class="row between">${crumb('科学周报')}${refresh()}</div>
      <header class="reportTop"><div class="flow"><b>OPENSCILANG　/　科学周报</b><span>${archive ? '已结束的一周' : '本周进行中'}</span></div>
      <h1>${isoDay(start)} — ${isoDay(start + 6 * calendarDay)}</h1>
      <p>${report.week.length} 次贡献　·　${new Set(report.week.map(key)).size} 个投稿账号　·　${report.week.filter(r => r.publication === 'check').length} 次跨账号核验</p>
      <div class="flow">${previous >= earliest ? go('#weekly/' + isoDay(previous), '上一周') : ''}
      ${next <= current ? go('#weekly/' + isoDay(next), next === current ? '本周动态' : '下一周') : ''}
      ${copyButton('复制本期链接')}</div></header>
      <details class="reportRules"><summary>每周一自动更新 · 如何选取进展和统计贡献？</summary>
        <p>按记录创建时间分周，周一 00:00 UTC 切换。历史周次按当前版本回看，核验状态会变化。首页公开记录包含迁入，投稿账号、周报和贡献卡排除迁入、旧版和未计入的复核。跨账号不能保证独立。</p>
        <p>每个课题优先选一项，先看整项一致核验，再按本周被引用次数和时间排序，最多五项。分歧或依据待复查的结果不入选。受阻尝试优先展示写明后续问题的记录。选例不代表同行评审或成果排名。</p></details>
      <div class="reportColumns"><div>
      ${section('本周进展', report.picks, '本周没有符合选取条件的新研究结果。')}
      <section class="reportBlock reportStop"><h2>本周最值得回看的失败</h2>
      ${stop ? item(stop) + `<p><b>卡在哪里</b>　${ESC(stop.obstacle || '请查看原记录的局限。')}</p>
        <p><b>再试一次</b>　${ESC(stop.retry || '先说明可以补充什么新证据。')}</p>
        ${go(stop.problem === 'pool' ? link(stop) : '#progress/' + stop.id, '查看尝试与后续')}` : '<p>本周没有符合条件的受阻记录。</p>'}
        <p class="small">核验状态只针对这份尝试记录。一次受阻不能排除整条研究路径。</p></section>
      ${section('被推翻的结论', report.overturned, '本周没有计入状态且推翻原结论的核验。')}
      ${report.disputes.length ? section('有分歧的核验与更正', report.disputes.slice(0, 3)) : ''}
      </div><aside>
      <section class="reportBlock"><h2>下一步，哪里需要帮助？</h2>
        <p class="small">按当前综述的分歧和局部核验数量选取。</p>
        ${needs.map(s => `<article class="reportItem"><b>${ESC(titleOf(s.topic))}</b><p>${ESC(s.next)}</p>${go(link(map.get(s.focus)), '查看研究材料')}</article>`).join('')}
        ${go('#tasks', '挑选新手任务')}</section>
      <section class="reportBlock"><h2>本周新增课题</h2>
        ${report.topics.map(recordLink).join('') || '<p class="muted">暂无新增公开课题。</p>'}</section>
      ${report.attempts.length > 1 ? section('其他受阻尝试', report.attempts.slice(1, 4)) : ''}
      </aside></div></div>`;
    copyLink('#weekly/' + isoDay(start));
  }

  function card(r) {
    if (!r?.publication) {
      main.innerHTML = `<div class="wrap page"><h1>这张贡献卡暂不可用</h1>${go('#community', '查看贡献者')}</div>`;
      return;
    }
    const own = events.filter(x => key(x) === key(r));
    const totals = [
      [own.length, '公开贡献'],
      [own.filter(x => x.publication === 'check').length, '跨账号核验'],
      [own.filter(x => x.publication === 'check' && objection(x)).length, '指出分歧'],
    ];
    const role = kinds[r.publication];
    const title = field(r);
    const profile = '#person/' + encodeURIComponent(key(r));
    main.innerHTML = `<div class="wrap page contributionPage">
      ${crumb('贡献者主页', profile)}<h1 class="pageTitle">分享这次科研贡献</h1>
      <div class="contributionLayout"><canvas id="creditCanvas" width="1200" height="760" aria-label="${ESC(r.by)} 贡献卡"></canvas>
      <aside><div class="subject">${ESC(role)}　·　${date(r.at)}</div>${recordLink(r)}${badge(r)}
      <p>${by(r)}　${totals.map(([n, label]) => label + ' ' + n).join(' · ')}</p>
      <div class="flow"><button class="btn" id="saveCredit">下载 PNG</button>${copyButton('复制卡片链接')}</div>
      <p class="small">数字按当前公开版本累计，排除迁入和未计入的复核。链接随记录更新，下载的图片保留此刻数据。跨账号不保证独立，指出分歧不代表已纠正错误。</p>
      ${go(profile, '查看贡献者主页')}　${go('#tasks/' + directionOf(r), '继续参与')}</aside></div></div>`;
    const canvas = $('#creditCanvas');
    paintCredit(canvas, r, role, title, totals, asOf());
    $('#saveCredit').onclick = () => {
      const a = document.createElement('a');
      a.download = 'OpenSciLang-' + r.id + '.png';
      a.href = canvas.toDataURL('image/png');
      a.click();
    };
    copyLink('#card/' + encodeURIComponent(r.id));
  }

  return { total: records.length, authors, checked, events, weekly, homeStrip, watch, card, shareLink };
}

function paintCredit(canvas, r, role, topic, totals, asOf) {
  const ctx = canvas.getContext('2d');
  const bg = ctx.createLinearGradient(0, 0, 1160, 760);
  bg.addColorStop(0, '#071933');
  bg.addColorStop(1, '#123d76');
  ctx.fillStyle = bg;
  ctx.fillRect(0, 0, 1200, 760);
  ctx.save();
  ctx.translate(1010, 118);
  ctx.rotate(-0.45);
  for (let i = 0; i < 8; i++) {
    ctx.beginPath();
    ctx.strokeStyle = 'rgba(137,210,255,0.30)';
    ctx.lineWidth = 2;
    ctx.ellipse(0, 0, 38 + 31*i, 17 + 14*i, 0, 0, 2*Math.PI);
    ctx.stroke();
    const a = i * 2.4;
    ctx.beginPath();
    ctx.arc((38 + 31*i)*Math.cos(a), (17 + 14*i)*Math.sin(a), i % 2 ? 5 : 8, 0, 2*Math.PI);
    ctx.fillStyle = i % 2 ? '#92c5ff' : '#73f1d1';
    ctx.fill();
  }
  ctx.restore();
  function line(label, x, y, size, color, width = 1060, weight = 500) {
    ctx.font = weight + ' ' + size + 'px system-ui, "Microsoft YaHei", sans-serif';
    ctx.fillStyle = color;
    const letters = Array.from(String(label).replace(/\s+/g, ' '));
    const chars = letters.slice(0, 200);
    let short = chars.length < letters.length;
    while (chars.length && ctx.measureText(chars.join('') + (short ? '…' : '')).width > width) {
      chars.pop();
      short = true;
    }
    ctx.fillText(chars.join('') + (short ? '…' : ''), x, y);
  }
  line('OpenSciLang   /   开放科学贡献者', 68, 82, 31, '#d2e6ff', 780, 650);
  line('@' + r.by, 68, 199, 69, '#fff', 780, 700);
  line(role + '　·　' + topic, 68, 277, 30, '#82eed6', 875);
  // Avoid cutting off a qualification at the end of a typical title.
  const text = Array.from(r.title.replace(/\s+/g, ' '));
  let size = 36, split;
  do {
    ctx.font = '650 ' + size + 'px system-ui, "Microsoft YaHei", sans-serif';
    split = 0;
    while (split < text.length && ctx.measureText(text.slice(0, split + 1).join('')).width < 1050) split++;
    if (ctx.measureText(text.slice(split).join('')).width < 1050 || size <= 27) break;
    size -= 3;
  } while (true);
  line(text.slice(0, split).join(''), 68, split < text.length ? 335 : 351, size, '#fff', 1050, 650);
  if (split < text.length) line(text.slice(split).join(''), 68, 382, size, '#fff', 1050, 650);
  line('记录状态　' + r.status, 68, 428, 24, '#c2d9fa');
  ctx.fillStyle = '#53749a';
  ctx.fillRect(68, 458, 1064, 2);
  totals.forEach(([n,label],i) => {
    line(n, 68 + i*359, 551, 57, '#fff', 310, 650);
    line(label, 68 + i*359, 601, 26, '#bcd5f6');
  });
  line('I contribute to open science.', 68, 685, 27, '#93f2df', 570);
  line('ai-native-research.github.io/OpenSciLang/#card/' + r.id, 68, 727, 20, '#c2d9fa', 1050);
  line(asOf, 760, 685, 23, '#c2d9fa', 390);
}
