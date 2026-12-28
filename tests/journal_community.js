'use strict';
// Exercise the actual weekly selector, routes and public card metadata. No network.
const assert = require('node:assert/strict');
const vm = require('node:vm');
const fs = require('node:fs');
const context = vm.createContext({ ESC: s => String(s).replaceAll('<', '&lt;') });
vm.runInContext(fs.readFileSync('docs/site/journal/community.js', 'utf8'), context);
const { monday, weeklyIssue, createOutreach, paintCredit } = context;
const start = Date.parse('2025-12-29T00:00:00Z');
assert.equal(monday(Date.parse('2026-01-04T23:59:59Z')), start);
assert.equal(monday(Date.parse('2026-01-05T00:00:00Z')), start + 7 * 86400000);
const item = (id, publication, extra = {}) => ({
  id, at: '20260103-010000', by: 'aa', problem: 'a', title: id,
  status: '未经他人验证', uses: [], publication, ...extra,
});
const events = [
  item('future', 'result', { at: '20260105-000000' }),
  item('before', 'result', { at: '20251228-235959' }),
  item('first', 'result', { at: '20251229-000000', status: '已验证，结果一致' }),
  item('final', 'result', { at: '20260104-235959' }),
  item('b', 'topic', { problem: 'b' }),
  item('second', 'result', { problem: 'b', title: '<img onerror=bad>' }),
  item('disputed', 'result', { status: '已验证，结论有分歧' }),
  item('unstable', 'result', { status: '已验证，结果一致，依据待复查' }),
  item('refuted', 'result', { status: '已验证，结果不一致' }),
  item('badSource', 'result', { withdrawnEvidence: true }),
  item('review', 'check', { about: 'refuted', result: 'fails' }),
  item('other', 'check', { about: 'disputed', result: 'fails' }),
  item('partial', 'check', { about: 'disputed', result: 'partly' }),
  item('subset', 'check', { about: 'second', result: 'holds', coverage: 'partial' }),
  item('unknown', 'attempt'),
  item('best', 'attempt', { retry: '<script>bad', obstacle: 'No data' }),
];
const map = new Map(events.map(r => [r.id, r]));
const report = weeklyIssue(events, map, start);
assert.equal(report.week.length, events.length - 2);
assert.equal(report.picks.map(x => x.id).join(), 'first,second,final');
assert.equal(report.attempts[0].id, 'best');
assert.equal(report.overturned.map(x => x.id).join(), 'review');
assert.equal(report.disputes.map(x => x.id).join(), 'other,partial');
assert.equal(report.topics[0].id, 'b');
assert.equal(weeklyIssue([], map, start).picks.length, 0);
const many = Array.from({length: 10}, (_, i) => item('more-' + i, 'result'));
assert.equal(weeklyIssue(many, map, start).picks.length, 5);
const main = {}, button = {};
const fields = {
  D: { records: events, built: '2026-01-05T12:00:00Z' },
  edition: true, map, key: r => r.by, main, $: () => button, crumb: () => '', link: r => '#' + r.id,
  date: t => t.slice(0,4)+'.'+t.slice(4,6)+'.'+t.slice(6,8), titleOf: t => t,
  badge: r => r.status, by: r => r.by, go: href => href, topics: ['a','b'],
};
const page = createOutreach(fields);
page.weekly('not-a-date');
assert.match(main.innerHTML, /2025-12-29 — 2026-01-04/);
assert.match(main.innerHTML, /&lt;script>/);
assert.doesNotMatch(main.innerHTML, /<script>|<img onerror/);
assert.match(main.innerHTML, /#compare\/review/);
assert.match(page.homeStrip(), /跨|次核验/);
assert.equal(page.checked, 4);
assert.equal(page.authors, 1);
assert.match(page.shareLink(map.get('second')), /#card\/second/);
assert.equal(page.shareLink(item('unconfirmed', null)), '');
page.card(undefined);
assert.match(main.innerHTML, /暂不可用/);
page.weekly('2026-01-05');
assert.match(main.innerHTML, /本周进行中/);
assert.doesNotMatch(main.innerHTML, /#compare\/review/);
const drawn = [];
const ctx = new Proxy({
  fillText: s => drawn.push(s), measureText: s => ({ width: Array.from(s).reduce((n,c) => n + (c < '一' ? 12 : 30), 0) }),
  createLinearGradient: () => ({addColorStop() {}}),
}, {get(obj, key) {return obj[key] || (() => {});}});
paintCredit({getContext: () => ctx}, {...events[0], title: '证据'.repeat(20)+'（局部核验）'}, '复核', '晶体', [[1,'公开贡献']], 'UTC');
assert(drawn.includes('OpenSciLang / 开放科学贡献者'));
assert(drawn.join('').includes('（局部核验）'));
assert(drawn.some(t => t.endsWith('#card/future')));
