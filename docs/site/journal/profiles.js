'use strict';

function createProfiles({
  main,
  $,
  $$,
  people,
  key,
  feed,
  map,
  link,
  repo,
  src,
  date,
  day,
  ico,
  follows,
  save,
  storageAvailable,
  isReview,
  notify,
  fieldName,
  cover,
  by,
  badge,
  bookmark,
  go,
  ex,
  verdict,
  needsCheck,
  option,
  reviewFilter,
  shareLink,
}) {
  // A profile uses the latest public version of an entry, not topic or pool headings.
  const publicWork = feed.filter((x) => x.up !== 'pool' && x.status !== '已有更新版本');
  const authorCache = new Map(),
    profileMemory = new Map();
  const directionsByRecord = new Map();
  function direction(r) {
    if (r.problem !== 'pool') return r.problem;
    if (directionsByRecord.has(r.id)) return directionsByRecord.get(r.id);
    let ancestor = r;
    const seen = new Set();
    while (ancestor?.problem === 'pool' && ancestor.up !== 'pool' && !seen.has(ancestor.id)) {
      seen.add(ancestor.id);
      ancestor = map.get(ancestor.up || ancestor.about);
    }
    const t = ancestor?.up === 'pool' ? ancestor.id : 'pool';
    directionsByRecord.set(r.id, t);
    return t;
  }
  const isCollection = (t) => map.get(t)?.up === 'pool';
  const directionLink = (t) => (isCollection(t) ? '#record/' + t : '#topic/' + t);
  const directionLabel = (t) =>
    isCollection(t) ? '题库 · ' + (t === 'pool-classic' ? '经典与模型' : map.get(t).title) : fieldName(t);
  function researchOf(uid) {
    if (authorCache.has(uid)) return authorCache.get(uid);
    const posts = publicWork.filter((x) => key(x) === uid);
    const index = new Map(posts.map((x) => [x.id, x]));
    const checked = posts.filter((x) => isReview(x) && key(map.get(x.about)) !== uid);
    const replies = [];
    for (const other of publicWork) {
      if (key(other) === uid) continue;
      const links = [];
      function connect(id, kind) {
        if (index.has(id) && !links.some((l) => l.original.id === id && l.kind === kind))
          links.push({ kind, original: index.get(id) });
      }
      if (isReview(other)) connect(other.about, '复核');
      if (other.answer || other.progress) connect(other.about, '解答');
      if (!other.about) connect(other.up, '接续');
      other.uses.forEach((id) => {
        if (id !== other.about) connect(id, '引用');
      });
      if (links.length) replies.push({ other, links });
    }
    const directions = [...new Set(posts.map(direction))]
      .map((t) => [t, posts.filter((r) => direction(r) === t).length])
      .sort((a, b) => b[1] - a[1]);
    const data = { posts, checked, replies, directions };
    authorCache.set(uid, data);
    return data;
  }
  function monogram(r) {
    const index = people.findIndex((p) => key(r) === key(p));
    const colors = ['#4168db', '#186a8b', '#454cb3', '#126e74', '#9b5138', '#7048a4', '#255391', '#83502c'];
    return `<span class="authorIcon" style="--tone:${colors[index % colors.length]}" aria-hidden="true"><span>${ESC(r.by.slice(0, 1).toUpperCase())}</span></span>`;
  }
  function orbit(uid) {
    let seed = Number(uid) % 98281 || 121;
    const random = () => (seed = (seed * 48271) % 2147483647) / 2147483647;
    let circles = '',
      stars = '';
    for (let i = 0; i < 100; i++) {
      stars += `<circle cx="${random() * 880}" cy="${random() * 265}" r="${0.3 + random() ** 3 * 1.2}" opacity="${0.2 + random() * 0.65}"/>`;
    }
    for (let i = 0; i < 8; i++) {
      const x = 85 + i * 55,
        y = x * 0.45,
        a = random() * 6.28;
      circles += `<ellipse rx="${x}" ry="${y}" stroke="#8dd0ff" fill="none" opacity="${i % 3 === 0 ? 0.33 : 0.16}" ${i % 3 === 0 ? 'stroke-dasharray="2 5"' : ''}/>
      <g transform="translate(${x * Math.cos(a)} ${y * Math.sin(a)})"><circle r="${i % 2 ? 3 : 4.5}" fill="#96dbff"/><circle r="${i % 2 ? 8 : 13}" opacity=".15"/></g>`;
    }
    return `<svg class="authorOrbit" aria-hidden="true" viewBox="0 0 880 265" fill="#c6e7ff">${stars}<g transform="translate(558 124) rotate(-23)">${circles}</g></svg>`;
  }
  function person(uid) {
    const author = people.find((r) => key(r) === uid);
    if (!author) return community();
    const { posts, checked, replies, directions } = researchOf(uid);
    const last = posts[0] || author,
      first = posts[posts.length - 1] || author;
    const label = directionLabel;
    const recent = [...new Set(posts.slice(0, 10).map(direction))].slice(0, 3);
    const awaiting = posts.filter(needsCheck);
    const samples = [];
    const incoming = replies.filter((x) => x.links.some((l) => l.kind === '复核'));
    for (const item of incoming) {
      const src = item.links.find((l) => l.kind === '复核').original;
      if (!samples.some((x) => direction(x.original) === direction(src)))
        samples.push({ original: src, other: item.other });
      if (samples.length >= 6) break;
    }
    if (!samples.length && replies.length)
      samples.push({ original: replies[0].links[0].original, other: replies[0].other });
    const state = profileMemory.get(uid) || {
      tab: 'overview',
      topic: '',
      type: '',
      q: '',
      limit: 12,
      example: 0,
      expanded: false,
    };
    profileMemory.set(uid, state);
    const followText = () => (follows.has(uid) ? ico('check', 17) + '已关注' : ico('add', 17) + '关注作者');
    const tabs = [
      ['overview', '主页概览'],
      ['works', '研究记录', posts.length],
      ['checks', '复核他人', checked.length],
      ['replies', '他人回应', replies.length],
    ];
    const seeProfile = `<a href="https://github.com/${encodeURIComponent(author.by)}" target="_blank" rel="noopener noreferrer" class="githubProfile">${ico('github', 17)} GitHub ${ico('up', 13)}</a>`;
    main.innerHTML = `<div class="profile">
      <section class="authorCover"><div class="wrap">${orbit(uid)}
        <div class="profilePath"><a href="#community">社区贡献者</a>${ico('right', 13)}个人主页</div>
        <div class="identity">${monogram(author)}
          <div class="identityInfo"><h1>@${ESC(author.by)}</h1>
          <div class="profileSubjects">${recent.length ? '最近参与 ' : ''}${recent.map((t) => `<a href="${directionLink(t)}">${ESC(label(t))}</a>`).join('<span>·</span>')}</div>
          <div class="profileDates">${ico('time', 14)}${first.at.slice(0, 8) === last.at.slice(0, 8) ? '记录日期 ' + date(first.at) : '最早记录 ' + date(first.at) + '　 / 　最近记录 ' + date(last.at)}</div>
          </div>
          <div class="authorActions"><button data-follow="${ESC(uid)}" class="btn" aria-pressed="${follows.has(uid)}">${followText()}</button>${shareLink(posts.find(x => x.publication) || author)}${seeProfile}</div>
        </div>
      </div></section>
      <div class="profileNav"><nav class="wrap" aria-label="个人主页栏目">${tabs.map(([id, name, n]) => `<button data-panel="${id}">${name}${n === undefined ? '' : `<span>${n}</span>`}</button>`).join('')}</nav></div>
      <div class="wrap profileLayout"><section id="profileMain"></section><aside id="profileSide"></aside></div>
    </div>`;
    const area = $('#profileMain'),
      side = $('#profileSide');
    const fbtn = $('[data-follow]');
    fbtn.onclick = (e) => {
      e.stopPropagation();
      const was = follows.has(uid);
      if (was) follows.delete(uid);
      else follows.add(uid);
      save();
      fbtn.innerHTML = followText();
      fbtn.setAttribute('aria-pressed', !was);
      notify((was ? '已取消关注' : '已加入我的关注') + (storageAvailable() ? '' : '，仅本次打开有效'));
    };
    const profileDate = (x) => `<time datetime="${date(x.at).replaceAll('.', '-')}">${date(x.at)}</time>`;
    const originalLine = (r) => `<a class="sourceName" href="${link(r)}">${ESC(r.title)}</a>`;
    const profileResult = (r) =>
      `<span class="chip ${reviewFilter(r) === 'agree' ? 'green' : 'amber'}">${ESC(verdict(r))}</span>`;
    const reviewLink = (r) => `<a class="link" href="#compare/${r.id}">${ico('compare', 16)}并排对照</a>`;
    function entry(r, mode = 'works', links = []) {
      const checking = mode === 'checks',
        response = mode === 'replies';
      const direct = links[0]?.kind === '复核';
      const compare = checking || direct || links[0]?.kind === '解答';
      const kinds = [...new Set(links.map((l) => l.kind))];
      const source = checking ? map.get(r.about) : null;
      const rel = links.map(
        (l, i) =>
          `<div class="responseTo"><span>${l.kind}了</span>${originalLine(l.original)}${i !== 0 && ['复核', '解答'].includes(l.kind) ? reviewLink(r) : ''}</div>`
      );
      const orig = source
        ? `<div class="responseTo"><span>复核对象</span>${by(source)}${originalLine(source)}</div>`
        : rel.length
          ? rel[0] +
            (rel.length > 1
              ? `<details><summary>另有 ${rel.length - 1} 项关联</summary>${rel.slice(1).join('')}</details>`
              : '')
          : '';
      return `<article class="entryLine"><div class="entryHead"><div class="entryMeta">${response ? by(r) : `<a href="${directionLink(direction(r))}" class="subject">${ESC(label(direction(r)))}</a>`}
        ${response ? `<span>${kinds.join('、')}</span>` : ''}${checking || direct ? profileResult(r) : response ? '' : badge(r)}${profileDate(r)}</div>${bookmark(r)}</div>
        <h3>${originalLine(r)}</h3>${orig}
        ${compare ? reviewLink(r) : ''}</article>`;
    }
    function showExample() {
      const x = samples[state.example];
      if (!x) return;
      const { original: r, other: v } = x,
        canCheck = v.about === r.id && isReview(v),
        answer = v.about === r.id && (v.answer || v.progress);
      $('#featuredWork').innerHTML =
        `<div class="exampleTop"><a href="${directionLink(direction(r))}">${ESC(label(direction(r)))}</a>
        ${samples.length > 1 ? `<div class="arrows"><span>${state.example + 1} / ${samples.length}</span><button aria-label="上一例" data-example="-1">${ico('left', 15)}</button><button aria-label="下一例" data-example="1">${ico('right', 15)}</button></div>` : ''}</div>
        <div class="threadBlock"><div class="branch"><div class="entryMeta"><b>原记录</b>${profileDate(r)}${/待复查|分歧|不一致/.test(r.status) ? badge(r) : ''}</div><h3>${originalLine(r)}</h3></div>
        <div class="branch nextBranch"><div class="entryMeta"><b>${canCheck ? '复核' : answer ? '解答' : '回应'}</b>${by(v)}${canCheck ? profileResult(v) : ''}${profileDate(v)}</div><h3>${originalLine(v)}</h3></div></div>
        <div class="exampleFoot">${canCheck || answer ? reviewLink(v) : go(link(v), '阅读回应')}${go(link(r), '阅读原记录')}</div>`;
    }
    function drawSide() {
      const dirs = state.expanded ? directions : directions.slice(0, 5);
      side.innerHTML = `<section class="sideUnit"><div class="unitTitle"><h2>参与方向</h2><span>共 ${directions.length} 个</span></div>
        <div class="subjectPick">${dirs.map(([t, n]) => `<button data-choose="${t}" aria-label="查看${ESC(label(t))}的 ${n} 条记录" aria-pressed="${state.tab === 'works' && state.topic === t}">${isCollection(t) ? `<span class="poolSymbol">${ico('book', 19)}</span>` : `<img src="${cover(t)}" alt="">`}<span>${ESC(label(t))}</span><b>${n} 条</b>${ico('right', 14)}</button>`).join('')}</div>
        ${directions.length > 5 ? `<button data-expand aria-expanded="${state.expanded}" class="showMore">${state.expanded ? '收起方向' : '展开全部 ' + directions.length + ' 个方向'}${ico('right', 15)}</button>` : ''}
      </section>
      ${
        awaiting.length
          ? `<section class="helpVerify"><div>${ico('shield', 19)}<b>参与复核</b></div>
      <p>还有 ${awaiting.length} 条记录需要进一步复核。可以从一项计算或一处引用开始。</p>
      <button class="link" data-pending>查看待复核记录 ${ico('arrow', 16)}</button></section>`
          : ''
      }
      <details class="scopeNote"><summary>这些数字如何统计？</summary>
      <p>截至 ${day} UTC，按公开账号归集署名记录。只计最新版本，含待验证题库的研究，不含课题首页和分组页。参与方向按课题统计，题库按原有分组细分，“经典与模型”指“经典著作、模型与科学猜想”。日期来自记录，与注册时间无关。</p><p>“复核他人”只计该作者对其他账号所作的复核。“他人回应”按对方记录去重，包含对作者当前记录的解答、直接复核、引用与接续。引用不代表赞同，复核只在其声明的范围内有效。</p><p>关注保存在本机浏览器。头像由作者名首字母生成。</p></details>`;
    }
    function overview() {
      const preview = posts.slice(0, 4);
      area.innerHTML = `${samples.length ? `<h2 class="unitTitle">${incoming.length ? '收到的复核' : '收到的回应'}</h2><div id="featuredWork" aria-live="polite"></div>` : ''}
        <div class="unitTitle"><h2>${posts.length > 1 ? '近期工作' : '研究记录'}</h2>${posts.length > 4 ? `<button class="link" data-all>全部 ${posts.length} 条 ${ico('arrow', 16)}</button>` : ''}</div>
        ${preview.map((r) => entry(r)).join('') || '<p class="viewNote">尚无公开的研究记录。</p>'}
        ${posts.length === 1 ? `<div class="singleNote">${go(directionLink(direction(last)), '了解所属方向')}${go('#ai/' + last.id, '让 AI 协助核对')}</div>` : ''}`;
      showExample();
    }
    function dataRows() {
      if (state.tab === 'replies') return replies.map((x) => ({ r: x.other, links: x.links }));
      return (state.tab === 'checks' ? checked : posts).map((r) => ({ r, links: [] }));
    }
    function drawResults() {
      const mode = state.tab;
      const q = state.q.trim().toLowerCase().replace(/^@/, '');
      const filtered = dataRows().filter(({ r, links }) => {
        const targets = mode === 'checks' ? [map.get(r.about)] : links.map((l) => l.original);
        if (
          q &&
          ![r, ...targets].some((x) => [x.id, x.title, x.by, x.ai].join(' ').toLowerCase().includes(q))
        )
          return false;
        if (state.topic && !(mode === 'replies' ? targets : [r]).some((x) => direction(x) === state.topic))
          return false;
        if (!state.type) return true;
        if (mode === 'replies')
          return links.some(
            (l) => l.kind === state.type && (!state.topic || state.topic === direction(l.original))
          );
        if (mode === 'checks') return reviewFilter(r) === state.type;
        if (state.type === 'waiting') return needsCheck(r);
        if (state.type === 'reviewed') return r.status.startsWith('已验证');
        return /分歧|不一致|待复查/.test(r.status);
      });
      $('#profileMatchCount').textContent = filtered.length + ' 条';
      $('#profileResults').innerHTML =
        filtered
          .slice(0, state.limit)
          .map(({ r, links }) => {
            if (mode === 'replies')
              links = [...links].sort(
                (a, b) =>
                  Number(b.kind === state.type) +
                  Number(direction(b.original) === state.topic) -
                  Number(a.kind === state.type) -
                  Number(direction(a.original) === state.topic)
              );
            return entry(r, mode, links);
          })
          .join('') ||
        `<div class="profileEmpty">${ico('book', 26)}<h3>${dataRows().length ? '没有符合筛选条件的记录' : mode === 'checks' ? '尚未收录对其他作者的复核' : '暂时没有其他作者的回应'}</h3>
        ${dataRows().length ? '<button class="link" data-reset-profile>清除筛选</button>' : '<button class="link" data-all>浏览署名记录</button>'}</div>`;
      $('#profileMore').innerHTML =
        filtered.length > state.limit
          ? `<button class="btn light" data-more>加载更多 · 剩余 ${filtered.length - state.limit} 条</button>`
          : '';
    }
    function listPanel() {
      const mode = state.tab,
        section = tabs.find((t) => t[0] === mode);
      const classifications =
        mode === 'works'
          ? [
              ['waiting', '待复核'],
              ['reviewed', '已有复核'],
              ['disputed', '分歧或待复查'],
            ]
          : mode === 'checks'
            ? [
                ['agree', '结果一致'],
                ['partial', '部分核验'],
                ['other', '部分一致或不一致'],
                ['unclear', '无法判定'],
                ['pending', '等待确认'],
                ['excluded', '不计入状态'],
              ]
            : ['复核', '解答', '引用', '接续'].map((x) => [x, x]);
      const note = {
        works: '按发表时间排列，显示每条记录当前的验证状态。',
        checks: '这里展示作者复核别人的工作时得出的结果。',
        replies: '其他作者提交的解答、复核、引用及接续研究。每条回应只计一次。',
      }[mode];
      const areas = directions.filter(
        ([t]) =>
          mode === 'works' ||
          (mode === 'checks'
            ? checked.some((v) => direction(v) === t)
            : replies.some((x) => x.links.some((l) => direction(l.original) === t)))
      );
      area.innerHTML = `<div class="unitTitle"><h2>${section[1]}</h2><span aria-live="polite" id="profileMatchCount"></span></div><p class="viewNote">${note}</p>
        ${
          section[2]
            ? `<div class="profileFilters"><label class="search">${ico('search', 17)}<input type="search" id="authorQuery" placeholder="搜索标题、作者或模型" aria-label="搜索个人主页记录"></label>
        <select id="authorField" aria-label="按方向筛选">${option('', mode === 'replies' ? '原作全部方向' : '全部方向') + areas.map(([t]) => option(t, label(t))).join('')}</select>
        <select id="authorType" aria-label="按类型筛选">${option('', '全部类型') + classifications.map(([k, n]) => option(k, n)).join('')}</select></div>`
            : ''
        }
        <div id="profileResults"></div><div id="profileMore"></div>`;
      if (section[2]) {
        $('#authorField').value = state.topic;
        $('#authorType').value = state.type;
        $('#authorQuery').value = state.q;
        for (const [el, prop] of [
          ['#authorField', 'topic'],
          ['#authorType', 'type'],
          ['#authorQuery', 'q'],
        ]) {
          $(el).oninput = (e) => {
            state[prop] = e.target.value;
            state.limit = 12;
            drawResults();
            if (prop === 'topic') drawSide();
          };
        }
      }
      drawResults();
    }
    function paint() {
      $$('[data-panel]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.panel === state.tab));
      if (state.tab === 'overview') overview();
      else listPanel();
      drawSide();
    }
    function select(tab, topic = '', type = '') {
      Object.assign(state, { tab, topic, type, q: '', limit: 12 });
      paint();
      const nav = $('.profileNav');
      if (nav.getBoundingClientRect().top < 0) nav.scrollIntoView({ block: 'start' });
    }
    $('.profile').onclick = (e) => {
      const b = e.target.closest('button');
      if (!b) return;
      const d = b.dataset;
      if (d.panel) select(d.panel);
      if (d.example) {
        state.example = (state.example + samples.length + Number(d.example)) % samples.length;
        showExample();
        $('#featuredWork [data-example="' + d.example + '"]').focus({ preventScroll: true });
      }
      if ('expand' in d) {
        state.expanded = !state.expanded;
        drawSide();
        $('[data-expand]').focus({ preventScroll: true });
      }
      if (d.choose) select('works', d.choose);
      if ('pending' in d) select('works', '', 'waiting');
      if ('all' in d) select('works');
      if ('resetProfile' in d) select(state.tab);
      if ('more' in d) {
        state.limit += 12;
        drawResults();
      }
    };
    paint();
  }

  function community() {
    main.innerHTML = `<div class="wrap page"><div class="row between"><h1 class="pageTitle">社区贡献者</h1>${go('#about', '关于 OpenSciLang')}</div><p class="lead">从一条记录认识它的作者，关注他们接下来的研究。</p>
    <div class="flow communityLinks">${go('#inbox', '个人反馈')}${go('#feedback', '反馈建议')}${go('#saved', '我的关注')}${go('#participate', '新手指南')}${ex(repo + '/issues/new?template=zh-help.yml', '发起公开求助')}${ex(repo + '/issues/new?template=zh-topic.yml', '提议课题')}</div>
    <div class="filter"><label class="search">${ico('search')}<input type="search" id="username" placeholder="搜索贡献者" aria-label="搜索贡献者"></label></div><div id="contrib"></div></div>`;
    const show = () => {
      const q = $('#username').value.trim().replace(/^@/, '').toLowerCase();
      $('#contrib').innerHTML =
        people
          .filter((r) => r.by.toLowerCase().includes(q))
          .sort((a, b) => a.by.localeCompare(b.by))
          .map((r) => {
            const { posts, directions } = researchOf(key(r));
            return `<a class="writer" href="#person/${encodeURIComponent(key(r))}">${monogram(r)}<div><h3>@${ESC(r.by)}</h3><p>${posts.length} 条研究记录 · ${directions.length} 个方向</p></div>${ico('right')}</a>`;
          })
          .join('') || '<p>未找到对应的贡献者。</p>';
    };
    $('#username').oninput = show;
    show();
  }

  return { person, community };
}
