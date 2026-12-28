'use strict';
// Exercise the bundled UI against a small synthetic index, without a browser or GitHub.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const journal = require('./journal_bundle');

const entry = (id, by, extra = {}) => ({
  id,
  by,
  problem: 'ice',
  title: id,
  at: '20261220',
  status: '未经他人验证',
  uses: [],
  files: [],
  body: '',
  ...extra,
});
const records = [
  entry('ice', 'Ada'),
  entry('unknown-topic', 'Ben', {
    problem: 'unknown-topic', title: '<img onerror=bad>',
    synthesis: {
      at: '20261222', goal: '新课题目标 <svg onload=bad>', summary: '一项待核查', next: '核对 <b>对照</b>',
      focus: 'unknown-topic',
      rows: [{ id: 'ice-baseline', label: '研究结果', detail: '限制 <img>',
        check: { id: 'partial', at: '20261222', verdict: '部分核验', note: '<script>untrusted</script>' } }],
    },
  }),
  entry('old', 'Ada', { status: '已有更新版本' }),
  entry('ice-baseline', 'Ada', { title: '<script>unsafe</script>' }),
  entry('other', 'Ben'),
  entry('question', 'Ben', { status: '研究中' }),
  entry('answer', 'Ada', { about: 'question', result: 'holds', answer: true }),
  entry('self', 'Ada', { about: 'ice-baseline', result: 'holds' }),
  entry('partial', 'Ada', { about: 'other', result: 'holds', coverage: 'partial' }),
  entry('unclear', 'Ada', { about: 'other', result: 'inconclusive' }),
  entry('progress', 'Ada', { about: 'question', result: null, progress: true, reported_result: 'partly' }),
  entry('circular', 'Ben', { about: 'other', result: 'holds', review_state: 'excluded' }),
  entry('pending', 'Ben', { about: 'other', result: 'partly', review_state: 'pending' }),
  entry('reply', 'Ben', {
    about: 'ice-baseline',
    up: 'ice-baseline',
    uses: ['ice-baseline'],
    result: 'partly',
  }),
];
const elements = new Map();
const events = {};
function el(id) {
  if (!elements.has(id))
    elements.set(id, {
      innerHTML: '',
      value: '',
      dataset: {},
      setAttribute() {},
      close() {},
      focus() {},
      querySelector() {
        return null;
      },
      insertAdjacentHTML(_, html) {
        this.innerHTML += html;
      },
      getBoundingClientRect() {
        return { top: 0 };
      },
    });
  return elements.get(id);
}
const document = {
  getElementById: () => ({ textContent: JSON.stringify({ sha: 'test', records }) }),
  querySelector: el,
  querySelectorAll: (q) => (q === '.filter select' ? [el('#resultFilter'), el('#reviewTopic')] : []),
  addEventListener: (k, fn) => {
    events[k] = fn;
  },
};
const location = { hash: '#person/ada' };
vm.runInNewContext(journal, {
  document,
  location,
  URLSearchParams,
  window: { addEventListener: document.addEventListener, scrollTo() {} },
});
const html = (id) => el(id).innerHTML;
assert.match(html('main'), /研究记录<span>6</);
assert.match(html('main'), /复核他人<span>2</);
assert.match(html('main'), /他人回应<span>1</);
assert.match(html('#featuredWork'), /#compare\/reply/);
assert.doesNotMatch(html('#profileMain') + html('#featuredWork'), /<script>unsafe/);
function openPanel(panel) {
  el('.profile').onclick({ target: { closest: () => ({ dataset: { panel } }) } });
}
openPanel('checks');
assert.match(html('#profileResults'), /部分核验，已核内容一致/);
assert.match(html('#profileResults'), /无法判定/);
el('#authorType').oninput({ target: { value: 'partial' } });
assert.equal(el('#profileMatchCount').textContent, '1 条');
assert.doesNotMatch(html('#profileResults'), /无法判定/);
openPanel('replies');
assert.equal(el('#profileMatchCount').textContent, '1 条');
assert.match(html('#profileResults'), /复核了/);
assert.doesNotMatch(html('#profileResults'), /接续了|引用了/);

function go(hash) {
  location.hash = hash;
  events.hashchange();
}
// An answer is a contribution and a reply, not a successful verification.
go('#person/ben');
openPanel('replies');
el('#authorType').oninput({ target: { value: '解答' } });
assert.equal(el('#profileMatchCount').textContent, '2 条');
assert.match(html('#profileResults'), /#compare\/answer/);
assert.doesNotMatch(html('#profileResults'), /结果一致/);
go('#tasks');
assert.match(html('main'), /新手任务/);
assert.match(html('main'), /参与能力/);
assert.match(html('main'), /长期/);
assert.match(html('#work'), /&lt;img onerror=bad&gt;/);
assert.doesNotMatch(html('#work'), /<img onerror|#lab\/wind|#lab\/oracle/);
go('#ai');
assert.match(el('#instruction').value, /自主探索/);
assert.match(el('#instruction').value, /explore --lang zh/);
assert.doesNotMatch(el('#instruction').value, /ice-baseline/);
go('#ai/ice-baseline');
assert.match(el('#instruction').value, /ice-baseline/);
assert.doesNotMatch(el('#instruction').value, /unsafe/);
assert.match(el('#instruction').value, /不要自动投稿/);
go('#reviews');
assert.doesNotMatch(html('#reviewRows'), /#compare\/(answer|progress)/);
assert.match(html('#reviewRows'), /不计入状态/);
assert.match(html('#reviewRows'), /等待确认/);
el('#resultFilter').value = 'agree';
el('#resultFilter').onchange();
assert.doesNotMatch(html('#reviewRows'), /#compare\/(answer|circular)/);
el('#resultFilter').value = 'other';
el('#resultFilter').onchange();
assert.doesNotMatch(html('#reviewRows'), /#compare\/(progress|pending)/);
el('#resultFilter').value = 'unclear';
el('#resultFilter').onchange();
assert.match(html('#reviewRows'), /无法判定/);
go('#topic/unknown-topic');
assert.match(html('#topicBody'), /新课题目标 &lt;svg/);
assert.match(html('#topicBody'), /#record\/partial/);
assert.match(html('#topicBody'), /&lt;script&gt;untrusted/);
assert.doesNotMatch(html('#topicBody'), /<script>|<img|<svg onload|晶体研究综述/);
