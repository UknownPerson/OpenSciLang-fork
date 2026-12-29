'use strict';
// Run the public views headlessly. No network, workspace data or browser accounts.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const bundle = require('./journal_bundle');
const items = new Map(), store = new Map(), handlers = {};
const el = (id) => {
  if (!items.has(id)) items.set(id, {
    innerHTML: '', value: '', dataset: {}, close() {}, setAttribute() {},
    querySelector: el, querySelectorAll() { return []; },
  });
  return items.get(id);
};
const entry = (id, by, title, more = {}) => ({
  id, by, title, problem: 'ice', at: '20261220', uses: [], status: '研究中', body: '', files: [], ...more,
});
const data = {
  sha: 'test',
  records: [
    entry('ice', 'Ada', 'Original question'),
    entry('branch', 'Bo', 'A branch', { up: 'ice' }),
    entry('study', 'Bo', '<img onerror=oops>', { up: 'branch', publication: 'result' }),
    entry('back', 'Ada', 'Back to the question', { up: 'ice', uses: ['study'] }),
    entry('check', 'Bo', 'Partial verification', { up: 'ice', about: 'back', result: 'holds', coverage: 'partial' }),
  ],
  frontier: {
    sha: 'test', lenses: {},
    nodes: {
      check: { question: 'ice', kind: 'check', target: 'back', cites: [], counted: false, note: '<script>unsafe' },
      back: { question: 'ice', kind: 'follow', target: 'ice', cites: ['study'] },
      study: { question: 'branch', kind: 'follow', target: 'branch', cites: [] },
      branch: { question: 'branch', kind: 'question', parent: 'ice', target: 'ice', cites: [] },
      ice: { question: 'ice', kind: 'question', cites: [] },
    },
    threads: {
      ice: { events: ['check','back'], branches: ['branch'], returns: [{source: 'study', record: 'back', branch: 'branch'}], reuse: [] },
      branch: { events: ['study'], branches: [], returns: [], reuse: ['back'] },
    },
  },
};
const location = { hash: '#progress?view=return' };
const treeTab = { ...el('tree-tab'), dataset: { tab: 'tree' }, classList: { toggle() {} } };
el('.results').insertAdjacentHTML = function (_, html) { this.innerHTML += html; };
const ctx = vm.createContext({
  document: {
    getElementById: () => ({ textContent: JSON.stringify(data) }),
    querySelector: el, querySelectorAll: (q) => q === '[data-tab]' ? [treeTab] : [], addEventListener() {},
  },
  URLSearchParams, location, clearTimeout() {}, setTimeout() {},
  window: { addEventListener(k, cb) { handlers[k] = cb; }, scrollTo() {} },
  localStorage: {
    get length() { return store.size; }, key: (j) => [...store.keys()][j],
    getItem: (k) => store.get(k) || null, setItem: (k, v) => store.set(k, v),
  },
});
vm.runInContext(bundle, ctx);
function open(hash) {
  location.hash = hash;
  handlers.hashchange();
  return el('main').innerHTML;
}
assert.match(el('#question-list').innerHTML, /Original question/);
assert.doesNotMatch(el('#question-list').innerHTML, /A branch/);
const story = open('#progress/check');
assert.match(story, /分支成果如何回到原题/);
assert.match(story, /部分核验，已核内容一致 · 尚未计入/);
assert.match(story, /&lt;img onerror=oops/);
assert.doesNotMatch(story, /<script>unsafe|<img onerror/);
assert.match(open('#progress/constructor'), /没有可追溯/);
open('#feedback/check');
el('#fp-note').value = 'local secret <tag>';
el('#fp-type').value = '社区使用建议';
el('#fp-type').onchange();
el('#fp-keep').onclick();
const out = decodeURIComponent(el('#fp-open').innerHTML);
assert.match(out, /\[Help\].+\[OSL-ice\].+\[OSL-by-bo\]/);
assert.doesNotMatch(out, /local secret/);
assert.match(open('#inbox'), /#feedback\/check/);
el('#fp-actor').onchange({ target: { value: 'bo' } });
assert.match(el('main').innerHTML, /#card\/study/);
el('#fp-actor').onchange({ target: { value: 'ada' } });
assert.match(el('#fp-messages').innerHTML, /Partial verification/);
assert.doesNotMatch(el('#fp-messages').innerHTML, /<script>unsafe/);
el('#fp-read').onclick();
assert.match(el('main').innerHTML, /未读 0/);
assert.match(open('#feedback/check'), /local secret &lt;tag&gt;/);
data.records.find((x) => x.id === 'check').status = '已验证，结果一致';
location.hash = '#inbox';
vm.runInContext('(function(){' + bundle + '\n})();', ctx);
assert.match(el('#fp-messages').innerHTML, /上次已读后状态有变/);
assert.match(el('main').innerHTML, /#feedback\/check/);
open('#feedback/check');
el('#fp-delete').onclick();
assert.doesNotMatch(open('#inbox'), /class="fp-branch" href="#feedback\/check"/);

// The topic tree includes unreviewed leaves. Only up determines indentation.
open('#topic/ice');
treeTab.onclick();
const branches = el('.results').innerHTML.split('<div class="chain"').slice(1);
assert.equal(branches.length, 4);
assert.match(branches[0], /#compare\/check/);
assert.match(branches[1], /margin-left:0px.*直属课题.*引用依据（1）.*#record\/study/s);
assert.match(branches[2], /直接后续 1/);
assert.match(branches[3], /margin-left:12px.*上级.*#record\/branch.*#record\/study/s);
assert.doesNotMatch(el('.results').innerHTML, /<img onerror/);
assert.match(open('#record/back'), /上级记录.*#topic\/ice.*引用依据.*#record\/study/s);
