'use strict';
// Run the Journal with an in-memory index. No browser, network or third-party packages.
const assert = require('node:assert/strict');
const journal = require('./journal_bundle');
const vm = require('node:vm');

const entry = (id, title, by = 'Ada', problem = 'ice', status = '研究中') =>
  ({ id, title, by, problem, status, at: '20261227', body: '', files: [], uses: [] });
const records = [
  entry('ice', '第一块冰需要多少个水分子？'),
  entry('new-topic', '新课题标题', 'Lin', 'new-topic'),
  entry('baseline', '水分子基准', 'Lin', 'ice', '待研究'),
  ...Array.from({ length: 41 }, (_, i) => entry('ice-' + i, '冰核模型 ' + i)),
];
const element = () => ({ value: '', innerHTML: '', focus() { this.focused = true; } });
const pageInput = element(), dialogInput = element(), dialogResults = element(), showAll = element();
const dialog = {
  ...element(), setAttribute() {}, showModal() { this.open = true; }, close() { this.open = false; },
  querySelector: (q) => q === '.search input' ? dialogInput : null,
};
const results = { insertAdjacentHTML(_, html) { this.innerHTML += html; } };
const more = element(), next = element();
const items = {
  set innerHTML(_) { results.innerHTML = ''; },
  querySelector: (q) => ({ '.results': results, '.more': more, '.more button': next })[q],
  querySelectorAll: () => results.innerHTML.match(/class="item"/g) || [],
};
const main = { ...element(), querySelector: (q) => q.includes('input') ? pageInput : null };
const controls = {
  main, dialog, '#subject': element(), '#status': element(), '#showAll': showAll,
  '#num': element(), '#items': items, '#matches': dialogResults, '#clearFilters': element(),
};
const events = {};
const document = {
  getElementById: () => ({ textContent: JSON.stringify({ sha: 'test', records }) }),
  querySelector: (q) => controls[q] || element(),
  querySelectorAll: () => [],
  addEventListener: (key, fn) => { events[key] = fn; },
};
const location = { hash: '#library' };
const history = { replaceState(state, _, url) { this.state = state; if (url) location.hash = url; } };
const window = { addEventListener: document.addEventListener, scrollTo(_, y) { this.scrollY = y; } };
vm.runInNewContext(journal, {
  document, location, history, window, URLSearchParams,
});

pageInput.value = '冰核';
pageInput.oninput();
const filtered = results.innerHTML;
events.keydown({ key: '/', target: { matches: () => false }, preventDefault() {} });
assert.ok(dialogInput.focused, 'global search should focus its own input');
dialogInput.value = '＠LIN 水分子';
dialogInput.oninput();
assert.match(dialogResults.innerHTML, /#record\/baseline/);
assert.doesNotMatch(dialogResults.innerHTML, /#record\/ice-1/);
assert.equal(results.innerHTML, filtered);
assert.equal(pageInput.value, '冰核');
assert.match(main.innerHTML, /value="new-topic">new-topic<\/option>/);
assert.match(showAll.innerHTML, /#library\?q=/);
assert.equal(new URLSearchParams(showAll.innerHTML.split('?')[1].split('"')[0]).get('q'), dialogInput.value);
dialogInput.value = 'ice-1';
dialogInput.oninput();
assert.equal(dialogResults.innerHTML.match(/href="([^"]+)"/)[1], '#record/ice-1');
dialogInput.value = '<no-match>';
dialogInput.oninput();
assert.match(dialogResults.innerHTML, /没有匹配/);
assert.equal(showAll.innerHTML, '');
dialog.close();

// Follow a record on the second page and restore the list via history.
controls['#subject'].value = 'ice';
controls['#status'].value = '研究中';
controls['#status'].oninput();
assert.equal(controls['#num'].textContent, '共 41 条记录');
assert.match(location.hash, /^#library\/ice\?q=.+&status=/);
assert.equal(items.querySelectorAll().length, 20);
next.onclick();
window.scrollY = 1800;
items.onclick({ target: { closest: () => true } });
pageInput.value = controls['#status'].value = controls['#subject'].value = '';
events.hashchange();
assert.equal(pageInput.value, '冰核');
assert.equal(controls['#subject'].value, 'ice');
assert.equal(controls['#status'].value, '研究中');
assert.equal(items.querySelectorAll().length, 40);
assert.equal(window.scrollY, 1800);
next.onclick();
assert.equal(items.querySelectorAll().length, 41);
assert.equal(more.innerHTML, '');

pageInput.value = 'H+ / ? # & "冰"';
pageInput.oninput();
events.hashchange();
assert.equal(pageInput.value, 'H+ / ? # & "冰"');
assert.equal(controls['#num'].textContent, '共 0 条记录');
controls['#clearFilters'].onclick();
assert.equal(location.hash, '#library');
assert.equal(controls['#num'].textContent, '共 42 条记录');
assert.ok(controls['#clearFilters'].hidden);
