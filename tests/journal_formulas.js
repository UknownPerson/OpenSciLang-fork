'use strict';
// Show records with formulas in the Journal. No browser, network or third-party packages.
const assert = require('node:assert/strict');
const journal = require('./journal_bundle');
const vm = require('node:vm');

const code = journal;
const element = () => ({ value: '', innerHTML: '', close() {} });

// The text of a record as the page shows it.
function show(body, browser = { MathMLElement: class {} }) {
  const entry = { title: '记录', by: 'Ada', problem: 'ice', status: '研究中', at: '20261227', files: [], uses: [], ai: '' };
  const records = [{ ...entry, id: 'ice', body: '' }, { ...entry, id: 'sample', body }];
  const main = { ...element(), querySelector: () => null };
  const document = {
    getElementById: () => ({ textContent: JSON.stringify({ sha: 'test', records }) }),
    querySelector: (q) => (q === 'main' ? main : element()),
    querySelectorAll: () => [],
    addEventListener() {},
  };
  const window = { addEventListener() {}, scrollTo() {} };
  vm.runInNewContext(code, {
    document, window, location: { hash: '#record/sample' }, history: {}, URL, URLSearchParams, ...browser,
  });
  return main.innerHTML.match(/<article class="read">([^]*?)<\/article>/)[1];
}
const count = (html, tag) => html.split('<' + tag).length - 1;
const text = (html) => html.replace(/<[^>]+>/g, '');

// Scripts, fractions, roots and signs.
assert.equal(show('$x_i^2$'),
  '<p><span class="whole"><math><msubsup><mi>x</mi><mi>i</mi><mn>2</mn></msubsup></math></span></p>');
assert.match(show('$$\n\\frac{a}{\\sqrt2}\n$$'),
  /<math display="block"><mfrac><mi>a<\/mi><msqrt><mn>2<\/mn><\/msqrt><\/mfrac><\/math>/);
assert.equal(text(show('Take $\\alpha\\le10^{-4}$, $f\'\\ne0$.')), 'Take α≤10−4, f′≠0.');
assert.equal(text(show('$\\mathbf v\\in\\mathbb R^3$')), '𝐯∈ℝ3');
assert.equal(count(show('$\\begin{pmatrix}1&0\\\\0&1\\end{pmatrix}$'), 'mtd'), 4);

// Signs that Markdown would read differently.
const table = show('| $|x|$ | $a_*$ |\n|---|---|\n| $b_*$ | 2 |');
assert.equal(count(table, 'th>'), 2);
assert.equal(count(table, 'td>'), 2);
assert.equal(count(table, 'math>'), 3);
assert.match(show('**$a*b$ 以内**'), /<b><span class="whole"><math>.*<\/math><\/span> 以内<\/b>/);
assert.match(show('[$x$ 的值](https://example.org/$a$b)'), /href="https:\/\/example\.org\/\$a\$b"[^>]*><span class="whole"><math>/);

// Ordinary dollar signs, code and unknown commands stay as written.
for (const plain of ['US$35 trillion and US$40 billion', 'from $5 to $10', 'costs $5 or 10$ more', '\\$x\\$', 'one $ sign',
  '首句 $x，次句 y$', '$\\unknown{x}$', '$\\frac{1}$'])
  assert.equal(show(plain), `<p>${plain}</p>`);
assert.equal(show('`$x$` 和 `$HOME`'), '<p><code>$x$</code> 和 <code>$HOME</code></p>');
assert.equal(show('```\n$x$\n```'), '<pre>$x$\n</pre>');

// Text in formulas is escaped.
const unsafe = show('$\\text{<img src=x onerror=alert(1)>}<\\mathrm{"}$');
assert.doesNotMatch(unsafe, /<img|<m?text>"/);
assert.match(unsafe, /&lt;img/);

// Long formulas may continue on the next line, and punctuation stays with the formula before it.
const long = show('（$a+b+c+d+e+f+g+h+i+j+k+l+m+n=0$）。');
assert.ok(count(long, 'wbr>') > 5);
assert.match(long, /^<p><span class="whole">（<math>/);
assert.match(long, /<\/math>）。<\/span><\/p>$/);

// Without MathML 10^4 would look like 104, so the source stays.
assert.equal(show('$10^4$', {}), '<p>$10^4$</p>');
