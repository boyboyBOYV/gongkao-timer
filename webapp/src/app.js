'use strict';

/* ============================================================
   5ive的考公计时器 · 离线网页版
   Data stays in this browser's localStorage. The JSON format is
   compatible with the Windows desktop app (data.json, version 3).
   ============================================================ */

const PRESET_ORDER = ['行测', '申论', '公安'];
const PRESETS = {
  行测: {
    totalMin: 120,
    modules: [
      { name: '常识判断', targetMin: 8 },
      { name: '言语理解', targetMin: 33 },
      { name: '数量关系', targetMin: 12 },
      { name: '判断推理', targetMin: 35 },
      { name: '资料分析', targetMin: 27 },
      { name: '涂卡检查', targetMin: 5 },
    ],
  },
  申论: {
    totalMin: 150,
    modules: [
      { name: '小题一', targetMin: 25 },
      { name: '小题二', targetMin: 25 },
      { name: '小题三', targetMin: 25 },
      { name: '大作文', targetMin: 65 },
      { name: '通读检查', targetMin: 10 },
    ],
  },
  公安: {
    totalMin: 120,
    modules: [{ name: '公安专业科目', targetMin: 120 }],
  },
};

const STORAGE_KEY = 'gkt.web.state.v1';
const INSTALL_KEY = 'gkt.web.install-dismissed';
const CLOUD_SPACE_KEY = 'gkt.cloud.space.v1';
const CLOUD_URL = 'https://aqvcjdhyowpycmmlxfqd.supabase.co';
const CLOUD_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImFxdmNqZGh5b3dweWNtbWx4ZnFkIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTcwNjY3ODQsImV4cCI6MjExMjY0Mjc4NH0.9zUWEMPOw9S9vgIJQ8EA6duXrYGvAsWXfPUiOU6Cxzk';
const CLOUD_TABLE = 'timer_docs';
const CLOUD_SPACE_RE = /^[A-Za-z0-9_-]{6,64}$/;
const MODULE_LIMIT = 16;
const MAX_TOTAL_MIN = 600;

const ICONS = {
  play: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M7 4.8v14.4l11-7.2Z"/></svg>',
  pause: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M8 5v14M16 5v14"/></svg>',
  next: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12h15M13 6l6 6-6 6"/></svg>',
  finish: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.2 4.2L19 7"/></svg>',
  reset: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 4v5h5M4.8 15.5A8 8 0 1 0 7 5.5"/></svg>',
  edit: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 20h4l10.5-10.5a2.8 2.8 0 0 0-4-4L4 16v4Z"/><path d="M13.5 6.5l4 4"/></svg>',
  trash: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 7h16M9 7V4.5h6V7M6.5 7l.8 13h9.4l.8-13M10 11v5.5M14 11v5.5"/></svg>',
  rename: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 6h10M4 12h6M4 18h9M15.5 18l5-5-2-2-5 5v2h2Z"/></svg>',
  download: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg>',
  upload: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 16V4M7 9l5-5 5 5M5 21h14"/></svg>',
  plus: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>',
  up: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 19V5M6 11l6-6 6 6"/></svg>',
  down: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 5v14M6 13l6 6 6-6"/></svg>',
  close: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>',
  info: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"><circle cx="12" cy="12" r="9"/><path d="M12 10v6M12 7h.01"/></svg>',
  install: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v12M7 10l5 5 5-5M5 21h14"/></svg>',
  chart: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19V5M4 19h17M7.5 16V11M12 16V7.5M16.5 16v-3"/></svg>',
};

/* ------------------------------------------------------------ small utils */

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => Array.from(root.querySelectorAll(sel));

const ESC_MAP = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
function esc(value) {
  return String(value ?? '').replace(/[&<>"']/g, (ch) => ESC_MAP[ch]);
}
function pad2(n) { return String(n).padStart(2, '0'); }
function clamp(n, lo, hi) { return Math.max(lo, Math.min(hi, n)); }
function num(value, fallback = 0) {
  const n = Number(value);
  return Number.isFinite(n) ? n : fallback;
}
function uid() {
  if (window.crypto && crypto.randomUUID) return crypto.randomUUID().replace(/-/g, '');
  return 'r' + Date.now().toString(36) + Math.random().toString(36).slice(2, 10);
}
function fmt(seconds, forceHours = false) {
  const total = Math.max(0, Math.round(num(seconds)));
  const h = Math.floor(total / 3600);
  const m = Math.floor((total % 3600) / 60);
  const s = total % 60;
  return (h || forceHours) ? `${h}:${pad2(m)}:${pad2(s)}` : `${pad2(m)}:${pad2(s)}`;
}
function fmtScore(value) {
  if (value === null || value === undefined || value === '') return '—';
  const n = Number(value);
  if (!Number.isFinite(n)) return '—';
  return Math.abs(n - Math.round(n)) < 0.05 ? String(Math.round(n)) : n.toFixed(1);
}
function scoreTotal(run) {
  if (!run || !Array.isArray(run.modules)) return null;
  const values = run.modules
    .map((m) => m.score)
    .filter((v) => v !== null && v !== undefined && v !== '');
  if (!values.length) return null;
  return Math.round(values.reduce((sum, v) => sum + Number(v), 0) * 10) / 10;
}
function parseDuration(text) {
  const raw = String(text ?? '').trim().replace(/：/g, ':');
  if (!raw) throw new Error('empty');
  if (!raw.includes(':')) {
    const minutes = Number(raw);
    if (!Number.isFinite(minutes) || minutes < 0) throw new Error('format');
    return minutes * 60;
  }
  const parts = raw.split(':').map((p) => Number(p.trim()));
  if (parts.some((p) => !Number.isFinite(p) || p < 0)) throw new Error('format');
  if (parts.length === 2) return parts[0] * 60 + parts[1];
  if (parts.length === 3) return parts[0] * 3600 + parts[1] * 60 + parts[2];
  throw new Error('format');
}
function dateStamp(epochMs = Date.now()) {
  const d = new Date(epochMs);
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())} ${pad2(d.getHours())}:${pad2(d.getMinutes())}`;
}
function shortDate(epochMs = Date.now()) {
  const d = new Date(epochMs);
  return `${d.getFullYear()}-${pad2(d.getMonth() + 1)}-${pad2(d.getDate())}`;
}
function fileStamp(epochMs = Date.now()) {
  const d = new Date(epochMs);
  return `${d.getFullYear()}${pad2(d.getMonth() + 1)}${pad2(d.getDate())}`;
}
function plural(n, unit) { return `${n} ${unit}`; }
function moduleColor(i) { return `var(--m${i % 8})`; }
function isSingleTimer() { return !!T && T.modules.length === 1; }

/* ------------------------------------------------------------ state */

function presetModules(preset) {
  const safe = PRESETS[preset] ? preset : '行测';
  return PRESETS[safe].modules.map((m) => ({ name: m.name, targetMin: m.targetMin }));
}
function defaultDesktopFocus() {
  return {
    enabled: false,
    whitelist: [{ name: '资源管理器', exe: 'explorer.exe', path: '' }],
    blocked: 0,
  };
}
function cleanDesktopFocus(raw) {
  const base = defaultDesktopFocus();
  if (!raw || typeof raw !== 'object') return base;
  const out = {
    enabled: !!raw.enabled,
    whitelist: [],
    blocked: Math.max(0, Math.round(num(raw.blocked, 0))),
  };
  const seen = new Set();
  if (Array.isArray(raw.whitelist)) {
    raw.whitelist.forEach((item) => {
      if (!item || typeof item !== 'object') return;
      const exe = String(item.exe ?? '').trim().split(/[\\/]/).pop().toLowerCase();
      if (!exe || seen.has(exe)) return;
      const name = String(item.name ?? '').trim().slice(0, 40) || exe.replace(/\.exe$/i, '');
      const path = String(item.path ?? '').slice(0, 260);
      seen.add(exe);
      out.whitelist.push({ name, exe, path });
    });
  }
  if (!out.whitelist.length) out.whitelist = base.whitelist;
  out.whitelist = out.whitelist.slice(0, 50);
  return out;
}
function defaultState() {
  return {
    version: 3,
    preset: '行测',
    totalTargetMin: 120,
    modules: presetModules('行测'),
    runs: [],
    ui: { theme: 'light', wake: true, lastSaved: 0 },
    focus: { enabled: false, totalLeft: 0, totalLeftSeconds: 0, runLeft: 0, runLeftSeconds: 0, desktop: defaultDesktopFocus() },
    timer: null,
    prefsU: 0,
    deleted: {},
  };
}
function cleanModules(raw, fallbackPreset = '行测') {
  const fallback = presetModules(fallbackPreset);
  if (!Array.isArray(raw)) return fallback;
  const out = [];
  raw.forEach((item) => {
    if (!item || typeof item !== 'object') return;
    const name = String(item.name ?? '').trim().slice(0, 16);
    if (!name) return;
    const target = num(item.targetMin ?? item.target_min, 10);
    out.push({ name, targetMin: clamp(parseFloat(target.toFixed(1)), 0.5, 600) });
  });
  return out.length ? out.slice(0, MODULE_LIMIT) : fallback;
}
function cleanRun(raw) {
  if (!raw || typeof raw !== 'object') return null;
  const name = String(raw.name ?? '').trim().slice(0, 60);
  if (!name) return null;
  let created = num(raw.created, 0);
  if (created && created < 1e12) created *= 1000;
  if (!created) {
    const parsed = Date.parse(String(raw.date ?? '').replace(/-/g, '/'));
    created = Number.isFinite(parsed) ? parsed : Date.now();
  }
  const mods = [];
  if (Array.isArray(raw.modules)) {
    raw.modules.forEach((m) => {
      if (!m || typeof m !== 'object') return;
      const mname = String(m.name ?? '').trim().slice(0, 16);
      if (!mname) return;
      const seconds = Math.max(0, num(m.seconds, 0));
      const target = Math.max(0, num(m.target, 0));
      let score = m.score;
      if (score === '' || score === null || score === undefined) score = null;
      else {
        const s = Number(score);
        score = Number.isFinite(s) ? clamp(s, 0, 2000) : null;
      }
      const modRec = { name: mname, seconds, target, score };
      if (m.q_count !== '' && m.q_count !== null && m.q_count !== undefined) {
        const qc = Number(m.q_count);
        if (Number.isFinite(qc)) modRec.q_count = Math.max(0, Math.round(qc));
      }
      if (m.q_correct !== '' && m.q_correct !== null && m.q_correct !== undefined) {
        const qr = Number(m.q_correct);
        if (Number.isFinite(qr)) modRec.q_correct = Math.max(0, Math.round(qr));
      }
      mods.push(modRec);
    });
  }
  const computed = mods.reduce((sum, m) => sum + m.seconds, 0);
  const total = Math.max(0, num(raw.total, computed) || computed);
  const preset = PRESET_ORDER.includes(raw.preset) ? raw.preset : String(raw.preset || '').slice(0, 20);
  return {
    id: String(raw.id || uid()).slice(0, 64),
    name,
    preset,
    date: String(raw.date || dateStamp(created)).slice(0, 30),
    created,
    total,
    modules: mods,
    u: Math.max(0, num(raw.u, 0)),
  };
}
function cleanTimer(raw) {
  if (!raw || typeof raw !== 'object') return null;
  if (!Array.isArray(raw.modules) || !raw.modules.length) return null;
  const mods = [];
  raw.modules.forEach((m) => {
    if (!m || typeof m !== 'object') return;
    const name = String(m.name ?? '').trim().slice(0, 16);
    if (!name) return;
    mods.push({
      name,
      target: Math.max(0, num(m.target, 0)),
      seconds: Math.max(0, num(m.seconds, 0)),
    });
  });
  if (!mods.length) return null;
  const preset = PRESET_ORDER.includes(raw.preset) ? raw.preset : '行测';
  const paused = !!raw.paused && !raw.running;
  const running = !!raw.running && !paused;
  return {
    name: String(raw.name || '').slice(0, 60),
    preset,
    total: Math.max(0, num(raw.total, 0)),
    totalTarget: clamp(num(raw.totalTarget, PRESETS[preset].totalMin * 60), 60, MAX_TOTAL_MIN * 60),
    modules: mods,
    active: clamp(Math.round(num(raw.active, 0)), 0, mods.length - 1),
    running,
    paused,
    activeStartedAt: running ? num(raw.activeStartedAt, Date.now()) : null,
    startedEpoch: num(raw.startedEpoch, 0) || null,
    nameTouched: !!raw.nameTouched,
    saved: false,
    lastTick: num(raw.lastTick, Date.now()),
  };
}
function normalizeState(raw, includeTimer = false) {
  const base = defaultState();
  if (!raw || typeof raw !== 'object') return base;
  const preset = PRESET_ORDER.includes(raw.preset) ? raw.preset : '行测';
  const totalTarget = clamp(num(raw.totalTargetMin ?? raw.total_target_min, PRESETS[preset].totalMin), 1, MAX_TOTAL_MIN);
  const modules = cleanModules(raw.modules, preset);
  const runs = [];
  if (Array.isArray(raw.runs)) {
    raw.runs.forEach((item) => {
      const run = cleanRun(item);
      if (run) runs.push(run);
    });
  }
  runs.sort((a, b) => a.created - b.created);
  const ui = raw.ui && typeof raw.ui === 'object' ? raw.ui : {};
  const focus = raw.focus && typeof raw.focus === 'object' ? raw.focus : {};
  return {
    version: 3,
    preset,
    totalTargetMin: totalTarget,
    modules,
    runs,
    ui: {
      theme: 'light',
      wake: ui.wake !== false,
      lastSaved: num(ui.lastSaved, 0),
    },
    focus: {
      enabled: !!focus.enabled,
      totalLeft: Math.max(0, Math.round(num(focus.totalLeft, 0))),
      totalLeftSeconds: Math.max(0, num(focus.totalLeftSeconds, 0)),
      runLeft: Math.max(0, Math.round(num(focus.runLeft, 0))),
      runLeftSeconds: Math.max(0, num(focus.runLeftSeconds, 0)),
      desktop: cleanDesktopFocus(focus.desktop),
    },
    timer: includeTimer ? cleanTimer(raw.timer) : null,
    prefsU: Math.max(0, num(raw.prefsU, 0)),
    deleted: raw.deleted && typeof raw.deleted === 'object' ? raw.deleted : {},
  };
}
function loadState() {
  try {
    const text = localStorage.getItem(STORAGE_KEY);
    if (!text) return defaultState();
    return normalizeState(JSON.parse(text), true);
  } catch (err) {
    try { localStorage.removeItem(STORAGE_KEY); } catch (_) { /* ignore */ }
    return defaultState();
  }
}

let state = defaultState();
let T = null;
let draft = null;
let currentView = 'timer';
let selectedRunId = null;
let recordsFilter = '全部';
let recordsRange = '10';
let recordsMetric = 'time';
const visibleSeries = new Set(['total']);
let hiddenAt = null;
let wakeLock = null;
let modalResolver = null;
let modalPreviousFocus = null;
let storageWarned = false;
let pendingToast = null;

function saveState() {
  state.ui.lastSaved = Date.now();
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
    return true;
  } catch (err) {
    if (!storageWarned) {
      storageWarned = true;
      pendingToast = ['无法写入浏览器本地存储，请尽快导出备份。', 'error'];
    }
    return false;
  }
}

/* ------------------------------------------------------------ cloud sync */
const cloud = {
  space: '', state: 'off', msg: '', last: 0, pushed: 0, pulled: 0, busy: false, timer: null, bound: false,
};

function cloudLoadSpace() {
  try { cloud.space = localStorage.getItem(CLOUD_SPACE_KEY) || ''; } catch (_) { cloud.space = ''; }
  if (!CLOUD_SPACE_RE.test(cloud.space)) cloud.space = '';
}
function cloudStoreSpace(space) {
  cloud.space = space;
  try {
    if (space) localStorage.setItem(CLOUD_SPACE_KEY, space);
    else localStorage.removeItem(CLOUD_SPACE_KEY);
  } catch (_) { /* ignore */ }
}
function cloudHeaders(extra) {
  return Object.assign({
    apikey: CLOUD_KEY,
    Authorization: `Bearer ${CLOUD_KEY}`,
    'x-space-code': cloud.space,
    'Content-Type': 'application/json',
  }, extra || {});
}
async function cloudFetchRows() {
  const url = `${CLOUD_URL}/rest/v1/${CLOUD_TABLE}?space=eq.${encodeURIComponent(cloud.space)}&select=key,payload,updated_at`;
  const res = await fetch(url, { headers: cloudHeaders(), cache: 'no-store' });
  if (!res.ok) throw new Error(`读取失败 HTTP ${res.status}`);
  return res.json();
}
async function cloudPushRows(rows) {
  if (!rows.length) return;
  const body = rows.map((r) => ({ space: cloud.space, key: r.key, payload: r.payload, updated_at: r.ts }));
  const res = await fetch(`${CLOUD_URL}/rest/v1/${CLOUD_TABLE}?on_conflict=space,key`, {
    method: 'POST',
    headers: cloudHeaders({ Prefer: 'resolution=merge-duplicates,return=minimal' }),
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`上传失败 HTTP ${res.status}`);
}
function cloudRunPayload(run) {
  return {
    id: run.id,
    name: run.name,
    preset: run.preset,
    date: run.date,
    created: run.created,
    total: run.total,
    modules: (run.modules || []).map((m) => {
      const out = { name: m.name, seconds: m.seconds, target: m.target, score: m.score };
      if (m.q_count !== undefined && m.q_count !== null) out.q_count = m.q_count;
      if (m.q_correct !== undefined && m.q_correct !== null) out.q_correct = m.q_correct;
      return out;
    }),
    u: Number(run.u || 0),
  };
}
function cloudPrefsPayload(stamp) {
  return {
    preset: state.preset,
    total_min: state.totalTargetMin,
    modules: state.modules.map((m) => ({ name: m.name, target_min: m.targetMin })),
    u: stamp,
  };
}
function cloudApplyPrefs(payload) {
  if (!payload || typeof payload !== 'object') return;
  if (PRESET_ORDER.includes(payload.preset)) state.preset = payload.preset;
  const total = Number(payload.total_min);
  if (Number.isFinite(total)) state.totalTargetMin = clamp(total, 1, MAX_TOTAL_MIN);
  if (Array.isArray(payload.modules) && payload.modules.length) {
    state.modules = cleanModules(payload.modules.map((m) => ({
      name: m.name,
      targetMin: m.target_min ?? m.targetMin,
    })), state.preset);
  }
}
function cloudStatusLabel() {
  if (!cloud.space) return '未连接';
  if (cloud.state === 'syncing') return '同步中…';
  if (cloud.state === 'error') return '同步失败';
  return '已连接';
}
function cloudRenderStatus() {
  const label = document.getElementById('cloudStatusText');
  const detail = document.getElementById('cloudMeta');
  const dot = document.getElementById('cloudDot');
  if (label) label.textContent = cloudStatusLabel();
  if (dot) {
    dot.className = 'dot ' + (!cloud.space ? '' : cloud.state === 'error' ? 'dot-error'
      : cloud.state === 'syncing' ? 'dot-busy' : 'dot-ok');
  }
  if (detail) {
    if (!cloud.space) {
      detail.textContent = '默认关闭，填写空间码后开启';
    } else {
      const bits = [];
      if (cloud.last) {
        bits.push(`最近同步 ${new Date(cloud.last).toLocaleTimeString()}`);
      } else {
        bits.push('等待首次同步');
      }
      if (cloud.msg && cloud.msg !== '已同步') bits.push(cloud.msg);
      if (cloud.pushed || cloud.pulled) bits.push(`上传 ${cloud.pushed} · 接收 ${cloud.pulled}`);
      detail.textContent = bits.join(' · ');
    }
  }
  const input = document.getElementById('cloudSpaceInput');
  if (input && document.activeElement !== input && cloud.space && input.value !== cloud.space) {
    input.value = cloud.space;
  }
}
async function cloudSync() {
  if (!cloud.space || cloud.busy) return false;
  cloud.busy = true;
  cloud.state = 'syncing';
  cloudRenderStatus();
  let changed = false;
  let pulled = 0;
  let pushed = 0;
  let ok = false;
  try {
    const rows = await cloudFetchRows();
    const map = new Map();
    rows.forEach((r) => map.set(String(r.key), { payload: r.payload || {}, ts: Number(r.updated_at) || 0 }));
    const toPush = [];

    const remotePrefs = map.get('prefs');
    const localPrefsU = Number(state.prefsU || 0);
    if (remotePrefs && remotePrefs.ts > localPrefsU) {
      cloudApplyPrefs(remotePrefs.payload);
      state.prefsU = remotePrefs.ts;
      changed = true;
      pulled += 1;
    } else if (!remotePrefs || localPrefsU > remotePrefs.ts) {
      const stamp = Math.max(localPrefsU, Date.now());
      state.prefsU = stamp;
      toPush.push({ key: 'prefs', payload: cloudPrefsPayload(stamp), ts: stamp });
    }

    const local = new Map(state.runs.map((r) => [r.id, r]));
    local.forEach((run, id) => {
      const localU = Number(run.u || 0);
      const item = map.get('run:' + id);
      if (!item) {
        const ts = localU || Date.now();
        run.u = ts;
        toPush.push({ key: 'run:' + id, payload: cloudRunPayload(run), ts });
        return;
      }
      if (item.payload && item.payload.deleted) {
        if (item.ts >= localU) { local.delete(id); changed = true; pulled += 1; }
        else toPush.push({ key: 'run:' + id, payload: cloudRunPayload(run), ts: localU });
        return;
      }
      if (item.ts > localU) {
        const cleaned = cleanRun(Object.assign({}, run, item.payload, { id: run.id, u: item.ts }));
        if (cleaned) {
          Object.assign(run, cleaned, { u: item.ts });
          changed = true;
          pulled += 1;
        }
      } else if (localU > item.ts) {
        toPush.push({ key: 'run:' + id, payload: cloudRunPayload(run), ts: localU });
      }
    });
    map.forEach((item, key) => {
      if (!key.startsWith('run:')) return;
      const id = key.slice(4);
      if (item.payload && item.payload.deleted) {
        if (local.has(id) && item.ts >= Number(local.get(id).u || 0)) {
          local.delete(id);
          changed = true;
          pulled += 1;
        }
        return;
      }
      if (!local.has(id)) {
        const run = cleanRun(Object.assign({}, item.payload, { u: item.ts }));
        if (run) {
          run.u = item.ts;
          local.set(id, run);
          changed = true;
          pulled += 1;
        }
      }
    });
    if (!state.deleted || typeof state.deleted !== 'object') state.deleted = {};
    Object.keys(state.deleted).forEach((id) => {
      const ts = Number(state.deleted[id]) || 0;
      const item = map.get('run:' + id);
      if (item && item.ts >= ts) { delete state.deleted[id]; changed = true; return; }
      toPush.push({ key: 'run:' + id, payload: { id, deleted: true }, ts });
      if (local.has(id) && Number(local.get(id).u || 0) <= ts) local.delete(id);
    });

    if (toPush.length) {
      await cloudPushRows(toPush);
      pushed = toPush.length;
    }
    if (changed || pushed) {
      state.runs = [...local.values()].sort((a, b) => a.created - b.created);
      saveState();
      if (currentView === 'records') renderRecords();
      if (currentView === 'settings' && !document.getElementById('cloudSpaceInput')) renderSettings();
    }
    cloud.state = 'idle';
    cloud.msg = '已同步';
    cloud.last = Date.now();
    cloud.pushed = pushed;
    cloud.pulled = pulled;
    ok = true;
  } catch (err) {
    cloud.state = 'error';
    cloud.msg = String(err && err.message ? err.message : err).slice(0, 80);
    ok = false;
  } finally {
    cloud.busy = false;
    cloudRenderStatus();
  }
  return ok;
}
function cloudStart(skipSync = false) {
  cloudLoadSpace();
  if (!cloud.space) return;
  if (!skipSync) cloudSync();
  if (!cloud.timer) {
    cloud.timer = window.setInterval(() => {
      if (document.visibilityState === 'visible' && cloud.space && !cloud.busy) cloudSync();
    }, 20000);
  }
  if (!cloud.bound) {
    cloud.bound = true;
    document.addEventListener('visibilitychange', () => {
      if (document.visibilityState === 'visible' && cloud.space) cloudSync();
    });
    window.addEventListener('online', () => { if (cloud.space) cloudSync(); });
  }
}
async function cloudConnectFromInput() {
  const input = document.getElementById('cloudSpaceInput');
  const code = (input && input.value ? input.value : '').trim();
  if (!CLOUD_SPACE_RE.test(code)) { toast('空间码需 6-64 位字母、数字、- 或 _', 'warn'); return; }
  if (cloud.busy) { toast('正在同步中，请稍候', 'info'); return; }
  cloudStoreSpace(code);
  cloud.state = 'idle';
  cloud.msg = '已连接，正在同步…';
  cloudRenderStatus();
  const ok = await cloudSync();
  cloudStart(true);
  if (ok) toast('已连接云端，同步成功', 'ok');
  else toast(`同步失败：${cloud.msg || '请检查空间码或网络'}`, 'error');
  renderSettings();
}
function cloudDisconnect() {
  if (cloud.timer) {
    window.clearInterval(cloud.timer);
    cloud.timer = null;
  }
  cloudStoreSpace('');
  cloud.state = 'off';
  cloud.msg = '';
  cloud.last = 0;
  cloud.pushed = 0;
  cloud.pulled = 0;
  renderSettings();
  toast('已断开云端，记录仍在本机', 'info');
}


function nextSuiteName(preset = state.preset) {
  return `第 ${state.runs.length + 1} 套 · ${preset}`;
}

/* ------------------------------------------------------------ timer runtime */

function makeTimerFromState() {
  const active = state.timer;
  const source = active && active.modules && active.modules.length
    ? active.modules
    : state.modules.map((m) => ({ name: m.name, target: m.targetMin * 60, seconds: 0 }));
  const preset = PRESET_ORDER.includes(active?.preset) ? active.preset : state.preset;
  const timer = {
    name: String(active?.name || nextSuiteName(preset)).slice(0, 60),
    preset,
    total: active ? Math.max(0, num(active.total, 0)) : 0,
    totalTarget: active ? Math.max(60, num(active.totalTarget, state.totalTargetMin * 60)) : state.totalTargetMin * 60,
    modules: source.map((m, i) => ({
      name: String(m.name || state.modules[i]?.name || `模块 ${i + 1}`).slice(0, 16),
      target: Math.max(0, num(m.target, state.modules[i]?.targetMin * 60 || 600)),
      seconds: Math.max(0, num(m.seconds, 0)),
    })),
    active: active ? clamp(Math.round(num(active.active, 0)), 0, source.length - 1) : 0,
    running: !!active?.running,
    paused: !!active?.paused,
    activeStartedAt: active?.running ? num(active.activeStartedAt, Date.now()) : null,
    startedEpoch: active?.startedEpoch || null,
    nameTouched: !!active?.nameTouched,
    saved: !active,
    lastTick: Date.now(),
  };
  if (active?.running) {
    const gap = (Date.now() - num(active.lastTick, Date.now())) / 1000;
    if (gap > 1800) {
      timer.running = false;
      timer.paused = true;
      timer.activeStartedAt = null;
      timer.autoPaused = true;
    }
  }
  return timer;
}

function liveDelta() {
  if (!T || !T.running || !T.activeStartedAt) return 0;
  return Math.max(0, (Date.now() - T.activeStartedAt) / 1000);
}
function displayTotalMinutes() { return (T?.total || 0) / 60; }
function displayTotal() { return (T?.total || 0) + liveDelta(); }
function moduleLiveSeconds(index) {
  if (!T) return 0;
  return (T.modules[index]?.seconds || 0) + (index === T.active ? liveDelta() : 0);
}
function commitClock() {
  if (!T) return;
  if (T.running && T.activeStartedAt) {
    const now = Date.now();
    const delta = Math.max(0, (now - T.activeStartedAt) / 1000);
    T.total += delta;
    if (T.modules[T.active]) T.modules[T.active].seconds += delta;
    T.activeStartedAt = now;
  }
  T.lastTick = Date.now();
}
function persistTimer() {
  if (!T) { state.timer = null; saveState(); return; }
  if (T.running) commitClock();
  if (T.saved && T.total <= 0 && !T.running && !T.paused) {
    state.timer = null;
  } else {
    state.timer = {
      name: T.name,
      preset: T.preset,
      total: T.total,
      totalTarget: T.totalTarget,
      modules: T.modules.map((m) => ({ name: m.name, target: m.target, seconds: m.seconds })),
      active: T.active,
      running: T.running,
      paused: T.paused,
      activeStartedAt: T.activeStartedAt,
      startedEpoch: T.startedEpoch,
      nameTouched: T.nameTouched,
      lastTick: T.lastTick,
    };
  }
  saveState();
}
function resetRuntime(keepName = true, startIndex = 0) {
  const name = keepName ? T.name : nextSuiteName(state.preset);
  const selected = Number.isInteger(startIndex)
    ? Math.min(Math.max(startIndex, 0), Math.max(0, T.modules.length - 1))
    : 0;
  T.total = 0;
  T.active = selected;
  T.modules.forEach((m) => { m.seconds = 0; });
  T.running = false;
  T.paused = false;
  T.activeStartedAt = null;
  T.startedEpoch = null;
  T.saved = true;
  T.name = String(name).slice(0, 60);
  if (!keepName) T.nameTouched = false;
  T.lastTick = Date.now();
}
function releaseWakeLock() {
  if (wakeLock) {
    try { wakeLock.release(); } catch (_) { /* ignore */ }
    wakeLock = null;
  }
}
async function requestWakeLock() {
  if (!state.ui.wake || !T?.running || !('wakeLock' in navigator)) return;
  try {
    wakeLock = await navigator.wakeLock.request('screen');
    wakeLock.addEventListener?.('release', () => { wakeLock = null; });
  } catch (_) { wakeLock = null; }
}
function stopClock() {
  if (!T) return;
  T.running = false;
  T.paused = false;
  T.activeStartedAt = null;
  releaseWakeLock();
}
async function startTimer() {
  if (!T) return;
  if (T.total > 0 && !T.saved) {
    const ok = await confirmDialog({
      title: '重新开始',
      desc: '当前计时还没有保存，确定要清空重新开始吗？',
      okText: '清空重开',
      danger: true,
    });
    if (!ok) return;
  }
  resetRuntime(true, T.active);
  T.running = true;
  T.paused = false;
  T.activeStartedAt = Date.now();
  T.startedEpoch = Date.now();
  T.saved = false;
  persistTimer();
  updateTimerLive();
  requestWakeLock();
  const startName = T.modules[T.active]?.name;
  toast(startName ? `从「${startName}」开始计时` : '开始计时，按顺序完成各模块', 'ok');
}
function pauseTimer() {
  if (!T?.running) return;
  commitClock();
  T.running = false;
  T.paused = true;
  T.activeStartedAt = null;
  persistTimer();
  releaseWakeLock();
  updateTimerLive();
  toast('已暂停，计时不再累计', 'info');
}
function resumeTimer() {
  if (!T?.paused) return;
  T.running = true;
  T.paused = false;
  T.activeStartedAt = Date.now();
  persistTimer();
  updateTimerLive();
  requestWakeLock();
  toast('继续计时', 'ok');
}
function toggleTimer() {
  if (!T) return;
  if (T.running) pauseTimer();
  else if (T.paused) resumeTimer();
  else startTimer();
}
function switchModule(index, quiet = false) {
  if (!T || index < 0 || index >= T.modules.length || index === T.active) return;
  if (!T.running && !T.paused) {
    T.active = index;
    T.activeStartedAt = null;
    persistTimer();
    updateTimerLive();
    if (!quiet) toast(`起始模块设为「${T.modules[index].name}」`, 'info');
    return;
  }
  commitClock();
  T.active = index;
  if (T.running) T.activeStartedAt = Date.now();
  persistTimer();
  updateTimerLive();
  if (!quiet) toast(`切换到「${T.modules[index].name}」`, 'info');
}
function nextModule() {
  if (!T) return;
  if (displayTotal() <= 0) { toast('先点「开始计时」，再切换模块', 'warn'); return; }
  if (T.active + 1 >= T.modules.length) { toast('已经是最后一个模块了', 'warn'); return; }
  switchModule(T.active + 1, true);
}
async function finishTimer() {
  if (!T) return;
  const total = displayTotal();
  if (total < 3) { toast('还没有有效计时，先开始做题吧', 'warn'); updateTimerLive(); return; }
  commitClock();
  const started = T.startedEpoch || Date.now();
  const name = (document.getElementById('suiteName')?.value || T.name || '').trim() || nextSuiteName(T.preset);
  const run = {
    id: uid(),
    name: name.slice(0, 60),
    preset: T.preset,
    date: dateStamp(started),
    created: started,
    total: Math.round(T.total * 10) / 10,
    modules: T.modules.map((m) => ({
      name: m.name,
      seconds: Math.round(m.seconds * 10) / 10,
      target: Math.round(m.target * 10) / 10,
      score: null,
    })),
    u: Date.now(),
  };
  stopClock();
  state.runs.push(run);
  state.runs.sort((a, b) => a.created - b.created);
  state.timer = null;
  if (recordsFilter !== '全部' && recordsFilter !== run.preset) recordsFilter = '全部';
  T = makeTimerFromState();
  saveState();
  selectedRunId = run.id;
  navigate('records');
  toast(`已保存「${run.name}」· 可在记录页补分数`, 'ok');
}
async function resetTimer() {
  if (!T) return;
  if (T.total > 0 && !T.saved) {
    const ok = await confirmDialog({
      title: '重置计时',
      desc: '当前计时还未保存，确定要清空吗？',
      okText: '清空',
      danger: true,
    });
    if (!ok) return;
  }
  stopClock();
  resetRuntime(false);
  persistTimer();
  renderTimer();
  toast('已重置', 'info');
}
async function switchPreset(preset) {
  if (!T || !PRESETS[preset] || preset === T.preset) return;
  if (T.total > 0 && !T.saved) {
    const ok = await confirmDialog({
      title: '切换试卷模板',
      desc: '切换模板会清空当前未保存的计时，确定吗？',
      okText: '切换',
      danger: true,
    });
    if (!ok) return;
  }
  stopClock();
  state.preset = preset;
  state.modules = presetModules(preset);
  state.totalTargetMin = PRESETS[preset].totalMin;
  state.prefsU = Date.now();
  state.timer = null;
  T = makeTimerFromState();
  draft = null;
  saveState();
  renderTimer();
  toast(`已切换到「${preset}」模板`, 'info');
}

/* ------------------------------------------------------------ toast / modal */

function toast(text, kind = 'info', ms = 3200) {
  const stack = document.getElementById('toastStack');
  if (!stack) return;
  const el = document.createElement('div');
  el.className = `toast ${kind}`;
  el.innerHTML = `<span class="t-dot"></span><span>${esc(text)}</span>`;
  stack.appendChild(el);
  while (stack.children.length > 3) stack.removeChild(stack.firstElementChild);
  window.setTimeout(() => {
    el.classList.add('out');
    window.setTimeout(() => el.remove(), 220);
  }, ms);
}

function openModal(options) {
  const {
    title = '',
    desc = '',
    body = '',
    actions = [],
    wide = false,
    dismissible = true,
    onMount = null,
  } = options;
  if (modalResolver) closeModal(null);
  modalPreviousFocus = document.activeElement;
  const backdrop = document.getElementById('modalBackdrop');
  const box = document.getElementById('modalBox');
  document.getElementById('modalTitle').textContent = title;
  const descEl = document.getElementById('modalDesc');
  descEl.textContent = desc;
  descEl.hidden = !desc;
  document.getElementById('modalBody').innerHTML = body;
  const errorEl = document.getElementById('modalError');
  errorEl.textContent = '';
  errorEl.classList.remove('show');
  const foot = document.getElementById('modalFoot');
  foot.innerHTML = '';
  box.classList.toggle('modal-lg', !!wide);
  backdrop.hidden = false;
  backdrop.setAttribute('aria-hidden', 'false');
  document.body.style.overflow = 'hidden';

  return new Promise((resolve) => {
    modalResolver = resolve;
    const close = document.getElementById('modalClose');
    close.style.display = dismissible ? '' : 'none';
    close.onclick = () => closeModal(null);
    backdrop.onclick = (event) => {
      if (event.target === backdrop && dismissible) closeModal(null);
    };
    actions.forEach((action) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = `btn ${action.kind || 'ghost'}`;
      btn.textContent = action.label;
      btn.addEventListener('click', async () => {
        if (action.onClick) {
          try {
            const result = await action.onClick();
            if (result === false) return;
          } catch (err) {
            showModalError(err?.message || '操作失败，请检查输入');
            return;
          }
        }
        closeModal(action.value === undefined ? true : action.value);
      });
      foot.appendChild(btn);
    });
    if (!foot.children.length) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'btn btn-ghost';
      btn.textContent = '关闭';
      btn.onclick = () => closeModal(null);
      foot.appendChild(btn);
    }
    if (onMount) {
      try { onMount(box); } catch (err) { showModalError(err?.message || '加载失败'); }
    }
    window.setTimeout(() => {
      const first = box.querySelector('input, [data-autofocus], button.btn-primary');
      if (first) first.focus({ preventScroll: true });
    }, 80);
  });
}
function showModalError(text) {
  const el = document.getElementById('modalError');
  if (!el) return;
  el.textContent = text;
  el.classList.add('show');
}
function closeModal(value) {
  const backdrop = document.getElementById('modalBackdrop');
  if (!backdrop || backdrop.hidden) return;
  backdrop.hidden = true;
  backdrop.setAttribute('aria-hidden', 'true');
  document.body.style.overflow = '';
  const resolver = modalResolver;
  modalResolver = null;
  if (modalPreviousFocus && typeof modalPreviousFocus.focus === 'function') {
    try { modalPreviousFocus.focus({ preventScroll: true }); } catch (_) { /* ignore */ }
  }
  modalPreviousFocus = null;
  if (resolver) resolver(value);
}
function confirmDialog({ title, desc = '', okText = '确定', cancelText = '取消', danger = false }) {
  return openModal({
    title,
    desc,
    actions: [
      { label: cancelText, kind: 'ghost', value: false },
      { label: okText, kind: danger ? 'btn-danger' : 'btn-primary', value: true },
    ],
    dismissible: true,
  });
}

/* ------------------------------------------------------------ header / nav */

function updateDateLabel() {
  const d = new Date();
  const week = '日一二三四五六'[d.getDay()];
  const text = `${d.getFullYear()} 年 ${d.getMonth() + 1} 月 ${d.getDate()} 日 · 周${week}`;
  const el = document.getElementById('dateLabel');
  if (el) el.textContent = text;
  const mobileEl = document.getElementById('mobileDateLabel');
  if (mobileEl) mobileEl.textContent = text;
}
function updateLiveChip() {
  const chip = document.getElementById('liveChip');
  const text = document.getElementById('liveText');
  const navTimer = document.querySelector('.nav-link[data-view-link="timer"]');
  const tabTimer = document.querySelector('.tabbar-btn[data-view-link="timer"]');
  if (!chip || !text) return;
  if (!T || (T.total <= 0 && !T.running)) {
    chip.dataset.state = 'idle';
    navTimer?.classList.remove('is-running');
    tabTimer?.classList.remove('is-running');
    return;
  }
  const total = displayTotal();
  let stateName = 'stopped';
  let label = '已停止';
  if (T.running) { stateName = 'running'; label = '计时中'; }
  else if (T.paused) { stateName = 'paused'; label = '已暂停'; }
  chip.dataset.state = stateName;
  text.textContent = `${label} ${fmt(total)}`;
  chip.title = '点击回到计时页';
  navTimer?.classList.toggle('is-running', T.running);
  tabTimer?.classList.toggle('is-running', T.running);
}
function updateDocumentTitle() {
  if (T && (T.total > 0 || T.running)) {
    document.title = `${fmt(displayTotal())} · ${T.preset} · 5ive的考公计时器`;
  } else {
    document.title = '5ive的考公计时器';
  }
}
function updateHeader() {
  updateDateLabel();
  updateLiveChip();
  updateDocumentTitle();
}
function moveNavThumb(instant = false) {
  const nav = document.querySelector('.nav');
  const thumb = document.getElementById('navThumb');
  const active = document.querySelector('.nav-link[aria-current="page"]');
  if (!nav || !thumb || !active) return;
  const navRect = nav.getBoundingClientRect();
  const activeRect = active.getBoundingClientRect();
  if (!activeRect.width) return;
  if (instant) thumb.style.transition = 'none';
  thumb.style.width = `${activeRect.width}px`;
  thumb.style.transform = `translateX(${activeRect.left - navRect.left - 4}px)`;
  if (instant) {
    void thumb.offsetWidth;
    thumb.style.transition = '';
  }
}
function clearToasts() {
  const stack = document.getElementById('toastStack');
  if (stack) stack.replaceChildren();
}
function navigate(name, { push = true } = {}) {
  if (!['timer', 'records', 'settings'].includes(name)) name = 'timer';
  const changed = currentView !== name;
  currentView = name;
  document.body.dataset.activeView = name;
  $$('.view').forEach((view) => view.classList.toggle('active', view.dataset.view === name));
  $$('.nav-link[data-view-link]').forEach((link) => {
    if (link.dataset.viewLink === name) link.setAttribute('aria-current', 'page');
    else link.removeAttribute('aria-current');
  });
  $$('.tabbar-btn[data-view-link]').forEach((btn) => {
    const active = btn.dataset.viewLink === name;
    btn.classList.toggle('on', active);
    if (active) btn.setAttribute('aria-current', 'page');
    else btn.removeAttribute('aria-current');
  });
  const mobileTitle = document.getElementById('mobilePageTitle');
  if (mobileTitle) {
    mobileTitle.textContent = { timer: '计时', records: '记录', settings: '模块设置' }[name] || '计时';
  }
  window.requestAnimationFrame(() => moveNavThumb());
  if (name === 'timer') renderTimer();
  else if (name === 'records') renderRecords();
  else if (name === 'settings') renderSettings();
  if (push && location.hash !== `#${name}`) {
    try { history.pushState({ view: name }, '', `#${name}`); } catch (_) { /* ignore */ }
  }
  if (changed) {
    clearToasts();
    window.scrollTo({ top: 0, left: 0, behavior: 'auto' });
  }
  updateHeader();
}

function applyTheme() {
  // Follow OS appearance automatically (matches cuoti, quick-notes, arbitrary-plan).
  const isDark = !!window.matchMedia?.('(prefers-color-scheme: dark)').matches;
  const mode = isDark ? 'dark' : 'light';
  document.documentElement.dataset.theme = mode;
  const meta = document.getElementById('themeColorMeta');
  if (meta) meta.setAttribute('content', isDark ? '#000000' : '#F2F2F7');
}

/* ------------------------------------------------------------ install */

function isStandalone() {
  return window.matchMedia?.('(display-mode: standalone)').matches
    || window.navigator.standalone === true;
}
function isIOS() {
  return /iPad|iPhone|iPod/.test(navigator.userAgent)
    || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
}
function showInstallBanner() {
  if (isStandalone()) return;
  if (!isIOS() && !window.matchMedia?.('(pointer: coarse)').matches) return;
  try { if (localStorage.getItem(INSTALL_KEY) === '1') return; } catch (_) { /* ignore */ }
  const banner = document.getElementById('installBanner');
  if (!banner) return;
  document.getElementById('installBannerText').textContent = isIOS()
    ? '用 Safari 添加到主屏幕，断网也能计时，数据留在本机。'
    : '安装到桌面 / 主屏幕，断网也能打开，数据留在本机。';
  window.setTimeout(() => { banner.hidden = false; }, 900);
}
function installInstructionsHTML() {
  const current = isStandalone()
    ? `<div class="callout" style="background:var(--mint-soft);border-color:color-mix(in srgb,var(--mint) 30%,transparent);color:var(--mint)"><span>${ICONS.finish}</span><div><strong style="color:var(--mint)">已经作为独立应用运行</strong>从主屏幕打开时不会再出现浏览器地址栏。</div></div>`
    : '';
  const steps = isIOS()
    ? [
        ['用 Safari 打开', '必须用 Safari；微信、QQ 等内置浏览器不能「添加到主屏幕」。'],
        ['点底部的「分享」按钮', '就是方框里向上箭头的图标。'],
        ['选择「添加到主屏幕」', '可以改名为「5ive的考公计时器」，点右上角「添加」。'],
        ['从主屏幕图标打开', '首次打开后即使断网也能用；数据只存在这台设备。'],
      ]
    : [
        ['用 Chrome 或 Edge 打开', '电脑端也可以安装成独立窗口。'],
        ['打开浏览器菜单', '手机端点右上角菜单，电脑端点地址栏右侧的安装图标。'],
        ['选择「安装应用」或「添加到主屏幕」', '确认后桌面会出现「5ive的考公计时器」图标。'],
        ['从图标打开', '断网也能启动；数据保存在当前浏览器里。'],
      ];
  const stepHTML = steps.map(([title, desc], i) => `
    <div class="focus-step">
      <span class="num">${i + 1}</span>
      <div><strong>${esc(title)}</strong><p>${esc(desc)}</p></div>
    </div>`).join('');
  return `${current}
    <div class="focus-steps">${stepHTML}</div>
    <div class="callout" style="margin-top:14px">
      ${ICONS.info}
      <div><strong>数据提醒</strong>清理 Safari 网站数据 / 浏览器缓存会清掉记录，换手机或重装前先在「模块设置 → 数据与备份」导出 JSON。建议固定用同一个入口（Safari 或主屏幕图标）打开，避免看到两套本地数据。</div>
    </div>`;
}
function openInstallModal() {
  openModal({
    title: '把计时器放到主屏幕',
    desc: '添加后可以像 App 一样全屏打开，并且离线可用。',
    body: installInstructionsHTML(),
    actions: [{ label: '知道了', kind: 'btn-primary', value: true }],
  });
}

/* ------------------------------------------------------------ timer page */

let saveSoonHandle = null;
function saveSoon() {
  if (saveSoonHandle) window.clearTimeout(saveSoonHandle);
  saveSoonHandle = window.setTimeout(() => {
    saveSoonHandle = null;
    persistTimer();
  }, 450);
}

function moduleRowHTML(module, index, active, interactive) {
  const tag = interactive ? 'button' : 'div';
  const type = interactive ? ' type="button"' : '';
  return `<${tag}${type} class="module-row${interactive ? ' is-clickable' : ''}${active ? ' is-active' : ''}"
    data-module-index="${index}" style="--c:${moduleColor(index)}"
    ${interactive ? `aria-label="切换到 ${esc(module.name)}"` : ''}>
    <span class="module-dot" aria-hidden="true"></span>
    <span class="module-main">
      <span class="module-name-line"><span class="module-name">${esc(module.name)}</span><span class="module-pill">当前</span></span>
      <span class="module-meta">
        <span>目标 <span class="mono meta-target">${fmt(module.target)}</span></span>
        <span class="module-over-note"></span>
      </span>
      <span class="module-bar"><i></i></span>
    </span>
    <span class="module-side">
      <span class="module-time">00:00</span>
      <span class="module-target">0%</span>
    </span>
  </${tag}>`;
}

function renderTimer() {
  if (!T) T = makeTimerFromState();
  const root = document.getElementById('view-timer');
  if (!root) return;
  const single = T.modules.length === 1;
  const presetButtons = PRESET_ORDER.map((name) => `
    <button type="button" data-preset="${name}" aria-pressed="${name === T.preset}">${name}</button>`).join('');
  const moduleRows = T.modules.map((m, i) => moduleRowHTML(m, i, i === T.active, !single)).join('');
  const distRows = T.modules.map((m, i) => `
    <div class="dist-row${i === T.active ? ' is-active' : ''}" data-dist-index="${i}" style="--c:${moduleColor(i)}">
      <span class="dist-dot" aria-hidden="true"></span>
      <span class="dist-name">${esc(m.name)}</span>
      <span class="dist-time">00:00</span>
      <span class="dist-bar"><i></i></span>
    </div>`).join('');
  const singleStats = single ? `
    <div class="single-stats">
      <div class="single-stat"><span>目标用时</span><strong id="singleTarget">${fmt(T.totalTarget)}</strong></div>
      <div class="single-stat"><span>已完成</span><strong id="singlePct">0%</strong></div>
      <div class="single-stat"><span>剩余</span><strong id="singleLeft">${fmt(T.totalTarget)}</strong></div>
    </div>
    <div class="single-note">公安卷不分模块：点「开始计时」后整卷连续累计，不需要切段；结束后在记录页给整卷录一个总分。</div>` : '';

  root.innerHTML = `
    <div class="timer-grid">
      <section class="card total-card area-total" aria-label="总用时">
        <div class="total-head">
          <div class="card-title">总用时</div>
          <span class="chip" id="totalTargetChip">目标 <span class="mono" id="totalTargetLabel">${fmt(T.totalTarget)}</span></span>
        </div>
        <div class="hero-time" id="bigTime">00:00</div>
        <div class="hero-remain" id="remainLine">剩余 <strong>${fmt(T.totalTarget)}</strong> · 已完成 <span class="pct">0%</span></div>
        <div class="progress hero-progress" id="heroProgress"><i></i></div>
        <div class="active-status">
          <span class="status-dot" id="activeDot" aria-hidden="true"></span>
          <span class="active-name" id="activeName">未开始</span>
          <span class="active-detail" id="activeDetail"></span>
        </div>
      </section>

      <section class="card suite-card area-suite" aria-label="套题名称与模板">
        <div class="suite-title-row">
          <span class="card-title">套题名称</span>
          <span class="suite-note">命名后开始计时，结束自动存为一条记录</span>
        </div>
        <div class="suite-row">
          <input class="input" id="suiteName" maxlength="60" autocomplete="off" spellcheck="false"
            value="${esc(T.name)}" placeholder="例如：第 3 套 · 2024 国考行政执法" aria-label="套题名称">
          <div class="seg preset-seg" id="presetSeg" role="group" aria-label="试卷模板">
            ${presetButtons}
          </div>
        </div>
      </section>

      <section class="card modules-card area-modules" aria-label="模块分段">
        <div class="modules-head">
          <div class="modules-title"><span class="card-title-lg">${single ? '整体计时' : '模块分段'}</span></div>
          <span class="modules-hint" id="modulesHint">${single ? '整套一次计时，不需要切换模块' : '开始前点科目行选起始段；计时中可随时切换，也可用「下一模块」推进'}</span>
        </div>
        <div class="module-list" id="moduleList">
          ${moduleRows}
        </div>
        ${singleStats}
        <div class="modules-foot">
          <span id="modulesFootHint">${single ? '目标 ' + fmt(T.totalTarget) : '从所选模块开始，按顺序继续；点「下一模块」推进'}</span>
          <button class="btn btn-ghost btn-sm js-adjust-target" type="button" ${T.total > 0 ? 'disabled' : ''}>调整目标</button>
        </div>
      </section>

      <section class="card dist-card area-dist" aria-label="本套分段">
        <div class="dist-head">
          <div class="card-title">${single ? '整体用时' : '本套分段'}</div>
          <span class="card-sub">目标 ${fmt(T.totalTarget)}</span>
        </div>
        <div class="dist-list">${distRows}</div>
      </section>

      <section class="card tips-card area-tips" aria-label="快捷键">
        <div class="card-title">快捷键</div>
        <div class="tips-grid">
          <span class="tip-key"><kbd>空格</kbd>开始 / 暂停</span>
          <span class="tip-key"><kbd>N</kbd>顺序进入下一模块</span>
          <span class="tip-key"><kbd>Ctrl ↵</kbd>结束并保存</span>
          <span class="tip-key"><kbd>点击</kbd>模块行可直接切换</span>
        </div>
      </section>

      <div class="timer-actions area-actions" aria-label="计时操作">
        <button class="btn btn-primary btn-start" id="startBtn" type="button">
          ${ICONS.play}<span class="btn-start-label">开始计时</span>
        </button>
        <button class="btn btn-soft btn-next" id="nextBtn" type="button" ${T.modules.length === 1 ? 'hidden' : ''}>
          ${ICONS.next}<span>下一模块</span>
        </button>
        <span class="spacer" aria-hidden="true"></span>
        <button class="btn btn-ghost btn-reset" id="resetBtn" type="button" title="重置">
          ${ICONS.reset}<span>重置</span>
        </button>
        <button class="btn btn-mint btn-end" id="finishBtn" type="button">
          ${ICONS.finish}<span class="end-long">结束并保存</span><span class="end-short">结束</span>
        </button>
      </div>
    </div>`;

  const nameInput = $('#suiteName');
  nameInput?.addEventListener('input', (event) => {
    T.name = event.target.value.slice(0, 60);
    T.nameTouched = T.name.trim() !== nextSuiteName(T.preset);
    saveSoon();
  });
  $$('#presetSeg button').forEach((btn) => {
    btn.addEventListener('click', () => switchPreset(btn.dataset.preset));
  });
  if (!single) {
    $$('#moduleList .module-row').forEach((row) => {
      row.addEventListener('click', () => switchModule(Number(row.dataset.moduleIndex)));
    });
  }
  $('#startBtn')?.addEventListener('click', toggleTimer);
  $('#nextBtn')?.addEventListener('click', nextModule);
  $('#finishBtn')?.addEventListener('click', finishTimer);
  $('#resetBtn')?.addEventListener('click', resetTimer);
  $('.js-adjust-target')?.addEventListener('click', openTargetModal);
  updateTimerLive();
  updateHeader();
}

function updateTimerLive() {
  if (!T) return;
  const total = displayTotal();
  const target = Math.max(1, T.totalTarget);
  const over = total > target;
  const pct = Math.min(100, Math.round((total / target) * 100));
  updateLiveChip();
  updateDocumentTitle();
  if (currentView !== 'timer') return;

  const big = document.getElementById('bigTime');
  if (!big) return;
  big.textContent = fmt(total);
  big.classList.toggle('is-over', over);
  const remain = document.getElementById('remainLine');
  if (remain) {
    remain.innerHTML = over
      ? `已超时 <strong style="color:var(--amber)">${fmt(total - target)}</strong> · 超出 ${Math.max(0, pct - 100)}%`
      : `剩余 <strong>${fmt(target - total)}</strong> · 已完成 <span class="pct">${pct}%</span>`;
  }
  const totalChip = document.getElementById('totalTargetLabel');
  if (totalChip) totalChip.textContent = fmt(target);
  const progress = document.getElementById('heroProgress');
  if (progress) {
    progress.classList.toggle('is-over', over);
    const bar = progress.querySelector('i');
    if (bar) bar.style.width = `${pct}%`;
  }

  const module = T.modules[T.active];
  const statusDot = document.getElementById('activeDot');
  const activeName = document.getElementById('activeName');
  const activeDetail = document.getElementById('activeDetail');
  if (statusDot) {
    statusDot.style.background = total > 0 ? moduleColor(T.active) : 'var(--dot-muted)';
    statusDot.classList.toggle('live', T.running);
  }
  if (activeName && module) {
    if (total <= 0) {
      activeName.textContent = isSingleTimer()
        ? '未开始 · 整卷计时'
        : `未开始 · 从「${module.name}」开始`;
      activeName.style.color = 'var(--faint)';
    } else {
      activeName.textContent = module.name;
      activeName.style.color = moduleColor(T.active);
    }
  }
  if (activeDetail && module) {
    if (total <= 0) {
      activeDetail.textContent = `目标 ${fmt(module.target)}`;
    } else {
      const used = moduleLiveSeconds(T.active);
      activeDetail.textContent = `${fmt(used)} / ${fmt(module.target)}${used > module.target ? '  已超' : ''}`;
    }
  }
  $$('#moduleList .module-row').forEach((row) => {
    const i = Number(row.dataset.moduleIndex);
    const m = T.modules[i];
    if (!m) return;
    const used = moduleLiveSeconds(i);
    const ratio = m.target > 0 ? used / m.target : 0;
    row.classList.toggle('is-active', i === T.active);
    row.classList.toggle('is-over', used > m.target);
    const timeEl = row.querySelector('.module-time');
    if (timeEl) timeEl.textContent = fmt(used);
    const pctEl = row.querySelector('.module-target');
    if (pctEl) pctEl.textContent = `${Math.round(Math.min(999, ratio * 100))}%`;
    const barEl = row.querySelector('.module-bar i');
    if (barEl) barEl.style.width = `${Math.min(100, ratio * 100)}%`;
    const overNote = row.querySelector('.module-over-note');
    if (overNote) {
      overNote.textContent = used > m.target ? `已超 ${fmt(used - m.target)}` : '';
      overNote.style.color = 'var(--amber)';
    }
    const metaTarget = row.querySelector('.meta-target');
    if (metaTarget) metaTarget.textContent = fmt(m.target);
  });

  $$('.dist-row').forEach((row) => {
    const i = Number(row.dataset.distIndex);
    const m = T.modules[i];
    if (!m) return;
    const used = moduleLiveSeconds(i);
    row.classList.toggle('is-active', i === T.active);
    const timeEl = row.querySelector('.dist-time');
    if (timeEl) timeEl.textContent = fmt(used);
    const bar = row.querySelector('.dist-bar i');
    if (bar) bar.style.width = `${Math.min(100, m.target > 0 ? (used / m.target) * 100 : 0)}%`;
  });

  if (isSingleTimer() && module) {
    const used = moduleLiveSeconds(0);
    const left = T.totalTarget - used;
    const singleTarget = document.getElementById('singleTarget');
    const singlePct = document.getElementById('singlePct');
    const singleLeft = document.getElementById('singleLeft');
    if (singleTarget) singleTarget.textContent = fmt(T.totalTarget);
    if (singlePct) singlePct.textContent = `${Math.round(Math.min(100, (used / Math.max(1, T.totalTarget)) * 100))}%`;
    if (singleLeft) {
      singleLeft.textContent = left < 0 ? `超 ${fmt(-left)}` : fmt(left);
      singleLeft.style.color = left < 0 ? 'var(--amber)' : 'var(--text)';
    }
    const hint = document.getElementById('modulesFootHint');
    if (hint) hint.textContent = `整卷目标 ${fmt(T.totalTarget)} · 中途不需要切段`;
  }

  const startBtn = document.getElementById('startBtn');
  if (startBtn) {
    const startState = T.running ? 'running' : T.paused ? 'paused' : 'idle';
    if (startBtn.dataset.state !== startState) {
      startBtn.dataset.state = startState;
      startBtn.innerHTML = `${T.running ? ICONS.pause : ICONS.play}<span class="btn-start-label">${T.running ? '暂停计时' : T.paused ? '继续计时' : '开始计时'}</span>`;
    }
  }
  const nextBtn = document.getElementById('nextBtn');
  if (nextBtn) nextBtn.disabled = total <= 0 || T.active >= T.modules.length - 1;
  const finishBtn = document.getElementById('finishBtn');
  if (finishBtn) finishBtn.disabled = total < 3;
  const resetBtn = document.getElementById('resetBtn');
  if (resetBtn) resetBtn.disabled = total <= 0;
  const adjustBtn = document.querySelector('.js-adjust-target');
  if (adjustBtn) adjustBtn.disabled = total > 0;
}

function openTargetModal() {
  if (!T) return;
  if (displayTotal() > 0 || T.running || T.paused) { toast('当前这套还在计时，请先结束或重置后再改目标', 'warn'); return; }
  const single = T.modules.length === 1;
  const totalMinutes = T.totalTarget / 60;
  const oldName = T.name;
  const oldTouched = T.nameTouched;
  const rows = T.modules.map((m, i) => `
    <div class="edit-row" style="--c:${moduleColor(i)}">
      <span class="e-dot"></span>
      <span class="e-name">${esc(m.name)}</span>
      <input class="input target-input" data-index="${i}" inputmode="decimal" value="${Math.round((m.target / 60) * 10) / 10}" aria-label="${esc(m.name)}目标分钟">
      <span class="tiny faint" style="text-align:right">分钟</span>
    </div>`).join('');
  openModal({
    title: single ? '调整整体目标' : '调整模块目标',
    desc: single
      ? '公安卷不分模块，整卷只有一个目标用时；只影响之后开始的套题。'
      : '每个模块的目标用时可以单独设置；只影响之后开始的套题，正在计时的这一套不变。',
    wide: false,
    body: `
      ${single ? '' : `<div class="form-row" style="margin-bottom:10px"><label>总时长目标</label><input class="input mono" id="targetTotal" inputmode="decimal" value="${Math.round(totalMinutes * 10) / 10}"><span class="tiny faint">分钟</span></div>`}
      <div class="edit-table-head"><span>模块</span><span>目标（分钟）</span><span></span></div>
      <div class="edit-table">${rows}</div>
      <div class="edit-total"><span>${single ? '整卷目标' : '模块合计'}</span><strong id="targetSum">—</strong></div>`,
    actions: [
      { label: '取消', kind: 'btn-ghost', value: null },
      {
        label: '保存目标',
        kind: 'btn-primary',
        value: 'save',
        onClick: () => {
          const inputs = $$('.target-input');
          const targets = [];
          for (const input of inputs) {
            const value = Number(input.value);
            if (!Number.isFinite(value) || value < 0.5 || value > 600) {
              throw new Error('目标分钟数需在 0.5 - 600 之间');
            }
            targets.push(value);
          }
          let total = targets[0];
          if (!single) {
            total = Number(document.getElementById('targetTotal').value);
            if (!Number.isFinite(total) || total < 1 || total > 600) {
              throw new Error('总时长目标需在 1 - 600 分钟之间');
            }
          }
          state.modules = T.modules.map((m, i) => ({ name: m.name, targetMin: Math.round(targets[i] * 10) / 10 }));
          state.totalTargetMin = Math.round(total * 10) / 10;
          state.timer = null;
          T = makeTimerFromState();
          T.name = oldName;
          T.nameTouched = oldTouched;
          draft = null;
          saveState();
          renderTimer();
          toast(single ? '整体目标已更新，下一套生效' : '模块目标已更新，下一套生效', 'ok');
        },
      },
    ],
    onMount: () => {
      const recalc = () => {
        const sum = $$('.target-input').reduce((acc, input) => acc + (Number(input.value) || 0), 0);
        const el = document.getElementById('targetSum');
        if (el) el.textContent = `${fmt(sum * 60)} · ${$$('.target-input').length} 个模块`;
      };
      $$('.target-input').forEach((input) => input.addEventListener('input', recalc));
      document.getElementById('targetTotal')?.addEventListener('input', recalc);
      recalc();
    },
  });
}

/* ------------------------------------------------------------ records */

function filteredRuns() {
  const runs = [...state.runs].sort((a, b) => a.created - b.created);
  if (recordsFilter === '全部') return runs;
  return runs.filter((r) => r.preset === recordsFilter);
}
function dateTimeOf(run) { return run.date || dateStamp(run.created); }
function deltaOf(run, runs = filteredRuns()) {
  const idx = runs.findIndex((r) => r.id === run.id);
  if (idx <= 0) return null;
  return run.total - runs[idx - 1].total;
}
function moduleNamesFor(shown, metric) {
  const names = [];
  shown.forEach((run) => {
    if (!Array.isArray(run.modules) || run.modules.length < 2) return;
    run.modules.forEach((m) => {
      if (metric === 'score' && m.score === null) return;
      if (!names.includes(m.name)) names.push(m.name);
    });
  });
  return names;
}
function seriesFor(shown, metric) {
  const moduleNames = moduleNamesFor(shown, metric);
  const totalValues = shown.map((run) => (metric === 'score' ? scoreTotal(run) : run.total / 60));
  const series = [{
    key: 'total',
    name: metric === 'score' ? '总分' : '总用时',
    color: 'var(--chart-total)',
    values: totalValues,
    total: true,
  }];
  moduleNames.forEach((name, idx) => {
    series.push({
      key: `m${idx}`,
      name,
      color: moduleColor(state.modules.findIndex((m) => m.name === name) >= 0
        ? state.modules.findIndex((m) => m.name === name)
        : idx),
      values: shown.map((run) => {
        const m = (run.modules || []).find((x) => x.name === name);
        if (!m) return null;
        return metric === 'score' ? m.score : m.seconds / 60;
      }),
    });
  });
  return { series, moduleNames };
}
function recordsStats(shown, metric) {
  if (!shown.length) return '';
  if (metric === 'score') {
    const scores = shown.map(scoreTotal).filter((v) => v !== null);
    if (!scores.length) return '还没有录入分数';
    const avg = scores.reduce((a, b) => a + b, 0) / scores.length;
    return `${scores.length} 套有分 · 平均 ${fmtScore(avg)} · 最高 ${fmtScore(Math.max(...scores))}`;
  }
  const totals = shown.map((r) => r.total);
  const avg = totals.reduce((a, b) => a + b, 0) / totals.length;
  return `${shown.length} 套 · 平均 ${fmt(avg)} · 最快 ${fmt(Math.min(...totals))}`;
}
function chartTargetMinutes(runs = []) {
  const last = runs[runs.length - 1];
  if (last) {
    const sum = (last.modules || []).reduce((acc, m) => acc + (Number.isFinite(m.target) ? m.target : 0), 0);
    if (sum > 0) return sum / 60;
  }
  if (recordsFilter !== '全部' && PRESETS[recordsFilter]) {
    return PRESETS[recordsFilter].totalMin;
  }
  return state.totalTargetMin;
}
function currentRunForDetail() {
  return state.runs.find((r) => r.id === selectedRunId) || null;
}
function storageSizeKB() {
  try { return Math.max(1, Math.round(new Blob([JSON.stringify(state)]).size / 1024)); } catch (_) { return 0; }
}
function syncIdleSuiteName() {
  if (!T) return;
  if (T.saved && T.total <= 0 && !T.nameTouched) {
    T.name = nextSuiteName(T.preset);
    if (currentView === 'timer') renderTimer();
  }
}

function renderRecords() {
  const root = document.getElementById('view-records');
  if (!root) return;
  const runs = filteredRuns();
  const shown = recordsRange === '10' ? runs.slice(-10) : runs;
  if (!selectedRunId || !shown.some((r) => r.id === selectedRunId)) {
    selectedRunId = shown.length ? shown[shown.length - 1].id : null;
  }
  const metric = recordsMetric;
  const { series, moduleNames } = seriesFor(shown, metric);
  const targetMin = chartTargetMinutes(shown);
  const singlePreset = recordsFilter === '公安';
  const chartSub = metric === 'score'
    ? (singlePreset ? '每套题的得分变化（分）' : '每套题的得分与分段变化（分）')
    : (singlePreset ? '每套题的总用时变化（分钟）' : '每套题的总用时与分段变化（分钟）');

  const filterButtons = ['全部', ...PRESET_ORDER].map((name) => `
    <button type="button" data-filter="${name}" aria-pressed="${recordsFilter === name}">${name}</button>`).join('');

  const listRows = shown.length ? [...shown].reverse().map((run) => {
    const delta = deltaOf(run, runs);
    const score = scoreTotal(run);
    const selected = run.id === selectedRunId;
    const deltaHTML = delta === null
      ? '<span class="run-delta">首套</span>'
      : `<span class="run-delta ${delta <= 0 ? 'fast' : 'slow'}">${delta <= 0 ? '↓' : '↑'} ${fmt(Math.abs(delta))}</span>`;
    return `<button type="button" class="run-row${selected ? ' is-selected' : ''}" data-run-id="${esc(run.id)}">
      <span>
        <span class="run-name">${esc(run.name)}</span>
        <span class="run-meta">${esc(dateTimeOf(run))} · ${esc(run.preset || '自定义')}${score !== null ? ` · 总分 ${fmtScore(score)}` : ''}</span>
      </span>
      <span class="run-right">
        <span class="run-total">${fmt(run.total)}</span>
        ${deltaHTML}
      </span>
    </button>`;
  }).join('') : '<div class="empty" style="padding:36px 12px;text-align:center;color:var(--faint);font-size:12px;line-height:1.7">还没有记录<br>完成第一套计时后会自动出现在这里</div>';

  const legend = series.map((s) => `
    <button type="button" class="legend-chip${s.total ? ' is-total' : ''}" data-series="${s.key}"
      aria-pressed="${s.total || visibleSeries.has(s.key)}">
      <span class="lg-dot" style="--c:${s.color}"></span>${esc(s.name)}
    </button>`).join('');

  const chartEmpty = metric === 'score'
    ? (shown.length ? '还没有录入分数' : '完成第一套计时后，这里会出现学习趋势')
    : '完成第一套计时后，这里会出现学习趋势';

  root.innerHTML = `
    <div class="records-grid">
      <section class="card history-card area-history" aria-label="历史记录">
        <div class="history-head">
          <div class="card-title-lg">历史记录</div>
          <span class="history-count">共 ${runs.length} 套</span>
        </div>
        <div class="history-filters"><div class="seg seg-soft" id="filterSeg" role="group" aria-label="按试卷类型筛选">${filterButtons}</div></div>
        <div class="run-list" id="runList">${listRows}</div>
        <div class="history-foot">
          <button class="btn btn-ghost btn-sm" type="button" id="exportCsvBtn">${ICONS.download}导出 CSV</button>
          <span class="storage-note">本地存储 · ${storageSizeKB()} KB</span>
        </div>
      </section>

      <section class="card chart-card area-chart" aria-label="学习趋势">
        <div class="chart-head">
          <div>
            <div class="chart-title-line"><span class="card-title-lg">学习趋势</span><span class="chart-sub">${chartSub}</span></div>
            <div class="chart-stats" style="margin-top:4px">${recordsStats(shown, metric)}</div>
          </div>
          <div class="seg seg-soft metric-seg" id="metricSeg" role="group" aria-label="趋势指标">
            <button type="button" data-metric="time" aria-pressed="${metric === 'time'}">用时</button>
            <button type="button" data-metric="score" aria-pressed="${metric === 'score'}">得分</button>
          </div>
        </div>
        <div class="chart-controls">
          <div class="legend" id="legend">${legend}</div>
          <div class="seg seg-soft range-seg" id="rangeSeg" role="group" aria-label="显示范围">
            <button type="button" data-range="10" aria-pressed="${recordsRange === '10'}">最近 10 套</button>
            <button type="button" data-range="all" aria-pressed="${recordsRange === 'all'}">全部</button>
          </div>
        </div>
        <div class="chart-wrap" id="chartWrap">
          <svg id="trendChart" role="img" aria-label="学习趋势折线图"></svg>
          <div class="chart-empty" id="chartEmpty" ${shown.length && (metric === 'time' || shown.some((r) => scoreTotal(r) !== null)) ? 'hidden' : ''}>${chartEmpty}</div>
        </div>
      </section>

      <section class="card detail-card area-detail" id="detailCard" aria-label="套题明细"></section>
    </div>`;

  $$('#filterSeg button').forEach((btn) => {
    btn.addEventListener('click', () => {
      recordsFilter = btn.dataset.filter;
      selectedRunId = null;
      visibleSeries.clear(); visibleSeries.add('total');
      renderRecords();
    });
  });
  $$('#metricSeg button').forEach((btn) => {
    btn.addEventListener('click', () => {
      recordsMetric = btn.dataset.metric;
      selectedRunId = null;
      visibleSeries.clear(); visibleSeries.add('total');
      renderRecords();
    });
  });
  $$('#rangeSeg button').forEach((btn) => {
    btn.addEventListener('click', () => {
      recordsRange = btn.dataset.range;
      selectedRunId = null;
      renderRecords();
    });
  });
  $$('#legend .legend-chip').forEach((chip) => {
    chip.addEventListener('click', () => {
      const key = chip.dataset.series;
      if (key === 'total') return;
      if (visibleSeries.has(key)) visibleSeries.delete(key);
      else visibleSeries.add(key);
      renderRecords();
    });
  });
  $$('#runList .run-row').forEach((row) => {
    row.addEventListener('click', () => selectRun(row.dataset.runId, false));
  });
  document.getElementById('exportCsvBtn')?.addEventListener('click', exportCSV);

  renderDetail();
  window.requestAnimationFrame(drawChart);
}

function selectRun(id, scrollDetail = false) {
  if (!id) return;
  selectedRunId = id;
  const list = document.getElementById('runList');
  const scrollTop = list ? list.scrollTop : 0;
  renderRecords();
  const nextList = document.getElementById('runList');
  if (nextList) nextList.scrollTop = scrollTop;
  if (scrollDetail && window.innerWidth <= 960) {
    window.setTimeout(() => {
      document.getElementById('detailCard')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }, 60);
  }
}

function renderDetail() {
  const card = document.getElementById('detailCard');
  if (!card) return;
  const run = currentRunForDetail();
  if (!run) {
    card.innerHTML = `
      <div class="detail-head"><div class="detail-title-wrap"><div class="detail-title">未选择记录</div>
      <div class="detail-meta">在左侧点一套题，查看每个模块的用时和得分。</div></div></div>
      <div class="empty" style="padding:44px 10px;text-align:center;color:var(--faint);font-size:12px">选择一条记录后，这里会显示分段明细</div>`;
    return;
  }
  const runs = filteredRuns();
  const delta = deltaOf(run, runs);
  const score = scoreTotal(run);
  const parts = [
    dateTimeOf(run),
    run.preset || '自定义',
    `总用时 ${fmt(run.total)}`,
  ];
  if (score !== null) parts.push(`总分 ${fmtScore(score)}`);
  const deltaText = delta === null ? '' : `${delta <= 0 ? '比上套快' : '比上套慢'} ${fmt(Math.abs(delta))}`;
  const avg = {};
  run.modules.forEach((m) => {
    const vals = [];
    runs.forEach((r) => {
      const x = (r.modules || []).find((mm) => mm.name === m.name);
      if (x) vals.push(x.seconds);
    });
    if (vals.length) avg[m.name] = vals.reduce((a, b) => a + b, 0) / vals.length;
  });
  const total = Math.max(1, run.total);
  const rows = run.modules.map((m, i) => {
    const ratio = Math.max(0, Math.min(1, m.seconds / total));
    const targetPct = m.target > 0 && m.target < total ? (m.target / total) * 100 : null;
    const avgVal = avg[m.name];
    let deltaHTML = '<span class="detail-delta">—</span>';
    let deltaSub = '平均 —';
    if (avgVal !== undefined) {
      const diff = m.seconds - avgVal;
      if (Math.abs(diff) < 1) {
        deltaHTML = '<span class="detail-delta">持平</span>';
        deltaSub = '较平均 持平';
      } else {
        const cls = diff > 0 ? 'slow' : 'fast';
        const sign = diff > 0 ? '+' : '-';
        deltaHTML = `<span class="detail-delta ${cls}">${sign}${fmt(Math.abs(diff))}</span>`;
        deltaSub = `较平均 ${sign}${fmt(Math.abs(diff))}`;
      }
    }
    return `<div class="detail-row" style="--c:${moduleColor(i)}">
      <span class="detail-dot"></span>
      <span class="detail-name">${esc(m.name)}</span>
      <span class="detail-bar"><i style="width:${ratio * 100}%"></i>${targetPct !== null ? `<b class="detail-tick" style="left:calc(${targetPct}% - 1px)"></b>` : ''}</span>
      <span class="detail-time">${fmt(m.seconds)}</span>
      <span class="detail-score${m.score !== null ? ' has-score' : ''}">${m.score !== null ? fmtScore(m.score) : '—'}</span>
      <span class="detail-target">${m.target ? fmt(m.target) : '—'}</span>
      ${deltaHTML}
      <span class="detail-sub">目标 ${m.target ? fmt(m.target) : '—'} · ${deltaSub}</span>
    </div>`;
  }).join('');

  const scored = run.modules.filter((m) => m.score !== null);
  const best = scored.length ? scored.reduce((a, b) => (a.score > b.score ? a : b)) : null;
  const foot = scored.length ? `
    <div class="detail-foot">
      <span class="detail-score-total">本套得分 ${fmtScore(scored.reduce((a, b) => a + b.score, 0))}</span>
      <span class="detail-foot-note">最高 ${esc(best.name)} ${fmtScore(best.score)} · 已录 ${scored.length}/${run.modules.length} 块</span>
    </div>` : `
    <div class="detail-foot">
      <span class="detail-foot-note">还没有录分数 · 点「编辑数据」可补录</span>
    </div>`;

  card.innerHTML = `
    <div class="detail-head">
      <div class="detail-title-wrap">
        <div class="detail-title">${esc(run.name)}</div>
        <div class="detail-meta">${parts.map(esc).join('  ·  ')}${deltaText ? ` · <span class="${delta <= 0 ? 'fast' : 'slow'}">${esc(deltaText)}</span>` : ''}</div>
      </div>
      <div class="detail-actions">
        <button class="btn btn-soft btn-sm" type="button" id="editRunBtn">${ICONS.edit}编辑数据</button>
        <button class="btn btn-ghost btn-sm" type="button" id="renameRunBtn">${ICONS.rename}重命名</button>
        <button class="btn btn-danger btn-sm" type="button" id="deleteRunBtn">${ICONS.trash}删除</button>
      </div>
    </div>
    <div class="detail-head-row"><span></span><span>模块</span><span>占本套用时</span><span>用时</span><span>得分</span><span>目标</span><span>较平均</span></div>
    <div class="detail-list">${rows}</div>
    ${foot}`;

  document.getElementById('editRunBtn')?.addEventListener('click', () => openEditRun(run.id));
  document.getElementById('renameRunBtn')?.addEventListener('click', () => renameRun(run.id));
  document.getElementById('deleteRunBtn')?.addEventListener('click', () => deleteRun(run.id));
}

function drawChart() {
  const wrap = document.getElementById('chartWrap');
  const svg = document.getElementById('trendChart');
  const empty = document.getElementById('chartEmpty');
  if (!wrap || !svg) return;
  if (currentView !== 'records') return;
  const runs = filteredRuns();
  const shown = recordsRange === '10' ? runs.slice(-10) : runs;
  const metric = recordsMetric;
  const { series } = seriesFor(shown, metric);
  const visible = series.filter((s) => s.total || visibleSeries.has(s.key));
  const values = [];
  visible.forEach((s) => s.values.forEach((v) => { if (v !== null && Number.isFinite(v)) values.push(v); }));
  const targetMin = chartTargetMinutes(shown);
  if (metric === 'time' && targetMin) values.push(targetMin);
  if (!shown.length || !values.length) {
    if (empty) empty.hidden = false;
    svg.innerHTML = '';
    return;
  }
  if (empty) empty.hidden = true;

  const width = Math.max(300, Math.round(wrap.clientWidth || 640));
  const height = Math.max(170, Math.round(wrap.clientHeight || 260));
  const pad = { left: 42, right: 18, top: 22, bottom: 30 };
  const plotW = width - pad.left - pad.right;
  const plotH = height - pad.top - pad.bottom;

  let min = Math.min(...values);
  let max = Math.max(...values);
  if (max - min < (metric === 'score' ? 1 : 0.5)) {
    const mid = (max + min) / 2;
    min = mid - 1;
    max = mid + 1;
  }
  const minStep = metric === 'time' ? 5 : 1;
  let step = niceStep(max - min, 4);
  if (step < minStep) step = minStep;
  const lo = Math.floor(min / step) * step;
  const hi = Math.ceil(max / step) * step;
  const span = hi - lo || step;
  const yFor = (v) => pad.top + plotH - ((v - lo) / span) * plotH;
  const xFor = (i) => (shown.length === 1
    ? pad.left + plotW / 2
    : pad.left + (i / (shown.length - 1)) * plotW);
  const formatAxis = (v) => (metric === 'time' ? String(Math.round(v)) : fmtScore(v));

  let svgParts = '';
  const ticks = [];
  for (let v = lo; v <= hi + step / 2; v += step) ticks.push(Math.round(v * 10) / 10);
  ticks.forEach((v) => {
    const y = yFor(v);
    svgParts += `<line class="chart-grid-line" x1="${pad.left}" y1="${y.toFixed(1)}" x2="${width - pad.right}" y2="${y.toFixed(1)}"/>`;
    svgParts += `<text class="chart-label" x="${pad.left - 8}" y="${(y + 3).toFixed(1)}" text-anchor="end">${formatAxis(v)}</text>`;
  });
  svgParts += `<line class="chart-axis-line" x1="${pad.left}" y1="${pad.top + plotH}" x2="${width - pad.right}" y2="${pad.top + plotH}"/>`;

  if (metric === 'time' && targetMin) {
    const ty = yFor(targetMin);
    if (ty >= pad.top - 1 && ty <= pad.top + plotH + 1) {
      svgParts += `<line class="chart-target" x1="${pad.left}" y1="${ty.toFixed(1)}" x2="${width - pad.right}" y2="${ty.toFixed(1)}"/>`;
      svgParts += `<text class="chart-target-label" x="${pad.left + 4}" y="${(ty - 4).toFixed(1)}">目标 ${fmt(targetMin * 60)}</text>`;
    }
  }

  const labelEvery = shown.length <= 6 ? 1 : Math.ceil(shown.length / 6);
  shown.forEach((run, i) => {
    if (i === shown.length - 1 || i % labelEvery === 0) {
      svgParts += `<text class="chart-label" x="${xFor(i).toFixed(1)}" y="${height - 8}" text-anchor="middle">#${i + 1}</text>`;
    }
  });

  const ordered = [...visible].sort((a, b) => (a.total ? 1 : 0) - (b.total ? 1 : 0));
  ordered.forEach((s) => {
    let path = '';
    let open = false;
    s.values.forEach((v, i) => {
      if (v === null || !Number.isFinite(v)) { open = false; return; }
      const x = xFor(i);
      const y = yFor(v);
      path += `${open ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`;
      open = true;
    });
    if (path) {
      svgParts += `<path class="chart-line${s.total ? ' total' : ''}" d="${path}" stroke="${s.color}"/>`;
    }
    s.values.forEach((v, i) => {
      if (v === null || !Number.isFinite(v)) return;
      svgParts += `<circle class="chart-point${s.total ? ' total' : ''}" cx="${xFor(i).toFixed(1)}" cy="${yFor(v).toFixed(1)}" r="${s.total ? 3.2 : 2.5}" fill="${s.color}" stroke="var(--surface)"/>`;
    });
  });

  const selectedIndex = shown.findIndex((r) => r.id === selectedRunId);
  if (selectedIndex >= 0) {
    const x = xFor(selectedIndex);
    svgParts += `<line class="chart-selected-line" x1="${x.toFixed(1)}" y1="${pad.top}" x2="${x.toFixed(1)}" y2="${pad.top + plotH}"/>`;
    const totalSeries = series.find((s) => s.total);
    const value = totalSeries ? totalSeries.values[selectedIndex] : null;
    if (value !== null && Number.isFinite(value)) {
      const y = yFor(value);
      const text = metric === 'time' ? fmt(value * 60) : fmtScore(value);
      const boxW = Math.max(44, text.length * 6.5 + 14);
      const bx = Math.min(width - pad.right - boxW, Math.max(pad.left, x - boxW / 2));
      const by = Math.max(2, y - 26);
      svgParts += `<rect class="chart-value-bg" x="${bx.toFixed(1)}" y="${by.toFixed(1)}" width="${boxW.toFixed(1)}" height="19" rx="6"/>`;
      svgParts += `<text class="chart-value-text" x="${(bx + boxW / 2).toFixed(1)}" y="${(by + 13.5).toFixed(1)}" text-anchor="middle">${text}</text>`;
      svgParts += `<circle cx="${x.toFixed(1)}" cy="${y.toFixed(1)}" r="5.2" fill="none" stroke="var(--accent)" stroke-width="2.2"/>`;
    }
  }

  shown.forEach((run, i) => {
    svgParts += `<circle class="chart-hit" data-run-id="${esc(run.id)}" cx="${xFor(i).toFixed(1)}" cy="${(pad.top + plotH / 2).toFixed(1)}" r="${Math.max(12, plotW / Math.max(8, shown.length * 2))}" pointer-events="all"/>`;
  });

  svg.setAttribute('viewBox', `0 0 ${width} ${height}`);
  svg.innerHTML = svgParts;
  svg.onclick = (event) => {
    const target = event.target.closest?.('[data-run-id]');
    if (target) selectRun(target.dataset.runId, true);
  };
}
function niceStep(range, count) {
  const raw = Math.max(0.0001, range / Math.max(1, count));
  const power = Math.pow(10, Math.floor(Math.log10(raw)));
  const norm = raw / power;
  let mult = 10;
  if (norm <= 1) mult = 1;
  else if (norm <= 2) mult = 2;
  else if (norm <= 2.5) mult = 2.5;
  else if (norm <= 5) mult = 5;
  return mult * power;
}

function openEditRun(id) {
  const run = state.runs.find((r) => r.id === id);
  if (!run) return;
  const rows = run.modules.map((m, i) => `
    <div class="edit-row" style="--c:${moduleColor(i)}">
      <span class="e-dot"></span>
      <span class="e-name">${esc(m.name)}</span>
      <input class="input mono edit-time" data-index="${i}" value="${fmt(m.seconds)}" inputmode="decimal" aria-label="${esc(m.name)}用时">
      <input class="input mono edit-score" data-index="${i}" value="${m.score !== null ? fmtScore(m.score) : ''}" placeholder="—" inputmode="decimal" aria-label="${esc(m.name)}得分">
    </div>`).join('');
  openModal({
    title: '编辑本套数据',
    desc: '可以修正每个模块的实际用时，并补上得分；保存后总用时和趋势图会一起更新。',
    wide: true,
    body: `
      <div class="edit-table-head"><span>模块</span><span>用时（分:秒）</span><span>得分</span></div>
      <div class="edit-table" id="editTable">${rows}</div>
      <div class="edit-total"><span>本套合计</span><strong id="editTotal">—</strong></div>
      <p class="form-hint" style="margin:7px 0 0">用时支持 08:30、1:02:03，也可以只填分钟数；得分可留空。</p>`,
    actions: [
      { label: '取消', kind: 'btn-ghost', value: null },
      {
        label: '保存修改',
        kind: 'btn-primary',
        value: 'save',
        onClick: () => {
          const times = $$('.edit-time');
          const scores = $$('.edit-score');
          const next = [];
          times.forEach((input, i) => {
            let seconds;
            try { seconds = parseDuration(input.value); } catch (_) { throw new Error('用时格式不对，请用 08:30 或 1:02:03'); }
            if (seconds > 86400) throw new Error('单个模块用时不能超过 24 小时');
            const rawScore = scores[i]?.value.trim() || '';
            let score = null;
            if (rawScore) {
              const s = Number(rawScore);
              if (!Number.isFinite(s) || s < 0 || s > 2000) throw new Error('得分请填 0 - 2000 之间的数字，或留空');
              score = s;
            }
            const modOut = { name: run.modules[i].name, seconds, target: run.modules[i].target, score };
            if (run.modules[i].q_count !== undefined && run.modules[i].q_count !== null) modOut.q_count = run.modules[i].q_count;
            if (run.modules[i].q_correct !== undefined && run.modules[i].q_correct !== null) modOut.q_correct = run.modules[i].q_correct;
            next.push(modOut);
          });
          run.modules = next;
          run.total = next.reduce((sum, m) => sum + m.seconds, 0);
          run.u = Date.now();
          saveState();
          renderRecords();
          toast('本套用时 / 分数已更新', 'ok');
        },
      },
    ],
    onMount: () => {
      const recalc = () => {
        let total = 0;
        let score = 0;
        let scored = 0;
        $$('.edit-time').forEach((input) => {
          try { total += parseDuration(input.value); } catch (_) { /* ignore */ }
        });
        $$('.edit-score').forEach((input) => {
          const value = Number(input.value);
          if (input.value.trim() && Number.isFinite(value)) { score += value; scored += 1; }
        });
        const el = document.getElementById('editTotal');
        if (el) el.textContent = `总用时 ${fmt(total)} · ${scored ? `总分 ${fmtScore(score)}` : '总分 —'}`;
      };
      $$('.edit-time, .edit-score').forEach((input) => input.addEventListener('input', recalc));
      recalc();
    },
  });
}
async function renameRun(id) {
  const run = state.runs.find((r) => r.id === id);
  if (!run) return;
  const result = await openModal({
    title: '重命名套题',
    desc: '修改这套题的名称，历史曲线不受影响。',
    body: `<div class="field"><label class="field-label" for="renameInput">套题名称</label><input class="input" id="renameInput" maxlength="60" value="${esc(run.name)}"></div>`,
    actions: [
      { label: '取消', kind: 'btn-ghost', value: null },
      {
        label: '保存名称',
        kind: 'btn-primary',
        value: 'save',
        onClick: () => {
          const name = document.getElementById('renameInput').value.trim();
          if (!name) throw new Error('名称不能为空');
          run.name = name.slice(0, 60);
          run.u = Date.now();
          saveState();
          renderRecords();
          toast('名称已更新', 'ok');
        },
      },
    ],
  });
  return result;
}
async function deleteRun(id) {
  const run = state.runs.find((r) => r.id === id);
  if (!run) return;
  const ok = await confirmDialog({
    title: '删除记录',
    desc: `确定删除「${run.name}」这条记录吗？删除后无法恢复。`,
    okText: '删除',
    danger: true,
  });
  if (!ok) return;
  if (!state.deleted || typeof state.deleted !== 'object') state.deleted = {};
  state.deleted[id] = Date.now();
  state.runs = state.runs.filter((r) => r.id !== id);
  if (selectedRunId === id) selectedRunId = null;
  saveState();
  renderRecords();
  syncIdleSuiteName();
  toast('记录已删除', 'info');
}

/* ------------------------------------------------------------ settings */

function makeDraft() {
  return {
    preset: state.preset,
    totalTargetMin: state.totalTargetMin,
    modules: state.modules.map((m) => ({ name: m.name, targetMin: m.targetMin })),
    dirty: false,
  };
}
function ensureDraft() {
  if (!draft) draft = makeDraft();
}
function collectDraftFromDOM() {
  const rows = $$('#templateRows .module-edit-row');
  if (!rows.length) return;
  draft.modules = rows.map((row) => ({
    name: (row.querySelector('.edit-name-input')?.value || '').trim(),
    targetMin: Number(row.querySelector('.edit-target-input')?.value || 0),
  }));
  const totalInput = document.getElementById('draftTotal');
  if (totalInput) draft.totalTargetMin = Number(totalInput.value);
}
function markDraftDirty() {
  if (!draft) return;
  draft.dirty = true;
  const tag = document.getElementById('draftStateTag');
  if (tag) {
    tag.textContent = '未保存';
    tag.className = 'chip chip-amber template-tag';
  }
}
function updateTemplatePreview() {
  if (!draft) return;
  const sum = draft.modules.reduce((acc, m) => acc + (Number.isFinite(m.targetMin) ? m.targetMin : 0), 0);
  const sumEl = document.getElementById('templateSum');
  if (sumEl) sumEl.textContent = `${draft.modules.length} 个模块 · 合计 ${fmt(sum * 60)}`;
  const totalInput = document.getElementById('draftTotal');
  if (draft.modules.length === 1 && totalInput) {
    totalInput.value = String(Math.round(draft.modules[0].targetMin * 10) / 10);
    draft.totalTargetMin = draft.modules[0].targetMin;
  }
  const preview = document.getElementById('targetPreview');
  if (!preview) return;
  const usable = draft.modules.filter((m) => Number.isFinite(m.targetMin) && m.targetMin > 0);
  if (!usable.length) { preview.innerHTML = ''; return; }
  preview.innerHTML = usable.map((m, i) => {
    const width = (m.targetMin / Math.max(0.1, sum)) * 100;
    const label = width > 13 ? (Number.isInteger(m.targetMin) ? m.targetMin : m.targetMin.toFixed(1)) : '';
    return `<span style="width:${width}%;background:${moduleColor(i)}" title="${esc(m.name)} ${m.targetMin} 分钟">${label}</span>`;
  }).join('');
}

function renderSettings() {
  ensureDraft();
  const root = document.getElementById('view-settings');
  if (!root) return;
  const single = draft.modules.length === 1;
  const dirtyTag = draft.dirty
    ? '<span class="chip chip-amber template-tag" id="draftStateTag">未保存</span>'
    : '<span class="chip template-tag" id="draftStateTag">已保存</span>';
  const moduleRows = draft.modules.map((m, i) => `
    <div class="module-edit-row" data-index="${i}" style="--c:${moduleColor(i)}">
      <span class="edit-dot"></span>
      <div class="edit-name"><input class="input edit-name-input" maxlength="16" value="${esc(m.name)}" aria-label="模块名称"></div>
      <div class="edit-target"><input class="input mono edit-target-input" inputmode="decimal" value="${Number.isInteger(m.targetMin) ? m.targetMin : (Math.round(m.targetMin * 10) / 10)}" aria-label="目标分钟"><span>分</span></div>
      <div class="edit-actions">
        <button class="icon-btn" type="button" data-action="up" ${i === 0 ? 'disabled' : ''} aria-label="上移" title="上移">${ICONS.up}</button>
        <button class="icon-btn" type="button" data-action="down" ${i === draft.modules.length - 1 ? 'disabled' : ''} aria-label="下移" title="下移">${ICONS.down}</button>
        <button class="icon-btn danger" type="button" data-action="remove" ${draft.modules.length <= 1 ? 'disabled' : ''} aria-label="删除模块" title="删除">${ICONS.trash}</button>
      </div>
    </div>`).join('');

  const totals = state.runs.map((r) => r.total);
  const avg = totals.length ? totals.reduce((a, b) => a + b, 0) / totals.length : 0;
  const totalSeconds = totals.reduce((a, b) => a + b, 0);
  const storageText = `localStorage · ${storageSizeKB()} KB`;
  const installed = isStandalone();

  root.innerHTML = `
    <div class="settings-grid">
      <section class="card template-card" aria-label="模块模板">
        <div class="template-head">
          <div>
            <div class="card-title-lg">模块模板</div>
            <div class="template-tip">设置每个模块的目标用时；用 ↑ ↓ 调整顺序。计时页默认从第一段开始，开始前可点模块行选择起始段。</div>
          </div>
          <div style="display:flex;flex-direction:column;align-items:flex-end;gap:5px">
            <span class="chip chip-accent template-tag">当前模板：${esc(draft.preset)}</span>
            ${dirtyTag}
          </div>
        </div>
        <div class="template-total">
          <span class="template-total-label">${single ? '整卷目标' : '总时长目标'}</span>
          <input class="input mono input-center" id="draftTotal" inputmode="decimal" value="${Number.isInteger(draft.totalTargetMin) ? draft.totalTargetMin : (Math.round(draft.totalTargetMin * 10) / 10)}" ${single ? 'disabled' : ''} aria-label="总时长目标分钟">
          <span class="tiny faint">分钟</span>
          <span class="template-sum" id="templateSum"></span>
        </div>
        <div class="module-editor" id="templateRows">${moduleRows}</div>
        ${single ? `<div class="callout" style="margin-top:12px">${ICONS.info}<div><strong>公安卷不分模块</strong>整卷只有一个模块、一个目标用时，计时页不会出现「下一模块」；记录页只需给整卷录一个总分。</div></div>` : ''}
        <div class="template-summary">
          <div class="summary-head"><span>时间分配预览</span><span>按各模块目标分钟数</span></div>
          <div class="target-preview" id="targetPreview"></div>
        </div>
        <div class="template-actions">
          <button class="btn btn-soft btn-sm add-btn" type="button" id="addModuleBtn" ${single || draft.modules.length >= MODULE_LIMIT ? 'disabled' : ''}>${ICONS.plus}添加模块</button>
          <button class="btn btn-ghost btn-sm" type="button" data-load-preset="行测">行测模板</button>
          <button class="btn btn-ghost btn-sm" type="button" data-load-preset="申论">申论模板</button>
          <button class="btn btn-ghost btn-sm" type="button" data-load-preset="公安">公安模板</button>
          <button class="btn btn-primary btn-sm btn-save" type="button" id="saveSettingsBtn">保存设置</button>
        </div>
      </section>

      <div class="settings-right">
        <section class="card sync-card" aria-label="云端同步">
          <div class="data-head"><div class="card-title">云端同步</div></div>
          <div class="sync-status-line">
            <span class="dot ${cloud.space ? (cloud.state === 'syncing' ? 'dot-busy' : cloud.state === 'error' ? 'dot-error' : 'dot-ok') : ''}" id="cloudDot"></span>
            <span id="cloudStatusText">${cloudStatusLabel()}</span>
            <span class="muted" id="cloudMeta">${cloud.last ? '最近同步 ' + new Date(cloud.last).toLocaleTimeString() : (cloud.space ? '等待首次同步' : '默认关闭，填写空间码后开启')}</span>
          </div>
          <div class="sync-input-row">
            <input class="input" id="cloudSpaceInput" type="text" placeholder="输入你的专属空间码" value="${esc(cloud.space)}">
          </div>
          <div class="sync-btn-row">
            <button class="btn btn-primary btn-sm" type="button" id="cloudConnectBtn">保存并连接</button>
            <button class="btn btn-ghost btn-sm" type="button" id="cloudSyncBtn">立即同步</button>
            <button class="btn btn-ghost btn-sm" type="button" id="cloudOffBtn">断开</button>
          </div>
          <div class="hint muted">安全提示：请妥善保管你的专属空间码，不要公开发布。</div>
        </section>
        <section class="card data-card" aria-label="数据与备份">
          <div class="data-head">
            <div class="card-title-lg">数据与备份</div>
            <div class="data-sub">默认仅保存在这台设备的浏览器里；填写上方空间码后才会按需云同步。</div>
          </div>
          <div class="storage-box">
            <span>存储位置</span>
            <strong>本机浏览器 localStorage · gkt.web.state.v1</strong>
          </div>
          <div class="data-stats">
            <div class="data-stat"><span>套题记录</span><strong>${state.runs.length}</strong></div>
            <div class="data-stat"><span>平均总用时</span><strong>${totals.length ? fmt(avg) : '—'}</strong></div>
            <div class="data-stat"><span>最好成绩</span><strong>${totals.length ? fmt(Math.min(...totals)) : '—'}</strong></div>
            <div class="data-stat"><span>累计计时</span><strong>${totalSeconds ? fmt(totalSeconds) : '—'}</strong></div>
          </div>
          <div class="data-actions">
            <button class="btn btn-ghost btn-sm" type="button" id="exportJsonBtn">${ICONS.download}导出 JSON 备份（可与电脑版互通）</button>
            <button class="btn btn-ghost btn-sm" type="button" id="importJsonBtn">${ICONS.upload}导入电脑版 data.json</button>
            <button class="btn btn-ghost btn-sm" type="button" id="exportCsvSettingsBtn">${ICONS.download}导出全部记录 CSV</button>
            <button class="btn btn-danger btn-sm" type="button" id="clearHistoryBtn">${ICONS.trash}清空历史记录</button>
            <span class="tiny faint">当前数据约 ${storageSizeKB()} KB · 清理浏览器数据会丢失，请定期备份</span>
          </div>
          <div class="data-divider"></div>
          <div class="appearance-row">
            <div class="appearance-copy"><strong>计时中保持屏幕常亮</strong><span>支持 Wake Lock 的设备上，避免边做题边黑屏。</span></div>
            <button class="switch" type="button" id="wakeToggle" role="switch" aria-checked="${state.ui.wake}" aria-label="计时中保持屏幕常亮"></button>
          </div>
          <div class="install-panel">
            <strong>${installed ? '已作为独立应用运行' : '还没有安装到桌面 / 主屏幕'}</strong>
            <p>${installed ? '从主屏幕图标打开时，即使断网也能使用。' : '添加后可以像 App 一样全屏打开，并且离线可用。'}</p>
            <button class="btn btn-soft btn-sm" type="button" id="installBtn">${ICONS.install}${installed ? '查看说明' : '安装说明'}</button>
          </div>
          <div class="version-line">5ive的考公计时器 · 离线网页版 v1.4.1 · 与桌面版 v2.1.1 数据格式互通<br>${storageText}</div>
        </section>
      </div>
    </div>`;

  updateTemplatePreview();

  $('#templateRows')?.addEventListener('input', (event) => {
    const row = event.target.closest('.module-edit-row');
    if (!row) return;
    const idx = Number(row.dataset.index);
    const module = draft.modules[idx];
    if (!module) return;
    if (event.target.classList.contains('edit-name-input')) module.name = event.target.value;
    if (event.target.classList.contains('edit-target-input')) {
      const value = Number(event.target.value);
      module.targetMin = Number.isFinite(value) ? value : 0;
      if (draft.modules.length === 1) {
        const totalInput = document.getElementById('draftTotal');
        if (totalInput) totalInput.value = event.target.value;
        draft.totalTargetMin = module.targetMin;
      }
    }
    markDraftDirty();
    updateTemplatePreview();
  });
  $('#templateRows')?.addEventListener('click', (event) => {
    const btn = event.target.closest('[data-action]');
    if (!btn) return;
    const row = btn.closest('.module-edit-row');
    const idx = Number(row.dataset.index);
    const action = btn.dataset.action;
    collectDraftFromDOM();
    if (action === 'up' && idx > 0) {
      [draft.modules[idx - 1], draft.modules[idx]] = [draft.modules[idx], draft.modules[idx - 1]];
    } else if (action === 'down' && idx < draft.modules.length - 1) {
      [draft.modules[idx + 1], draft.modules[idx]] = [draft.modules[idx], draft.modules[idx + 1]];
    } else if (action === 'remove') {
      if (draft.modules.length <= 1) { toast('至少保留一个模块', 'warn'); return; }
      draft.modules.splice(idx, 1);
    }
    markDraftDirty();
    renderSettings();
  });
  $('#draftTotal')?.addEventListener('input', (event) => {
    draft.totalTargetMin = Number(event.target.value);
    markDraftDirty();
    updateTemplatePreview();
  });
  $('#addModuleBtn')?.addEventListener('click', () => {
    if (draft.preset === '公安' || draft.modules.length === 1) { toast('公安卷不分模块，只保留一个整卷计时', 'warn'); return; }
    collectDraftFromDOM();
    if (draft.modules.length >= MODULE_LIMIT) { toast('最多 16 个模块', 'warn'); return; }
    draft.modules.push({ name: '新模块', targetMin: 10 });
    markDraftDirty();
    renderSettings();
  });
  $$('[data-load-preset]').forEach((btn) => {
    btn.addEventListener('click', async () => {
      const preset = btn.dataset.loadPreset;
      if (draft.dirty) {
        const ok = await confirmDialog({
          title: '载入模板',
          desc: `用「${preset}」默认模块替换当前编辑内容？（点「保存设置」后才生效）`,
          okText: '载入',
        });
        if (!ok) return;
      }
      draft.preset = preset;
      draft.modules = presetModules(preset);
      draft.totalTargetMin = PRESETS[preset].totalMin;
      draft.dirty = true;
      renderSettings();
      toast(`已载入${preset}模板，点「保存设置」生效`, 'info');
    });
  });
  $('#saveSettingsBtn')?.addEventListener('click', saveSettings);
  document.getElementById('exportJsonBtn')?.addEventListener('click', exportJSON);
  document.getElementById('cloudConnectBtn')?.addEventListener('click', cloudConnectFromInput);
  document.getElementById('cloudSyncBtn')?.addEventListener('click', () => { if (cloud.space) cloudSync(); else toast('先填写并连接空间码', 'warn'); });
  document.getElementById('cloudOffBtn')?.addEventListener('click', cloudDisconnect);
  document.getElementById('importJsonBtn')?.addEventListener('click', () => document.getElementById('importFile').click());
  document.getElementById('exportCsvSettingsBtn')?.addEventListener('click', exportCSV);
  document.getElementById('clearHistoryBtn')?.addEventListener('click', clearHistory);
  document.getElementById('wakeToggle')?.addEventListener('click', () => {
    state.ui.wake = !state.ui.wake;
    saveState();
    if (!state.ui.wake) releaseWakeLock();
    else if (T?.running) requestWakeLock();
    renderSettings();
    toast(state.ui.wake ? '计时中会尽量保持屏幕常亮' : '已关闭屏幕常亮', 'info');
  });
  document.getElementById('installBtn')?.addEventListener('click', openInstallModal);
}

function saveSettings() {
  collectDraftFromDOM();
  const names = new Set();
  if (!draft.modules.length) { toast('至少保留一个模块', 'warn'); return; }
  for (const module of draft.modules) {
    const name = String(module.name || '').trim();
    if (!name) { toast('模块名称不能为空', 'warn'); return; }
    if (names.has(name)) { toast(`模块名称重复：${name}`, 'warn'); return; }
    names.add(name);
    if (!Number.isFinite(module.targetMin) || module.targetMin < 0.5 || module.targetMin > 600) {
      toast(`「${name}」的目标用时需在 0.5 - 600 分钟之间`, 'warn');
      return;
    }
  }
  let total = Number(draft.totalTargetMin);
  if (!Number.isFinite(total) || total < 1 || total > MAX_TOTAL_MIN) {
    toast('总时长目标需在 1 - 600 分钟之间', 'warn');
    return;
  }
  if (draft.modules.length === 1) total = draft.modules[0].targetMin;
  state.preset = draft.preset;
  state.modules = draft.modules.map((m) => ({
    name: String(m.name).trim().slice(0, 16),
    targetMin: Math.round(m.targetMin * 10) / 10,
  }));
  state.totalTargetMin = Math.round(total * 10) / 10;
  state.prefsU = Date.now();
  state.timer = T && !T.saved ? state.timer : null;
  saveState();
  const active = T && (T.total > 0 || T.running) && !T.saved;
  if (!active) {
    T = makeTimerFromState();
    renderTimer();
  }
  draft.dirty = false;
  renderSettings();
  toast(active ? '设置已保存，下一套生效' : '设置已保存', 'ok');
}

/* ------------------------------------------------------------ data export / import */

function desktopPayload() {
  return {
    version: 3,
    preset: state.preset,
    total_target_min: state.totalTargetMin,
    modules: state.modules.map((m) => ({ name: m.name, target_min: m.targetMin })),
    runs: state.runs.map((r) => ({
      id: r.id,
      name: r.name,
      preset: r.preset,
      date: r.date,
      created: r.created / 1000,
      total: r.total,
      modules: r.modules.map((m) => ({
        name: m.name,
        seconds: m.seconds,
        target: m.target,
        score: m.score,
      })),
    })),
    ui: { theme: state.ui.theme },
    focus: cleanDesktopFocus(state.focus.desktop),
    exported_at: new Date().toISOString(),
    exported_from: 'web',
  };
}
async function downloadBlob(filename, content, type) {
  const blob = new Blob([content], { type });
  if (isIOS() && navigator.canShare && navigator.share) {
    try {
      const file = new File([blob], filename, { type });
      if (navigator.canShare({ files: [file] })) {
        await navigator.share({ files: [file], title: filename });
        return true;
      }
    } catch (err) {
      if (err && err.name === 'AbortError') return false;
      // 分享面板不可用时，继续走普通下载。
    }
  }
  const url = URL.createObjectURL(blob);
  const a = document.createElement('a');
  a.href = url;
  a.download = filename;
  a.rel = 'noopener';
  document.body.appendChild(a);
  a.click();
  window.setTimeout(() => { URL.revokeObjectURL(url); a.remove(); }, 5000);
  return true;
}
async function exportJSON() {
  const payload = desktopPayload();
  const text = JSON.stringify(payload, null, 1);
  const ok = await downloadBlob(`5ive的考公计时器-备份-${fileStamp()}.json`, text, 'application/json');
  if (!ok) return;
  state.ui.lastExport = Date.now();
  saveState();
  toast('已导出 JSON 备份，可导入电脑版或用其他设备恢复', 'ok');
}
function csvCell(value) {
  const text = String(value ?? '');
  return /[",\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text;
}
async function exportCSV() {
  const runs = [...state.runs].sort((a, b) => a.created - b.created);
  const names = [];
  runs.forEach((run) => {
    (run.modules || []).forEach((m) => { if (!names.includes(m.name)) names.push(m.name); });
  });
  const headers = ['序号', '套题名称', '试卷类型', '日期', '总用时', '总用时(秒)', '总分',
    ...names.map((n) => `${n}用时(秒)`), ...names.map((n) => `${n}得分`)];
  const lines = [headers.map(csvCell).join(',')];
  runs.forEach((run, i) => {
    const score = scoreTotal(run);
    const row = [i + 1, run.name, run.preset, run.date, fmt(run.total), Math.round(run.total * 10) / 10,
      score === null ? '' : fmtScore(score)];
    const byName = {};
    (run.modules || []).forEach((m) => { byName[m.name] = m; });
    names.forEach((n) => row.push(byName[n] ? Math.round(byName[n].seconds * 10) / 10 : ''));
    names.forEach((n) => row.push(byName[n] && byName[n].score !== null ? fmtScore(byName[n].score) : ''));
    lines.push(row.map(csvCell).join(','));
  });
  const ok = await downloadBlob(`5ive考公记录-${fileStamp()}.csv`, `\uFEFF${lines.join('\r\n')}`, 'text/csv;charset=utf-8');
  if (!ok) return;
  toast('已导出 CSV，可用 Excel 打开', 'ok');}
function importNormalize(raw) {
  if (!raw || typeof raw !== 'object') throw new Error('文件内容不是有效的 JSON 对象');
  const preset = PRESET_ORDER.includes(raw.preset) ? raw.preset : '行测';
  const modules = cleanModules(raw.modules, preset);
  const total = clamp(num(raw.total_target_min ?? raw.totalTargetMin, PRESETS[preset].totalMin), 1, MAX_TOTAL_MIN);
  const runs = [];
  if (Array.isArray(raw.runs)) {
    raw.runs.forEach((item) => {
      const run = cleanRun(item);
      if (run) runs.push(run);
    });
  }
  runs.sort((a, b) => a.created - b.created);
  const next = defaultState();
  next.preset = preset;
  next.modules = modules;
  next.totalTargetMin = total;
  next.runs = runs;
  next.ui.theme = raw.ui?.theme === 'light' || raw.ui?.theme === 'dark' ? raw.ui.theme : state.ui.theme;
  next.ui.wake = state.ui.wake;
  next.focus.desktop = cleanDesktopFocus(raw.focus);
  return next;
}
function readFileText(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result || ''));
    reader.onerror = () => reject(new Error('读取文件失败'));
    reader.readAsText(file, 'utf-8');
  });
}
async function handleImportFile(event) {
  const file = event.target.files && event.target.files[0];
  event.target.value = '';
  if (!file) return;
  try {
    const text = await readFileText(file);
    let raw;
    try { raw = JSON.parse(text); } catch (_) { throw new Error('不是有效的 JSON 文件'); }
    const next = importNormalize(raw);
    const active = T && (T.total > 0 || T.running) && !T.saved;
    const ok = await confirmDialog({
      title: '导入备份',
      desc: `将用这份数据覆盖当前的全部记录（${state.runs.length} 套）和模板，导入 ${next.runs.length} 套记录${active ? '；当前未保存的计时会丢失' : ''}。`,
      okText: '覆盖导入',
      danger: true,
    });
    if (!ok) return;
    stopClock();
    state = next;
    state.timer = null;
    selectedRunId = null;
    draft = null;
    recordsFilter = '全部';
    recordsRange = '10';
    applyTheme();
    saveState();
    T = makeTimerFromState();
    renderTimer();
    renderSettings();
    renderRecords();
    navigate('timer');
    toast(`已导入 ${state.runs.length} 套记录`, 'ok');
  } catch (err) {
    openModal({
      title: '导入失败',
      desc: err?.message || '文件格式不正确',
      body: '<div class="form-hint">请确认选择的是桌面版的 data.json，或本网页「导出 JSON 备份」生成的文件。</div>',
      actions: [{ label: '知道了', kind: 'btn-primary', value: true }],
    });
  }
}
async function clearHistory() {
  if (!state.runs.length) { toast('还没有历史记录', 'info'); return; }
  const ok = await confirmDialog({
    title: '清空历史',
    desc: `将删除全部 ${state.runs.length} 套计时记录，且无法恢复。建议先导出 JSON 备份。`,
    okText: '全部删除',
    danger: true,
  });
  if (!ok) return;
  if (!state.deleted || typeof state.deleted !== 'object') state.deleted = {};
  const delTs = Date.now();
  state.runs.forEach((r) => { state.deleted[r.id] = delTs; });
  state.runs = [];
  selectedRunId = null;
  saveState();
  renderRecords();
  renderSettings();
  syncIdleSuiteName();
  toast('历史记录已清空', 'info');
}

/* ------------------------------------------------------------ lifecycle / boot */

function bindChrome() {
  $$('[data-view-link]').forEach((el) => {
    el.addEventListener('click', (event) => {
      event.preventDefault();
      navigate(el.dataset.viewLink);
    });
  });
  document.getElementById('liveChip')?.addEventListener('click', () => navigate('timer'));
  document.getElementById('installBannerBtn')?.addEventListener('click', openInstallModal);
  document.getElementById('installBannerClose')?.addEventListener('click', () => {
    document.getElementById('installBanner').hidden = true;
    try { localStorage.setItem(INSTALL_KEY, '1'); } catch (_) { /* ignore */ }
  });
  document.getElementById('modalClose')?.addEventListener('click', () => closeModal(null));
  document.getElementById('importFile')?.addEventListener('change', handleImportFile);

  document.addEventListener('keydown', (event) => {
    const backdrop = document.getElementById('modalBackdrop');
    if (event.key === 'Escape' && backdrop && !backdrop.hidden) {
      closeModal(null);
      return;
    }
    if (currentView !== 'timer') return;
    if (backdrop && !backdrop.hidden) return;
    if (event.repeat) return;
    const tag = event.target?.tagName?.toLowerCase();
    if (tag === 'input' || tag === 'textarea' || tag === 'select' || event.target?.closest?.('button, a')) return;
    if (event.code === 'Space') {
      event.preventDefault();
      toggleTimer();
    } else if (event.key === 'n' || event.key === 'N') {
      event.preventDefault();
      nextModule();
    } else if ((event.ctrlKey || event.metaKey) && event.key === 'Enter') {
      event.preventDefault();
      finishTimer();
    }
  });

  window.addEventListener('popstate', () => {
    const name = location.hash.replace('#', '');
    if (name && name !== currentView) navigate(name, { push: false });
  });
  window.addEventListener('hashchange', () => {
    const name = location.hash.replace('#', '');
    if (name && name !== currentView) navigate(name, { push: false });
  });

  document.addEventListener('visibilitychange', () => {
    if (!T) return;
    if (document.visibilityState === 'hidden') {
      if (T.running) {
        commitClock();
        persistTimer();
      }
      if (!hiddenAt) hiddenAt = Date.now();
      return;
    }
    const away = hiddenAt ? (Date.now() - hiddenAt) / 1000 : 0;
    hiddenAt = null;
    if (T.running && away > 1800) {
      // 离开超过 30 分钟：不把整段离开时间算进套题，自动转暂停。
      T.running = false;
      T.paused = true;
      T.activeStartedAt = null;
      T.autoPaused = true;
      releaseWakeLock();
      persistTimer();
      if (currentView === 'timer') updateTimerLive();
      updateHeader();
      toast('离开超过 30 分钟，已自动暂停；这段离开时间没有算进套题', 'warn', 4200);
      return;
    }
    if (T.running) {
      ensureWakeLock();
      updateTimerLive();
    }
    updateHeader();
  });

  window.addEventListener('pagehide', () => {
    if (T && (T.total > 0 || T.running) && !T.saved) persistTimer();
  });
  window.addEventListener('resize', () => {
    moveNavThumb(true);
    if (currentView === 'records') {
      if (window.__chartResize) window.clearTimeout(window.__chartResize);
      window.__chartResize = window.setTimeout(drawChart, 140);
    }
  });
}

function ensureWakeLock() {
  if (state.ui.wake && T?.running && !wakeLock) requestWakeLock();
}

function boot() {
  state = loadState();
  applyTheme();
  const darkMQ = window.matchMedia?.('(prefers-color-scheme: dark)');
  if (darkMQ) {
    const onScheme = () => applyTheme();
    if (typeof darkMQ.addEventListener === 'function') darkMQ.addEventListener('change', onScheme);
    else if (typeof darkMQ.addListener === 'function') darkMQ.addListener(onScheme);
  }
  T = makeTimerFromState();
  bindChrome();
  const initial = location.hash.replace('#', '');
  navigate(['timer', 'records', 'settings'].includes(initial) ? initial : 'timer', { push: false });
  updateDateLabel();
  window.requestAnimationFrame(() => moveNavThumb(true));
  document.fonts?.ready.then(() => moveNavThumb(true)).catch(() => {});
  window.addEventListener('load', () => moveNavThumb(true));

  window.setInterval(() => {
    if (T) {
      if (currentView === 'timer') updateTimerLive();
      else { updateLiveChip(); updateDocumentTitle(); }
    }
  }, 250);

  window.setInterval(() => {
    if (document.visibilityState === 'hidden') return;
    if (T && (T.total > 0 || T.running || T.paused)) persistTimer();
    updateDateLabel();
  }, 5000);

  window.setInterval(updateDateLabel, 60000);

  cloudStart();

  if (T?.autoPaused) {
    window.setTimeout(() => toast('距离上次记录已超过 30 分钟，已自动暂停，避免把离开的时间算进去。', 'warn', 4200), 1300);
  }
  if (pendingToast) {
    window.setTimeout(() => toast(pendingToast[0], pendingToast[1]), 900);
    pendingToast = null;
  }

  if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) {
    const hadController = !!navigator.serviceWorker.controller;
    let reloaded = false;
    navigator.serviceWorker.addEventListener('controllerchange', () => {
      if (!hadController || reloaded) return;
      if (T && (T.running || T.total > 0)) return;
      reloaded = true;
      location.reload();
    });
    navigator.serviceWorker.register('./sw.js', { updateViaCache: 'none' })
      .then((reg) => { try { reg.update(); } catch (_) { /* ignore */ } })
      .catch(() => { /* offline registration is best effort */ });
  }
  showInstallBanner();
}

document.addEventListener('DOMContentLoaded', boot);


/* ---- v2 Pace Radar helper ---- */
function paceDeltaText(usedSec, targetSec) {
  const diff = Math.round(targetSec - usedSec);
  const abs = Math.abs(diff);
  const mm = String(Math.floor(abs / 60)).padStart(2, '0');
  const ss = String(abs % 60).padStart(2, '0');
  if (diff < 0) return `滞后 ${mm}:${ss}`;
  if (usedSec >= targetSec * 0.8) return `剩 ${mm}:${ss}（预警）`;
  return `领先 ${mm}:${ss}`;
}
