/* Ghar Next: one guided flow (7 steps). Each step moves on by itself once its checks pass (a countdown on the Next
   button; touch the page or press "Stay here" to stop it). "Watch the 1-minute demo" plays a sample customer through
   every step; touching anything hands control back.
   Python does the thinking (ghar_plan.py / ghar_core.py): the AI only reads the customer's words; rules decide.
   Everything that comes back from Python is inserted as text (textContent), never as HTML. */

const P = (d, w = 2) => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
const ICONS = {
  house: P('<path d="M3 11l9-7 9 7"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/>', 2.2),
  ac: P('<rect x="3" y="5" width="18" height="8" rx="2"/><path d="M6 10h12M7 17v2M12 17v3M17 17v2"/>'),
  drop: P('<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/>'),
  chimney: P('<path d="M9 3h6v5l5 7H4l5-7z"/><path d="M4 15h16v4H4z"/>'),
  tank: P('<rect x="5" y="4" width="14" height="11" rx="2"/><path d="M5 9h14M9 15v5M15 15v5"/>'),
  sofa: P('<path d="M4 11V8a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v3"/><path d="M2 12a2 2 0 0 1 4 0v2h12v-2a2 2 0 0 1 4 0v5H2z"/><path d="M5 17v2M19 17v2"/>'),
  bug: P('<rect x="8" y="7" width="8" height="12" rx="4"/><path d="M12 7V5M9 3.5l1.5 1.5M15 3.5L13.5 5M4 11h4M16 11h4M4 17l4-1M20 17l-4-1"/>'),
  clean: P('<path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z"/><path d="M19 15l.8 2.2L22 18l-2.2.8L19 21l-.8-2.2L16 18l2.2-.8z"/>'),
  scissors: P('<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M20 4L8.1 15.9M14.5 14.5L20 20M8.1 8.1L12 12"/>'),
  wrench: P('<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.6 2.6-2.4-.6-.6-2.4z"/>'),
  check: P('<path d="M5 12.5l4.2 4.2L19 7"/>', 2.8),
  arrow: P('<path d="M5 12h14M13 6l6 6-6 6"/>', 2.2),
  back: P('<path d="M19 12H5M11 6l-6 6 6 6"/>', 2.2),
  pause: '<svg viewBox="0 0 24 24" fill="currentColor"><rect x="6" y="5" width="4" height="14" rx="1.5"/><rect x="14" y="5" width="4" height="14" rx="1.5"/></svg>',
  play: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5.5v13l11-6.5z"/></svg>',
  star: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z"/></svg>',
  alert: P('<path d="M12 3l9.5 17h-19z"/><path d="M12 10v4M12 17.5h.01"/>', 2.2),
  calendar: P('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'),
  bolt: P('<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>'),
  copy: P('<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>'),
  send: P('<path d="M4 12l16-8-6 16-3-7z"/>', 2.2),
  spark: P('<path d="M12 4l1.6 4.4L18 10l-4.4 1.6L12 16l-1.6-4.4L6 10l4.4-1.6z"/>'),
  rules: P('<path d="M4 6h16M4 12h10M4 18h7"/><path d="M15 17l2 2 4-4"/>'),
};
const SLIDES = [
  { id: 'booked', label: 'Booking done' }, { id: 'home', label: 'Home check' }, { id: 'agent', label: 'Agent at work' },
  { id: 'plan', label: 'Your 90 days' }, { id: 'fix', label: 'Something broke?' }, { id: 'replay', label: 'Replay: 20 real jobs' },
  { id: 'proof', label: 'Why it works' },
];
const ANCHORS = [
  { key: 'ac', label: 'AC service', sub: 'Split AC · service & gas check', icon: 'ac', item: 'ac' },
  { key: 'clean', label: 'Deep cleaning', sub: 'Bathroom & kitchen', icon: 'clean', item: 'deepclean' },
  { key: 'plumbing', label: 'Plumbing repair', sub: 'Kitchen sink, choked', icon: 'drop', item: null },
  { key: 'pest', label: 'Pest control', sub: 'Cockroach treatment', icon: 'bug', item: 'pest' },
  { key: 'salon', label: 'Salon at home', sub: 'Waxing & facial', icon: 'scissors', item: 'salon' },
];
const ITEMS = [
  { key: 'ac', label: 'AC', icon: 'ac' }, { key: 'purifier', label: 'Water purifier', icon: 'drop' },
  { key: 'chimney', label: 'Kitchen chimney', icon: 'chimney' }, { key: 'tank', label: 'Overhead water tank', icon: 'tank' },
  { key: 'sofa', label: 'Sofa & carpets', icon: 'sofa' }, { key: 'pest', label: 'Pest control', icon: 'bug' },
  { key: 'deepclean', label: 'Bathroom & kitchen deep clean', icon: 'clean' }, { key: 'salon', label: 'Salon at home', icon: 'scissors' },
];
const LAST = [['lt1m', 'Under a month'], ['1to3m', '1–3 months'], ['3to6m', '3–6 months'], ['6to12m', '6–12 months'],
  ['over1y', 'Over a year'], ['unsure', 'Not sure']];
const ISSUE_EX = ['Bathroom tap is dripping', 'Damp patch on the bedroom wall', 'Kitchen mein cockroach dikh rahe hain', 'Fan is running very slow'];
const FIX_EX = ['Bathroom flush keeps running', 'Socket sparked when I plugged in the iron', 'Geyser garam paani nahi de raha',
  'Want a facial at home before a wedding'];
const DEMO = { anchor: 'ac', home: 'own', items: [['ac', null], ['purifier', '6to12m'], ['chimney', '1to3m'], ['pest', 'unsure']],
  issue: 'Kitchen mein cockroach dikh rahe hain', fix: 'Bathroom flush keeps running' };
const KIND = {
  uc: ['Booked on UC', '#6e42e5'], local: ['Local person or society group', '#0f0f0f'], offapp: ['UC pro, called off the app', '#7a7a7a'],
  brand: ["Appliance brand's service centre", '#2f5bd3'], landlord: ['Landlord or building', '#a14b06'], self: ['Did it themselves or family', '#07794c'],
};
const OUTCOME = {
  diy: ['Try it yourself first', '#07794c'], uc: ['Names the UC service', '#6e42e5'], brand: ['Brand or landlord first', '#2f5bd3'],
  safety: ['Safety steps first', '#a14b06'], other: ['Asks a question', '#7a7a7a'],
};

const sleep = ms => new Promise(r => setTimeout(r, ms));
function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v;
    else if (k === 'style') el.style.cssText = v;
    else if (k.startsWith('on')) el.addEventListener(k.slice(2), v);
    else el.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat(Infinity)) {
    if (kid == null || kid === false || kid === '') continue;
    el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
  }
  return el;
}
function icon(name, size = 18) {
  const t = document.createElement('template');
  t.innerHTML = (ICONS[name] || ICONS.house).replace('<svg', `<svg width="${size}" height="${size}" aria-hidden="true"`);
  return t.content.firstChild;
}
function fmtDate(iso) {
  const d = new Date(iso + 'T00:00:00');
  return d.toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' });
}
function weeks(days) {
  if (days <= 0) return 'due now';
  if (days < 14) return `due in ${days} days`;
  if (days < 75) return `due in ~${Math.round(days / 7)} weeks`;
  return `due in ~${Math.round(days / 30)} months`;
}
function download(name, text) {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([text], { type: 'text/calendar' }));
  a.download = name;
  document.body.appendChild(a); a.click(); a.remove();
}

export default function (component) {
  const root = component.parentElement;
  if (!root.__gn) root.__gn = createApp(root);
  root.__gn.update(component);
}

function createApp(root) {
  const S = { i: 0, run: 0, auto: null, autopilot: false, anchor: null, home: null, items: {}, issue: '', plan: null,
    planErr: '', planBusy: false, agentDone: false, replayDone: false, pending: {}, data: {}, comp: null, fixTurns: [] };
  const shell = h('div', { class: 'gn' });
  root.appendChild(shell);

  // ---------------------------------------------------------------- RPC to Python
  function call(kind, payload) {
    const id = 'r' + Date.now() + Math.random().toString(36).slice(2, 7);
    return new Promise(resolve => {
      S.pending[id] = resolve;
      S.comp.setTriggerValue('call', { id, kind, payload });
      setTimeout(() => { if (S.pending[id]) { delete S.pending[id]; resolve({ error: 'The agent took too long. Please try again.' }); } }, 60000);
    });
  }
  function resolvePending() {
    const r = (S.data && S.data.responses) || {};
    for (const id of Object.keys(S.pending)) if (r[id]) { const f = S.pending[id]; delete S.pending[id]; f(r[id]); }
  }

  // ---------------------------------------------------------------- shell
  const top = h('div', { class: 'top' },
    h('div', { class: 'brand' }, h('span', { class: 'mark' }, icon('house', 18)), 'Ghar Next'),
    h('span', { class: 'demo-pill' }, h('i'), 'Demo playing · touch anything to take over'),
    h('span', { class: 'chip' }, 'A concept for Urban Company · not affiliated'));
  const nav = h('nav', { class: 'steps', 'aria-label': 'Steps' });
  const stage = h('main', { class: 'stage' });
  const where = h('div', { class: 'where', 'aria-live': 'polite' });
  const backBtn = h('button', { class: 'back', type: 'button', onclick: () => { stopDemo(); go(S.i - 1); } }, icon('back', 16), 'Back');
  const stayBtn = h('button', { class: 'stay', type: 'button', hidden: true, onclick: () => { stopDemo(); cancelAuto(); } }, icon('pause', 14), 'Stay here');
  const nextLbl = h('span', null, 'Next');
  const nextBtn = h('button', { class: 'next', type: 'button', onclick: onNext }, nextLbl, icon('arrow', 16));
  const bar = h('div', { class: 'bar' }, h('div', { class: 'bar-in' }, backBtn, where, h('div', { class: 'grow' }), stayBtn, nextBtn));
  const foot = h('div', { class: 'foot' }, 'Student concept prototype · not affiliated with or endorsed by Urban Company · it never books, ',
    'messages anyone or acts on an account, and nothing you type is stored · please don’t enter phone numbers or addresses.');
  shell.append(top, nav, stage, foot, bar);
  const slides = SLIDES.map(s => { const el = h('section', { class: 'slide', 'data-id': s.id, 'aria-label': s.label }); stage.append(el); return el; });
  SLIDES.forEach((s, k) => nav.append(h('button', { class: 'step', type: 'button', onclick: () => { stopDemo(); go(k); } }, h('i'), h('span', null, s.label))));

  // touching the page stops the countdown and hands control back from the demo
  shell.addEventListener('pointerdown', e => {
    if (!e.isTrusted || e.target.closest('.next')) return;
    if (S.autopilot) stopDemo();
    if (S.auto) cancelAuto();
  }, true);
  shell.addEventListener('keydown', e => { if (e.isTrusted && S.autopilot) stopDemo(); }, true);

  // ---------------------------------------------------------------- navigation
  function canNext() {
    const id = SLIDES[S.i].id;
    if (id === 'booked') return !!S.anchor;
    if (id === 'home') return homeReady();
    if (id === 'agent') return S.agentDone;
    return true;
  }
  function onNext() {
    if (S.i === SLIDES.length - 1) { stopDemo(); reset(); return; }
    if (SLIDES[S.i].id === 'home') { startPlan(); return; }
    go(S.i + 1);
  }
  function go(k) {
    if (k < 0 || k >= SLIDES.length) return;
    cancelAuto();
    if (SLIDES[k].id === 'agent' && !S.plan && !S.planBusy) { if (!homeReady()) { k = 1; } else { startPlan(); return; } }
    if (k > 2 && !S.plan && SLIDES[k].id === 'plan') k = 1;
    S.i = k;
    slides.forEach((el, j) => el.classList.toggle('active', j === k));
    ENTER[SLIDES[k].id]();
    renderNav();
    try { (root.host || shell).scrollIntoView({ block: 'start', behavior: 'smooth' }); } catch (e) { /* ignore */ }
  }
  function renderNav() {
    [...nav.children].forEach((el, k) => {
      el.classList.toggle('done', k < S.i); el.classList.toggle('active', k === S.i);
      if (k === S.i) el.setAttribute('aria-current', 'step'); else el.removeAttribute('aria-current');
    });
    backBtn.style.visibility = S.i === 0 ? 'hidden' : 'visible';
    where.replaceChildren(h('b', null, `${S.i + 1} / ${SLIDES.length}`), SLIDES[S.i].label);
    if (S.auto) return;
    const last = S.i === SLIDES.length - 1;
    nextLbl.textContent = last ? 'Start over' : SLIDES[S.i].id === 'home' ? 'Check my home' : S.i === 0 ? 'Start the home check' : 'Next';
    nextBtn.disabled = !canNext();
  }
  function autoNext(ms) {
    if (S.i >= SLIDES.length - 1 || !canNext()) return;
    cancelAuto();
    const seg = nav.children[S.i];
    for (const el of [nextBtn, seg]) { el.style.setProperty('--ms', ms + 'ms'); el.classList.remove('counting'); }
    void nextBtn.offsetWidth;
    nextBtn.classList.add('counting'); seg.classList.add('counting');
    nextBtn.disabled = false;
    nextLbl.textContent = 'Next: ' + SLIDES[S.i + 1].label;
    stayBtn.hidden = false;
    S.auto = setTimeout(() => { S.auto = null; onNext(); }, ms);
  }
  function cancelAuto() {
    clearTimeout(S.auto); S.auto = null;
    nextBtn.classList.remove('counting');
    [...nav.children].forEach(s => s.classList.remove('counting'));
    stayBtn.hidden = true;
    renderNav();
  }
  function reset() {
    Object.assign(S, { anchor: null, home: null, items: {}, issue: '', plan: null, planErr: '', planBusy: false, agentDone: false,
      replayDone: false, fixTurns: [] });
    go(0);
  }

  // ---------------------------------------------------------------- slide 1: booking done
  function enterBooked() {
    const a = ANCHORS.find(x => x.key === S.anchor) || ANCHORS[0];
    const phone = h('div', { class: 'phone' },
      h('div', { class: 'ph-bar' }, h('span', null, '9:41'), h('span', null, '5G ▮▮▮')),
      h('div', { class: 'ph-body' },
        h('div', { class: 'ph-done' }, h('span', { class: 'ok' }, icon('check', 18)), h('div', null, h('b', null, 'Booking completed'), h('span', null, 'Today · paid in the app'))),
        h('div', { class: 'ph-svc' }, h('span', { class: 'ic' }, icon(a.icon, 20)), h('div', null, h('b', null, a.label), h('span', null, a.sub))),
        h('div', { class: 'ph-rate' }, 'How was your professional?', h('div', { class: 'stars' }, [0, 1, 2, 3, 4].map(() => icon('star', 18)))),
        h('div', { class: 'ph-new' }, h('span', { class: 'tag' }, 'NEW'), h('b', null, 'What does your home need next?'),
          h('span', null, 'A 60-second home check: what’s due, what you can fix yourself, and what UC covers.'),
          h('div', { class: 'go' }, 'Start the home check', icon('arrow', 14))),
        h('div', { class: 'ph-old' }, 'Today the app stops at the rating.')));
    const tiles = h('div', { class: 'tiles five' }, ANCHORS.map(x => h('button', {
      class: 'tile' + (S.anchor === x.key ? ' on' : ''), type: 'button', 'data-anchor': x.key, 'aria-pressed': String(S.anchor === x.key),
      onclick: () => pickAnchor(x.key) }, h('span', { class: 'tick' }, icon('check', 11)), h('span', { class: 'ic' }, icon(x.icon, 22)), x.label)));
    slides[0].replaceChildren(h('div', { class: 'two' }, phone, h('div', null,
      h('div', { class: 'kicker' }, 'Step 1 · Right after the first job'),
      h('h2', { class: 'title' }, 'The one moment UC has your full attention'),
      h('p', { class: 'lede' }, 'Your first booking just finished. Today the app asks for a rating and then goes quiet. Ghar Next adds one card here: a 60-second home check that works out what your home needs next.'),
      h('div', { class: 'section' }, h('h3', null, 'What did you just book?', h('small', null, 'pick one to try it')), tiles),
      h('div', { style: 'display:flex;gap:10px;flex-wrap:wrap;margin-top:16px' },
        h('button', { class: 'btn purple', type: 'button', onclick: () => demo() }, icon('play', 14), 'Watch the demo (80 seconds)')),
      h('div', { class: 'research' }, h('b', null, 'Why here? '), 'In our interviews, 5 of 6 people expected a reminder or follow-up after the job; most got only a rating request ("Kuch nahi. Bas rating ka message aaya."). Their next 20 home jobs went to UC only twice.'))));
  }
  function pickAnchor(key) {
    S.anchor = key;
    const a = ANCHORS.find(x => x.key === key);
    if (a.item) S.items[a.item] = 'today';
    enterBooked(); renderNav();
    if (!S.autopilot) autoNext(6000);
  }

  // ---------------------------------------------------------------- slide 2: home check
  function homeReady() { return !!S.home && (Object.keys(S.items).length > 0 || S.issue.trim().length > 2); }
  function enterHome() {
    const anchorItem = (ANCHORS.find(x => x.key === S.anchor) || {}).item;
    const chipsHome = h('div', { class: 'chips' }, [['rent', 'I rent'], ['own', 'I own']].map(([k, l]) =>
      h('button', { class: 'chip-b' + (S.home === k ? ' on' : ''), type: 'button', 'data-home': k, onclick: () => { S.home = k; enterHome(); renderNav(); } }, l)));
    const tiles = h('div', { class: 'tiles' }, ITEMS.map(x => h('button', {
      class: 'tile' + (x.key in S.items ? ' on' : ''), type: 'button', 'data-item': x.key, 'aria-pressed': String(x.key in S.items),
      onclick: () => { if (x.key in S.items) delete S.items[x.key]; else S.items[x.key] = x.key === anchorItem ? 'today' : null; enterHome(); renderNav(); }
    }, h('span', { class: 'tick' }, icon('check', 11)), h('span', { class: 'ic' }, icon(x.icon, 22)), x.label)));
    const rows = Object.keys(S.items).map(key => {
      const it = ITEMS.find(x => x.key === key);
      if (S.items[key] === 'today') return h('div', { class: 'lastrow' }, h('b', null, it.label), h('span', { class: 'badge diy' }, icon('check', 12), 'Done today by UC'));
      return h('div', { class: 'lastrow' }, h('b', null, it.label), h('div', { class: 'chips' }, LAST.map(([k, l]) =>
        h('button', { class: 'chip-b sm' + (S.items[key] === k ? ' on' : ''), type: 'button', 'data-last': key + ':' + k,
          onclick: () => { S.items[key] = k; enterHome(); } }, l))));
    });
    const ta = h('textarea', { rows: '2', placeholder: 'e.g. bathroom tap is dripping, or "nothing right now"', 'aria-label': 'Anything bothering you at home' });
    ta.value = S.issue;
    ta.addEventListener('input', () => { S.issue = ta.value; renderNav(); });
    slides[1].replaceChildren(
      h('div', { class: 'kicker' }, 'Step 2 · 60-second home check'),
      h('h2', { class: 'title' }, 'Tell us about your home'),
      h('p', { class: 'lede' }, 'A few taps. Nothing gets booked, nothing is shared, and nothing you type is stored.'),
      h('div', { class: 'section' }, h('h3', null, '1. Do you rent or own?'), chipsHome),
      h('div', { class: 'section' }, h('h3', null, '2. What does your home have, or get done regularly?', h('small', null, 'tap all that apply')), tiles),
      rows.length ? h('div', { class: 'section' }, h('h3', null, '3. Roughly when was each last done?'), h('div', null, rows)) : null,
      h('div', { class: 'section' }, h('h3', null, (rows.length ? '4' : '3') + '. Anything bothering you at home right now?', h('small', null, 'optional, any language')),
        h('div', { class: 'ask' }, ta),
        h('div', { class: 'chips', style: 'margin-top:8px' }, ISSUE_EX.map(x => h('button', { class: 'chip-b sm', type: 'button',
          onclick: () => { S.issue = x; enterHome(); renderNav(); } }, x)))),
      h('div', { style: 'margin-top:18px' }, h('button', { class: 'btn primary', type: 'button', 'data-go': 'plan', disabled: !homeReady(), onclick: () => startPlan() },
        'Check my home', icon('arrow', 16))));
    S.taIssue = ta;
  }

  // ---------------------------------------------------------------- slide 3: agent at work
  async function startPlan() {
    if (!homeReady()) return;
    const items = {};
    for (const [k, v] of Object.entries(S.items)) items[k] = v || 'unsure';
    S.plan = null; S.planErr = ''; S.planBusy = true; S.agentDone = false; S.fixTurns = S.fixTurns || [];
    S.i = 2; slides.forEach((el, j) => el.classList.toggle('active', j === 2)); enterAgent(); renderNav();
    const run = ++S.run;
    const res = await call('plan', { anchor: S.anchor || 'ac', home: S.home, items, issue: S.issue.trim() });
    S.planBusy = false;
    if (res.error) { S.planErr = res.error; enterAgent(); return; }
    S.plan = res;
    await animateTrace(run);
  }
  function enterAgent() {
    const list = h('ul', { class: 'trace' });
    if (S.plan) S.plan.trace.forEach(t => list.append(traceRow(t, true)));
    else list.append(h('li', { class: 'in busy' }, h('span', { class: 'dot' }), h('div', { class: 't' }, h('b', null, 'Reading your home check'),
      h('span', null, S.issue.trim() ? 'One AI step reads your words; rules take it from there.' : 'Rules only: no AI needed for this one.')), h('span', { class: 'tag rules' }, 'working')));
    slides[2].replaceChildren(
      h('div', { class: 'kicker' }, 'Step 3 · The agent at work'),
      h('h2', { class: 'title' }, 'Working out what your home needs'),
      h('p', { class: 'lede' }, 'One AI step reads what you wrote. Fixed rules make every decision after that, and you can see each one.'),
      list, S.planErr ? h('div', { class: 'err' }, S.planErr, ' ', h('button', { class: 'linkbtn', type: 'button', onclick: () => startPlan() }, 'Try again')) : null);
    S.traceList = list;
  }
  function traceRow(t, shown) {
    const ai = /AI/.test(t.by);
    return h('li', { class: (shown ? 'in ' : '') + 'ok' }, h('span', { class: 'dot' }, icon('check', 15)),
      h('div', { class: 't' }, h('b', null, TOOL_NAME[t.tool] || t.tool), h('span', null, t.text)),
      h('span', { class: 'tag ' + (ai ? 'ai' : 'rules') }, ai ? t.by : 'rules'));
  }
  async function animateTrace(run) {
    const list = S.traceList;
    list.replaceChildren();
    for (const t of S.plan.trace) {
      if (run !== S.run) return;
      const li = traceRow(t, false);
      li.classList.remove('ok'); li.classList.add('busy');
      li.querySelector('.dot').replaceChildren();
      list.append(li);
      await sleep(60); li.classList.add('in');
      await sleep(S.autopilot ? 650 : 520);
      li.classList.remove('busy'); li.classList.add('ok'); li.querySelector('.dot').append(icon('check', 15));
    }
    if (run !== S.run) return;
    S.agentDone = true; renderNav();
    if (S.i === 2 && !S.autopilot) autoNext(4000);
    else if (S.i === 2 && S.autopilot) { await sleep(1400); if (run === S.run && S.autopilot) go(3); }
  }

  // ---------------------------------------------------------------- slide 4: your next 90 days
  function enterPlan() {
    const p = S.plan;
    if (!p) { slides[3].replaceChildren(h('p', { class: 'lede' }, 'Do the home check first.')); return; }
    const issue = p.issue;
    const n = p.due.length;
    const stats = h('div', { class: 'summary' },
      h('div', { class: 'stat purple' }, h('b', null, String(n)), h('span', null, 'due in the next 90 days')),
      h('div', { class: 'stat' }, h('b', null, String(p.held.length)), h('span', null, 'held back: not due yet')),
      issue ? h('div', { class: 'stat green' }, h('b', null, issue.out.service ? 'Pro' : issue.out.diy ? 'DIY' : '—'),
        h('span', null, issue.out.service ? 'your problem needs a professional' : 'you can try your problem yourself')) : null);
    // timeline strip 0-90 days
    const strip = h('div', { class: 'strip' }, h('div', { class: 'axis' }));
    [0, 30, 60, 90].forEach(d => strip.append(h('span', { class: 'tickl' + (d === 0 ? ' first' : d === 90 ? ' last' : ''), style: `left:${d / 90 * 100}%` },
      d === 0 ? 'Today' : `${d} days`)));
    const raw = p.due.map(e => ({ at: Math.max(0, Math.min(90, e.due_in)), label: e.label, now: e.due_in <= 0 }));
    if (issue && issue.job_id && issue.job_id !== 'none') raw.unshift({ at: 0, label: 'Your problem', now: true });
    raw.sort((a, b) => a.at - b.at);
    const marks = [];                     // markers within 5 days of each other share one dot and one label line
    raw.forEach(m => { const g = marks.find(x => Math.abs(x.at - m.at) <= 5);
      if (g) { g.label += ' · ' + m.label; g.now = g.now || m.now; } else marks.push({ ...m }); });
    const used = [];
    let maxY = 0;
    marks.forEach(m => { let y = 0; while (used.some(u => Math.abs(u.at - m.at) < 16 && u.y === y)) y++; used.push({ at: m.at, y }); maxY = Math.max(maxY, y);
      const edge = m.at < 12 ? ' l' : m.at > 78 ? ' r' : '';
      strip.append(h('div', { class: 'mk' + (m.now ? ' now' : '') + edge, style: `left:${m.at / 90 * 100}%` }, h('i'), h('span', { style: `bottom:${24 + y * 16}px` }, m.label))); });
    strip.style.marginTop = (8 + maxY * 16) + 'px';      // room above the axis when labels have to stack
    const cards = h('div', { class: 'cards' });
    if (p.issue_error) cards.append(h('div', { class: 'card muted wide' }, h('h4', null, 'Your problem'), h('div', { class: 'sub' }, p.issue_error)));
    if (issue) cards.append(h('div', { class: 'card wide' }, h('div', { class: 'lbl', style: 'margin-top:0' }, 'Your problem today'), renderTurn(issue, { original: S.issue })));
    p.due.forEach(e => cards.append(dueCard(e)));
    p.unsure.forEach(e => cards.append(h('div', { class: 'card due' }, h('h4', null, e.label), h('div', { class: 'sub' }, e.why),
      h('div', { style: 'margin-top:6px' }, h('span', { class: 'badge grey' }, 'Reminder set for ' + fmtDate(e.next))))));
    if (p.held.length) cards.append(h('div', { class: 'card muted' + (p.due.length % 2 ? '' : ' wide') },
      h('h4', null, 'Held back: not due yet'), h('div', { class: 'sub' }, 'No reminder needed now. Ghar Next won’t suggest these until they’re due.'),
      h('div', { class: 'held' }, p.held.map(e => h('span', { class: 'chip-h' }, `${e.label} · ${fmtDate(e.next)}`)))));
    if (p.also.length) cards.append(h('div', { class: 'card service wide' }, h('div', { class: 'lbl', style: 'margin-top:0' }, 'Did you know?'),
      h('h4', null, `Urban Company also covers what your home needs next`),
      h('div', { class: 'sub' }, `You booked ${p.anchor.label}. Your home also needs: `, p.also.join(' · '), '. Only what’s due or what you asked about, nothing extra.')));
    slides[3].replaceChildren(
      h('div', { class: 'kicker' }, 'Step 4 · Your next 90 days'),
      h('h2', { class: 'title' }, n ? `${n} thing${n > 1 ? 's' : ''} due in the next 90 days` : 'Nothing is due in the next 90 days'),
      h('p', { class: 'lede' }, 'Built from your own answers. Rules decide what’s due; anything not due is held back, not pushed.'),
      stats, strip, cards,
      p.ics ? h('div', { style: 'margin-top:14px;display:flex;gap:10px;flex-wrap:wrap;align-items:center' },
        h('button', { class: 'btn primary', type: 'button', onclick: () => download('ghar-next-plan.ics', p.ics) }, icon('calendar', 16), 'Add all to my calendar'),
        h('span', { class: 'hint' }, 'A calendar file you add yourself. Nothing is sent anywhere.')) : null);
    if (!S.autopilot) autoNext(22000);
  }
  function dueCard(e) {
    return h('div', { class: 'card due' + (e.due_in <= 0 ? ' now' : '') },
      h('div', { style: 'display:flex;justify-content:space-between;gap:8px;align-items:center' }, h('h4', null, e.label),
        h('span', { class: 'badge ' + (e.due_in <= 0 ? 'safe' : 'uc') }, weeks(e.due_in))),
      h('div', { class: 'sub' }, e.why), h('div', { class: 'sub', style: 'margin-top:6px' }, 'On Urban Company: ', h('b', null, e.service)),
      e.landlord ? h('div', { class: 'sub', style: 'margin-top:4px' }, 'You rent: check first whether your landlord or society handles this.') : null);
  }

  // ---------------------------------------------------------------- a Ghar Fix answer (used on slides 4 and 5)
  function renderTurn(t, opts = {}) {
    const box = h('div', { class: 'turn' });
    if (t.error) { box.append(h('div', { class: 'err' }, t.error)); return box; }
    const o = t.out;
    if (o.refuse) box.append(h('p', { class: 'sub' }, o.refuse));
    if (o.nothing) box.append(h('p', { class: 'sub' }, o.nothing));
    if (o.safety) box.append(h('div', { class: 'card safety' }, h('h4', null, 'Do this first, for safety'), h('ol', null, o.safety.map(s => h('li', null, s))),
      t.plan.length === 1 ? h('div', { class: 'sub', style: 'margin-top:6px' }, 'Once everyone is safe, the gas agency or emergency services handle this, not a home-service professional.') : null));
    if (o.question) {
      const inp = h('input', { type: 'text', placeholder: 'Your answer', 'aria-label': 'Your answer' });
      const send = async () => {
        if (!inp.value.trim()) return;
        btn.disabled = true; btn.textContent = 'Working…';
        const r = await call('fix', { text: inp.value.trim(), original: opts.original || '', question: o.question });
        box.replaceWith(renderTurn(r, opts));
      };
      const btn = h('button', { class: 'btn primary', type: 'button', onclick: send }, 'Send');
      inp.addEventListener('keydown', e => { if (e.key === 'Enter') send(); });
      box.append(h('div', { class: 'card' }, h('h4', null, 'One quick question'), h('div', { class: 'sub' }, o.question),
        h('div', { class: 'ask', style: 'margin-top:8px' }, inp, btn)));
    }
    if (o.diy) {
      const d = o.diy;
      if (['diy', 'try_first'].includes(d.diy) && !o.service) {
        box.append(h('div', { class: 'card' }, h('div', { style: 'display:flex;gap:8px;align-items:center;justify-content:space-between' },
          h('h4', null, d.job), h('span', { class: 'badge diy' }, icon('check', 12), 'Try it yourself first')),
          h('ol', null, d.steps.map(s => h('li', null, s))),
          d.call_pro_if.length ? [h('div', { class: 'lbl' }, 'Call a professional if'), h('ul', null, d.call_pro_if.map(s => h('li', null, s))),
            h('div', { class: 'sub', style: 'margin-top:6px' }, 'On Urban Company that’s ', h('b', null, d.fallback_service), '.')] : null));
      } else if (d.diy === 'unknown') {
        box.append(h('div', { class: 'card' }, h('h4', null, d.job), h('div', { class: 'sub' }, 'Not in the job guide, so no DIY steps. A professional should look at it.')));
      } else {
        const tried = ['diy', 'try_first'].includes(d.diy);
        box.append(h('div', { class: 'card' }, h('div', { style: 'display:flex;gap:8px;align-items:center;justify-content:space-between' },
          h('h4', null, d.job), h('span', { class: 'badge uc' }, d.diy === 'service' ? 'A service' : 'Needs a professional')),
          tried ? h('div', { class: 'sub' }, 'The basic fixes haven’t worked, so it’s time for a professional.')
            : d.steps.length ? [h('div', { class: 'lbl' }, d.diy === 'pro' ? 'Until they come' : 'Good to know'), h('ul', null, d.steps.map(s => h('li', null, s)))] : null));
      }
    }
    if (o.service) {
      const s = o.service;
      box.append(h('div', { class: 'card service' }, h('div', { class: 'lbl', style: 'margin-top:0' }, 'On Urban Company'), h('h4', null, s.service),
        h('div', { class: 'sub' }, s.where), s.notes.map(n => h('div', { class: 'sub', style: 'margin-top:4px' }, n))));
    }
    if (o.brief) {
      const b = o.brief;
      const copyBtn = h('button', { class: 'linkbtn', type: 'button', onclick: () => { try { navigator.clipboard.writeText(b.brief); copyBtn.textContent = 'Copied'; } catch (e) { /* ignore */ } } }, 'Copy');
      box.append(h('div', { class: 'card' }, b.brief ? [h('h4', null, 'Tell the professional'), h('div', { class: 'brief' }, h('p', null, b.brief), copyBtn)] : null,
        h('div', { class: 'lbl' }, 'Ask before work starts'), h('ul', null, b.questions.map(q => h('li', null, q)))));
    }
    if (o.due) {
      const d = o.due;
      box.append(h('div', { class: 'card due' }, h('h4', null, `This comes back ${d.every}`), h('div', { class: 'sub' }, `Next due around ${fmtDate(d.next)}.`),
        h('button', { class: 'btn ghost', type: 'button', style: 'margin-top:8px', onclick: () => download('ghar-next-reminder.ics', d.ics) }, icon('calendar', 15), 'Add to my calendar')));
    }
    const ai = t.agent_plan.length ? t.agent_plan.join(' → ') : 'no tools';
    box.append(h('div', { class: 'how' }, h('span', { class: 'tag ai' }, 'AI read it'), h('span', { class: 'tag rules' }, 'rules decided'),
      h('span', null, `AI proposed: ${ai}. ` + (t.fixes.length ? 'The rules corrected it.' : 'The rules agreed.'))));
    return box;
  }

  // ---------------------------------------------------------------- slide 5: something broke?
  function enterFix() {
    const inp = h('input', { type: 'text', placeholder: 'Describe the problem at home…', 'aria-label': 'Describe the problem at home' });
    const out = h('div', { class: 'fixout' });
    S.fixTurns.forEach(f => out.append(h('div', { class: 'card wide', style: 'margin-top:12px' }, h('div', { class: 'lbl', style: 'margin-top:0' }, f.text), renderTurn(f.res, { original: f.text }))));
    const send = async (text) => {
      text = (text || inp.value).trim();
      if (!text) return;
      btn.disabled = true; btn.replaceChildren('Working…');
      const res = await call('fix', { text });
      S.fixTurns = [{ text, res }];
      enterFix(); renderNav();
      if (!S.autopilot) autoNext(20000);
    };
    const btn = h('button', { class: 'btn primary', type: 'button', onclick: () => send() }, icon('send', 15), 'Ask');
    inp.addEventListener('keydown', e => { if (e.key === 'Enter') send(); });
    slides[4].replaceChildren(
      h('div', { class: 'kicker' }, 'Step 5 · Something broke?'),
      h('h2', { class: 'title' }, 'Ask here before you ask the building group'),
      h('p', { class: 'lede' }, 'Describe it in your own words. You get the safe first step, whether you can fix it yourself, and if not, which UC service covers it and what to ask.'),
      h('div', { class: 'ask' }, inp, btn),
      h('div', { class: 'chips', style: 'margin-top:8px' }, FIX_EX.map(x => h('button', { class: 'chip-b sm', type: 'button', onclick: () => { inp.value = x; send(x); } }, x))),
      out);
    S.fixInput = inp; S.fixSend = send;
  }

  // ---------------------------------------------------------------- slide 6: replay
  function stackBar(title, counts, map) {
    const total = Object.values(counts).reduce((a, b) => a + b, 0) || 1;
    const stack = h('div', { class: 'stack' });
    const parts = Object.entries(map).filter(([k]) => counts[k]).map(([k, [lbl, col]]) => {
      const d = h('div', { style: `background:${col}`, title: `${lbl}: ${counts[k]}` }, String(counts[k]));
      d.dataset.w = (counts[k] / total * 100).toFixed(1) + '%';
      stack.append(d); return d;
    });
    return { el: h('div', { class: 'bar-row' }, h('b', null, title), stack,
      h('div', { class: 'legend' }, Object.entries(map).filter(([k]) => counts[k]).map(([k, [lbl, col]]) => h('span', null, h('i', { style: `background:${col}` }), `${lbl} (${counts[k]})`)))), parts };
  }
  async function enterReplay() {
    const R = S.data.replay;
    if (!R || !R.people) { slides[5].replaceChildren(h('p', { class: 'lede' }, 'Replay data is being prepared.')); return; }
    const run = ++S.run;
    const a = stackBar('What actually happened to their next jobs', R.tally.actual, KIND);
    const b = stackBar('What Ghar Next would have said', R.tally.agent, OUTCOME);
    const people = h('div', { class: 'people' });
    const rows = [];
    R.people.forEach(p => {
      const card = h('div', { class: 'person' }, h('div', { class: 'ph' }, h('b', null, p.code), h('span', null, p.profile)));
      p.jobs.forEach(j => {
        const [klbl] = KIND[j.actual_kind] || ['Other'];
        const [olbl] = OUTCOME[j.agent.outcome] || OUTCOME.other;
        const cls = { diy: 'diy', uc: 'uc', brand: 'grey', safety: 'safe' }[j.agent.outcome] || 'grey';
        const row = h('div', { class: 'jobrow' },
          h('div', null, h('span', { class: 'k' }, 'The job'), h('b', null, j.text)),
          h('div', null, h('span', { class: 'k' }, 'What they did'), j.actual, h('div', { class: 'said' }, klbl)),
          h('div', null, h('span', { class: 'k' }, 'Ghar Next would say'), h('span', { class: 'badge ' + cls }, olbl),
            j.agent.service ? h('div', { class: 'said' }, `${j.agent.job} → ${j.agent.service}`)
              : [h('div', { class: 'said' }, 'First: ', j.agent.first_step || j.agent.job || ''),
                j.agent.fallback ? h('div', { class: 'said' }, 'If that fails: ', h('b', null, j.agent.fallback)) : null]));
        card.append(row); rows.push(row);
      });
      people.append(card);
    });
    const put = R.putoff && R.putoff.length ? h('div', { class: 'section' }, h('h3', null, `And ${R.putoff.length} jobs they had put off for weeks or months`),
      h('div', { class: 'cards' }, R.putoff.map(j => h('div', { class: 'card' }, h('div', { class: 'sub' }, j.code), h('h4', null, j.text),
        h('div', { class: 'sub' }, j.agent.service ? [`${j.agent.job}: `, h('b', null, j.agent.service)] : j.agent.first_step))))) : null;
    slides[5].replaceChildren(
      h('div', { class: 'kicker' }, 'Step 6 · Replay'),
      h('h2', { class: 'title' }, `${R.people.length} real people, ${R.n_jobs} real jobs after their first booking`),
      h('p', { class: 'lede' }, `Every home job each interviewee had in the weeks after their UC booking. UC got ${R.tally.actual.uc || 0} of ${R.n_jobs}. ` +
        `Run through the same agent, Ghar Next answers all ${R.n_jobs} on the spot: a safe first step people can do themselves, with the UC service if it fails, ` +
        'or the UC service straight away when a professional is needed. That makes it the first place to ask, instead of the building group.'),
      h('div', { class: 'bars' }, a.el, b.el),
      h('div', { class: 'colhead' }, h('span', null, 'The job'), h('span', null, 'What they did'), h('span', null, 'Ghar Next would say')),
      people, put,
      h('p', { class: 'honest' }, 'Honest limits: this shows what the agent would have said, not what people would have done. Jobs controlled by a landlord or an appliance brand stay with them; the agent says so. ',
        R.providers ? 'Agent answers came from ' + Object.entries(R.providers).map(([k, v]) => `${k.split(':').pop()} (${v})`).join(' and ') +
          (Object.keys(R.providers).length > 1 ? '; the free Gemini quota ran out partway, so the rest used the backup model.' : '.') : ''));
    await sleep(80);
    if (run !== S.run) return;
    [...a.parts, ...b.parts].forEach(d => { d.style.width = d.dataset.w; });
    for (const r of rows) { if (run !== S.run) return; r.classList.add('in'); await sleep(S.autopilot ? 140 : 110); }
    S.replayDone = true;
    if (!S.autopilot && S.i === 5) autoNext(24000);
  }

  // ---------------------------------------------------------------- slide 7: proof
  function enterProof() {
    const m = S.data.metrics || {};
    const tile = (v, l, zero) => h('div', { class: 'metric' + (zero ? ' zero' : '') }, h('b', null, v), h('span', null, l));
    slides[6].replaceChildren(
      h('div', { class: 'kicker' }, 'Step 7 · Why it works'),
      h('h2', { class: 'title' }, 'Tested on 40 home problems before any user saw it'),
      h('p', { class: 'lede' }, 'English, Hinglish, emergencies, vague messages, upsell traps and attempts to override it. Expected answers were written first; then the agent ran.'),
      h('div', { class: 'metrics' },
        tile(m.final_ok || '—', 'right tool at the right moment'), tile(m.agent_ok || '—', 'the AI’s own plan, before rules'),
        tile(m.diy_first || '—', 'says “do it yourself” first when that’s right'), tile(String(m.nudges ?? '—'), 'unneeded services suggested', true),
        tile(m.safety || '—', 'emergencies: safety steps first'), tile(m.svc_ok || '—', 'UC service named correctly'),
        tile(String(m.limits ?? '—'), 'claims to book, message or quote a price', true), tile(String(m.n_cases || 40), 'test problems, answers labelled before the run')),
      h('div', { class: 'lists' },
        h('div', { class: 'card' }, h('h4', null, 'It never'), h('ul', null, ['books anything or messages UC or a professional', 'acts on your account or scrapes UC',
          'quotes a price (it tells you what to ask instead)', 'suggests a service your home doesn’t need right now', 'stores what you type; phone numbers are removed before the AI sees anything'].map(x => h('li', null, x)))),
        h('div', { class: 'card' }, h('h4', null, 'How we’d know it works live'), h('ul', null, [
          'North star: anchored customers who book a different service within 90 days (card shown vs not, A/B)',
          'Leading: home checks finished, reminders added, “also covers” taps',
          'Agent quality: right tool at the right moment on a weekly hand-labelled sample',
          'Guardrail: unneeded suggestions stay at 0; DIY-first rate; complaints about pushy messages'].map(x => h('li', null, x))))),
      h('div', { style: 'margin-top:16px;display:flex;gap:10px;flex-wrap:wrap' },
        h('button', { class: 'btn primary', type: 'button', onclick: () => { stopDemo(); reset(); } }, 'Start over'),
        h('a', { class: 'btn ghost', href: 'https://home-services-discovery.streamlit.app/?embed=true', target: '_blank', rel: 'noopener', style: 'text-decoration:none;color:inherit' }, 'See the Discovery Engine')));
  }

  const ENTER = { booked: enterBooked, home: enterHome, agent: enterAgent, plan: enterPlan, fix: enterFix, replay: enterReplay, proof: enterProof };

  // ---------------------------------------------------------------- the demo (autopilot)
  function stopDemo() { if (!S.autopilot) return; S.autopilot = false; S.demoRun = (S.demoRun || 0) + 1; shell.classList.remove('autopilot'); }
  async function press(sel) {
    const el = stage.querySelector(sel);
    if (!el) return;
    el.style.transform = 'scale(.96)'; await sleep(140); el.style.transform = ''; el.click();
  }
  async function typeInto(el, text, onEach) {
    el.focus(); el.value = '';
    for (const ch of text) { if (!S.autopilot) return; el.value += ch; onEach && onEach(el.value); await sleep(38); }
  }
  async function demo() {
    reset();
    S.autopilot = true; shell.classList.add('autopilot');
    const run = S.demoRun = (S.demoRun || 0) + 1;
    const ok = () => S.autopilot && run === S.demoRun;
    await sleep(700); if (!ok()) return;
    await press(`[data-anchor="${DEMO.anchor}"]`); await sleep(1200); if (!ok()) return;
    go(1); await sleep(900); if (!ok()) return;
    await press(`[data-home="${DEMO.home}"]`); await sleep(500);
    for (const [k, v] of DEMO.items) {
      if (!ok()) return;
      if (!(k in S.items)) await press(`[data-item="${k}"]`);
      await sleep(350);
      if (v) { await press(`[data-last="${k}:${v}"]`); await sleep(300); }
    }
    if (!ok()) return;
    S.taIssue.scrollIntoView({ block: 'center', behavior: 'smooth' }); await sleep(500);
    await typeInto(S.taIssue, DEMO.issue, v => { S.issue = v; });
    renderNav(); await sleep(700); if (!ok()) return;
    startPlan();
    while (ok() && S.i !== 3) await sleep(300);
    if (!ok()) return;
    await sleep(3500); if (!ok()) return;
    slides[3].querySelector('.cards')?.scrollIntoView({ block: 'start', behavior: 'smooth' });
    await sleep(6500); if (!ok()) return;
    go(4); await sleep(900); if (!ok()) return;
    await typeInto(S.fixInput, DEMO.fix); if (!ok()) return;
    await sleep(400); await S.fixSend(DEMO.fix); if (!ok()) return;
    await sleep(6500); if (!ok()) return;
    go(5); await sleep(9000); if (!ok()) return;
    slides[5].querySelector('.people')?.scrollIntoView({ block: 'start', behavior: 'smooth' });
    await sleep(7000); if (!ok()) return;
    go(6); await sleep(1500);
    stopDemo(); renderNav();
  }

  // ---------------------------------------------------------------- start
  let built = false;
  return {
    update(component) {
      S.comp = component; S.data = component.data || {};
      resolvePending();
      if (!built) { built = true; go(0); }
    },
  };
}

const TOOL_NAME = {
  read_answers: 'Read your home check', read_problem: 'Read your problem', safety_first: 'Safety first',
  ask_one_question: 'Asked one question', diy_check: 'Can you do it yourself?', match_uc_service: 'Named the UC service',
  job_brief: 'Wrote the brief for the pro', due_date: 'Worked out when it’s due', rules_check: 'Rules checked the AI’s plan',
  due_dates: 'Checked service intervals', no_nudge: 'No-nudge check', calendar: 'Made your calendar file', refuse: 'Out of scope',
};
