'use strict';
// Exercise the real pointer handlers without a browser or any external packages.
const assert = require('node:assert/strict');
const journal = require('./journal_bundle');
const vm = require('node:vm');

// Six markers along the coordinate axes. The nearest marker is drawn last.
const markers = [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]];
const data = { sha: 'test', records: [], examples: [], xyz: { 90: markers } };
let front;
const noop = () => {};
const ctx = new Proxy({
  arc(x, y) { front = [x, y]; },
  createRadialGradient: () => ({ addColorStop: noop }),
}, { get: (target, key) => target[key] ?? noop });
const canvas = { clientWidth: 640, clientHeight: 414, getContext: () => ctx, setPointerCapture: noop };
const reset = {};
const elements = { canvas, '[data-reset]': reset, '[data-spin]': { setAttribute: noop } };
const document = {
  getElementById: () => ({ textContent: JSON.stringify(data) }),
  querySelector: (key) => elements[key] || { close: noop, querySelector: () => null },
  querySelectorAll: () => [],
  addEventListener: noop,
};
vm.runInNewContext(journal, {
  // The molecule viewer lives in the ice experiment.
  researchDesk: { open(_, {model}) { model(90); } },
  document, location: { hash: '#lab/ice' }, window: { addEventListener: noop, scrollTo: noop },
  devicePixelRatio: 1, cancelAnimationFrame: noop, ResizeObserver: class { observe() {} },
});

function drag(dx, dy) {
  const start = { pointerId: 1, button: 0, clientX: 320, clientY: dy > 0 ? 40 : 370 };
  const end = { ...start, clientX: start.clientX + dx, clientY: start.clientY + dy };
  canvas.onpointerdown(start);
  canvas.onpointermove(end);
  canvas.onpointerup(end);
}

const initial = front;
// Roughly 180, 90 and -90 degrees, including the initial tilt.
for (const tilt of [324, 149, -200, 0]) {
  for (const dx of [25, -25]) {
    reset.onclick();
    assert.deepEqual(front, initial);
    drag(0, tilt);
    const [x, y] = front;
    drag(dx, 0);
    assert.ok((front[0] - x) * Math.sign(dx) > 10, `drag ${dx} after tilt ${tilt}: x ${x} -> ${front[0]}`);
    assert.ok(Math.abs(front[1] - y) < 2, 'horizontal drag should stay nearly level');
  }
}
