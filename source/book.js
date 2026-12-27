(() => {
'use strict';
const A = %%A%%, D = %%D%%;
const GLOSS = %%GLOSS%%;
const PAGES = Array.from({length: 12}, (_, i) => 'p' + (i + 1));
const ORDER = ['cover', ...PAGES, 'back'];                 // single-page reading order
const SIDES = ['cover', 'blank', ...PAGES, 'blank', 'back']; // the 16 sides of the stapled booklet
const N = 8;                                                // leaves (sheets folded in half)
const tpl = {};
document.querySelectorAll('template[data-name]').forEach(t => tpl[t.dataset.name] = t);
const root = document.documentElement, book = document.getElementById('book'), stage = document.getElementById('stage');
const prevB = document.getElementById('prev'), nextB = document.getElementById('next'), contB = document.getElementById('cont');
const tip = document.getElementById('tip');
let mode = null, state = 0, pos = 0, view = 'cover', tipFor = null, suppress = false;

const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const stateFor = k => k === 'cover' ? 0 : k === 'back' ? N : (n => n % 2 ? (n + 1) / 2 : (n + 2) / 2)(+k.slice(1));
const viewOfState = s => s === 0 ? 'cover' : s === N ? 'back' : (SIDES[2 * s] === 'blank' ? SIDES[2 * s - 1] : SIDES[2 * s]);

function parseHash() {
  const h = (location.hash || '').slice(1).toLowerCase();
  if (!h) return 'cover';
  if (h === 'contents') return 'p1';
  if (h === 'glossary') return 'p12';
  if (h === 'cover' || h === 'back') return h;
  const m = h.match(/^p?(\d{1,2})$/);
  return m && +m[1] >= 1 && +m[1] <= 12 ? 'p' + (+m[1]) : 'cover';
}
function setHash() { try { history.replaceState(null, '', '#' + view); } catch (e) {} }

function face(kind, name) {
  const f = document.createElement('div');
  f.className = 'face ' + kind;
  f.append(tpl[name].content.cloneNode(true));
  return f;
}
function chooseSize() {
  const w = innerWidth, h = innerHeight - (parseFloat(getComputedStyle(root).getPropertyValue('--bar')) || 58);
  const fitH = h * 0.97 / 1.41414;
  const dbl = Math.min(w * 0.97 / 2, fitH), sgl = Math.min(w * 0.97, fitH);
  return dbl >= 270 ? ['double', dbl] : ['single', sgl];
}
function paint() {
  const L = [...book.children];
  if (mode === 'double') L.forEach((leaf, i) => { const f = i < state; leaf.classList.toggle('flipped', f); leaf.style.zIndex = f ? i + 1 : N - i; });
  else L.forEach((leaf, i) => { leaf.classList.toggle('flipped', i < pos); leaf.style.zIndex = ORDER.length - i; });
  book.classList.toggle('at-start', mode === 'double' ? state === 0 : false);
  book.classList.toggle('at-end', mode === 'double' ? state === N : false);
}
function build() {
  tip.hidden = true; book.innerHTML = '';
  book.classList.toggle('single', mode === 'single');
  if (mode === 'double') {
    state = stateFor(view);
    for (let i = 0; i < N; i++) {
      const leaf = document.createElement('div'); leaf.className = 'leaf';
      leaf.append(face('front', SIDES[2 * i]), face('back', SIDES[2 * i + 1]));
      book.append(leaf);
    }
  } else {
    pos = Math.max(0, ORDER.indexOf(view));
    ORDER.forEach(k => { const leaf = document.createElement('div'); leaf.className = 'leaf'; leaf.append(face('front', k)); book.append(leaf); });
  }
  book.classList.add('noanim'); paint(); void book.offsetWidth; book.classList.remove('noanim');
  fitBodies(); buttons();
}
function fitBodies() {            // same rule as the print: line step = min(1 cm, 15 cm / number of lines)
  const pw = parseFloat(getComputedStyle(root).getPropertyValue('--pw')), cmPx = pw * 0.0673401;
  book.querySelectorAll('.body').forEach(b => {
    b.style.lineHeight = cmPx + 'px';
    const lines = Math.max(1, Math.round(b.scrollHeight / cmPx));
    const step = Math.min(1, 15 / lines), fs = 15.5 * 2.54 / 72;
    const off = (step - (A + D) * fs) / 2 + A * fs;
    b.style.lineHeight = `calc(var(--u)*${(step * 6.73401).toFixed(4)})`;
    b.style.top = `calc(var(--u)*${((4 + step - 0.27 - off) * 6.73401).toFixed(4)})`;
    b.dataset.lines = lines;
  });
}
function render() {
  const [m, pw] = chooseSize();
  root.style.setProperty('--pw', pw.toFixed(2) + 'px');
  if (m !== mode) { mode = m; build(); }
}
function buttons() {
  const first = mode === 'double' ? state === 0 : pos === 0, last = mode === 'double' ? state === N : pos === ORDER.length - 1;
  prevB.disabled = first; nextB.disabled = last;
}
function afterMove() { view = mode === 'double' ? viewOfState(state) : ORDER[pos]; buttons(); setHash(); hideTip(); }

function setState(ns) {
  ns = clamp(ns, 0, N); if (ns === state) return;
  const fwd = ns > state, idx = [];
  if (fwd) for (let i = state; i < ns; i++) idx.push(i); else for (let i = state - 1; i >= ns; i--) idx.push(i);
  const gap = Math.min(110, 650 / idx.length);
  idx.forEach((li, k) => {
    const leaf = book.children[li];
    clearTimeout(leaf._t);
    leaf.style.transitionDelay = (k * gap) + 'ms';
    leaf.style.zIndex = 50 + (fwd ? li : N - li);
    leaf.classList.toggle('flipped', fwd);
    leaf._t = setTimeout(() => { leaf.style.zIndex = fwd ? li + 1 : N - li; leaf.style.transitionDelay = ''; }, k * gap + 1050);
  });
  state = ns; book.classList.toggle('at-start', state === 0); book.classList.toggle('at-end', state === N); afterMove();
}
function setPos(np) {
  np = clamp(np, 0, ORDER.length - 1); if (np === pos) return;
  const fwd = np > pos, from = pos, L = [...book.children];
  const gap = Math.min(110, 500 / Math.abs(np - from));
  L.forEach((leaf, i) => {
    const moves = fwd ? (i >= from && i < np) : (i >= np && i < from);
    if (!moves) return;
    clearTimeout(leaf._t);
    leaf.style.transitionDelay = ((fwd ? i - from : from - 1 - i) * gap) + 'ms';
    leaf.style.zIndex = ORDER.length - i + 40;
    leaf.classList.toggle('flipped', fwd);
    leaf._t = setTimeout(() => { leaf.style.zIndex = ORDER.length - i; leaf.style.transitionDelay = ''; }, 1200);
  });
  pos = np; afterMove();
}
const next = () => mode === 'double' ? setState(state + 1) : setPos(pos + 1);
const prev = () => mode === 'double' ? setState(state - 1) : setPos(pos - 1);
const goTo = k => { if (!ORDER.includes(k)) return; mode === 'double' ? setState(stateFor(k)) : setPos(ORDER.indexOf(k)); };

function hideTip() { tip.hidden = true; tipFor = null; }
function showTip(el) {
  if (tipFor === el) return hideTip();
  tip.textContent = ''; const b = document.createElement('b');
  b.textContent = el.dataset.term + ':'; tip.append(b, ' ' + (GLOSS[el.dataset.term] || ''));
  tip.hidden = false; tipFor = el;
  const r = el.getBoundingClientRect(), t = tip.getBoundingClientRect();
  const x = clamp(r.left + r.width / 2 - t.width / 2, 8, innerWidth - t.width - 8);
  let y = r.top - t.height - 8; if (y < 8) y = r.bottom + 8;
  tip.style.left = x + 'px'; tip.style.top = y + 'px';
}

document.addEventListener('click', e => {
  if (suppress) return;
  const term = e.target.closest('.term');
  if (term) { showTip(term); return; }
  if (!e.target.closest('#tip')) hideTip();
  const g = e.target.closest('[data-goto]');
  if (g) { goTo(g.dataset.goto); return; }
  const f = e.target.closest('.face');
  if (!f) return;
  const r = f.getBoundingClientRect(), x = (e.clientX - r.left) / r.width;
  if (mode === 'single') { if (x > 0.72) next(); else if (x < 0.28) prev(); }
  else if (f.classList.contains('front') && x > 0.72) next();
  else if (f.classList.contains('back') && x < 0.28) prev();
});
document.addEventListener('keydown', e => {
  if (e.key === 'Enter' || e.key === ' ') {
    const t = e.target.closest && e.target.closest('.term, [data-goto]');
    if (t) { e.preventDefault(); t.classList.contains('term') ? showTip(t) : goTo(t.dataset.goto); return; }
  }
  if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') { e.preventDefault(); next(); }
  else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); prev(); }
  else if (e.key === 'Home') goTo('cover');
  else if (e.key === 'End') goTo('back');
  else if (e.key === 'Escape') hideTip();
});
let sx = null, sy = 0;
stage.addEventListener('pointerdown', e => { sx = e.clientX; sy = e.clientY; });
stage.addEventListener('pointerup', e => {
  if (sx === null) return;
  const dx = e.clientX - sx, dy = e.clientY - sy; sx = null;
  if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) { dx < 0 ? next() : prev(); suppress = true; setTimeout(() => suppress = false, 60); }
});
prevB.onclick = prev; nextB.onclick = next; contB.onclick = () => goTo('p1');
let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(render, 80); });
addEventListener('hashchange', () => goTo(parseHash()));

view = parseHash();
render();
Promise.all([document.fonts.load('16px Almendra'), document.fonts.load('700 16px Almendra')])
  .catch(() => {}).then(() => { fitBodies(); document.body.classList.add('ready'); });
})();
