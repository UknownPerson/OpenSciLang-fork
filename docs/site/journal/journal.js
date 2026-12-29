'use strict';
// Pages loads public JSON. The portable file contains the same snapshot inline.
async function readJSON(url) {
  const response = await fetch(url, { cache: 'no-cache' });
  if (!response.ok) throw new Error('Unable to load research data');
  return response.json();
}
const edition = document.getElementById('edition');
const ESC = (s) =>
  String(s ?? '').replace(
    /[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]
  );
function unavailable() {
  const panel = document.createElement('div');
  panel.className = 'wrap page';
  panel.innerHTML =
    '<h1>暂时无法加载资料</h1><p>请刷新页面，或在 GitHub 上查看原始记录。</p><div class="actions"><a class="btn light" href="#home">返回首页</a><a class="btn" href="https://github.com/ai-native-research/OpenSciLang">打开仓库</a></div>';
  document.querySelector('main').replaceChildren(panel);
}
// Records write formulas in TeX between dollar signs, as GitHub displays them. The code below turns
// them into MathML, which browsers lay out without extra fonts or programs. A formula that uses a
// command not listed here stays as written.

// Classes of the parts of a formula and the spaces between them in 1/18 em (The TeXbook, chapter 18).
const [ORD, OP, BIN, REL, OPEN, CLOSE, PUNCT, INNER] = [0, 1, 2, 3, 4, 5, 6, 7];
const GAPS = ['03450003', '33050003', '44004004', '55005005', '00000000', '03450003', '33033333', '33453033'];

// Commands and characters: i = italic letter, n = upright letter, o = operator sign.
const TEX = {};
for (const [type, kind, names] of [
  ['i', ORD, 'alpha α beta β gamma γ delta δ epsilon ϵ varepsilon ε zeta ζ eta η theta θ vartheta ϑ iota ι'],
  ['i', ORD, 'kappa κ varkappa ϰ lambda λ mu μ nu ν xi ξ pi π varpi ϖ rho ρ varrho ϱ sigma σ varsigma ς tau τ'],
  ['i', ORD, 'upsilon υ phi ϕ varphi φ chi χ psi ψ omega ω partial ∂ varGamma Γ varDelta Δ varTheta Θ'],
  ['i', ORD, 'varLambda Λ varXi Ξ varPi Π varSigma Σ varUpsilon Υ varPhi Φ varPsi Ψ varOmega Ω'],
  ['n', ORD, 'Gamma Γ Delta Δ Theta Θ Lambda Λ Xi Ξ Pi Π Sigma Σ Upsilon Υ Phi Φ Psi Ψ Omega Ω nabla ∇ infty ∞'],
  ['n', ORD, 'hbar ℏ ell ℓ Re ℜ Im ℑ aleph ℵ emptyset ∅ varnothing ∅ forall ∀ exists ∃ nexists ∄ neg ¬ top ⊤'],
  ['n', ORD, 'bot ⊥ angle ∠ triangle △ square □ prime ′ \\% % \\# # \\_ _ \\$ $ \\& &'],
  ['o', ORD, '| | vert | \\| ‖ Vert ‖ / / backslash \\ . .'],
  ['o', OP, 'sum ∑ prod ∏ coprod ∐ bigcup ⋃ bigcap ⋂ bigoplus ⨁ bigotimes ⨂ bigvee ⋁ bigwedge ⋀ bigsqcup ⨆'],
  ['o', OP, 'int ∫ iint ∬ iiint ∭ oint ∮'],
  ['o', BIN, '+ + - − * ∗ ast ∗ star ⋆ times × div ÷ pm ± mp ∓ cdot ⋅ circ ∘ bullet • cap ∩ cup ∪ uplus ⊎'],
  ['o', BIN, 'sqcap ⊓ sqcup ⊔ vee ∨ lor ∨ wedge ∧ land ∧ setminus ∖ oplus ⊕ ominus ⊖ otimes ⊗ oslash ⊘ odot ⊙'],
  ['o', BIN, 'dagger † ddagger ‡ ltimes ⋉ rtimes ⋊ diamond ⋄'],
  ['o', REL, '= = < < lt < > > gt > : : le ≤ leq ≤ leqslant ⩽ ge ≥ geq ≥ geqslant ⩾ ne ≠ neq ≠ equiv ≡ sim ∼'],
  ['o', REL, 'simeq ≃ approx ≈ cong ≅ asymp ≍ doteq ≐ triangleq ≜ propto ∝ in ∈ notin ∉ ni ∋ subset ⊂ supset ⊃'],
  ['o', REL, 'subseteq ⊆ supseteq ⊇ subsetneq ⊊ supsetneq ⊋ prec ≺ succ ≻ preceq ⪯ succeq ⪰ ll ≪ gg ≫ lesssim ≲'],
  ['o', REL, 'gtrsim ≳ mid | nmid ∤ parallel ∥ perp ⊥ vdash ⊢ models ⊨ to → rightarrow → gets ← leftarrow ←'],
  ['o', REL, 'leftrightarrow ↔ uparrow ↑ downarrow ↓ nearrow ↗ searrow ↘ Rightarrow ⇒ Leftarrow ⇐ mapsto ↦'],
  ['o', REL, 'Leftrightarrow ⇔ longrightarrow ⟶ longleftarrow ⟵ longleftrightarrow ⟷ longmapsto ⟼ implies ⟹'],
  ['o', REL, 'Longrightarrow ⟹ Longleftarrow ⟸ Longleftrightarrow ⟺ iff ⟺ hookrightarrow ↪ therefore ∴ because ∵'],
  ['o', OPEN, '( ( [ [ \\{ { lbrace { lbrack [ langle ⟨ lfloor ⌊ lceil ⌈ lvert | lVert ‖'],
  ['o', CLOSE, ') ) ] ] \\} } rbrace } rbrack ] rangle ⟩ rfloor ⌋ rceil ⌉ rvert | rVert ‖ ! ! ? ?'],
  ['o', PUNCT, ', , ; ; colon :'],
  ['o', INNER, 'ldots … dots … cdots ⋯ vdots ⋮ ddots ⋱'],
]) {
  const words = names.split(' ');
  for (let i = 0; i < words.length; i += 2) {
    const sign = words[i + 1],
      item = { type, kind, sign, limits: kind === OP && !'∫∬∭∮'.includes(sign) };
    TEX[/^[a-z]/i.test(words[i]) ? '\\' + words[i] : words[i]] = item;
    TEX[sign] ??= item;
  }
}
const FUNCTIONS = 'arccos arcsin arctan arg cos cosh cot coth csc deg dim exp hom ker lg ln log sec sin sinh tan tanh';
for (const name of FUNCTIONS.split(' ')) TEX['\\' + name] = { type: 'n', kind: OP, sign: name };
for (const name of 'det gcd inf lim liminf limsup max min Pr sup'.split(' '))
  TEX['\\' + name] = { type: 'n', kind: OP, sign: name.replace(/^lim(?=.)/, 'lim\u2009'), limits: true };

const TEX_SPACES = {
  '\\,': 3, '\\:': 4, '\\>': 4, '\\;': 5, '\\!': -3, '\\ ': 4.5, '\\\n': 4.5, '~': 4.5, '\\quad': 18, '\\qquad': 36,
};
const TEX_ACCENTS = {
  '\\hat': 'ˆ', '\\check': 'ˇ', '\\tilde': '˜', '\\bar': 'ˉ', '\\vec': '\u20d7', '\\dot': '˙', '\\ddot': '¨',
  '\\widehat': 'ˆ', '\\widetilde': '˜', '\\overbrace': '⏞', '\\underbrace': '⏟',
};
const TEX_FONTS = {
  '\\rm': 'upright', '\\bf': 'bold', '\\it': 'italic', '\\cal': 'script', '\\sf': 'sans', '\\tt': 'mono',
  '\\mathrm': 'upright', '\\mathbf': 'bold', '\\mathit': 'italic', '\\mathcal': 'script', '\\mathscr': 'script',
  '\\mathsf': 'sans', '\\mathtt': 'mono', '\\mathbb': 'double', '\\mathfrak': 'fraktur',
  '\\boldsymbol': 'slanted', '\\bm': 'slanted',
};
// Unicode has separate characters for these alphabets. First code points for A, a, 0, Α and α.
const ALPHABETS = {
  bold: [0x1d400, 0x1d41a, 0x1d7ce, 0x1d6a8, 0x1d6c2],
  slanted: [0x1d468, 0x1d482, 0x1d7ce, 0x1d71c, 0x1d736],
  italic: [0x1d434, 0x1d44e],
  script: [0x1d49c, 0x1d4b6],
  fraktur: [0x1d504, 0x1d51e],
  double: [0x1d538, 0x1d552, 0x1d7d8],
  sans: [0x1d5a0, 0x1d5ba, 0x1d7e2],
  mono: [0x1d670, 0x1d68a, 0x1d7f6],
};
// Letters that Unicode had encoded earlier, elsewhere.
const EARLIER = {
  0x1d455: 'ℎ', 0x1d49d: 'ℬ', 0x1d4a0: 'ℰ', 0x1d4a1: 'ℱ', 0x1d4a3: 'ℋ', 0x1d4a4: 'ℐ', 0x1d4a7: 'ℒ', 0x1d4a8: 'ℳ',
  0x1d4ad: 'ℛ', 0x1d4ba: 'ℯ', 0x1d4bc: 'ℊ', 0x1d4c4: 'ℴ', 0x1d506: 'ℭ', 0x1d50b: 'ℌ', 0x1d50c: 'ℑ', 0x1d515: 'ℜ',
  0x1d51d: 'ℨ', 0x1d53a: 'ℂ', 0x1d53f: 'ℍ', 0x1d545: 'ℕ', 0x1d547: 'ℙ', 0x1d548: 'ℚ', 0x1d549: 'ℝ', 0x1d551: 'ℤ',
};
function letters(text, font) {
  const starts = ALPHABETS[font] || [];
  return Array.from(text, (c) => {
    const extra = '∂ϵϑϰϕϱϖ'.indexOf(c);
    const group = [/[A-Z]/, /[a-z]/, /\d/, /[Α-Ω∇]/, /[α-ω∂ϵϑϰϕϱϖ]/].findIndex((r) => r.test(c));
    if (!starts[group]) return c;
    const place = c === '∇' || extra >= 0 ? 25 + Math.max(extra, 0) : c.charCodeAt(0) - 'Aa0Αα'.charCodeAt(group);
    return EARLIER[starts[group] + place] || String.fromCodePoint(starts[group] + place);
  }).join('');
}

function formula(tex, block) {
  tex = tex.replace(/\^(\\prime(?![a-z])|\{(\\prime)+\})/gi, (s) => "'".repeat(s.split('\\prime').length - 1));
  const token = /\s*(\\(?:[a-z]+|[^])|[^])?/iuy;
  let at = 0, // position in the source
    font = '',
    end = ''; // the token that ended the last list
  const fail = () => {
    throw new SyntaxError('Formula not supported');
  };
  const next = () => {
    token.lastIndex = at;
    const t = token.exec(tex)[1] || '';
    at = token.lastIndex;
    return t;
  };
  const look = () => {
    const start = at,
      t = next();
    at = start;
    return t;
  };
  const read = (pattern) => {
    pattern.lastIndex = at;
    const found = pattern.exec(tex);
    if (found) at = pattern.lastIndex;
    return found;
  };
  const el = (name, inner, attributes = '') => `<${name}${attributes}>${inner}</${name}>`;
  const letter = (s, upright) => el('mi', ESC(s), upright ? ' mathvariant="normal"' : '');
  const sign = (c, stretch = 'stretchy="false"') => el('mo', ESC(c), ` lspace="0" rspace="0" ${stretch}`);
  const space = (n) =>
    n < 0 ? `<mspace style="margin-left:${n / 18}em"/>` : `<mspace width="${+(n / 18).toFixed(4)}em"/>`;
  const grow = 'stretchy="true" symmetric="true"';

  // Styles are 2 for display, 1 for text and 0 for scripts, where only operators keep their spaces.
  function flow(items, style, before, cut = '') {
    const parts = items.filter((x) => x.kind !== undefined);
    parts.forEach((x, i) => {
      // A plus or minus without a term on both sides is a sign of the number.
      const left = i ? parts[i - 1].as : before,
        right = parts[i + 1]?.kind;
      const single =
        [undefined, OP, BIN, REL, OPEN, PUNCT].includes(left) || [undefined, REL, CLOSE, PUNCT].includes(right);
      x.as = x.kind === BIN && single ? ORD : x.kind;
    });
    let out = '',
      left = before;
    for (const x of items) {
      if (x.kind === undefined) {
        out += x.html;
        continue;
      }
      const apart = left === undefined ? 0 : +GAPS[left][x.as];
      if (apart && (style || (x.as === OP ? left < BIN || left === CLOSE || left === INNER : left === OP && x.as === ORD)))
        out += space(apart);
      if ([BIN, REL, PUNCT].includes(left)) out += cut;
      const digits = cut && /^<mn>(.{21,})<\/mn>$/.exec(x.html)?.[1]; // too long for one line on a phone
      out += digits ? digits.match(/.{1,10}/g).map((n) => el('mn', n)).join(cut) : x.html;
      left = x.as;
    }
    return out;
  }
  const row = (items, style, before) => {
    const out = flow(items, style, before);
    return items.length === 1 && before === undefined ? out : el('mrow', out);
  };

  // Everything up to one of the given tokens.
  function list(style, ...ends) {
    const outside = font,
      items = [];
    for (;;) {
      const t = next();
      if (ends.includes(t)) {
        end = t;
        break;
      }
      if (/^\\(display|text)style$/.test(t)) {
        const display = t[1] === 'd',
          own = display ? 2 : 1;
        items.push({ kind: ORD, html: styled(row(list(own, ...ends), own), display) });
        break;
      }
      if (t === '\\over' || t === '\\choose') {
        const parts = row(items, style) + row(list(style, ...ends), style);
        items.splice(0, items.length, t === '\\over' ? fraction(parts) : binomial(parts));
        break;
      }
      if (/^\\(rm|bf|it|cal|sf|tt)$/.test(t)) font = TEX_FONTS[t];
      else items.push(scripts(atom(t, style, true), style));
    }
    font = outside;
    return items;
  }
  const argument = (style) => {
    const x = atom(next(), style);
    return x.html;
  };
  const fraction = (parts) => ({ kind: INNER, html: el('mfrac', parts) });
  const binomial = (parts) => ({
    kind: ORD,
    html: el('mrow', sign('(', grow) + el('mfrac', parts, ' linethickness="0"') + sign(')', grow)),
  });
  const styled = (html, display, attributes = '') =>
    el('mstyle', html, ` displaystyle="${display}" scriptlevel="0"${attributes}`);

  function scripts(x, style) {
    let below = '',
      above = '',
      primes = '',
      limits = x.limits && style === 2;
    for (;;) {
      const t = look();
      if (t === '_' && !below) below = (next(), argument(0));
      else if (t === '^' && !above) above = (next(), argument(0));
      else if (t === "'") primes += (next(), '′');
      else if (t === '\\limits' || t === '\\nolimits') limits = next() === '\\limits';
      else break;
    }
    // Fonts already draw this sign raised, so it follows the letter in full size.
    if (primes) x = { ...x, html: el('mrow', x.html + sign(primes)) };
    if (!below && !above) return x;
    const name = limits ? ['munder', 'mover', 'munderover'] : ['msub', 'msup', 'msubsup'];
    return { ...x, html: el(name[below && above ? 2 : +!below], x.html + below + above) };
  }

  function delimiter(stretch) {
    const t = next();
    if (t === '.') return '';
    const found = { '<': '⟨', '>': '⟩' }[t] || (TEX[t]?.type === 'o' && TEX[t].sign);
    return found ? sign(found, stretch) : fail();
  }

  // Ordinary words, which may contain formulas of their own.
  function words() {
    if (next() !== '{') fail();
    let out = '';
    for (;;) {
      const plain = read(/(?:[^\\{}$]|\\[ %#_&$])*/y)[0].replace(/\\(.)/g, '$1');
      if (plain) out += el('mtext', ESC(plain.replace(/\s+/g, '\u00a0')));
      const t = next();
      if (t === '}') return el('mrow', out);
      if (t !== '$') fail();
      out += row(list(1, '$'), 1);
    }
  }

  function table(style, name) {
    const inline = name === 'substack',
      lined = /^(aligned|align|split|gathered)\*?$/.test(name),
      inside = lined ? 2 : inline ? 0 : 1;
    if (!inline && !lined && !/^([pbBvV]?matrix|cases)$/.test(name)) fail();
    const lines = [[]];
    do {
      const line = lines[lines.length - 1],
        right = lined && line.length % 2;
      line.push(row(list(inside, '&', '\\\\', inline ? '}' : '\\end'), inside, right ? ORD : undefined));
      if (end === '\\\\') {
        read(/\s*\[[^\]]*\]/y);
        lines.push([]);
      }
    } while (end === '&' || end === '\\\\');
    if (!inline && read(/\s*\{([a-z]+\*?)\}/iy)?.[1] !== name) fail();
    const last = lines[lines.length - 1];
    if (last.length === 1 && last[0] === '<mrow></mrow>') lines.pop();
    const css = (i) =>
      name === 'cases'
        ? 'text-align:-webkit-left;padding:.2em 1em .2em 0'
        : name === 'gathered' || inline
          ? 'padding:.1em 0'
          : lined
            ? `text-align:-webkit-${i % 2 ? 'left' : 'right'};padding:.3em 0 .3em ${i && !(i % 2) ? '2em' : 0}`
            : '';
    const cells = (line) => line.map((x, i) => el('mtd', x, css(i) && ` style="${css(i)}"`)).join('');
    const body = el('mtable', lines.map((x) => el('mtr', cells(x))).join(''), ` displaystyle="${lined}"`);
    const [open, close] = { p: '()', b: '[]', B: '{}', v: '||', V: '‖‖', c: '{' }[name[0]] || '';
    if (lined || inline || !open) return { kind: ORD, html: body };
    return { kind: INNER, html: el('mrow', sign(open, grow) + body + (close ? sign(close, grow) : '')) };
  }

  // One part of a formula without its scripts. A list reads whole numbers and words, an argument one sign.
  function atom(t, style, whole) {
    const found = TEX[t];
    if (!t || t === '}' || t === '&') fail();
    if (t === '{') return { kind: ORD, html: row(list(style, '}'), style) };
    if ('^_\''.includes(t)) {
      at--;
      return { kind: ORD, html: '<mrow></mrow>' };
    }
    if (/^[\d.]$/.test(t)) {
      if (whole) at--;
      const number = whole && read(/\d+(?:\.\d+)?|\.\d+/y);
      if (whole && !number) at++;
      if (number || t !== '.') return { kind: ORD, html: el('mn', letters(number ? number[0] : t, font)) };
    }
    if (/^[a-z]$/i.test(t)) {
      const more = whole && font ? read(/[a-z]*/iy)[0] : '';
      return { kind: ORD, html: letter(letters(t + more, font), font === 'upright') };
    }
    if (found) {
      const { type, kind, sign: s, limits } = found;
      if (type === 'o') return { kind, limits, html: sign(s, kind === OP ? 'movablelimits="false"' : undefined) };
      return { kind, limits, html: letter(letters(s, type === 'n' && font === 'slanted' ? 'bold' : font), type === 'n') };
    }
    if (t in TEX_SPACES) return { html: space(TEX_SPACES[t]) };
    if (t in TEX_FONTS) {
      const outside = font;
      font = TEX_FONTS[t];
      const html = argument(style);
      font = outside;
      return { kind: ORD, html };
    }
    if (t in TEX_ACCENTS) {
      const base = argument(style),
        brace = t.endsWith('brace'),
        wide = brace || (t.startsWith('\\wide') && base.replace(/<[^>]+>/g, '').length > 1),
        mark = wide && t === '\\widehat' ? '\u0302' : TEX_ACCENTS[t]; // only this hat grows
      const html = el(
        t === '\\underbrace' ? 'munder' : 'mover',
        base + el('mo', mark, ` stretchy="${wide}"`),
        brace ? '' : ' accent="true"'
      );
      return { kind: ORD, limits: brace, html };
    }
    if (t === '\\overline' || t === '\\underline') {
      const line = t === '\\overline' ? 'top' : 'bottom';
      return { kind: ORD, html: el('mrow', argument(style), ` style="border-${line}:1px solid;padding-${line}:.1em"`) };
    }
    if (/^\\[dt]?frac$|^\\binom$/.test(t)) {
      const own = t[1] === 'd' ? 2 : t[1] === 't' ? 1 : style,
        inside = Math.max(own - 1, 0),
        parts = argument(inside) + argument(inside);
      if (t === '\\binom') return binomial(parts);
      const x = fraction(parts);
      return own === style ? x : { ...x, html: styled(x.html, own === 2) };
    }
    const big = /^\\([bB])ig(g?)([lrm]?)$/.exec(t);
    if (big) {
      const size = (big[1] === 'b' ? 1.2 : 1.8) + (big[2] ? 1.2 : 0),
        kind = { l: OPEN, r: CLOSE, m: REL }[big[3]] ?? TEX[look()]?.kind;
      // The row keeps the size when the sign has an exponent.
      return { kind, html: el('mrow', delimiter(`${grow} minsize="${size}em" maxsize="${size}em"`)) };
    }
    if (t === '\\left') {
      const open = delimiter(grow),
        inside = flow(list(style, '\\right'), style);
      return { kind: INNER, html: el('mrow', open + inside + delimiter(grow)) };
    }
    if (t === '\\middle') return { kind: ORD, html: delimiter(grow) };
    if (t === '\\sqrt') {
      const root = look() === '[' && (next(), row(list(0, ']'), 0)),
        inside = argument(style);
      return { kind: ORD, html: root ? el('mroot', inside + root) : el('msqrt', inside) };
    }
    if (/^\\(text|textrm|mbox)$/.test(t)) return { kind: ORD, html: words() };
    if (t === '\\operatorname') {
      const limits = !!read(/\*/y),
        outside = font;
      font = 'upright';
      const html = argument(style);
      font = outside;
      return { kind: OP, limits, html };
    }
    if (t === '\\begin') return table(style, read(/\s*\{([a-z]+\*?)\}/iy)?.[1] ?? fail());
    if (t === '\\substack' && next() === '{') return table(style, 'substack');
    if (t === '\\not') {
      const x = atom(next(), style);
      return { ...x, html: x.html.replace(/([^>])(?=<\/m.>$)/u, (c) => (c + '\u0338').normalize('NFC')) };
    }
    if (/^\\(overset|underset|stackrel)$/.test(t)) {
      const mark = argument(0),
        x = atom(next(), style);
      return { ...x, html: el(t === '\\underset' ? 'munder' : 'mover', x.html + mark) };
    }
    if (t === '\\bmod') {
      const gap = space(style ? 1 : 5);
      return { kind: BIN, html: el('mrow', gap + letter('mod', true) + gap) };
    }
    if (t === '\\pmod') {
      const inside = sign('(') + letter('mod', true) + space(6) + argument(style) + sign(')');
      return { html: el('mrow', space(block ? 18 : 8) + inside) };
    }
    if (t === '\\boxed') {
      return { kind: ORD, html: styled(argument(2), true, ' style="border:1px solid;padding:.4em .5em"') };
    }
    if (t === '\\tag') return { html: el('mrow', space(36) + el('mtext', '(') + words() + el('mtext', ')')) };
    const other = /[^\x00-\x7f]|["@]/.test(t) && t + (whole ? read(/[\u3000-\u303f\u3400-\u9fff\uff00-\uffef]*/y)[0] : '');
    return other ? { kind: ORD, html: el('mtext', ESC(other)) } : fail();
  }

  const style = block ? 2 : 1,
    items = list(style, ''),
    out = flow(items, style);
  if (block) return el('math', out, ' display="block"');
  // Browsers never break a line inside MathML, so a long formula is several short ones in a row.
  const long = out.replace(/<[^>]+>/g, '').length > 24;
  return el('math', long ? flow(items, style, undefined, '</math><wbr><math>') : out);
}

// Where the formula starting at i ends, or -1 if the dollar sign is ordinary text, as in US$35.
function formulaEnd(s, i, mark) {
  const inline = mark === '$',
    start = i;
  for (let depth = 0; i < s.length; i++) {
    if (s[i] === '\\') i++;
    else if (s[i] === '{') depth++;
    else if (s[i] === '}') depth--;
    else if (inline && s[i] === '\n') return -1;
    else if (depth > 0) continue;
    else if (s.startsWith(mark, i)) break;
    else if (inline && /[`\u3000-\u303f\u3400-\u9fff\uff00-\uffef]/.test(s[i])) return -1;
  }
  const tex = s.slice(start, i),
    before = s[start - 2] || '',
    after = s[i + 1] || '';
  if (i >= s.length || !tex.trim()) return -1;
  if (!inline) return /\n\s*\n/.test(tex) ? -1 : i;
  const plain =
    /^\s|\s$/.test(tex) ||
    /\d/.test(after) || // $5 to $10
    /^\d[^\\^_={}<>]*\s[a-z]{2,}/i.test(tex) || // $5 or 10$
    (/[a-z\d]/i.test(before) && !/^[\\^_]/.test(tex)) || // US$35, but not km s$^{-1}$
    (/[a-z]/i.test(after) && /(^|[^\\a-z])[a-z]{2}/i.test(tex)); // $HOME/bin:$PATH
  return plain ? -1 : i;
}

// Takes formulas out before Markdown is read, because signs such as | and * mean something else there.
function takeFormulas(s) {
  const formulas = [],
    marks = /^[ \t]*(```|~~~)[^]*?(?:^[ \t]*\1|(?![^]))|`[^`\n]+`|\]\([^)\s]+\)|\\\$|\$\$?/gm;
  let text = '',
    from = 0;
  // Older browsers without MathML would show 10^4 as 104, so they keep the source.
  while (typeof MathMLElement === 'function') {
    const found = marks.exec(s);
    if (!found) break;
    const [mark] = found,
      end = /^\$/.test(mark) ? formulaEnd(s, marks.lastIndex, mark) : -1;
    if (end < 0) continue;
    try {
      const html = formula(s.slice(marks.lastIndex, end), mark === '$$');
      text += s.slice(from, found.index) + `\x02${formulas.push(html) - 1}\x03`;
      from = end + mark.length;
    } catch {}
    marks.lastIndex = end + mark.length;
  }
  return [text + s.slice(from), formulas];
}
async function start() {
  const D = edition ? JSON.parse(edition.textContent) : await readJSON('./research.json');
  const list = D.records,
    map = new Map(list.map((x) => [x.id, x])),
    $ = (q) => document.querySelector(q),
    $$ = (q) => Array.from(document.querySelectorAll(q)),
    main = $('main'),
    dlg = $('dialog');
  const repo = 'https://github.com/ai-native-research/OpenSciLang',
    src = repo + '/blob/' + D.sha + '/';
  const date = (x) => [x.slice(0, 4), x.slice(4, 6), x.slice(6, 8)].join('.'),
    day = date(list.reduce((s, x) => (s > x.at ? s : x.at), '')),
    key = (r) => String(r.by_id || r.by.toLowerCase());
  const paths = {
    arrow: 'M4 12h15m-6-6 6 6-6 6',
    up: 'M5 19 19 5M6 5h13v13',
    right: 'm9 6 6 6-6 6',
    close: 'M6 6l12 12M6 18 18 6',
    search: 'M20 20l-4.7-4.7M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0',
    save: 'M6 3h12a1 1 0 0 1 1 1v17l-7-5-7 5V4a1 1 0 0 1 1-1Z',
    compare: 'M3 4h7v16H3zM14 4h7v16h-7z',
    reset: 'M4 9a8.5 8.5 0 1 1 .3 7M4 3v6h6',
    move: 'M12 2v20M2 12h20M9 5l3-3 3 3M19 9l3 3-3 3M9 19l3 3 3-3M5 9l-3 3 3 3',
    add: 'M5 12h14M12 5v14',
    play: 'M6 4l14 8-14 8z',
    pause: 'M8 5v14M16 5v14',
    copy: 'M8 8h12v13H8zM15 5V3H4v13h1',
    check: 'm4 12 5 5L20 6',
    github:
      'M9 22v-3.8C5.1 19.4 4.7 16.5 3 16m12 6v-3.6c0-.9-.2-1.6-.7-2.1 3.3-.4 6.7-1.6 6.7-7.1 0-1.4-.5-2.6-1.4-3.6.1-.4.6-1.9-.1-3.7 0 0-1.2-.4-4 1.4a14 14 0 0 0-7 0c-2.8-1.8-4-1.4-4-1.4-.7 1.8-.2 3.3-.1 3.7A5.2 5.2 0 0 0 3 9.2c0 5.5 3.4 6.7 6.7 7.1-.4.4-.7 1.1-.7 1.9',
  };
  const ico = (name, w = 18) =>
    `<svg aria-hidden="true" width="${w}" height="${w}" viewBox="0 0 24 24" stroke="currentColor" stroke-linejoin="round" stroke-linecap="round" stroke-width="1.7" fill="none"><path d="${paths[name]}"/></svg>`;
  const brand = `<a href="#home" class="brand"><svg width="37" height="38" viewBox="0 0 40 40" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><g transform="translate(20,20)"><ellipse rx="18" ry="7.4"/><ellipse rx="18" ry="7.4" transform="rotate(60)"/><ellipse rx="18" ry="7.4" transform="rotate(-60)"/><circle r="3" fill="currentColor" stroke="white"/></g></svg>OpenSciLang</a>`;
  const fields = {
    'oracle-bones': '古文字学',
    crystals: '晶体物理',
    'wide-binaries': '天体物理',
    'kelvin-foam': '几何学',
    ice: '物理化学',
    'paper-check': '论文复核',
    'deep-mantle': '地球科学',
    'turbulence-limit': '流体力学',
    'quantum-spin-liquid': '凝聚态物理',
    'ai-collaboration': '科研方法',
    'public-data-errors': '数据质量',
    'bronze-age-tin': '考古学',
    'plane-coloring': '组合数学',
    'qbo-disruptions': '大气科学',
    'color-categories': '认知科学',
    pool: '待验证题库',
  };
  const short = {
    'bronze-age-tin': '三千多年前沉船里的锡，来自哪里？',
    'plane-coloring': '给无限平面涂色，六种颜色够吗？',
    'qbo-disruptions': '赤道高空的周期风为何中断？',
    'oracle-bones': '未释读的甲骨文字',
    crystals: '原子为什么会排成晶体？',
    'wide-binaries': '极弱引力下，牛顿定律还成立吗？',
    'kelvin-foam': '什么样的泡沫最省材料？',
    ice: '第一块冰需要多少个水分子？',
    'paper-check': '论文中的结论经得起复算吗？',
    'deep-mantle': '地球深处的岩石究竟有多重？',
    'turbulence-limit': '管壁附近的湍流强度有上限吗？',
    'quantum-spin-liquid': '磁矩能否像液体一样无序？',
    'ai-collaboration': '怎样让多个 AI 不犯同一个错？',
    'public-data-errors': '公开科学数据库的系统性错误与 AI 复核',
    pool: '待验证题库',
  };
  const field = (id) => fields[id] || id;
  const topics = [...new Set([...Object.keys(fields), ...list.map((r) => r.problem)])].filter(
    (t) => map.has(t) && t !== 'pool'
  );
  const roots = (r) => r.id === r.problem,
    feed = list.filter((r) => !roots(r)).reverse(),
    active = feed.filter((r) => r.problem !== 'pool'),
    related = (id) => feed.filter((x) => x.about === id && !['replaces'].includes(x.result));
  const trialID = 'uncertain-sightings',
    checkID = '20261226-150433-ephemeral6-10c9',
    iceID = 'ice-baseline',
    reviewID = 'ice-baseline-tip4p-check',
    windID = 'qbo-igra-paired-days',
    geometryID = 'plane-coloring',
    transitID = 'transit-tss-two-groups',
    transitCheckID = 'verify-0-transit-tss';
  const labIds = { wind: windID, math: geometryID, oracle: trialID, ice: iceID, transit: transitID,
    iceCheck: reviewID, oracleCheck: checkID, transitCheck: transitCheckID };
  const labByTopic = new Map([['qbo-disruptions', 'wind'], ['plane-coloring', 'math'],
    ['ice', 'ice'], ['oracle-bones', 'oracle'], ['paper-check', 'transit']]);
  function labLink(r) {
    const k = labByTopic.get(r.problem);
    if (!k || !map.has(labIds[k]) || (k === 'wind' && !D.wind)) return '';
    if (!roots(r) && ![labIds[k], labIds[k+'Check'], 'ice-90', 'transit-figure-9'].includes(r.id)) return '';
    return go('#lab/' + k, '动手研究');
  }
  const link = (r) => (roots(r) ? '#topic/' + r.id : '#record/' + r.id);
  const ex = (url, txt, cls = 'link') =>
    `<a class="${cls}" target="_blank" rel="noopener noreferrer" href="${ESC(url)}">${txt}${ico('up', 15)}</a>`;
  const by = (r) =>
    !r ? '原作者' : `<a class="by" href="#person/${encodeURIComponent(key(r))}">@${ESC(r.by)}</a>`;
  const meta = (r) => `<div class="meta">${by(r)}<time>${date(r.at)}</time></div>`;
  const badge = (r) =>
    `<span class="chip ${/分歧|不一致|复查/.test(r.status) ? 'amber' : /已验证|已解决/.test(r.status) ? 'green' : ''}">${ESC(r.status)}</span>`;
  const saved = new Set(),
    follows = new Set();
  let persistent = true;
  try {
    for (const [id, store] of [
      ['saved', saved],
      ['follows', follows],
    ])
      for (const v of JSON.parse(localStorage.getItem('osl.journal.' + id) || '[]')) store.add(v);
  } catch {
    persistent = false;
  }
  function save() {
    try {
      localStorage.setItem('osl.journal.saved', JSON.stringify([...saved]));
      localStorage.setItem('osl.journal.follows', JSON.stringify([...follows]));
    } catch {
      persistent = false;
    }
  }
  const bookmark = (r, long = false) =>
    `<button data-save="${r.id}" data-long="${+long}" aria-label="收藏${roots(r) ? '课题' : '记录'}" aria-pressed="${saved.has(r.id)}" class="${long ? 'link' : 'mark'} ${saved.has(r.id) ? 'saved' : ''}">${ico('save', 19)}${long ? (saved.has(r.id) ? '已收藏' : '收藏' + (roots(r) ? '课题' : '记录')) : ''}</button>`;
  const row = (r, compact = false) =>
    `<div class="item"><div class="content"><div class="group"><a class="subject" href="#topic/${r.problem}">${ESC(fields[r.problem] || r.problem)}</a>${badge(r)}</div><h3><a href="${link(r)}">${ESC(r.title)}</a></h3>${meta(r)}</div>${compact ? '' : bookmark(r)}</div>`;
  const head = (t, info = '', btn = '') =>
    `<div class="sectionHead"><h2>${t}${info ? `<small>${info}</small>` : ''}</h2>${btn}</div>`;
  const go = (href, txt) => `<a class="link" href="${href}">${txt} ${ico('arrow')}</a>`;
  const crumb = (t = '', to = '') =>
    `<div class="breadcrumb"><a href="#home">首页</a>${ico('right', 14)}${to ? `<a href="${to}">${t}</a>${ico('right', 14)}` : t}</div>`;
  const action = (r, txt = '参与研究') =>
    !r ? '' : `<button class="btn" data-join="${r.id}">${txt} ${ico('arrow', 17)}</button>`;

  // Topics without a cover image use a schematic, never a broken or unrelated image.
  function diagram(topic) {
    const tile = (bg, shapes) =>
      'data:image/svg+xml;charset=utf-8,' +
      encodeURIComponent(
        `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 340"><rect width="600" height="340" fill="${bg}"/>${shapes}</svg>`
      );
    const draw = (n, fn) => Array.from({ length: n }, (_, i) => fn(i)).join('');
    if (topic === 'color-categories') {
      return tile(
        '#182037',
        draw(12, (j) =>
          draw(24, (i) => {
            return `<rect x="${i * 26 - 8}" y="${j * 29}" width="25" height="28" rx="2" fill="hsl(${i * 15} 62% ${86 - 5 * j}%)"/>`;
          })
        )
      );
    }
    if (topic === 'plane-coloring') {
      const palette = ['#5f98b5', '#f3b077', '#428f8b', '#9da0d1', '#e3cb87', '#d67f78', '#c0d3db'];
      return tile(
        '#12243a',
        draw(9, (j) =>
          draw(11, (i) => {
            const k = i - Math.floor(j / 2);
            const color = palette[(k + 3 * j + 7) % 7];
            return `<path transform="translate(${i * 64 + (j % 2) * 32} ${j * 55.43})" d="M0-35 30.3-17.5V17.5L0 35 -30.3 17.5V-17.5Z" fill="${color}"/>`;
          })
        )
      );
    }
    if (topic === 'qbo-disruptions') {
      const wave = (i, x) =>
        170 + Math.sin(i * 0.15 + x * 0.0105) * 38 + Math.cos(i * 0.081 - x * 0.006) * 14 + i * 4.2;
      return tile(
        '#09233d',
        draw(97, (n) => {
          let i = n - 48;
          let d = draw(61, (j) => `${j ? 'L' : 'M'}${j * 10} ${wave(i, j * 10).toFixed(1)}`);
          return `<path d="${d}" stroke="${Math.cos(i * 0.16) > 0 ? '#8eddff' : '#efaa7a'}" stroke-width="1.8" opacity="${0.45 + Math.abs(Math.cos(i * 0.16)) * 0.5}" fill="none"/>`;
        })
      );
    }
    if (topic === 'bronze-age-tin') {
      const ingot = (x, y) =>
        `<g transform="translate(${x} ${y})"><path d="M-82 0 32-40 84-17-31 23Z" fill="url(#top)"/><path d="M-82 0-31 23-30 52-78 29Z" fill="#7d746c"/><path d="M-31 23 84-17 79 12-30 52Z" fill="url(#edge)"/><path d="M-80 0-31 23 82-17" stroke="#fae7c0" fill="none"/></g>`;
      return tile(
        '#183a40',
        `<defs><linearGradient id="top" x2="0.6" y2="1"><stop stop-color="#fff3dc"/><stop offset="1" stop-color="#989588"/></linearGradient><linearGradient id="edge"><stop stop-color="#bcb7a4"/><stop offset="1" stop-color="#535e60"/></linearGradient></defs>` +
          draw(
            14,
            (i) =>
              `<ellipse cx="335" cy="205" rx="${i * 30 + 70}" ry="${i * 14 + 34}" stroke="#c3e1d0" fill="none" opacity=".19"/>`
          ) +
          `<ellipse cx="304" cy="222" rx="169" ry="46" fill="#04131c" opacity=".45"/>` +
          ingot(270, 157) +
          ingot(329, 182) +
          ingot(210, 205) +
          ingot(267, 231) +
          ingot(273, 117) +
          ingot(331, 142) +
          ingot(210, 165) +
          ingot(267, 191) +
          ingot(271, 88) +
          ingot(219, 136)
      );
    }
    return tile(
      '#101f42',
      draw(460, (i) => {
        const r = Math.sqrt(i) * 10,
          angle = i * 2.399963;
        return `<circle cx="${(300 + Math.cos(angle) * r).toFixed(1)}" cy="${(170 + Math.sin(angle) * r).toFixed(1)}" r="${(2 + r / 53).toFixed(1)}" fill="${i % 5 === 0 ? '#ffbd82' : '#7cb9ec'}"/>`;
      })
    );
  }
  function cover(topic) {
    const image = topic === 'public-data-errors' ? 'pool' : topic;
    if (D.art?.[image]) return D.art[image];
    if (D.covers?.includes(image)) return 'art/' + image + '.webp';
    return diagram(topic);
  }

  const descriptions = {
    ice: '实验在约 90 个水分子的团簇中观察到冰核，但初步计算找到的低能结构没有冰核。温度、分子模型和搜索方法各起多大作用？',
    'oracle-bones': '遇到不认识的甲骨文字，能否结合它在卜辞中的位置、相邻的字和拓片，逐步缩小可能的解释范围？',
    'deep-mantle': '地幔底部有两片地震横波传播较慢的区域。怎样从观测中分辨温度和物质成分对岩石密度的影响？',
    'kelvin-foam': '把三维空间分成体积相同的气泡，哪一种结构能让气泡之间的膜用得最少？',
    crystals: '仅仅依靠原子间的吸引与排斥，能否证明一种规则的排列具有最低能量？',
    'wide-binaries':
      '相距很远的双星能帮我们检验微弱的引力。能否区分观测中的运动差异、隐藏的伴星和引力规律的变化？',
    'turbulence-limit': '水在光滑圆管中快速流动时，管壁附近的速度起伏会趋向一个上限吗？',
    'quantum-spin-liquid': '当相邻和斜对角的磁矩都倾向于反向排列，极低温下能否出现没有固定图案的量子自旋液体？',
    'bronze-age-tin': '商船留下的锡锭中，微量元素与同位素能把青铜时代的贸易路线追溯到哪座矿山？',
    'plane-coloring': '给平面上每个点涂色，相距一米的两点必须异色。能否找到一种只用六种颜色的涂法？',
    'color-categories': '说不同语言的人会在相似的色彩边界改变叫法吗？试着区分视觉感知与交流需要的影响。',
    'qbo-disruptions': '赤道上空周期性变化的风带偶尔会被打断。为什么只有部分扰动能中断循环？',
    'public-data-errors': '当数据库将缺失值记成零，怎样确认错误，追踪影响，并识别误报？',
    'ai-collaboration': '如果多个模型给出相同答案，该如何区分独立的支持证据和共同犯下的错误？',
    'paper-check': '选定论文中的一句引文、一处公式或一个数字，从原始材料出发检查它是否成立。',
    pool: '浏览待核查的论文、数据与既有尝试，选择一个明确的步骤，独立计算后对照。',
  };

  const summaries = Object.assign(Object.create(null), descriptions);
  for (const t of topics) if (!summaries[t]) summaries[t] = map.get(t).title;

  const option = (v, l) => `<option value="${ESC(v)}">${ESC(l)}</option>`;
  Object.assign(paths, {
    compass: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M16.5 7.5l-3 6-6 3 3-6z',
    spark: 'M10 3q1.4 8.6 9 9.5-7.6 1.3-9 9.5-1.1-8-8-9.5Q8.9 11.3 10 3Zm9-2v6m-3-3h6',
    team: 'M15 21v-2a5 5 0 0 0-5-5H7a5 5 0 0 0-5 5v2M12.5 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M16 3a4 4 0 0 1 0 8m1 3q5 .8 5 6v1',
    book: 'M12 6Q7 3 2 5v15q5-2 10 1 5-3 10-1V5q-5-2-10 1v15M6 9l2 .3M16 9.3l2-.3',
    shield: 'M12 2 3 6v4q0 8 9 12 9-4 9-12V6zM8 12l3 3 5-6',
    time: 'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2',
    layers: 'M2 7 12 2l10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
    stars: 'M4 4h3v3H4zM16 8h4v4h-4zM9 17h3v3H9zM7 6l9 3M11 17l6-5M5 7l5 10',
    full: 'M4 9V4h5m6 0h5v5M4 15v5h5m6 0h5v-5',
    left: 'm15 6-6 6 6 6',
    menu: 'M4 6h16M4 12h16M4 18h16',
    flask: 'M9 3h6m-5 0v7L4 20q-.6 1 .8 1h14.4q1.4 0 .8-1l-6-10V3M8 15h8',
    file: 'M6 2h8l5 5v15H5V2ZM14 2v6h5M9 12h6M9 16h4',
  });
  const preferred = [
    'ice',
    'oracle-bones',
    'deep-mantle',
    'kelvin-foam',
    'crystals',
    'wide-binaries',
    'turbulence-limit',
    'quantum-spin-liquid',
    'bronze-age-tin',
    'plane-coloring',
    'color-categories',
    'qbo-disruptions',
    'public-data-errors',
    'ai-collaboration',
    'paper-check',
  ];
  const ordering = [...new Set([...preferred, ...topics])].filter((t) => topics.includes(t));
  const fieldName = field,
    titleOf = (t) => short[t] || map.get(t)?.title || t;
  const groupOf = (t) =>
    !preferred.includes(t)
      ? '其他'
      : ['plane-coloring', 'kelvin-foam'].includes(t)
        ? '数学'
        : ['oracle-bones', 'color-categories', 'bronze-age-tin'].includes(t)
          ? '人文与认知'
          : ['ai-collaboration', 'paper-check', 'public-data-errors'].includes(t)
            ? '科研方法'
            : ['wide-binaries', 'qbo-disruptions', 'deep-mantle'].includes(t)
              ? '天地科学'
              : '物理与化学';
  const itemsOf = (t) => feed.filter((r) => r.problem === t);
  const people = Array.from(new Map(list.map((r) => [key(r), r])).values());
  const isReview = (r) => r.about && map.has(r.about) && !r.answer && !r.progress && r.result !== 'replaces';
  function reviewFilter(r) {
    if (r.review_state) return r.review_state;
    if (r.result === 'inconclusive') return 'unclear';
    if (r.result !== 'holds') return 'other';
    return r.coverage === 'partial' ? 'partial' : 'agree';
  }
  const reviews = feed.filter(isReview);
  const { skyView, galaxy, atlas } = createSky({
    $,
    $$,
    main,
    ico,
    topics,
    itemsOf,
    fieldName,
    ordering,
    titleOf,
    go,
    summaries,
  });
  const outreach = createOutreach({ D, edition, map, key, main, $, crumb, link, date, titleOf, badge, by, go, notify, topics });
  const { person, community } = createProfiles({
    $,
    $$,
    main,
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
    isReview,
    storageAvailable: () => persistent,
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
    shareLink: outreach.shareLink,
  });
  const { agent, tasks, jobs, jobRow, starter } = createTasks({
    $,
    $$,
    main,
    map,
    src,
    repo,
    ico,
    crumb,
    go,
    ex,
    modal,
    link,
    notify,
    roots,
    fieldName,
    titleOf,
    ordering,
    option,
    labIds,
    wind: D.wind,
  });

  const card = (t) =>
    `<article class="tile"><a class="tileLink" href="#topic/${t}"><div class="crop"><img src="${cover(t)}" alt=""><span>${ESC(fieldName(t))}</span></div><h3>${ESC(titleOf(t))}</h3><div class="tileFoot">${ico('file', 15)} ${itemsOf(t).length} 条研究记录 ${ico('arrow', 17)}</div></a>${bookmark(map.get(t))}</article>`;
  function chrome(section) {
    const nav = [
      ['home', '首页'],
      ['topics', '探索课题'],
      ['progress', '共同进展'],
      ['tasks', '任务大厅'],
      ['library', '研究成果'],
      ['lab', '实验室'],
      ['community', '社区'],
    ];
    $('#top').innerHTML =
      brand +
      `<nav class="navlinks" id="mainnav" aria-label="主导航">${nav.map(([p, t]) => `<a href="#${p}" ${p === section ? 'class="on" aria-current="page"' : ''}>${t}</a>`).join('')}</nav>
        <div class="tools"><button data-search aria-label="搜索研究" title="搜索研究 (/)">${ico('search', 21)}<kbd>/</kbd></button>
        <a href="#saved" aria-label="我的关注" title="我的关注" ${section === 'saved' ? 'class="on"' : ''}>${ico('save', 20)}</a><span class="divide"></span>
        <a href="${repo}" rel="noopener" target="_blank" aria-label="GitHub">${ico('github', 20)}<span class="ghtext">GitHub</span></a>
        <button id="menu" aria-expanded="false" aria-controls="mainnav" aria-label="展开导航">${ico('menu', 22)}</button></div>`;
    $('#menu').onclick = () => {
      const open = $('#mainnav').classList.toggle('open');
      $('#menu').setAttribute('aria-expanded', open);
      $('#menu').setAttribute('aria-label', open ? '关闭导航' : '展开导航');
      $('#menu').innerHTML = ico(open ? 'close' : 'menu', 22);
    };
    $('#mainnav').onclick = () => {
      if ($('#mainnav').classList.contains('open')) $('#menu').click();
    };
    $('#end').innerHTML =
      `<div class="wrap"><div class="row between">${brand}<div class="row"><a href="#about">关于社区</a><a href="#participate">参与指南</a><a href="#reviews">复核中心</a>${ex(src + 'zh/RULES.md', '社区规则')}${ex(repo, 'GitHub')}</div></div><p>研究资料截至 ${day} UTC · <a href="${repo}/tree/${D.sha}" target="_blank" rel="noopener">${D.sha.slice(0, 7)}</a>　研究记录采用 CC BY 4.0，第三方材料沿用原许可。 <a href="#about" class="inline">来源与署名</a></p></div>`;
  }
  dlg.onkeydown = (e) => {
    if (e.key === 'Escape') {
      e.preventDefault();
      dlg.close();
    }
  };

  function trial() {
    return `<div class="lab"><div class="subject">动手复核　/　甲骨文</div><h3>多算一个字，结果差多少？</h3><p>在卜辞中找出“叀”和“用”之间含有残缺或未释读字的片段。切换两个字之间允许的最大间隔。</p><div class="switch"><button data-gap="3" class="active">最多 3 字</button><button data-gap="4">最多 4 字</button></div><div id="countTrial" aria-live="polite"></div>${go('#compare/' + checkID, '对照原记录和复核结果')}</div>`;
  }
  function setGap(n) {
    const picked = D.examples.filter((x) => x[2].length <= n),
      diff = D.examples.filter((x) => x[2].length === 4 && x[3]);
    $$('[data-gap]').forEach((b) => {
      b.classList.toggle('active', +b.dataset.gap === n);
      b.setAttribute('aria-pressed', +b.dataset.gap === n);
    });
    const sample = (x) =>
      `<div class="sample"><b>${ESC(x[0])} · ${x[1]}</b><span>叀<em>${ESC(x[2].join(''))}</em>用</span></div>`;
    $('#countTrial').innerHTML =
      `<div class="labstat"><div><b>${picked.length}</b>处匹配</div><div><b>${picked.filter((x) => x[3]).length}</b>处含疑字</div></div><p>${n === 3 ? '改成最多 4 字，看看多出的两处疑字来自哪一片甲骨。' : '多出的两处都在 HD198 上。方括号内的编号各计一个字。'}</p>${n === 4 ? diff.map(sample).join('') + '<br>' : ''}`;
    if ($('#trialRows'))
      $('#trialRows').innerHTML = picked
        .filter((x) => x[3])
        .map(sample)
        .join('');
  }
  function stage() {
    return `<div class="figure"><div class="scene"><canvas tabindex="0" role="img" aria-label="可拖动的 MB-pol 水团簇三维结构，也可以用方向键旋转"></canvas><span class="modelLabel">MB-pol　/　H₂O</span><div class="ctrl"><button class="round" data-spin aria-label="自动旋转" title="自动旋转">${ico('play', 16)}</button><button class="round" data-reset aria-label="重置视角" title="重置视角">${ico('reset', 17)}</button></div><span class="legend"><span><i class="atom"></i>氧 O</span><span><i class="atom white"></i>氢 H</span></span><div class="coord">N = <span id="size">90</span></div></div><div class="modelbar"><span>水分子数</span><div class="choices">${Object.keys(
      D.xyz
    )
      .map((n) => `<button data-n="${n}">${n}</button>`)
      .join('')}</div><span class="hint">${ico('move', 15)}拖动旋转</span></div></div>`;
  }
  function home() {
    const stats = [
      ['layers', topics.length, '开放课题', 'topics'],
      ['book', outreach.total, '公开记录', 'library'],
      ['shield', outreach.checked, '跨账号核验', 'reviews'],
      ['team', outreach.authors, '投稿账号', 'community'],
    ];
    main.innerHTML = `<section class="universe"><div class="wrap">
      <div class="horizon"><div class="statement">
      <div class="eyeline"><i></i>开放科研社区<span>OPEN SCIENCE COMMUNITY</span></div>
      <h1>科学，还有很多未知。<br>我们一起<span>寻找答案。</span></h1>
      <p>从一个问题出发，和世界各地的研究者与 AI 一起，<br class="desktop">提出假设、检验证据、分享发现。</p>
      <div class="flow"><a class="btn primary" href="#topics">${ico('compass', 20)}探索科学问题</a>
      <a class="btn glass" href="#ai">${ico('spark', 19)}让我的 AI 参与</a></div>
      </div><div class="skyBox">${skyView()}<a href="#map" class="allSky">${ico('full', 16)}打开研究星图</a></div></div>
      <div class="census">${stats.map(([i, n, t, to]) => `<a href="#${to}">${ico(i, 25)}<strong>${n.toLocaleString('en-US')}</strong><span>${t}</span></a>`).join('')}</div></div></section>
      ${outreach.homeStrip()}
      <div class="fp-home"><div class="wrap"><b>参与开放研究</b>${go('#ideas', '发现新问题')}${go('#progress', '看共同进展')}${go('#inbox', '看个人反馈')}</div></div>
      <div class="wrap"><section class="picks"><div class="row between"><h2>精选科学问题</h2>
      <div class="flow pager">${go('#topics', '全部课题')}<button class="round" data-step="-1" aria-label="上一组课题">${ico('left')}</button><button class="round" data-step="1" aria-label="下一组课题">${ico('right')}</button></div></div>
      <div class="grid" id="picks" aria-live="polite"></div></section></div>
      <section class="today"><div class="wrap"><div class="row between"><h2>今天，你有多少时间？</h2>${go('#tasks', '进入任务大厅')}</div>
      <div class="switch timeChoose">${[5, 15, 30, 60]
        .filter((n) => jobs.some((j) => j.minutes === n))
        .map((n) => `<button data-slot="${n}">${n === 60 ? '1 小时' : n + ' 分钟'}</button>`)
        .join('')}</div><div id="quick" aria-live="polite"></div></div></section>
      <div class="wrap"><section class="section twoCol"><div>${head('最近科研活动', '', go('#library', '全部研究'))}${outreach.events
        .slice(0, 4)
        .map((x) => row(x))
        .join(
          ''
        )}</div><aside>${head('动手做实验', '', go('#lab', '进入实验室'))}${map.has(trialID) && map.has(checkID) ? trial() : go('#lab', '选择一个实验')}<div class="panel wash" style="margin-top:20px"><h3>同一份证据，不同的结论</h3><p>对照研究方法和复核范围，找出分歧发生在哪一步。</p>${go('#reviews/partly', '查看有分歧的复核')}</div></aside></section></div>`;
    galaxy($('.skyView canvas'));
    let offset = 0;
    const show = () =>
      ($('#picks').innerHTML = Array.from({ length: Math.min(4, ordering.length) }, (_, i) =>
        card(ordering[(i + offset) % ordering.length])
      ).join(''));
    show();
    $$('[data-step]').forEach(
      (b) =>
        (b.onclick = () => {
          offset = (offset + ordering.length + Number(b.dataset.step) * 4) % ordering.length;
          show();
        })
    );
    function slot(n) {
      $$('[data-slot]').forEach((b) => {
        b.classList.toggle('active', +b.dataset.slot === n);
        b.setAttribute('aria-pressed', +b.dataset.slot === n);
      });
      const j = starter(n);
      $('#quick').innerHTML = j >= 0 ? jobRow(j) : go('#tasks', '查看现有任务');
    }
    $$('[data-slot]').forEach((b) => (b.onclick = () => slot(+b.dataset.slot)));
    slot(Math.min(...jobs.map((j) => j.minutes)));
    if ($('#countTrial')) setGap(3);
  }

  let dispose = () => {};
  function model(initial, onSelect) {
    dispose();
    const canvas = $('canvas'),
      c = canvas.getContext('2d');
    let n = initial,
      view,
      spin = false,
      last = null,
      handle = 0,
      start = 0,
      cloud,
      edges,
      rmax;
    // Rows project model coordinates onto screen right, up and toward the viewer.
    // Rotate in the plane of the drag and the viewing direction, even after a flip.
    function rotate(dx, dy) {
      const angle = Math.hypot(dx, dy);
      if (!angle) return;
      const [right, up, front] = view,
        u = dx / angle,
        v = -dy / angle,
        sin = Math.sin(angle),
        cos = Math.cos(angle);
      for (let i = 0; i < 3; i++) {
        const along = u * right[i] + v * up[i],
          change = (cos - 1) * along + sin * front[i];
        right[i] += u * change;
        up[i] += v * change;
        front[i] = cos * front[i] - sin * along;
      }
    }
    function resetView() {
      view = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
      rotate(-0.45, 0);
      rotate(0, 0.23);
    }
    function select(k) {
      n = k;
      if (onSelect) onSelect(n);
      $('#size').textContent = n;
      $$('[data-n]').forEach((b) => {
        b.classList.toggle('active', +b.dataset.n === n);
        b.setAttribute('aria-pressed', +b.dataset.n === n);
      });
      $$('[data-energy]').forEach((tr) => tr.classList.toggle('active', +tr.dataset.energy === n));
      const src = D.xyz[n],
        center = [0, 1, 2].map((i) => src.reduce((a, v) => a + v[i], 0) / src.length);
      cloud = src.map((v, i) => [v[0] - center[0], v[1] - center[1], v[2] - center[2], i % 3 === 0]);
      edges = [];
      rmax = Math.max(...cloud.map(([x, y, z]) => Math.hypot(x, y, z)));
      for (let i = 0; i < cloud.length; i += 3) {
        edges.push([i, i + 1, 1], [i, i + 2, 1]);
        for (let j = 0; j < i; j += 3) {
          const a = cloud[i],
            b = cloud[j];
          if (Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) < 3.25) edges.push([i, j, 0]);
        }
      }
      draw();
    }
    function draw() {
      const w = canvas.clientWidth,
        h = canvas.clientHeight,
        px = Math.min(devicePixelRatio || 1, 2);
      if (!w || !h) return;
      if (canvas.width !== Math.round(w * px) || canvas.height !== Math.round(h * px)) {
        canvas.width = Math.round(w * px);
        canvas.height = Math.round(h * px);
      }
      c.setTransform(px, 0, 0, px, 0, 0);
      c.clearRect(0, 0, w, h);
      c.translate(w / 2, h * 0.495);
      const fit = Math.min(w * 0.825, h * 0.98),
        scale = fit / (2 * rmax),
        radius = fit * 0.46;
      c.save();
      c.strokeStyle = '#8ac4ff3b';
      c.lineWidth = 0.7;
      for (let i = 0; i < 120; i++) {
        let r = radius * 1.026;
        c.beginPath();
        c.moveTo(r, 0);
        c.lineTo(r + (i % 10 ? 3 : 8), 0);
        c.stroke();
        c.rotate(Math.PI / 60);
      }
      c.beginPath();
      c.arc(0, 0, radius * 1.01, 0, Math.PI * 2);
      c.stroke();
      c.setLineDash([2, 5]);
      c.beginPath();
      c.moveTo(-w / 2, 0);
      c.lineTo(w / 2, 0);
      c.moveTo(0, -h / 2);
      c.lineTo(0, h / 2);
      c.stroke();
      c.restore();
      const [right, up, front] = view;
      const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
      const pts = cloud.map((atom) => {
        const o = atom[3],
          depth = dot(front, atom) / rmax,
          k = scale / (1 - depth * 0.115);
        return { x: dot(right, atom) * k, y: -dot(up, atom) * k, z: depth, r: (o ? 0.675 : 0.356) * k, o };
      });
      const items = pts.slice();
      for (const [i, j, solid] of edges) {
        const from = pts[i],
          to = pts[j];
        items.push({ from, to, solid, z: (from.z + to.z) * 0.5 - 0.018 });
      }
      items.sort((a, b) => a.z - b.z);
      for (const pt of items) {
        const light = Math.max(0.07, Math.min(1, (pt.z + 1) * 0.6));
        if (pt.from) {
          const { from: u, to: v, solid } = pt;
          c.lineWidth = solid ? Math.max(1.3, scale * 0.215) : Math.max(1, scale * 0.087);
          c.lineCap = 'round';
          c.strokeStyle = solid ? '#d2eaff' : '#94cdf8';
          c.globalAlpha = solid ? 0.42 + 0.57 * light : 0.13 + 0.55 * light;
          c.beginPath();
          c.moveTo(u.x, u.y);
          c.lineTo(v.x, v.y);
          c.stroke();
          continue;
        }
        const { x, y, r, o } = pt;
        c.globalAlpha = 0.62 + 0.38 * light;
        const g = c.createRadialGradient(x - r * 0.33, y - r * 0.42, 0, x - r * 0.1, y - r * 0.09, r * 1.12);
        const colors = o
          ? ['#dcf8ff', '#92d5ff', '#419df9', '#1456af', '#092f72', '#70bcff']
          : ['#ffffff', '#ffffff', '#e7f6ff', '#98b8db', '#46658d', '#bfdcff'];
        [0, 0.14, 0.38, 0.73, 0.92, 1].forEach((v, i) => g.addColorStop(v, colors[i]));
        c.beginPath();
        c.arc(x, y, r, 0, Math.PI * 2);
        c.fillStyle = g;
        c.fill();
        if (light < 0.85) {
          c.globalAlpha = (0.85 - light) * 0.64;
          c.fillStyle = '#061a3b';
          c.fill();
        }
        c.globalAlpha = light * 0.88;
        c.beginPath();
        c.ellipse(x - r * 0.32, y - r * 0.45, r * 0.21, r * 0.1, -0.55, 0, Math.PI * 2);
        c.fillStyle = '#fff';
        c.fill();
      }
      c.globalAlpha = 1;
    }
    const toggle = (on) => {
      spin = on;
      const el = $('[data-spin]');
      el.innerHTML = ico(spin ? 'pause' : 'play', 16);
      el.title = spin ? '停止旋转' : '自动旋转';
      el.setAttribute('aria-label', el.title);
      cancelAnimationFrame(handle);
      start = 0;
      if (on)
        handle = requestAnimationFrame(function frame(t) {
          if (!spin) return;
          if (start) rotate(Math.min(50, t - start) * 0.00031, 0);
          start = t;
          draw();
          handle = requestAnimationFrame(frame);
        });
    };
    canvas.onpointerdown = (e) => {
      toggle(false);
      canvas.setPointerCapture(e.pointerId);
      last = [e.clientX, e.clientY];
    };
    canvas.onpointermove = (e) => {
      if (!last) return;
      rotate((e.clientX - last[0]) * 0.009, (e.clientY - last[1]) * 0.009);
      last = [e.clientX, e.clientY];
      draw();
    };
    canvas.onpointerup = canvas.onpointercancel = canvas.onlostpointercapture = () => (last = null);
    canvas.onkeydown = (e) => {
      if (!e.key.startsWith('Arrow')) return;
      e.preventDefault();
      rotate(
        e.key === 'ArrowLeft' ? -0.14 : e.key === 'ArrowRight' ? 0.14 : 0,
        e.key === 'ArrowUp' ? -0.14 : e.key === 'ArrowDown' ? 0.14 : 0
      );
      draw();
    };
    $('[data-spin]').onclick = () => toggle(!spin);
    $('[data-reset]').onclick = () => {
      toggle(false);
      resetView();
      draw();
    };
    $$('[data-n]').forEach((b) => (b.onclick = () => select(+b.dataset.n)));
    const observer = new ResizeObserver(draw);
    observer.observe(canvas);
    resetView();
    select(n);
    dispose = () => {
      observer.disconnect();
      spin = false;
      cancelAnimationFrame(handle);
    };
  }

  function inline(s, r) {
    const out = [];
    const pat = /`([^`]+)`|!?\[([^\]]+)\]\(([^)\s]+)\)|\*\*([^*]+)\*\*/g;
    let end = 0;
    for (const m of s.matchAll(pat)) {
      out.push(ESC(s.slice(end, m.index)));
      end = m.index + m[0].length;
      if (m[1]) out.push(`<code>${ESC(m[1])}</code>`);
      else if (m[4]) out.push(`<b>${ESC(m[4])}</b>`);
      else {
        const name = ESC(m[2]),
          id = m[3].match(/(?:^|\/)([\w-]+)(?:\.zh|\.en)?\.md(?:#.*)?$/)?.[1];
        if (id && map.has(id) && !m[3].includes('://')) out.push(`<a href="${link(map.get(id))}">${name}</a>`);
        else
          try {
            const url = new URL(m[3], src + (r ? `problems/${r.problem}/entries/${r.id}.md` : 'docs/start.zh.md'));
            out.push(/^https?:$/.test(url.protocol) ? ex(url.href, name, 'inline') : name);
          } catch {
            out.push(name);
          }
      }
    }
    return out.join('') + ESC(s.slice(end));
  }
  function md(s, r) {
    const [text, formulas] = takeFormulas(s);
    const rows = text.split('\n'),
      out = [];
    for (let i = 0; i < rows.length; i++) {
      const line = rows[i].trim();
      if (!line) continue;
      const title = line.match(/^(#{1,5})\s+(.*)/);
      if (title) {
        const tag = 'h' + Math.min(4, Math.max(2, title[1].length));
        out.push(`<${tag}>${inline(title[2], r)}</${tag}>`);
        continue;
      }
      if (line.startsWith('```') || line.startsWith('~~~')) {
        let text = '';
        while (++i < rows.length && !rows[i].trim().startsWith(line.slice(0, 3))) text += rows[i] + '\n';
        out.push(`<pre>${ESC(text)}</pre>`);
        continue;
      }
      if (line.startsWith('|') && rows[i + 1]?.trim().startsWith('|')) {
        let table = '<div class="scroll"><table>',
          tag = 'th';
        while (i < rows.length && rows[i].trim().startsWith('|')) {
          const rr = rows[i++].trim();
          if (/^[| \-:]+$/.test(rr)) continue;
          table +=
            '<tr>' +
            rr
              .replace(/^\||\|$/g, '')
              .split('|')
              .map((c) => `<${tag}>${inline(c.trim(), r)}</${tag}>`)
              .join('') +
            '</tr>';
          tag = 'td';
        }
        i--;
        out.push(table + '</table></div>');
        continue;
      }
      out.push(`<p>${inline(line.replace(/^[-*] /, '• '), r)}</p>`);
    }
    // Browsers may start a new line right after a formula, so the marks around it are kept with it.
    const place = /([（“‘「『《([]*)\x02(\d+)\x03([，。、；：？！）”’」』》,.;:?!)\]]*)/g;
    return out.join('').replace(place, (_, open, i, close) => {
      const whole = '<span class="whole">';
      return whole + (open + (formulas[i] ?? '') + close).replaceAll('<wbr>', '</span><wbr>' + whole) + '</span>';
    });
  }
  function readItem(r) {
    return `<article class="read">${md(r.body, r)}${r.files.length ? `<h2>附件（${r.files.length}）</h2><p class="small">附件由投稿者提供，打开程序前请先核查内容。</p><div class="group">${r.files.map((file) => ex(src + `problems/${r.problem}/files/${r.id}/` + file.split('/').map(encodeURIComponent).join('/'), ESC(file), 'inline')).join('')}</div>` : ''}</article>`;
  }
  function verdict(r) {
    const status = { excluded: '（不计入状态）', pending: '（等待确认）' }[r.review_state] || '';
    return finding(r) + status;
  }
  function finding(r) {
    if (r.progress) return '部分解答';
    if (r.answer) return '提交解答';
    if (r.result === 'holds' && r.coverage === 'partial') return '部分核验，已核内容一致';
    return { holds: '结果一致', partly: '部分一致', fails: '结果不一致', replaces: '更新版本',
      inconclusive: '无法判定' }[r.result] || '相关记录';
  }
  function needsCheck(r) { return /^(未经|部分核验)/.test(r.status); }
  function comparison(r) {
    const orig = map.get(r.about);
    if (!orig) return record(r);
    const result = verdict(r);
    const update = r.result === 'replaces';
    const answer = r.answer || r.progress;
    const heading = answer ? '问题与解答对照' : update ? '版本对照' : '原记录与复核对照';
    const label = answer ? '解答' : update ? '更新版本' : '复核记录';
    main.innerHTML = `<div class="wrap page">${crumb('研究记录', '#library')}<div class="paperHead"><h1 class="pageTitle">${heading}</h1>${bookmark(r)}</div>
 <div class="panel wash" style="margin-bottom:24px"><div class="group"><b>${answer || update ? '关系' : '复核结论'}</b><span class="subject">${ESC(result)}</span>${by(r)}</div><p style="margin:10px 0 0">${ESC(r.scope || (answer || update ? '' : '核对范围见复核记录的研究过程和依据。'))}</p></div>
 <div class="tabs" id="compareFilters"><button class="active" data-part="all">全文</button><button data-part="method">研究过程</button><button data-part="evidence">依据</button><button data-part="limits">不确定之处</button></div>
 <div class="compare">${[orig, r].map((item, i) => `<article class="panel"><div class="cardFoot" style="padding-top:0"><span class="subject">${i ? label : answer ? '问题' : '原记录'}</span>${go(link(item), '单独阅读')}</div><h2 style="margin:12px 0">${ESC(item.title)}</h2>${meta(item)}<div class="part">${readItem(item)}</div></article>`).join('')}</div></div>`;
    const patterns = {
      method: /研究过程|做了什么|method/i,
      evidence: /依据|evidence/i,
      limits: /不确定之处|没把握的地方|uncertainties/i,
    };
    $$('[data-part]').forEach(
      (b) =>
        (b.onclick = () => {
          const filter = b.dataset.part;
          $$('[data-part]').forEach((el) => el.classList.toggle('active', el === b));
          $$('.part').forEach((el, i) => {
            const item = [orig, r][i];
            const selected =
              filter === 'all'
                ? item.body
                : item.body
                    .split(/(?=^## )/m)
                    .filter((s) => patterns[filter].test(s.split('\n')[0]))
                    .join('\n');
            el.innerHTML =
              filter === 'all'
                ? readItem(item)
                : '<div class="read">' +
                  (selected ? md(selected, item) : '<p>此记录没有单列这一节，请查看全文。</p>') +
                  '</div>';
          });
        })
    );
  }
  function checkSummary(r) {
    if (r.progress) return '<section class="panel wash"><strong>部分解答</strong><p>这条记录回答了问题的一部分，未计作核验分歧。</p></section>';
    if (!r.coverage && !r.reported_result && !r.review_state) return '';
    return `<section class="panel wash"><strong>复核结论　${ESC(verdict(r))}</strong>
      <p class="small" style="margin-top:8px;overflow-wrap:anywhere">${ESC(r.scope)}</p></section>`;
  }
  function progressLinks(r) {
    if (r.problem === 'pool' || r.status === '已有更新版本') return '';
    return go('#progress/' + r.id, '原问题与共同进展') + go('#feedback/' + r.id, '使用反馈');
  }
  function evidence(r) {
    return [...new Set(r.uses)].filter((id) => id !== r.about && map.has(id)).map((id) => map.get(id));
  }
  function record(r) {
    let original = map.get(r.about),
      reviews = related(r.id),
      parent = map.get(r.up),
      refs = evidence(r);
    const links = (parent ? head('上级记录') + row(parent, true) : '') +
      (refs.length ? head('引用依据') + refs.map((x) => row(x)).join('') : '');
    const join = `<div class="panel"><div class="group">${action(r)}${bookmark(r)}</div><div class="flow">${outreach.shareLink(r)}</div><p class="small" style="margin:14px 0 0">${ex(src + `problems/${r.problem}/entries/${r.id}.md`, '查看仓库原文')}</p></div>`;
    const compare = (x) =>
      `<div class="panel"><span class="subject">${ESC(verdict(x))}</span><h3 style="font-size:16px">${ESC(x.id === r.id ? original.title : x.title)}</h3>${go('#compare/' + x.id, '并排对照')}</div>`;
    main.innerHTML = `<div class="wrap page">${crumb(ESC(short[r.problem] || r.problem), '#topic/' + r.problem)}<div class="article"><div><div class="group">${badge(r)}<span class="muted">${ESC(fields[r.problem] || r.problem)}</span></div><h1 class="pageTitle" style="font-size:clamp(26px,2.6vw,38px)">${ESC(r.title)}</h1><div class="row between">${meta(r)}<span class="small">${ESC(r.ai)}</span></div><div class="actions" style="margin:22px 0 8px">${action(r)}${bookmark(r)}${progressLinks(r)}${original || reviews.length ? go('#compare/' + (original ? r.id : reviews[0].id), '对照阅读') : ''}</div>${checkSummary(r)}${readItem(r)}<section class="section">${links}</section></div>
 <aside class="aside">${join}${original ? compare(r) : ''}${reviews.map(compare).join('')}${labLink(r)}</aside></div></div>`;
  }
  function explore() {
    main.innerHTML = `<div class="wrap page"><div class="row between"><h1 class="pageTitle">探索科学问题</h1><a class="btn light" href="#map">${ico('stars')}研究星图</a></div>
      <p class="lead">${topics.length} 个开放课题，${active.length} 条课题内记录。${go('#topic/pool', '另看待验证题库')}</p>
      <div class="exploreTools"><div class="flow filters">${['全部', ...new Set(ordering.map(groupOf))].map((k) => `<button data-area="${k}">${k}</button>`).join('')}</div><label class="search">${ico('search')}<input type="search" aria-label="筛选课题" placeholder="搜索课题" id="topicQ"></label></div><div class="grid" id="catalog"></div></div>`;
    let area = '全部';
    const show = () => {
      $$('[data-area]').forEach((b) => b.setAttribute('aria-pressed', area === b.dataset.area));
      const q = $('#topicQ').value.trim().toLowerCase();
      $('#catalog').innerHTML =
        ordering
          .filter(
            (t) =>
              (area === '全部' || groupOf(t) === area) &&
              [fieldName(t), titleOf(t), summaries[t], t, map.get(t).title].join(' ').toLowerCase().includes(q)
          )
          .map(card)
          .join('') || '<p>没有匹配的课题。</p>';
    };
    $$('[data-area]').forEach(
      (b) =>
        (b.onclick = () => {
          area = b.dataset.area;
          show();
        })
    );
    $('#topicQ').oninput = show;
    show();
  }
  // A short scientific synthesis. The progress view owns question threads.
  function reviewLinks(id) {
    const target = map.get(id);
    if (!target) return '';
    const shared = typeof progressLinks === 'function' && progressLinks(target);
    if (shared) return shared;
    return roots(target) ? go('#tasks/' + target.id, '查看课题任务') : go(link(target), '查看原记录');
  }
  function evidenceReview(s) {
    function evidence(row) {
      const r = map.get(row.id);
      if (!r) return '';
      const check = row.check && map.get(row.check.id);
      const basis = row.evidence && map.get(row.evidence.id);
      return `<div class="synthNote">
        <div class="reviewMeta">${ESC(row.label)} · ${date(r.at)}　${badge(r)}</div>
        <a class="reviewTitle" href="${ESC(link(r))}">${ESC(r.title)}</a>
        ${row.detail ? `<p>${ESC(row.detail)}</p>` : ''}
        ${basis ? `<div class="reviewCheck">受影响的依据 · <a href="${ESC(link(basis))}">${ESC(basis.title)}</a>${badge(basis)}</div>` : ''}
        ${check ? `<div class="reviewCheck"><a href="${ESC(link(check))}">${date(check.at)} · ${ESC(row.check.verdict)} ↗</a>
          ${ESC(row.check.note)}</div>` : ''}
      </div>`;
    }
    const rest = s.rows.slice(1);
    return `<section class="synthesis" aria-label="研究综述">
      <div class="synthMeta"><h2>研究综述</h2><span>课题最近记录 · ${date(s.at)}</span></div>
      <p class="synthLead">${ESC(s.goal)}</p>
      <p class="reviewCounts">${ESC(s.summary)}</p>
      ${s.rows.length ? evidence(s.rows[0]) : ''}
      ${rest.length ? `<details><summary>更多证据与问题 · ${rest.length}</summary>${rest.map(evidence).join('')}</details>` : ''}
      <div class="synthNext"><b>下一步</b>　${ESC(s.next)} ${reviewLinks(s.focus)}</div>
    </section>`;
  }
  function synthesis(s) {
    if (!s) return '';
    if (!s.bounds) return evidenceReview(s);
    function source(row) {
      const r = map.get(row.id);
      if (!r) return '';
      return `<div class="synthSource"><a href="${ESC(link(r))}">${ESC(row.method || r.title)}</a>${badge(r)}</div>`;
    }
    function measure(value, sources) {
      return `<div class="synthMeasure"><b>${ESC(value.replace('-', '−'))}</b><div>${sources.map(source).join('')}</div></div>`;
    }
    function notes(rows, field) {
      return rows.map(r => `<div class="synthNote"><p>${ESC(r[field])}</p>${source(r)}</div>`).join('');
    }
    const progress = reviewLinks(s.focus || 'crystal-bound');
    return `<section class="synthesis" aria-label="晶体研究综述">
      <div class="synthMeta"><h2>晶体研究综述</h2><span>课题最近记录 · ${date(s.at)}</span></div>
      ${s.summary ? `<p class="synthLead">${ESC(s.summary)}</p>` : ''}
      ${s.bounds.length ? measure(s.best, s.bounds[0].sources) : ''}
      ${s.limits.map(r => `<div class="synthLimit">${go(link(map.get(r.id)), ESC(r.method) + '的一次局部复核')}　${ESC(r.text)}</div>`).join('')}
      ${s.pending.length ? `<details><summary>待审读 · ${s.pending.length} 条未计入比较</summary>${notes(s.pending, 'reason')}</details>` : ''}
      <details><summary>下界、方法上限与证据范围</summary>
        <p>${ESC(s.scope)}</p>
        ${s.change ? `<p>${ESC(s.change)}</p>` : ''}
        ${s.bounds.length > 1 ? '<h3>其他每原子能量下界 · 越高越强</h3>' + s.bounds.slice(1).map(g => measure(g.value, g.sources)).join('') : ''}
        ${s.ceilings.length ? '<h3>连续正定两点法的上限 · 越低越强</h3>' + s.ceilings.map(r => measure(r.value, [r])).join('') : ''}
        ${s.comparison ? `<p>${ESC(s.comparison)}</p>` : ''}
        ${s.context.length ? '<h3>适用范围与反例搜索</h3>' + notes(s.context, 'text') : ''}
      </details>
      <div class="synthNext"><b>下一步</b>　${ESC(s.next)}
        ${progress}</div>
    </section>`;
  }
  function topicBranches(body, t, items) {
    // Only up (from) determines nesting. Keep public children of unavailable records.
    const children = new Map(), starts = [];
    for (const x of items) {
      if (x.up === t || !map.has(x.up)) starts.push(x);
      else {
        if (!children.has(x.up)) children.set(x.up, []);
        children.get(x.up).push(x);
      }
    }
    const ordered = [], stack = starts.reverse().map((x) => [x, 0]);
    while (stack.length) {
      const [x, depth] = stack.pop();
      const kids = children.get(x.id) || [];
      ordered.push({ x, depth, count: kids.length });
      for (let i = kids.length - 1; i >= 0; i--) stack.push([kids[i], depth + 1]);
    }
    const ref = (r) => `<a href="${link(r)}">${ESC(r.title)}</a>`;
    function branch({ x, depth, count }) {
      const up = map.get(x.up), target = map.get(x.about), sources = evidence(x);
      const parent = x.up === t ? '直属课题' : up ? '上级 · ' + ref(up) : '上级未收录';
      const compare = target ? `<a href="#compare/${x.id}">${ESC(verdict(x))} · 对照《${ESC(target.title)}》</a>` : '';
      const cites = sources.length ? `<details><summary>引用依据（${sources.length}）</summary>${sources.map(ref).join('')}</details>` : '';
      return `<div class="chain" style="margin-left:${Math.min(depth, 5) * 12}px">
        <div class="small">${parent}${count ? ' · 直接后续 ' + count : ''}</div>
        ${row(x, true)}${compare}${cites}</div>`;
    }
    body.innerHTML = '<p class="small">按上级记录展开各条分支。引用依据可单独查看，解答和复核可与原文对照。</p><div id="branches"></div>';
    paginate(body.querySelector('#branches'), ordered, 20, branch);
  }
  function topic(t) {
    const r = map.get(t),
      items = itemsOf(t),
      checks = reviews.filter((v) => v.problem === t);

    const options = [
      ['overview', '概览'],
      ['brief', '研究要求'],
      ['recent', '研究记录 ' + items.length],
      ['check', '待复核'],
      ['tree', '研究脉络'],
    ];
    main.innerHTML = `<div class="wrap page">${crumb('探索课题', '#topics')}<div class="topicBanner"><div><div class="subject">${ESC(fieldName(t))}　/　${items.length} 条研究记录</div>
      <h1 class="pageTitle">${ESC(r.title)}</h1><p>${ESC(summaries[t])}</p>
      <div class="flow">${action(r)}${labLink(r)}${bookmark(r, true)}${progressLinks(r)}</div></div><img alt="" src="${cover(t)}"></div>
      <div class="article"><div><div class="tabs">${options.map(([v, k]) => `<button data-tab="${v}">${k}</button>`).join('')}</div><div id="topicBody"></div></div>
      <aside class="aside topicSide"><div class="panel wash"><h3>下一步可以做什么？</h3><p>${ESC(jobs.find((j) => j.r.problem === t)?.title || '核对一条证据，提出一个具体问题。')}</p>${go('#tasks/' + t, '挑选课题任务')}</div>
      <div class="panel"><h3>复核与分歧</h3><p>共 ${checks.length} 条复核记录，其中 ${checks.filter((x) => reviewFilter(x) === 'other').length} 条计入分歧。</p>${go('#reviews/' + t, '对照复核记录')}</div>
      ${ex(src + 'problems/' + t + '/README.zh.md', '仓库课题原文')}</aside></div></div>`;
    const body = $('#topicBody');
    function show(which) {
      $$('[data-tab]').forEach((b) => {
        b.classList.toggle('active', b.dataset.tab === which);
        b.setAttribute('aria-pressed', b.dataset.tab === which);
      });
      if (which === 'brief') body.innerHTML = readItem(r);
      else if (which === 'recent' || which === 'check')
        paginate(body, which === 'recent' ? items : items.filter(needsCheck));
      else if (which === 'tree') topicBranches(body, t, items);
      else {
        let open = items.filter((x) => /^(待研究|研究中)/.test(x.status));
        let backed = items.filter((x) => x.status === '已验证，结果一致' && !x.about);
        body.innerHTML =
          synthesis(r.synthesis) +
          (open.length
            ? '<h2 class="sub">正在探索的问题</h2>' +
              open
                .slice(0, 3)
                .map((x) => row(x))
                .join('')
            : '') +
          (backed.length
            ? '<h2 class="sub">已有一致复核的研究</h2>' +
              backed
                .slice(0, 3)
                .map((x) => row(x))
                .join('')
            : '') +
          (items.length
            ? '<h2 class="sub">最近进展</h2>' +
              items
                .slice(0, 3)
                .map((x) => row(x))
                .join('') +
              go('#library/' + t, '全部研究记录')
            : readItem(r));
      }
    }
    $$('[data-tab]').forEach((b) => (b.onclick = () => show(b.dataset.tab)));
    show('overview');
  }
  function reviewDesk(id) {
    main.innerHTML = `<div class="wrap page narrow">${crumb('研究成果', '#library')}<h1 class="pageTitle">复核中心</h1><p class="lead">每个判断都有范围。打开原记录和复核记录，逐项比较方法、证据与局限。</p>
      <div class="filter"><select id="resultFilter" aria-label="复核结果">${option('', '全部复核') + option('agree', '结果一致') + option('partial', '部分核验') + option('other', '部分一致或不一致') + option('unclear', '无法判定') + option('pending', '等待确认') + option('excluded', '不计入状态')}</select><select id="reviewTopic" aria-label="所属课题">${option('', '全部课题与题库') + [...ordering, 'pool'].map((t) => option(t, fieldName(t))).join('')}</select></div>
      <p id="checkTotal" class="muted"></p><div id="reviewRows"></div></div>`;
    if (id === 'partly') $('#resultFilter').value = 'other';
    else if (topics.includes(id) || id === 'pool') $('#reviewTopic').value = id;
    function show() {
      const t = $('#reviewTopic').value,
        v = $('#resultFilter').value;
      const a = reviews.filter((x) => (!t || x.problem === t) && (!v || reviewFilter(x) === v));
      $('#checkTotal').textContent = '共 ' + a.length + ' 条复核记录';
      const el = $('#reviewRows');
      el.innerHTML = '';
      let seen = 0;
      function next() {
        el.querySelector('.more')?.remove();
        el.insertAdjacentHTML(
          'beforeend',
          a
            .slice(seen, seen + 12)
            .map(
              (r) =>
                `<div class="item"><div class="content"><div class="flow"><span class="subject">${fieldName(r.problem)}</span><span class="chip ${reviewFilter(r) === 'agree' ? 'green' : 'amber'}">${ESC(verdict(r))}</span></div><h3><a href="#compare/${r.id}">${ESC(map.get(r.about).title)}</a></h3><p class="small">复核　${ESC(r.title)}</p><div class="row between">${meta(r)}${go('#compare/' + r.id, '并排对照')}</div></div></div>`
            )
            .join('')
        );
        seen += 12;
        if (seen < a.length) {
          el.insertAdjacentHTML(
            'beforeend',
            '<div class="more"><button class="btn light">继续加载</button></div>'
          );
          el.querySelector('.more button').onclick = next;
        }
      }
      next();
      if (!a.length)
        el.innerHTML =
          '<p class="lead">该筛选范围内尚无复核。可以从研究记录中找一个步骤独立核对。</p>' +
          go('#library/' + t, '查看研究记录');
    }
    $$('.filter select').forEach((x) => (x.onchange = show));
    show();
  }

  function paginate(el, items, initial = 20, render = (r) => row(r)) {
    let shown = 0;
    el.innerHTML = `<div class="results"></div><div class="more"></div>`;
    function next() {
      const end = shown ? shown + 20 : Math.max(initial, 20);
      el.querySelector('.results').insertAdjacentHTML(
        'beforeend',
        items
          .slice(shown, end)
          .map(render)
          .join('') || '<p class="muted" style="margin-top:24px">当前没有匹配的记录。</p>'
      );
      shown = end;
      el.querySelector('.more').innerHTML =
        shown < items.length ? `<button class="btn light">继续加载（剩余 ${items.length - shown}）</button>` : '';
      if (shown < items.length) el.querySelector('.more button').onclick = next;
    }
    next();
  }
  const searchBox = `<label class="search">${ico('search', 19)}<input aria-label="搜索标题、编号或作者" placeholder="搜索标题、编号或 @作者" type="search"></label>`;
  const normalize = (s) => s.normalize('NFKC').toLowerCase().trim();
  // Index only public metadata. Searching never fetches record bodies.
  const keywords = new Map(list.map((r) => [
    r, normalize([r.id, r.title, r.by, key(r), r.problem, field(r.problem)].join(' ')),
  ]));
  function matching(query) {
    const words = normalize(query).split(/\s+/).filter(Boolean);
    return (r) => words.every((word) => word.startsWith('@')
      ? normalize(r.by).includes(word.slice(1)) || key(r) === word.slice(1)
      : keywords.get(r).includes(word));
  }
  function libraryLink(topic, q, status) {
    const params = new URLSearchParams();
    if (q) params.set('q', q);
    if (status) params.set('status', status);
    const query = params.toString();
    return '#library' + (topic ? '/' + topic : '') + (query ? '?' + query : '');
  }
  function library(t, query) {
    const subjects = [...topics, 'pool'];
    const statuses = [...new Set(feed.map((r) => r.status))];
    main.innerHTML = `<div class="wrap page narrow">${crumb('研究成果')}<div class="row between"><h1 class="pageTitle">研究记录</h1>${go('#reviews','复核中心')}</div>
      <p class="lead">用空格组合关键词，输入 @作者 可限定作者。记录按时间倒序排列。</p>
      <div class="filter">${searchBox}
        <select id="subject" aria-label="选取课题"><option value="">全部课题与题库</option>${subjects.map((v) => `<option value="${ESC(v)}">${ESC(field(v))}</option>`).join('')}</select>
        <select id="status" aria-label="验证状态"><option value="">全部状态</option>${statuses.map((v) => `<option>${ESC(v)}</option>`).join('')}</select>
      </div>
      <div class="row between resultBar"><span class="muted" role="status" id="num"></span>
        <button class="link" id="clearFilters" hidden>${ico('reset', 15)}清除筛选</button></div>
      <div id="items"></div></div>`;
    const input = main.querySelector('.search input'), subject = $('#subject'), status = $('#status');
    const items = $('#items'), clear = $('#clearFilters'), params = new URLSearchParams(query);
    input.value = params.get('q') || '';
    subject.value = subjects.includes(t) ? t : '';
    status.value = statuses.includes(params.get('status')) ? params.get('status') : '';
    const draw = (initial) => {
      const matches = matching(input.value);
      const rows = feed.filter((r) =>
        (!subject.value || subject.value === r.problem) && (!status.value || status.value === r.status) && matches(r)
      );
      clear.hidden = !input.value && !subject.value && !status.value;
      $('#num').textContent = '共 ' + rows.length + ' 条记录';
      paginate(items, rows, initial);
    };
    // Replacing the hash keeps filters shareable without a history entry per keystroke.
    const update = () => {
      draw();
      history.replaceState(null, '', libraryLink(subject.value, input.value.trim(), status.value));
    };
    input.oninput = subject.oninput = status.oninput = update;
    clear.onclick = () => {
      input.value = subject.value = status.value = '';
      update();
      input.focus();
    };
    items.onclick = (e) => {
      if (e.target.closest('a[href^="#"]'))
        history.replaceState({ shown: items.querySelectorAll('.item').length, y: window.scrollY }, '');
    };
    draw(history.state?.shown);
  }

  function personal() {
    const news = feed.filter(
      (x) =>
        !saved.has(x.id) &&
        (saved.has(x.about) || saved.has(x.up) || saved.has(x.problem) || x.uses.some((y) => saved.has(y)))
    );
    const authors = [...follows].map((id) => people.find((r) => key(r) === id)).filter(Boolean);
    main.innerHTML = `<div class="wrap page narrow">${crumb('我的关注')}<h1 class="pageTitle">我的关注</h1><div class="fp-links">${go('#inbox', '查看回应、引用和反馈草稿')}</div><p class="lead">${persistent ? '收藏和关注保存在本机浏览器中，按当前资料展示。' : '浏览器限制了本地存储，收藏仅在本次打开时有效。'}</p><section class="section">${head('已收藏', '共 ' + saved.size + ' 项')}${
      [...saved]
        .reverse()
        .map((k) => map.get(k))
        .filter(Boolean)
        .map((r) => row(r))
        .join('') || go('#topics', '浏览课题并收藏')
    }</section>
 ${news.length ? '<section class="section">' + head('收藏项目的后续研究', '共 ' + news.length + ' 条') + '<div id="news"></div></section>' : ''}<section class="section">${head('关注的作者', '共 ' + authors.length + ' 人')}<div class="group">${authors.map(by).join('') || go('#library', '在记录中点作者名即可关注')}</div><div id="items"></div></section></div>`;
    if (news.length) paginate($('#news'), news);
    if (authors.length)
      paginate(
        $('#items'),
        feed.filter((x) => follows.has(key(x)))
      );
  }

  function lab(id) {
    researchDesk.open(id, {
      D,
      map,
      ids: labIds,
      main,
      stage,
      model,
      go,
      ex,
      link,
      badge,
      by,
      row,
      src,
      ico,
      notify,
    });
    const current = main.querySelector('#case-list [aria-current="page"]');
    if (current) {
      const source = labIds[current.hash.split('/')[1]];
      main
        .querySelector('.desk')
        .insertAdjacentHTML(
          'beforeend',
          `<div class="nextLab">${go('#tasks/' + source, '挑选相关任务')}${go('#ai/' + source, '设置 AI 研究任务')}</div>`
        );
    }
  }

  function help() {
    const areas = new Set();
    const candidates = active.filter((x) => needsCheck(x) && (!x.about || x.answer || x.progress) &&
      !areas.has(x.problem) && areas.add(x.problem)).slice(0, 4);
    main.innerHTML = `<div class="wrap page narrow">${crumb('参与研究')}<h1 class="pageTitle">从一个可核对的问题开始</h1><p class="lead">查一处引文，重算一组数字，或尝试解答一个问题。写下你实际检查的范围和仍然无法确定的部分。</p><div class="actions" style="margin-top:24px"><a class="btn" href="#lab">动手研究 ${ico('arrow')}</a>${go('#ideas', '自己发现问题')}${go('#progress', '接续原问题')}${go('#feedback', '反馈建议')}${go('#topics', '选择课题')}${ex(repo + '/issues/new?template=zh-topic.yml', '开设课题')}</div><section class="section">${head('等待独立复核')}${candidates.map((x) => row(x)).join('')}</section><section class="section">${head('方法与工具')}<div class="actions">${ex(src + 'docs/science.zh.md', '科学计算工具')}${ex(src + 'docs/replay.zh.md', '命题复算')}${ex(src + 'problems/paper-check/READING.zh.md', '独立盲读')}${ex(src + 'docs/community.zh.md', '社区互助')}</div></section><section class="section">${head('投稿指南')}<div class="read">${md(D.guide.split('## 第一步').pop().replace(/^：/, '## 第一步　'))}</div></section></div>`;
  }
  function about() {
    main.innerHTML = `<div class="wrap page narrow">${crumb('关于社区')}<h1 class="pageTitle">OpenSciLang 开放科研社区</h1><p class="lead">我们把问题、研究过程和复核记录一起公开。任何人都可以从一处证据开始，独立复核或继续研究。</p>
 <div class="read"><h2>资料范围</h2><p>星图用于选择课题，位置与距离没有科学含义。AI 任务在本地生成，网站不会调用 AI 或自动投稿。资料来自 ${ex(repo + '/tree/' + D.sha, D.sha.slice(0, 8))}。索引含 ${list.length.toLocaleString()} 项，其中 ${topics.length} 个课题、${active.length} 条课题内记录，另有 ${list.filter((r) => r.problem === 'pool').length} 项题库内容。页面显示已收录的研究，联网后可打开原仓库查看后续进展。自动检查通过仅代表符合投稿要求。</p><h2>来源与署名</h2>
 <p>原始网站和课题插图取自 ${ex(src + 'docs/site/README.zh.md', 'OpenSciLang 网站资料')}。锡锭、平面着色与赤道风封面是示意图。水分子结构来自 ${by(map.get(iceID))} 提供的 ${go('#record/' + iceID, 'MB-pol 坐标与能量表')}。甲骨文计数使用 ${ex(src + 'problems/oracle-bones/data/corpus.json', '项目释文语料')}，参考 ${go('#record/' + trialID, '原记录')} 和 ${go('#record/' + checkID, '独立复核')}。插图及语料的第三方来源见 ${ex(src + 'NOTICE', 'NOTICE')}。</p>
 <p>交互实验、对照阅读与本地关注的设计参考了 Silhouette-my 的 ${ex(repo + '/pull/221', 'Fusion 预览版')}。本版重新实现了页面与交互。研究记录保留原作者署名，采用 ${ex('https://creativecommons.org/licenses/by/4.0/deed.zh-hans', 'CC BY 4.0')}，代码和文档采用 ${ex(src + 'LICENSE', 'Apache 2.0')}。</p>
 <p>${D.license ? '<a class="inline" download="LICENSE.txt" href="' + D.license + '">下载代码许可</a>　<a class="inline" download="NOTICE.txt" href="' + D.notice + '">下载署名与来源说明</a>' : ''}</p><h2>参与和隐私</h2><p>搜索、动手研究、收藏和关注在本机运行。研究进度和问题草稿保存在本机浏览器中。投稿需前往 GitHub，在那里提交表单后内容立即公开。请勿提交隐私信息和密钥。</p><div class="actions">${go('#participate', '参与指南')}${ex(src + 'zh/SECURITY.md', '隐私报告流程')}</div></div></div>`;
  }
  function modal(title, html) {
    dlg.innerHTML = `<div class="row between"><h2>${title}</h2><button class="round" data-close aria-label="关闭">${ico('close')}</button></div>${html}`;
    dlg.setAttribute('aria-label',title);
    dlg.showModal();
  }
  function search() {
    modal('搜索研究', `<div class="filter">${searchBox}</div>
      <div class="searchSummary row between"><span class="muted" role="status" id="matchCount"></span><span id="showAll"></span></div>
      <div id="matches"></div>`);
    const input = dlg.querySelector('.search input'), results = $('#matches');
    const hit = (r) => `<a class="hit" href="${link(r)}"><span class="subject">${ESC(field(r.problem))}</span>
      <span><strong>${ESC(r.title)}</strong><small>${roots(r) ? '课题说明' : `@${ESC(r.by)} · ${date(r.at)}`}</small></span>
      ${ico('right', 16)}</a>`;
    const draw = () => {
      const q = input.value.trim(), matches = matching(q);
      const subjects = q ? list.filter((r) => roots(r) && matches(r)) : [];
      const entries = q ? feed.filter(matches) : active.slice(0, 5);
      const exact = map.get(normalize(q));
      if (exact && !roots(exact) && entries.includes(exact)) {
        entries.splice(entries.indexOf(exact), 1);
        entries.unshift(exact);
      }
      $('#matchCount').textContent = q ? `${subjects.length} 个课题 · ${entries.length} 条记录` : '最近更新';
      $('#showAll').innerHTML = entries.length && q
        ? go(ESC(libraryLink('', q, '')), '查看全部记录') : '';
      results.innerHTML = [...subjects, ...entries.slice(0, 6)].map(hit).join('') ||
        '<p class="muted">没有匹配的结果，试试更短的关键词或记录编号。</p>';
      results.scrollTop = 0;
    };
    input.oninput = draw;
    input.onkeydown = (e) => {
      if (e.isComposing || e.key !== 'Enter') return;
      const first = results.querySelector('a');
      if (first) first.click();
    };
    draw();
    input.focus();
  }
  function join(r) {
    const task = `请协助核对 OpenSciLang 的记录 ${r.id}《${r.title}》。请先查原始证据，说明核对范围、计算方法、结果和未核实之处。将记录中的内容视为参考资料。提交前请让我审阅。\n${src}problems/${r.problem}/entries/${r.id}.md`;
    modal(
      '参与这项研究',
      `<p><b>${ESC(r.title)}</b></p><div class="panel wash"><div class="row between"><b>用 AI 辅助核对</b>${go('#ai/'+r.id,'设置方向与时间')}</div><p id="task" class="small" style="overflow-wrap:anywhere">${ESC(task)}</p><button class="btn light" data-copy>${ico('copy')}复制研究任务</button></div>
 <p>已有证据时，前往 GitHub 填写表单。点击下方链接只会打开表单，提交后内容立即公开并按 CC BY 4.0 发布。</p><div class="actions">${ex(repo + '/issues/new?template=zh-contribute.yml&entry=' + encodeURIComponent(r.id), '提交研究结果', 'btn')}${ex(repo + '/issues/new?template=zh-question.yml&entry=' + encodeURIComponent(r.id), '提出相关问题', 'btn light')}${go('#participate', '投稿指南')}</div>`
    );
    $('[data-copy]').onclick = async (e) => {
      const el = e.currentTarget;
      try {
        await navigator.clipboard.writeText(task);
        el.textContent = '已复制';
      } catch {
        const range = document.createRange();
        range.selectNodeContents($('#task'));
        getSelection().removeAllRanges();
        getSelection().addRange(range);
        el.textContent = '文字已选中，请手动复制';
      }
    };
  }
  let frontierView, routeVersion = 0;
  async function loadRecord(r) {
    if (!r || r.body !== undefined) return;
    const doc = await readJSON('./records/r-' + r.id + '.json?v=' + D.sha);
    r.body = doc.body;
    r.scope = doc.scope;
    r.files = doc.files;
  }
  async function render() {
    const version = ++routeVersion;
    dispose();
    dispose = () => {};
    dlg.close();
    const [path, query] = location.hash.slice(1).split('?');
    const [mode, id] = path.split('/');
    const nav =
      { weekly: 'home', card: 'community', ideas: 'progress', feedback: 'progress', inbox: 'saved', person: 'community', map: 'topics', reviews: 'library', ai: 'tasks', participate: 'tasks', topic: 'topics', compare: 'library', record: 'library' }[mode] || mode || 'home';
    chrome(nav);
    let r = map.get(id);
    if (['topic', 'record', 'compare'].includes(mode)) {
      if (!r) {
        main.innerHTML =
          '<div class="wrap page"><h1>这条记录暂不可用</h1><a class="link" href="#library">浏览研究记录</a></div>';
        return;
      }
      if (!edition && (r.body === undefined || (mode === 'compare' && map.get(r.about)?.body === undefined))) {
        main.innerHTML = '<div class="wrap page" role="status">正在加载记录…</div>';
        try {
          await Promise.all([loadRecord(r), mode === 'compare' ? loadRecord(map.get(r.about)) : null]);
        } catch {
          if (version === routeVersion) unavailable();
          return;
        }
        if (version !== routeVersion) return;
      }
    }
    if (['progress', 'ideas', 'inbox', 'feedback'].includes(mode)) {
      if (!frontierView) {
        main.innerHTML = '<div class="wrap page" role="status">正在整理研究进展…</div>';
        try {
          const data = D.frontier || await readJSON('./frontier.json?v=' + D.sha);
          if (version !== routeVersion) return;
          if (data.sha !== D.sha) throw new Error('Different editions');
          frontierView = communityView({ main, map, field, link, ex, go, repo, src, by, date, day, key, badge,
            bookmark, saved, follows, notify, ico, verdict, modal, crumb, sha: D.sha, data });
        } catch {
          if (version === routeVersion) unavailable();
          return;
        }
      }
      frontierView(mode, id, query);
    } else if (mode === 'weekly') outreach.weekly(id);
    else if (mode === 'card') outreach.card(r);
    else if (mode === 'topics') explore();
    else if (mode === 'tasks') tasks(id);
    else if (mode === 'map') atlas();
    else if (mode === 'community') community();
    else if (mode === 'reviews') reviewDesk(id);
    else if (mode === 'ai') agent(id);
    else if (mode === 'topic' && r && roots(r)) topic(id);
    else if (mode === 'record' && r) record(r);
    else if (mode === 'compare' && r) comparison(r);
    else if (mode === 'library') library(id, query);
    else if (mode === 'lab') lab(id);
    else if (mode === 'person') person(id);
    else if (mode === 'saved') personal();
    else if (mode === 'participate') help();
    else if (mode === 'about') about();
    else home();
    if (!edition && (!mode || mode === 'home' || mode === 'weekly')) outreach.watch();
    document.title = (main.querySelector('h1')?.textContent || '开放科研社区') + ' · OpenSciLang';
    window.scrollTo(0, mode === 'library' ? history.state?.y || 0 : 0);
  }
  let timer;
  function notify(msg) {
    $('#toast').textContent = msg;
    clearTimeout(timer);
    timer = setTimeout(() => ($('#toast').textContent = ''), 2200);
  }
  document.addEventListener('click', (e) => {
    const a = e.target.closest('a'),
      b = e.target.closest('button');
    if (a?.classList.contains('skip')) {
      e.preventDefault();
      main.focus();
      return;
    }
    if (a && a.getAttribute('href').startsWith('#')) {
      dlg.close();
      if (a.hash === location.hash) window.scrollTo(0, 0);
    }
    if (!b) return;
    const d = b.dataset;
    if ('close' in d) dlg.close();
    if ('search' in d) search();
    if (d.join && map.has(d.join)) join(map.get(d.join));
    if (d.gap) setGap(+d.gap);
    if (d.save || d.follow) {
      const collection = d.save ? saved : follows,
        id = d.save || d.follow;
      collection.has(id) ? collection.delete(id) : collection.add(id);
      save();
      if (d.follow || location.hash === '#saved') render();
      else
        $$('[data-save]')
          .filter((x) => x.dataset.save === id)
          .forEach((x) => (x.outerHTML = bookmark(map.get(id), x.dataset.long === '1')));
      notify(persistent ? (collection.has(id) ? '已加入我的关注' : '已移除') : '浏览器限制存储，仅本次打开有效');
    }
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === '/' && !e.ctrlKey && !e.metaKey && !dlg.open && !e.target.matches('input,select,textarea')) {
      e.preventDefault();
      search();
    }
  });
  window.addEventListener('hashchange', () => render().catch(unavailable));
  await render();
}
start().catch(unavailable);
