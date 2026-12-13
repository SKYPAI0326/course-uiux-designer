/* ============================================================
   設定區：把網站換成你自己的版本，只要改這一段。
   - 文字放在引號 '…' 裡面，每一項後面的逗號不要刪。
   - 改完存檔，回瀏覽器重新整理就能看到。
   - 寫錯時，畫面最上方會出現紅色說明，照著改回來就好。
   - 品牌色不在這裡，在 styles.css 最上面的 4 行。
   ============================================================ */

const SETTINGS = {
  pageTitle: '工作室待處理清單',        // 瀏覽器分頁上的名稱
  appName: '工作室任務',                // App 名稱：登入頁、桌面版左上角
  tagline: '今天要交的，一眼就看到。',  // 登入頁 App 名稱下面那一句
  me: { name: '小晴', email: 'xiaoqing@studio.tw', role: '工作室成員' },  // 登入的人
  team: ['小晴', '小安', '小宇'],       // 團隊成員；任務的負責人要從這裡挑
  today: '11 月 25 日 · 星期三',        // 畫面上顯示的「今天」
  week: '第 48 週',
  weekRange: '11 月 23 日～29 日'
};

// 行事曆的今日提醒：[時間, 內容]；最後加 true 會用警示色
const REMINDERS = [
  ['09:30', '和客戶確認交付格式'],
  ['13:00', '設計檢查會議'],
  ['17:00', '首頁格線截止', true]
];

// 任務：一筆一個 { }。每一筆可以寫的項目：
//   id       編號，不能重複，例如 'A-102'
//   title    任務名稱
//   note     清單卡第二行的短說明
//   detail   詳情頁的完整說明（可以不寫，不寫就用 note）
//   status   只能寫這四種：'逾期 1 天'（天數可改）、'今天到期'、'進行中'、'已完成'
//   due      期限，例如 '週二 18:00'
//   people   負責人，從上面 team 挑，例如 ['小晴', '小安']
//   project  專案名稱
//   checklist 檢查清單（可以不寫），做完的項目前面加 ✓
//   files    附件（可以不寫）：[檔名, 大小]
//   comments 留言（可以不寫）：[留言的人, 內容]
const TASKS = [
  {
    id: 'A-102', title: '整理交付包給客戶', note: '匯出設計稿、規格說明與切圖',
    detail: '把最新版設計稿、規格說明和切圖整理成一包，交給客戶確認。',
    status: '逾期 1 天', due: '週二 18:00', people: ['小晴', '小安'], project: '官網改版',
    checklist: ['✓ 匯出設計稿 PNG', '✓ 寫好規格說明', '檢查切圖命名', '寄給客戶確認'],
    files: [['登入畫面 v3.fig', '2.4 MB'], ['規格說明.pdf', '860 KB']],
    comments: [['小安', '客戶希望週三前拿到，PNG 要匯出 2 倍。']]
  },
  {
    id: 'A-097', title: '確認首頁格線與跨欄', note: '手機四欄、桌面十二欄，主區跨 8 欄',
    detail: '對照規則表的格線，確認手機四欄、桌面十二欄，主區跨 8 欄、側區跨 4 欄。',
    status: '今天到期', due: '今天 17:00', people: ['小晴'], project: '官網改版',
    checklist: ['✓ 手機版對齊四欄', '桌面版主區跨 8 欄', '側區跨 4 欄'],
    files: [['首頁格線.fig', '1.8 MB']]
  },
  {
    id: 'A-091', title: '登入畫面對比檢查', note: '白字 × Primary 7.90 : 1，提示字 5.32 : 1',
    detail: '逐一量登入畫面的文字對比，白字在主色上 7.90 : 1，提示字 5.32 : 1，都要過 AA。',
    status: '進行中', due: '週五 12:00', people: ['小宇', '小晴'], project: '登入流程',
    checklist: ['✓ 按鈕字對比', '提示字對比', '錯誤訊息對比']
  },
  {
    id: 'A-088', title: '建立色卡與文字樣式', note: '20 色、8 種文字樣式',
    detail: '照規則表建立 20 個顏色變數和 8 種文字樣式，畫面上的顏色都綁變數。',
    status: '已完成', due: '週一 10:00', people: ['小晴'], project: '設計系統',
    checklist: ['✓ 建立顏色變數', '✓ 建立文字樣式']
  },
  {
    id: 'A-085', title: '登入畫面套上格線', note: '手機四欄，左右邊界 24',
    detail: '登入畫面改成手機四欄格線，左右邊界 24，輸入框和按鈕跨滿四欄。',
    status: '已完成', due: '上週五 17:00', people: ['小晴'], project: '登入流程',
    checklist: ['✓ 設定四欄格線', '✓ 對齊輸入框與按鈕']
  },
  {
    id: 'A-083', title: '按鈕做成元件', note: '主要、次要兩種，八種狀態',
    detail: '把主要與次要按鈕做成元件，一般、滑過、按下、停用各一種樣子。',
    status: '已完成', due: '上週四 15:00', people: ['小安'], project: '設計系統',
    checklist: ['✓ 主要按鈕四種狀態', '✓ 次要按鈕四種狀態']
  },
  {
    id: 'A-080', title: '清單卡加上陰影層次', note: '卡片一層、浮動按鈕兩層',
    detail: '照規則表的陰影層次：卡片一層、浮動按鈕與底部列兩層、對話框三層。',
    status: '已完成', due: '上週三 12:00', people: ['小安', '小晴'], project: '設計系統',
    checklist: ['✓ 卡片套層次 1', '✓ 浮動按鈕套層次 2']
  },
  {
    id: 'A-076', title: '整理規則表第一版', note: '顏色、文字樣式與對比紀錄',
    detail: '把顏色、文字樣式和對比檢查的結果整理成規則表第一版。',
    status: '已完成', due: '上週二 18:00', people: ['小宇'], project: '設計系統',
    checklist: ['✓ 顏色區', '✓ 文字樣式區', '✓ 對比紀錄']
  }
];

/* ============================================================
   設定區到這裡為止。下面是網站運作的程式，不用改。
   ============================================================ */

const ME = SETTINGS.me.name;
const TEAM = SETTINGS.team;

// 檢查設定區的寫法，寫錯就在畫面最上方用中文說明
const settingProblems = [];
function checkSettings() {
  const need = (value, where) => { if (typeof value !== 'string' || !value.trim()) settingProblems.push(`${where} 沒有填，請在引號裡寫上文字。`); };
  need(SETTINGS.appName, 'SETTINGS 的 appName');
  need(SETTINGS.me && SETTINGS.me.name, 'SETTINGS 的 me.name');
  if (!Array.isArray(TEAM) || !TEAM.length) settingProblems.push('SETTINGS 的 team 要寫成 [\'名字\', \'名字\'] 的樣子。');
  const ids = new Set();
  TASKS.forEach((task, index) => {
    const where = `第 ${index + 1} 筆任務${task && task.title ? `「${task.title}」` : ''}`;
    if (!task || typeof task !== 'object') { settingProblems.push(`${where}的格式不對，要用 { } 包起來。`); return; }
    need(task.id, `${where}的 id`);
    need(task.title, `${where}的 title`);
    need(task.due, `${where}的 due`);
    if (ids.has(task.id)) settingProblems.push(`${where}的 id「${task.id}」和前面的任務重複了。`);
    ids.add(task.id);
    if (!/^(逾期.*|今天到期|進行中|已完成)$/.test(task.status || '')) {
      settingProblems.push(`${where}的 status 寫成「${task.status || '（空白）'}」，只能寫：逾期 1 天、今天到期、進行中、已完成。`);
    }
    if (!Array.isArray(task.people) || !task.people.length) {
      settingProblems.push(`${where}的 people 要寫成 ['名字'] 的樣子。`);
    } else {
      task.people.filter(name => !TEAM.includes(name)).forEach(name => settingProblems.push(`${where}的負責人「${name}」不在 team 裡，請加進 team 或改名字。`));
    }
  });
}

// 把設定區的任務轉成網站內部用的格式
function toTask(item) {
  const status = item.status || '進行中';
  const overdue = status.startsWith('逾期');
  return {
    id: item.id, title: item.title, summary: item.note || '', description: item.detail || item.note || '',
    status: overdue ? 'overdue' : status === '今天到期' ? 'today' : 'progress',
    lateLabel: overdue ? status : '', dueNote: overdue ? `（已${status}）` : '',
    due: item.due, people: Array.isArray(item.people) && item.people.length ? item.people : [ME],
    project: item.project || '未分類',
    checklist: (item.checklist || []).map(text => {
      const done = /^\s*✓/.test(text);
      return [text.replace(/^\s*✓\s*/, ''), done];
    }),
    files: item.files || [], comments: item.comments || [], done: status === '已完成'
  };
}
checkSettings();
const tasks = TASKS.filter(item => item && typeof item === 'object').map(toTask);
const reminders = REMINDERS.map(([time, text, warn]) => [time, text, warn ? 'is-warning' : '']);
const DUE_OPTIONS = { today: ['今天 18:00', 'today'], tomorrow: ['明天 18:00', 'progress'], friday: ['週五 18:00', 'progress'] };

const filters = [
  { key: 'all', label: '全部', test: () => true },
  { key: 'today', label: '今天', test: task => !task.done && task.status === 'today' },
  { key: 'overdue', label: '逾期', test: task => !task.done && task.status === 'overdue' },
  { key: 'done', label: '已完成', test: task => task.done }
];
const badgeInfo = {
  overdue: task => ['badge-error', task.lateLabel],
  today: () => ['badge-warning', '今天到期'],
  progress: () => ['badge-primary', '進行中'],
  done: () => ['badge-neutral', '已完成']
};

const $ = selector => document.querySelector(selector);
const confirmDialog = $('#confirm-dialog');
const infoDialog = $('#info-dialog');
const TAB_SCREENS = ['list-screen', 'tasks-screen', 'calendar-screen', 'profile-screen', 'report-screen'];
const ALL_SCREENS = ['login-screen', ...TAB_SCREENS, 'detail-screen', 'notify-screen', 'new-task-screen'];
let selectedTask = null;
let currentFilter = 'all';
let currentTab = 'list-screen';
let searchTerm = '';
let toastTimer;

/* ---------- 小工具 ---------- */
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}
function icon(name, size) {
  const svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  svg.setAttribute('class', `icon icon-${size}`);
  svg.setAttribute('aria-hidden', 'true');
  const use = document.createElementNS('http://www.w3.org/2000/svg', 'use');
  use.setAttribute('href', '#i-' + name);
  svg.append(use);
  return svg;
}
function badge(task) {
  const [tone, label] = badgeInfo[task.done ? 'done' : task.status](task);
  return el('span', 'badge ' + tone, label);
}
function avatars(people) {
  const box = el('span', 'avatars');
  people.forEach(name => box.append(el('span', 'avatar avatar-32', name.slice(-1))));
  return box;
}
function others(task) {
  return task.people.filter(name => name !== ME);
}
function showToast(message) {
  $('#feedback-text').textContent = message;
  $('#feedback').hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { $('#feedback').hidden = true; }, 4000);
}

/* ---------- 換畫面 ---------- */
function showScreen(id) {
  ALL_SCREENS.forEach(name => { $('#' + name).hidden = name !== id; });
  const isTab = TAB_SCREENS.includes(id);
  if (isTab) currentTab = id;
  $('#bottom-nav').hidden = !isTab;
  $('#top-nav').hidden = id === 'login-screen';
  $('#fab').hidden = !(id === 'list-screen' || id === 'tasks-screen');
  document.querySelectorAll('[data-tab]').forEach(tab => {
    tab.setAttribute('aria-current', tab.dataset.tab === id ? 'page' : 'false');
  });
  window.scrollTo(0, 0);
}
const renderers = {
  'list-screen': renderList,
  'tasks-screen': renderTasks,
  'calendar-screen': renderCalendar,
  'profile-screen': renderProfile,
  'report-screen': renderReport
};
function openTab(id) {
  renderers[id]();
  showScreen(id);
}

/* ---------- 任務卡（首頁與任務分頁共用） ---------- */
function taskCard(task) {
  const card = el('button', 'task-card' + (task.done ? ' is-done' : ''));
  card.type = 'button';
  card.setAttribute('aria-label', `查看任務：${task.title}，${badgeInfo[task.done ? 'done' : task.status](task)[1]}，期限 ${task.due}`);

  const top = el('span', 'task-top');
  top.append(badge(task), el('span', 'type-caption muted', '#' + task.id));

  const text = el('span', 'task-text');
  text.append(el('span', 'task-title', task.title), el('span', 'task-desc', task.summary));

  const bottom = el('span', 'task-bottom');
  const due = el('span', 'due' + (!task.done && task.status === 'overdue' ? ' is-late' : ''));
  due.append(icon('clock', 16), document.createTextNode(task.due));
  bottom.append(avatars(task.people), due);
  if (task.done) {
    // 已完成的勾選圖案用交付包裡的透明 PNG 徽章
    const img = el('img', 'done-badge');
    img.src = 'assets/status-badge.png';
    img.alt = '';
    bottom.append(img);
  } else {
    bottom.append(el('span', 'check-box-static'));
  }

  card.append(top, text, bottom);
  card.addEventListener('click', () => openDetail(task));
  return card;
}

/* ---------- ② 首頁（待處理清單） ---------- */
function renderSummary() {
  const done = tasks.filter(task => task.done).length;
  const pending = tasks.filter(task => !task.done);
  $('#done-count').textContent = done;
  $('#total-count').textContent = `/ ${tasks.length} 件已完成`;
  $('#week-progress').style.width = (tasks.length ? done / tasks.length * 100 : 0) + '%';
  $('#stat-today').textContent = pending.filter(task => task.status === 'today').length;
  $('#stat-overdue').textContent = pending.filter(task => task.status === 'overdue').length;
  $('#stat-progress').textContent = pending.filter(task => task.status === 'progress').length;
}
function renderFilters() {
  const box = $('#filters');
  box.replaceChildren();
  filters.forEach(filter => {
    const chip = el('button', 'chip', `${filter.label} ${tasks.filter(filter.test).length}`);
    chip.type = 'button';
    chip.setAttribute('aria-pressed', String(filter.key === currentFilter));
    chip.addEventListener('click', () => { currentFilter = filter.key; renderList(); });
    box.append(chip);
  });
}
function matchesSearch(task) {
  if (!searchTerm) return true;
  return [task.title, task.summary, task.id, task.project].join(' ').toLowerCase().includes(searchTerm);
}
function visibleTasks() {
  const test = filters.find(filter => filter.key === currentFilter).test;
  return tasks.filter(task => test(task) && matchesSearch(task));
}
function renderList() {
  renderSummary();
  renderFilters();
  const visible = visibleTasks();
  $('#task-list').replaceChildren(...visible.map(taskCard));
  $('#empty-message').hidden = visible.length !== 0;
  renderDesk(visible);
}

/* ---------- 桌面版總覽（對應 Figma「Screen / Desktop」） ---------- */
function firstNote(list, format) {
  return list.length ? format(list[0]) : '目前沒有';
}
function renderDesk(visible) {
  const pending = tasks.filter(task => !task.done);
  const done = tasks.length - pending.length;
  const today = pending.filter(task => task.status === 'today');
  const overdue = pending.filter(task => task.status === 'overdue');
  const progress = pending.filter(task => task.status === 'progress');
  $('#desk-sub').textContent = `${SETTINGS.today} · 還有 ${pending.length} 件待處理`;
  $('#desk-done').textContent = `${done} / ${tasks.length}`;
  $('#desk-progress').style.width = (tasks.length ? done / tasks.length * 100 : 0) + '%';
  $('#desk-today').textContent = today.length;
  $('#desk-today-note').textContent = firstNote(today, task => `${task.due.replace('今天 ', '')} 前要交`);
  $('#desk-overdue').textContent = overdue.length;
  $('#desk-overdue-note').textContent = firstNote(overdue, task => `${task.title}，${task.lateLabel}`);
  $('#desk-progress-count').textContent = progress.length;
  $('#desk-progress-note').textContent = firstNote(progress, task => task.title);

  $('#desk-filters').replaceChildren(...filters.map(filter => {
    const chip = el('button', 'chip', filter.label);
    chip.type = 'button';
    chip.setAttribute('aria-pressed', String(filter.key === currentFilter));
    chip.addEventListener('click', () => { currentFilter = filter.key; renderList(); });
    return chip;
  }));
  $('#desk-rows').replaceChildren(...visible.map(task => {
    const row = el('button', 'desk-row' + (task.done ? ' is-done' : ''));
    row.type = 'button';
    row.setAttribute('aria-label', `查看任務：${task.title}`);
    const cell = el('span', 'desk-task');
    if (task.done) {
      const img = el('img', 'done-badge');
      img.src = 'assets/status-badge.png';
      img.alt = '';
      cell.append(img);
    } else {
      cell.append(el('span', 'check-box-static'));
    }
    const text = el('span', 'row-text');
    text.append(el('span', 'task-title', task.title), el('span', 'task-desc', task.summary));
    cell.append(text);
    const due = el('span', 'desk-due' + (!task.done && task.status === 'overdue' ? ' is-late' : ''), task.due);
    const state = el('span');
    state.append(badge(task));
    row.append(cell, avatars(task.people), due, state);
    row.addEventListener('click', () => openDetail(task));
    return row;
  }));
  $('#desk-empty').hidden = visible.length !== 0;

  $('#desk-reminders').replaceChildren(...reminders.map(([time, text, tone]) => {
    const item = el('div', 'desk-reminder');
    const copy = el('span', 'row-text');
    const timeText = el('span', 'type-label-small', time);
    timeText.style.color = tone ? 'var(--warning)' : 'var(--primary)';
    copy.append(timeText, el('span', 'type-body', text));
    item.append(el('span', 'reminder-bar ' + tone), copy);
    return item;
  }));
  $('#desk-team').replaceChildren(...TEAM.map(name => {
    const count = pending.filter(task => task.people.includes(name)).length;
    const member = el('div', 'desk-member');
    const copy = el('span', 'row-text');
    copy.append(el('span', 'type-label', name), el('span', 'type-supporting muted', count ? `${count} 件進行中` : '目前沒有待處理'));
    member.append(el('span', 'avatar avatar-40', name.slice(-1)), copy);
    return member;
  }));
}

/* ---------- 任務分頁 ---------- */
function renderTasks() {
  const pending = tasks.filter(task => !task.done);
  const done = tasks.filter(task => task.done);
  $('#tasks-pending-count').textContent = `${pending.length} 件`;
  $('#tasks-done-count').textContent = `${done.length} 件`;
  $('#tasks-pending').replaceChildren(...pending.map(taskCard));
  $('#tasks-done').replaceChildren(...done.map(taskCard));
}

/* ---------- 行事曆分頁 ---------- */
function renderCalendar() {
  $('#reminders').replaceChildren(...reminders.map(([time, text, tone]) => {
    const row = el('div', 'row');
    const timeText = el('span', 'row-time', time);
    timeText.style.color = tone ? 'var(--warning)' : 'var(--primary)';
    row.append(el('span', 'reminder-bar ' + tone), timeText, el('span', 'type-body', text));
    return row;
  }));
  const pending = tasks.filter(task => !task.done);
  const box = $('#deadlines');
  if (!pending.length) {
    box.replaceChildren(el('p', 'row muted', '這週的任務都完成了。'));
    return;
  }
  box.replaceChildren(...pending.map(task => {
    const row = el('button', 'row');
    row.type = 'button';
    const due = el('span', 'row-time', task.due);
    if (task.status === 'overdue') due.style.color = 'var(--error)';
    const text = el('span', 'row-text');
    text.append(el('span', 'type-label', task.title), el('span', 'type-caption muted', '#' + task.id));
    row.append(due, text, badge(task));
    row.addEventListener('click', () => openDetail(task));
    return row;
  }));
}

/* ---------- 我的分頁 ---------- */
function renderProfile() {
  const done = tasks.filter(task => task.done).length;
  $('#profile-summary').textContent = `本週完成 ${done} / ${tasks.length} 件`;
  $('#team').replaceChildren(...TEAM.map(name => {
    const count = tasks.filter(task => !task.done && task.people.includes(name)).length;
    const row = el('div', 'row');
    const text = el('span', 'row-text');
    text.append(el('span', 'type-label', name), el('span', 'type-supporting muted', count ? `${count} 件進行中` : '目前沒有待處理'));
    row.append(el('span', 'avatar avatar-40', name.slice(-1)), text);
    return row;
  }));
}

/* ---------- 報表 ---------- */
const STATUS_ROWS = [
  ['逾期', task => !task.done && task.status === 'overdue', 'badge-error'],
  ['今天到期', task => !task.done && task.status === 'today', 'badge-warning'],
  ['進行中', task => !task.done && task.status === 'progress', 'badge-primary'],
  ['已完成', task => task.done, 'badge-neutral']
];
function renderReport() {
  const done = tasks.filter(task => task.done).length;
  const rate = tasks.length ? Math.round(done / tasks.length * 100) : 0;
  $('#report-rate').textContent = rate + '%';
  $('#report-progress').style.width = rate + '%';
  $('#report-count').textContent = `${done} / ${tasks.length} 件已完成`;
  $('#report-status').replaceChildren(...STATUS_ROWS.map(([label, test, tone]) => {
    const row = el('div', 'row');
    row.append(el('span', 'badge ' + tone, label), el('span', 'row-text'), el('span', 'type-label', `${tasks.filter(test).length} 件`));
    return row;
  }));
  $('#report-people').replaceChildren(...TEAM.map(name => {
    const mine = tasks.filter(task => task.people.includes(name));
    const row = el('div', 'row');
    const text = el('span', 'row-text');
    text.append(el('span', 'type-label', name), el('span', 'type-supporting muted', `待處理 ${mine.filter(task => !task.done).length} 件 · 已完成 ${mine.filter(task => task.done).length} 件`));
    row.append(el('span', 'avatar avatar-40', name.slice(-1)), text);
    return row;
  }));
}
// 匯出報表：把目前的任務存成 CSV 檔，Excel、Google 試算表都能開
function exportCsv() {
  const cell = value => `"${String(value).replace(/"/g, '""')}"`;
  const lines = [['編號', '任務', '說明', '狀態', '期限', '負責人', '專案'].map(cell).join(',')];
  tasks.forEach(task => {
    const state = badgeInfo[task.done ? 'done' : task.status](task)[1];
    lines.push([task.id, task.title, task.summary, state, task.due, task.people.join('、'), task.project].map(cell).join(','));
  });
  const blob = new Blob(['﻿' + lines.join('\r\n')], { type: 'text/csv;charset=utf-8' });
  const link = el('a');
  link.href = URL.createObjectURL(blob);
  link.download = `${SETTINGS.appName}-${SETTINGS.week}.csv`;
  document.body.append(link);
  link.click();
  link.remove();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  showToast('已匯出報表');
}

/* ---------- 通知 ---------- */
function renderNotifications() {
  const items = [];
  tasks.filter(task => !task.done && task.status === 'overdue').forEach(task => items.push(['flag', 'is-error', `「${task.title}」${task.lateLabel}`, `期限 ${task.due}`, task]));
  tasks.filter(task => !task.done && task.status === 'today').forEach(task => items.push(['clock', 'is-warning', `「${task.title}」今天到期`, `期限 ${task.due}`, task]));
  tasks.forEach(task => (task.comments || []).filter(([name]) => name !== ME).forEach(([name, text]) => items.push(['message', '', `${name}在「${task.title}」留言`, text, task])));
  const box = $('#notifications');
  if (!items.length) {
    box.replaceChildren(el('p', 'row muted', '目前沒有新通知。'));
    return;
  }
  box.replaceChildren(...items.map(([iconName, tone, title, sub, task]) => {
    const row = el('button', 'row');
    row.type = 'button';
    const circle = el('span', 'icon-circle ' + tone);
    circle.append(icon(iconName, 20));
    const text = el('span', 'row-text');
    text.append(el('span', 'type-label', title), el('span', 'type-supporting muted', sub));
    row.append(circle, text);
    row.addEventListener('click', () => openDetail(task));
    return row;
  }));
}

/* ---------- ③ 任務詳情 ---------- */
function checklistText(task) {
  return `${task.checklist.filter(item => item[1]).length} / ${task.checklist.length}`;
}
function updateChecklistCount(task) {
  const checked = task.checklist.filter(item => item[1]).length;
  $('#checklist-count').textContent = checklistText(task) + ' 完成';
  $('#checklist-progress').style.width = (task.checklist.length ? checked / task.checklist.length * 100 : 0) + '%';
}
function renderChecklist(task) {
  $('#checklist').closest('.stack-12').hidden = task.checklist.length === 0;
  $('#checklist').replaceChildren(...task.checklist.map((item, index) => {
    const row = el('label', 'check-item');
    const input = el('input', 'checkbox');
    input.type = 'checkbox';
    input.checked = item[1];
    input.disabled = task.done;
    input.addEventListener('change', () => { task.checklist[index][1] = input.checked; updateChecklistCount(task); });
    row.append(input, el('span', 'type-body', item[0]));
    return row;
  }));
  updateChecklistCount(task);
}
function renderFiles(task) {
  $('#attachments').hidden = task.files.length === 0;
  $('#files').replaceChildren(...task.files.map(([name, size]) => {
    const file = el('button', 'file');
    file.type = 'button';
    const iconBox = el('span', 'file-icon');
    iconBox.append(icon('file', 20));
    const meta = el('span', 'file-meta');
    meta.append(el('span', 'type-label-small', name), el('span', 'type-caption muted', size));
    file.append(iconBox, meta);
    file.addEventListener('click', () => openFile(task, name, size));
    return file;
  }));
}
function openDetail(task) {
  selectedTask = task;
  $('#detail-badge').replaceChildren(badge(task));
  $('#detail-id').textContent = '#' + task.id;
  $('#detail-title').textContent = task.title;
  $('#detail-description').textContent = task.description;
  const due = $('#detail-due');
  due.textContent = task.due + (task.done ? '' : task.dueNote);
  due.classList.toggle('is-late-text', !task.done && task.status === 'overdue');
  $('#detail-avatars').replaceChildren(...avatars(task.people).childNodes);
  $('#detail-people').textContent = task.people.join('、');
  $('#detail-project').textContent = task.project;
  renderChecklist(task);
  renderFiles(task);
  $('#complete-task').disabled = task.done;
  $('#complete-label').textContent = task.done ? '已完成' : '標記為完成';
  showScreen('detail-screen');
}

/* ---------- ④ 確認完成 ---------- */
function openConfirm() {
  if (!selectedTask || selectedTask.done) return;
  const notify = others(selectedTask);
  $('#dialog-text').textContent = (notify.length ? `完成後會通知${notify.join('、')}，` : '完成後') + '任務移到「已完成」，需要時可以再打開。';
  $('#dialog-task').textContent = selectedTask.title;
  $('#dialog-progress').textContent = selectedTask.checklist.length ? checklistText(selectedTask) : '';
  confirmDialog.showModal();
}

/* ---------- 共用對話框：忘記密碼、聯絡管理員、更多、留言、附件 ---------- */
// actions：[{ label, kind: 'primary' | 'secondary' | 'danger', onClick }]；onClick 回傳 false 時不關閉
function openInfo({ iconName, tone = '', title, text = '', body = [], actions, stacked = false }) {
  const iconBox = $('#info-icon');
  iconBox.hidden = !iconName;
  iconBox.className = 'dialog-icon' + (tone ? ' ' + tone : '');
  iconBox.replaceChildren(...(iconName ? [icon(iconName, 32)] : []));
  $('#info-title').textContent = title;
  $('#info-text').textContent = text;
  $('#info-text').hidden = !text;
  $('#info-body').replaceChildren(...body);
  const box = $('#info-actions');
  box.className = 'actions' + (stacked ? ' actions-stack' : '');
  box.replaceChildren(...actions.map(action => {
    const button = el('button', 'btn btn-' + (action.kind || 'secondary'), action.label);
    button.type = 'button';
    button.addEventListener('click', () => {
      const keepOpen = action.onClick && action.onClick() === false;
      if (!keepOpen && infoDialog.open) infoDialog.close();
    });
    return button;
  }));
  if (!infoDialog.open) infoDialog.showModal();
}

function openForgot() {
  openInfo({
    iconName: 'mail', title: '重設密碼',
    text: `我們會把重設連結寄到 ${SETTINGS.me.email}，30 分鐘內有效。`,
    actions: [
      { label: '取消' },
      { label: '寄出連結', kind: 'primary', onClick: () => showToast(`已寄出重設連結到 ${SETTINGS.me.email}`) }
    ]
  });
}
function openContact() {
  openInfo({
    iconName: 'user', title: '聯絡管理員',
    text: '工作室帳號由管理員開通，請用以下方式聯絡。',
    body: [infoRow('user', '管理員', '小安'), infoRow('mail', '信箱', 'admin@studio.tw')],
    actions: [{ label: '知道了', kind: 'primary' }]
  });
}
function infoRow(iconName, label, value) {
  const row = el('div', 'dialog-summary');
  const iconNode = icon(iconName, 20);
  iconNode.classList.add('muted');
  row.append(iconNode, el('span', 'type-supporting muted', label), el('span', 'type-label-small', value));
  return row;
}
function openMore() {
  if (!selectedTask) return;
  openInfo({
    title: `#${selectedTask.id} ${selectedTask.title}`, stacked: true,
    actions: [
      { label: '複製任務編號', onClick: copyTaskId },
      { label: '刪除任務', kind: 'danger', onClick: () => { askDelete(); return false; } },
      { label: '取消' }
    ]
  });
}
function copyTaskId() {
  const text = '#' + selectedTask.id;
  const done = () => showToast(`已複製 ${text}`);
  if (navigator.clipboard && window.isSecureContext) {
    navigator.clipboard.writeText(text).then(done, () => showToast(`任務編號：${text}`));
  } else {
    showToast(`任務編號：${text}`);
  }
}
function askDelete() {
  openInfo({
    iconName: 'x', tone: 'is-error', title: '刪除這件任務？',
    text: `「${selectedTask.title}」會從清單移除，重新整理網頁才會回來。`,
    actions: [
      { label: '取消' },
      { label: '刪除', kind: 'danger', onClick: () => {
        tasks.splice(tasks.indexOf(selectedTask), 1);
        selectedTask = null;
        openTab(currentTab);
        showToast('已刪除任務');
      } }
    ]
  });
}
function openComments() {
  if (!selectedTask) return;
  const task = selectedTask;
  task.comments = task.comments || [];
  const list = el('div', 'comments');
  const renderComments = () => {
    if (!task.comments.length) {
      list.replaceChildren(el('p', 'type-supporting muted', '還沒有留言。'));
      return;
    }
    list.replaceChildren(...task.comments.map(([name, text]) => {
      const item = el('div', 'comment');
      const copy = el('div', 'row-text');
      copy.append(el('span', 'type-label-small', name), el('span', 'type-body', text));
      item.append(el('span', 'avatar avatar-32', name.slice(-1)), copy);
      return item;
    }));
    list.scrollTop = list.scrollHeight;
  };
  const box = el('span', 'input');
  const input = el('input');
  input.type = 'text';
  input.placeholder = '寫下留言';
  input.setAttribute('aria-label', '留言內容');
  box.append(input);
  const send = () => {
    const text = input.value.trim();
    if (!text) { input.focus(); return false; }
    task.comments.push([ME, text]);
    input.value = '';
    renderComments();
    return false;
  };
  input.addEventListener('keydown', event => { if (event.key === 'Enter') { event.preventDefault(); send(); } });
  renderComments();
  openInfo({
    title: '留言', text: task.title, body: [list, box],
    actions: [{ label: '關閉' }, { label: '送出', kind: 'primary', onClick: send }]
  });
}
function openFile(task, name, size) {
  const type = name.endsWith('.fig') ? 'Figma 設計檔' : name.endsWith('.pdf') ? 'PDF 文件' : '檔案';
  openInfo({
    iconName: 'file', title: name,
    body: [infoRow('file', '類型', type), infoRow('folder', '大小', size), infoRow('tasks', '任務', task.title)],
    actions: [{ label: '關閉', kind: 'primary' }]
  });
}

/* ---------- 新增任務 ---------- */
function openNewTask() {
  $('#new-task-form').reset();
  setTitleError(false);
  showScreen('new-task-screen');
}
function setTitleError(on) {
  $('#new-title-box').classList.toggle('is-error', on);
  $('#new-title-error').hidden = !on;
  $('#new-title').setAttribute('aria-invalid', String(on));
}
function createTask(event) {
  event.preventDefault();
  const title = $('#new-title').value.trim();
  if (!title) {
    setTitleError(true);
    $('#new-title').focus();
    return;
  }
  const form = event.currentTarget;
  const [due, status] = DUE_OPTIONS[form.elements.due.value];
  const people = [...form.querySelectorAll('[name=people]:checked')].map(input => input.value);
  const description = $('#new-desc').value.trim();
  const nextId = Math.max(...tasks.map(task => Number(task.id.slice(2))), 100) + 1;
  tasks.unshift({
    id: 'A-' + nextId, title, summary: description || '還沒寫說明',
    description: description || '還沒寫說明。',
    status, due, dueNote: '', people: people.length ? people : [ME], project: tasks.length ? tasks[0].project : '未分類',
    checklist: [], files: [], comments: [], done: false
  });
  currentFilter = 'all';
  openTab('list-screen');
  showToast('已新增任務');
}

/* ---------- 綁定按鈕 ---------- */
$('#login-form').addEventListener('submit', event => { event.preventDefault(); openTab('list-screen'); });
$('#sso-button').addEventListener('click', () => { openTab('list-screen'); showToast('已用公司帳號登入'); });
$('#forgot-button').addEventListener('click', openForgot);
$('#contact-button').addEventListener('click', openContact);
$('#toggle-password').addEventListener('click', event => {
  const field = $('#password');
  const show = field.type === 'password';
  field.type = show ? 'text' : 'password';
  event.currentTarget.setAttribute('aria-pressed', String(show));
  event.currentTarget.setAttribute('aria-label', show ? '隱藏密碼' : '顯示密碼');
});
document.querySelectorAll('[data-notify]').forEach(button => button.addEventListener('click', () => { renderNotifications(); showScreen('notify-screen'); }));
document.querySelectorAll('[data-new-task]').forEach(button => button.addEventListener('click', openNewTask));
document.querySelectorAll('[data-export]').forEach(button => button.addEventListener('click', exportCsv));
$('#search').addEventListener('input', event => {
  searchTerm = event.target.value.trim().toLowerCase();
  if ($('#list-screen').hidden) openTab('list-screen');
  else renderList();
});
$('#view-all').addEventListener('click', () => {
  currentFilter = 'all';
  renderList();
  $('#task-section').scrollIntoView({ behavior: 'smooth', block: 'start' });
});
document.querySelectorAll('[data-tab]').forEach(tab => tab.addEventListener('click', () => openTab(tab.dataset.tab)));
document.querySelectorAll('[data-back]').forEach(button => button.addEventListener('click', () => openTab(currentTab)));
$('#new-task-form').addEventListener('submit', createTask);
$('#new-title').addEventListener('input', () => { if ($('#new-title').value.trim()) setTitleError(false); });
$('#logout-button').addEventListener('click', () => { showScreen('login-screen'); showToast('已登出'); });

$('#back-button').addEventListener('click', () => openTab(currentTab));
$('#more-button').addEventListener('click', openMore);
$('#comment-button').addEventListener('click', openComments);
$('#complete-task').addEventListener('click', openConfirm);
$('#cancel-button').addEventListener('click', () => confirmDialog.close());
$('#confirm-button').addEventListener('click', () => {
  if (!selectedTask || selectedTask.done) return;
  selectedTask.done = true;
  confirmDialog.close();
  openTab(currentTab);
  const notify = others(selectedTask);
  showToast(notify.length ? `已標記完成，已通知${notify.join('、')}` : '已標記完成');
});
// 點對話框外面的遮罩也能關閉
[confirmDialog, infoDialog].forEach(dialog => dialog.addEventListener('click', event => {
  const box = dialog.getBoundingClientRect();
  const outside = event.clientX < box.left || event.clientX > box.right || event.clientY < box.top || event.clientY > box.bottom;
  if (event.target === dialog && outside) dialog.close();
}));

/* ---------- 把設定區的文字放到畫面上 ---------- */
function applySettings() {
  document.title = SETTINGS.pageTitle || SETTINGS.appName;
  const fill = (selector, text) => document.querySelectorAll(selector).forEach(node => { node.textContent = text; });
  fill('[data-app-name]', SETTINGS.appName);
  fill('[data-tagline]', SETTINGS.tagline || '');
  fill('[data-greeting]', `早安，${ME}`);
  fill('[data-user-name]', ME);
  fill('[data-user-initial]', ME.slice(-1));
  fill('[data-user-line]', `${SETTINGS.me.email} · ${SETTINGS.me.role || ''}`.replace(/ · $/, ''));
  fill('[data-today]', SETTINGS.today);
  fill('[data-week]', SETTINGS.week);
  fill('[data-week-range]', `${SETTINGS.week} · ${SETTINGS.weekRange}`);
  document.querySelectorAll('[data-user-email]').forEach(input => { input.value = SETTINGS.me.email; });
  document.querySelectorAll('[aria-label="小晴"]').forEach(node => node.setAttribute('aria-label', ME));
  // 新增任務的負責人選項跟著 team
  $('#people-options').replaceChildren(...TEAM.map(name => {
    const option = el('label', 'chip chip-option');
    const input = el('input');
    input.type = 'checkbox';
    input.name = 'people';
    input.value = name;
    input.checked = name === ME;
    input.defaultChecked = name === ME;
    option.append(input, document.createTextNode(name));
    return option;
  }));
  if (settingProblems.length) {
    const box = $('#settings-error');
    box.replaceChildren(el('strong', '', '設定區有地方要改：'), ...settingProblems.map(text => el('span', '', text)));
    box.hidden = false;
  }
}

applySettings();
showScreen('login-screen');
