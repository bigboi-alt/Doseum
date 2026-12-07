const STORAGE_KEY = 'pharmatrack-demo-v2';
const BASE_FILES = { medicines: 'medicines.csv', sales: 'sales.csv', credits: 'credit_ledger.csv' };
const LABELS = { dashboard: 'Overview', pos: 'Checkout', sales: 'Sales', inventory: 'Inventory', batches: 'Batches & expiry', receivables: 'Receivables', analytics: 'Reports', insights: 'Visual Insights', calendar: 'Calendar', workbook: 'CSV Records' };
let state = { medicines: [], sales: [], credits: [], movements: [], payments: [], calendarEvents: [] };
let activePage = 'dashboard';
let workbookTab = 'medicines';
let cart = [];
let productQuery = '';
let inventoryQuery = '';
let workbookQuery = '';
let workbookSelection = { row: 0, col: 0 };
let insightChart = 'revenue';
let insightRange = 'all';
let dashboardChart = 'revenue';
let dashboardRange = '7';
let salesRange = 'all';
let expandedSalesDate = '';
let barcodeStream = null;
let barcodeActive = false;
let calendarMonth = new Date(new Date().getFullYear(), new Date().getMonth(), 1);
let calendarDate = '';
let toastTimer;

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];
const esc = (value) => String(value ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const money = (value) => `₹${Number(value || 0).toLocaleString('en-IN', { maximumFractionDigits: 2, minimumFractionDigits: 0 })}`;
const qty = (value) => Number(value || 0).toLocaleString('en-IN');
const day = (value) => { const d = new Date(value); return Number.isNaN(d.getTime()) ? '—' : d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }); };
const todayISO = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const dateObj = (value) => { const d = new Date(value); return Number.isNaN(d.getTime()) ? null : d; };
const statusPill = (label, kind = '') => `<span class="status ${kind}">${esc(label)}</span>`;

function parseCSV(text) {
  const rows = []; let row = []; let field = ''; let quoted = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) { if (c === '"' && text[i + 1] === '"') { field += '"'; i++; } else if (c === '"') quoted = false; else field += c; }
    else if (c === '"') quoted = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\n') { row.push(field.replace(/\r$/, '')); if (row.some((x) => x !== '')) rows.push(row); row = []; field = ''; }
    else field += c;
  }
  if (field || row.length) { row.push(field.replace(/\r$/, '')); if (row.some((x) => x !== '')) rows.push(row); }
  const headers = rows.shift() || [];
  return rows.map((values) => Object.fromEntries(headers.map((header, i) => [header, values[i] ?? ''])));
}
async function sampleState() {
  if (window.PHARMATRACK_SAMPLE) return JSON.parse(JSON.stringify(window.PHARMATRACK_SAMPLE));
  const entries = await Promise.all(Object.entries(BASE_FILES).map(async ([key, path]) => {
    const response = await fetch(path); if (!response.ok) throw new Error(`Could not load ${path}`);
    return [key, parseCSV(await response.text())];
  }));
  return Object.fromEntries(entries);
}
async function start() {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    state = saved ? JSON.parse(saved) : await sampleState();
    state.movements ||= [];
    state.payments ||= [];
    state.calendarEvents ||= [];
    calendarDate ||= todayISO();
    ensureBarcodeFields();
    saveState();
  } catch (error) {
    $('#page-root').innerHTML = `<div class="load-error"><h1>Start the demo from the project folder</h1><p>Open a terminal in the PharmaTrack folder and run <code>python -m http.server 8000</code>, then visit <code>http://localhost:8000</code>. The demo loads its sample CSV files from the project.</p><a class="app-button primary" href="index.html">Back to product page</a></div>`;
    return;
  }
  $('#dismiss-banner').addEventListener('click', () => { $('#demo-banner').remove(); });
  $('#reset-data').addEventListener('click', resetState);
  $('#global-search-button').addEventListener('click', () => { navigate('inventory'); setTimeout(() => $('#inventory-search')?.focus(), 30); });
  $$('.app-nav button').forEach((button) => button.addEventListener('click', () => navigate(button.dataset.page)));
  window.addEventListener('hashchange', () => handleHash());
  document.addEventListener('keydown', keyboardShortcuts);
  handleHash();
  render();
}
function saveState() { localStorage.setItem(STORAGE_KEY, JSON.stringify(state)); }
async function resetState() {
  try { state = await sampleState(); state.movements = []; state.payments = []; state.calendarEvents = []; ensureBarcodeFields(); cart = []; saveState(); render(); notify('Sample data restored.'); }
  catch { notify('Could not reload the sample files.'); }
}
function ensureBarcodeFields() { state.medicines.forEach((medicine) => { if (!Object.hasOwn(medicine, 'Barcode')) medicine.Barcode = ''; }); }
function navigate(page) {
  if (!LABELS[page]) return;
  activePage = page;
  history.replaceState(null, '', `#${page}`);
  render();
  window.scrollTo({ top: 0, behavior: 'smooth' });
}
function handleHash() {
  const page = location.hash.slice(1);
  if (LABELS[page]) activePage = page;
}
function keyboardShortcuts(event) {
  if (event.key === '/' && !['INPUT', 'TEXTAREA'].includes(document.activeElement.tagName)) { event.preventDefault(); navigate('inventory'); setTimeout(() => $('#inventory-search')?.focus(), 30); }
  if (event.altKey && /^[1-8]$/.test(event.key)) { const pages = ['dashboard', 'pos', 'sales', 'inventory', 'batches', 'receivables', 'analytics', 'workbook']; navigate(pages[Number(event.key) - 1]); }
  if (event.key === 'Escape') closeBarcodeScanner();
}
function notify(message) {
  const toast = $('#toast'); toast.textContent = message; toast.classList.add('show');
  clearTimeout(toastTimer); toastTimer = setTimeout(() => toast.classList.remove('show'), 2400);
}
function daysUntil(value) {
  const d = dateObj(value); if (!d) return Infinity;
  const today = new Date(); today.setHours(0, 0, 0, 0); d.setHours(0, 0, 0, 0);
  return Math.ceil((d - today) / 86400000);
}
function soonBatches() { return state.medicines.filter((m) => Number(m.Stock) > 0 && daysUntil(m.ExpiryDate) <= 45).sort((a, b) => daysUntil(a.ExpiryDate) - daysUntil(b.ExpiryDate)); }
function lowStock() { return state.medicines.filter((m) => Number(m.Stock) < 50).sort((a, b) => Number(a.Stock) - Number(b.Stock)); }
function overdueCredits() { return state.credits.filter((c) => Number(c.BalanceDue) > 0 && daysUntil(c.DueDate) < 0); }
function totalRevenue() { return state.sales.reduce((sum, s) => sum + Number(s.TotalAmount || 0), 0); }
function render() {
  $$('.app-nav button').forEach((button) => button.classList.toggle('active', button.dataset.page === activePage));
  $('#crumb-current').textContent = LABELS[activePage];
  $('#low-nav-count').textContent = lowStock().length;
  $('#expiry-nav-count').textContent = soonBatches().length;
  const renderers = { dashboard: renderDashboard, pos: renderPOS, sales: renderSales, inventory: renderInventory, batches: renderBatches, receivables: renderReceivables, analytics: renderAnalytics, insights: renderInsights, calendar: renderCalendar, workbook: renderWorkbook };
  try {
    $('#page-root').innerHTML = renderers[activePage]();
    bindPageEvents();
  } catch (error) {
    console.error(`Could not render ${activePage}:`, error);
    $('#page-root').innerHTML = `<div class="load-error"><h1>This page could not be displayed</h1><p>Refresh the demo. If it continues, share this detail: <code>${esc(error.message)}</code></p></div>`;
  }
}
function pageHead(title, subtitle, actions = '') { return `<div class="page-heading"><div><h1>${title}</h1><p>${subtitle}</p></div><div class="heading-actions">${actions}</div></div>`; }
function renderDashboardLegacy() {
  const medsTotal = state.medicines.reduce((sum, m) => sum + Number(m.Stock || 0), 0);
  const due = state.credits.reduce((sum, c) => sum + Number(c.BalanceDue || 0), 0);
  const soon = soonBatches().length;
  const recent = [...state.sales].reverse().slice(0, 5);
  const daily = new Map();
  state.sales.forEach((sale) => { const date = String(sale.Date || '').slice(0, 10); if (date) daily.set(date, (daily.get(date) || 0) + Number(sale.TotalAmount || 0)); });
  const last7 = [...daily.entries()].sort((a, b) => a[0].localeCompare(b[0])).slice(-7);
  const max = Math.max(...last7.map((x) => x[1]), 1);
  const bars = last7.map(([date, value]) => `<div class="bar-col ${date === last7[last7.length - 1]?.[0] ? 'today' : ''}"><div style="height:${Math.max(7, value / max * 100)}%" title="${money(value)}"></div><span>${day(date).split(' ')[0]}</span></div>`).join('') || `<div class="empty-state">Sales appear here after they are recorded.</div>`;
  const actions = [];
  if (soon) { const b = soonBatches()[0]; actions.push(`<div class="attention-item" data-goto="batches"><span class="attention-icon amber">◷</span><div><b>${esc(b.Name)} needs a batch review</b><small>${esc(b.BatchNo)} · ${daysUntil(b.ExpiryDate) < 0 ? 'expired' : `${daysUntil(b.ExpiryDate)} days left`}</small></div><span>↗</span></div>`); }
  if (lowStock().length) { const m = lowStock()[0]; actions.push(`<div class="attention-item" data-goto="inventory"><span class="attention-icon green">↻</span><div><b>Prepare a reorder</b><small>${esc(m.Name)} · ${qty(m.Stock)} units remaining</small></div><span>↗</span></div>`); }
  if (overdueCredits().length) { const c = overdueCredits()[0]; actions.push(`<div class="attention-item" data-goto="receivables"><span class="attention-icon violet">₹</span><div><b>Follow up on a payment</b><small>${esc(c.CustomerName)} · ${money(c.BalanceDue)} overdue</small></div><span>↗</span></div>`); }
  if (!actions.length) actions.push(`<div class="empty-state">No urgent items. You're in good shape.</div>`);
  return `${pageHead('Your shop at a glance', 'A useful view of stock, sales, and follow-ups.', `<button class="app-button" data-goto="workbook">▤ Open workbook</button><button class="app-button primary" data-goto="pos">＋ New sale</button>`)}
    <div class="metric-grid"><div class="app-card metric-card"><div class="metric-card-top">SALES RECORDED <span>₹</span></div><strong>${money(totalRevenue())}</strong><small class="trend-up">Across ${qty(state.sales.length)} sale lines</small></div><div class="app-card metric-card"><div class="metric-card-top">UNITS ON HAND <span>▦</span></div><strong>${qty(medsTotal)}</strong><small>Across ${qty(state.medicines.length)} tracked batches</small></div><div class="app-card metric-card"><div class="metric-card-top">NEEDS A REORDER <span>↻</span></div><strong>${String(lowStock().length).padStart(2, '0')} <small>items</small></strong><small>${lowStock().filter((m) => Number(m.Stock) < 30).length} critically low</small></div><div class="app-card metric-card"><div class="metric-card-top">PAYMENTS DUE <span>₹</span></div><strong>${money(due)}</strong><small>${overdueCredits().length} overdue accounts</small></div></div>
    <div class="dash-grid"><section class="app-card panel"><div class="panel-title"><div><h2>Sales activity</h2><p>Revenue by date from the sample ledger</p></div><button data-goto="analytics">View reports →</button></div><div class="bar-chart">${bars}</div><div class="bar-note"><span>Recorded revenue <b>${money(totalRevenue())}</b></span><em>${qty(state.sales.length)} sale lines</em></div></section><section class="app-card panel"><div class="panel-title"><div><h2>Next best actions</h2><p>Based on your current sample records</p></div><span class="demo-pill">${actions.length} ITEMS</span></div><div class="attention-list">${actions.join('')}</div></section></div>
    <div class="dashboard-bottom"><section class="app-card panel"><div class="panel-title"><div><h2>Recent sales</h2><p>Latest entries in the sales file</p></div><button data-goto="workbook" data-tab="sales">Open ledger →</button></div>${recent.length ? `<table class="activity-table"><thead><tr><th>ITEM</th><th>DATE</th><th>QUANTITY</th><th>AMOUNT</th><th>SALE ID</th></tr></thead><tbody>${recent.map((s) => `<tr><td><b>${esc(s.Name)}</b></td><td>${day(s.Date)}</td><td>${qty(s.Quantity)}</td><td>${money(s.TotalAmount)}</td><td>${esc(s.SaleID)}</td></tr>`).join('')}</tbody></table>` : `<div class="empty-state">No sales recorded yet.</div>`}</section><section class="app-card panel"><div class="panel-title"><div><h2>Quick actions</h2><p>Common counter tasks</p></div></div><div class="quick-actions"><button data-goto="pos"><span>▣</span><b>Start checkout</b></button><button data-goto="inventory"><span>＋</span><b>Receive stock</b></button><button data-goto="batches"><span>◷</span><b>Review batches</b></button><button data-goto="receivables"><span>₹</span><b>Log payment</b></button></div></section></div>`;
}
function salesInRange(range = 'all') {
  const sorted = [...state.sales].sort((a, b) => String(a.Date).localeCompare(String(b.Date)));
  if (range === 'all' || !sorted.length) return sorted;
  const anchor = dateObj(sorted[sorted.length - 1].Date); if (!anchor) return sorted;
  anchor.setHours(0, 0, 0, 0); anchor.setDate(anchor.getDate() - Number(range) + 1);
  return sorted.filter((sale) => { const date = dateObj(sale.Date); return date && date >= anchor; });
}
function groupedSales(sales, by, reducer) {
  const map = new Map(); sales.forEach((sale) => { const key = by(sale); map.set(key, (map.get(key) || 0) + reducer(sale)); });
  return [...map.entries()].sort((a, b) => a[0].localeCompare(b[0]));
}
function salesCount(sales) { return new Set(sales.map((sale) => sale.SaleID || `${sale.Date}-${sale.MedicineID}`)).size; }
function nextCalendarEvents() { return (state.calendarEvents || []).filter((item) => !item.dismissed && item.date >= todayISO()).sort((a, b) => a.date.localeCompare(b.date)); }
function priorityName(level) { return ({ high: 'Urgent', medium: 'Important', low: 'Flexible' })[level] || 'Important'; }
function renderDashboard() {
  const medsTotal = state.medicines.reduce((sum, m) => sum + Number(m.Stock || 0), 0);
  const due = state.credits.reduce((sum, c) => sum + Number(c.BalanceDue || 0), 0);
  const sales = salesInRange(dashboardRange);
  const groups = groupedSales(sales, (s) => String(s.Date || '').slice(0, 10), (s) => dashboardChart === 'revenue' ? Number(s.TotalAmount || 0) : dashboardChart === 'orders' ? 0 : Number(s.Quantity || 0));
  if (dashboardChart === 'orders') { const counts = new Map(); sales.forEach((s) => { const d = String(s.Date || '').slice(0, 10); counts.set(d, new Set([...(counts.get(d) || []), s.SaleID])); }); groups.splice(0, groups.length, ...[...counts].map(([date, ids]) => [date, ids.size])); }
  const plotted = groups.slice(-Number(dashboardRange === 'all' ? 14 : dashboardRange));
  const max = Math.max(1, ...plotted.map(([, value]) => Number(value)));
  const chart = plotted.length ? plotted.map(([date, value]) => { const label = dashboardChart === 'revenue' ? money(value) : `${qty(value)} ${dashboardChart === 'orders' ? 'sales' : 'units'}`; return `<button class="bar-col interactive-bar ${date === plotted[plotted.length - 1][0] ? 'today' : ''}" style="--bar-height:${Math.max(5, Number(value) / max * 100)}%" title="${day(date)} · ${label}" aria-label="${day(date)}: ${label}"><span class="dashboard-tip"><b>${day(date)}</b><small>${label}</small></span><i></i><span>${day(date).split(' ')[0]}</span></button>`; }).join('') : `<div class="empty-state">No sales in this date range.</div>`;
  const events = nextCalendarEvents().slice(0, 4);
  const actions = [];
  if (events.length) events.forEach((item) => actions.push(`<div class="attention-item priority-${esc(item.priority || 'medium')}" data-goto="calendar"><span class="priority-dot"></span><div><b>${item.kind === 'bulk' ? 'Bulk shipment · ' : ''}${esc(item.title)}</b><small>${day(item.date)}${item.supplier ? ` · ${esc(item.supplier)}` : ''}${item.detail ? ` · ${esc(item.detail)}` : ''}</small></div>${item.priority === 'high' || item.kind === 'bulk' ? '<span>◆</span>' : `<button class="dismiss-event" data-action="dismiss-event" data-id="${esc(item.id)}" title="Dismiss">×</button>`}</div>`));
  if (soonBatches().length) { const b = soonBatches()[0]; actions.push(`<div class="attention-item" data-goto="batches"><span class="attention-icon amber">◷</span><div><b>${esc(b.Name)} needs a batch review</b><small>${esc(b.BatchNo)} · ${daysUntil(b.ExpiryDate) < 0 ? 'expired' : `${daysUntil(b.ExpiryDate)} days left`}</small></div><span>↗</span></div>`); }
  if (lowStock().length) { const m = lowStock()[0]; actions.push(`<div class="attention-item" data-goto="inventory"><span class="attention-icon green">↻</span><div><b>Prepare a reorder</b><small>${esc(m.Name)} · ${qty(m.Stock)} units remaining</small></div><span>↗</span></div>`); }
  if (overdueCredits().length) { const c = overdueCredits()[0]; actions.push(`<div class="attention-item" data-goto="receivables"><span class="attention-icon violet">₹</span><div><b>Follow up on a payment</b><small>${esc(c.CustomerName)} · ${money(c.BalanceDue)} overdue</small></div><span>↗</span></div>`); }
  const recent = [...state.sales].reverse().slice(0, 7);
  const todaySales = state.sales.filter((s) => String(s.Date || '').slice(0, 10) === todayISO());
  return `${pageHead('Your shop at a glance', 'Daily sales, stock health, and what needs attention.', `<button class="app-button" data-goto="calendar">▦ Calendar</button><button class="app-button primary" data-goto="pos">＋ New sale</button>`)}
    <div class="metric-grid"><div class="app-card metric-card"><div class="metric-card-top">SALES TODAY <span>₹</span></div><strong>${money(todaySales.reduce((n, s) => n + Number(s.TotalAmount || 0), 0))}</strong><small>${salesCount(todaySales)} completed sales</small></div><div class="app-card metric-card"><div class="metric-card-top">UNITS ON HAND <span>▦</span></div><strong>${qty(medsTotal)}</strong><small>Across ${qty(state.medicines.length)} tracked batches</small></div><div class="app-card metric-card"><div class="metric-card-top">NEEDS A REORDER <span>↻</span></div><strong>${String(lowStock().length).padStart(2, '0')} <small>items</small></strong><small>${lowStock().filter((m) => Number(m.Stock) < 30).length} critically low</small></div><div class="app-card metric-card"><div class="metric-card-top">PAYMENTS DUE <span>₹</span></div><strong>${money(due)}</strong><small>${overdueCredits().length} overdue accounts</small></div></div>
    <div class="dash-grid"><section class="app-card panel"><div class="panel-title"><div><h2>Sales activity</h2><p>${dashboardChart === 'revenue' ? 'Revenue by day' : dashboardChart === 'orders' ? 'Completed sales by day' : 'Units sold by day'} · Hover a bar for details</p></div><div class="chart-actions"><select class="select-field" id="dashboard-chart"><option value="revenue" ${dashboardChart === 'revenue' ? 'selected' : ''}>Revenue</option><option value="orders" ${dashboardChart === 'orders' ? 'selected' : ''}>Sales count</option><option value="units" ${dashboardChart === 'units' ? 'selected' : ''}>Units sold</option></select><select class="select-field" id="dashboard-range"><option value="7" ${dashboardRange === '7' ? 'selected' : ''}>7 days</option><option value="30" ${dashboardRange === '30' ? 'selected' : ''}>30 days</option><option value="90" ${dashboardRange === '90' ? 'selected' : ''}>90 days</option><option value="all" ${dashboardRange === 'all' ? 'selected' : ''}>All</option></select></div></div><div class="bar-chart">${chart}</div><div class="bar-note"><span>${qty(salesCount(sales))} sales in selected period</span><button data-goto="sales">Open detailed sales →</button></div></section><section class="app-card panel"><div class="panel-title"><div><h2>Coming up & needs attention</h2><p>Important dates, shipments, and shop actions</p></div><button data-goto="calendar">Calendar →</button></div><div class="attention-list">${actions.join('') || '<div class="empty-state">Nothing urgent. Add a reminder when you need one.</div>'}<button class="app-button calendar-add-shortcut" data-action="add-calendar-event">＋ Add task or shipment</button></div></section></div>
    <div class="dashboard-bottom"><section class="app-card panel"><div class="panel-title"><div><h2>Daily sales ledger</h2><p>Latest item lines from the sales record</p></div><button data-goto="sales">View all sales →</button></div>${recent.length ? `<table class="activity-table"><thead><tr><th>ITEM</th><th>DATE</th><th>QUANTITY</th><th>AMOUNT</th><th>SALE ID</th></tr></thead><tbody>${recent.map((s) => `<tr><td><b>${esc(s.Name)}</b></td><td>${day(s.Date)}</td><td>${qty(s.Quantity)}</td><td>${money(s.TotalAmount)}</td><td>${esc(s.SaleID)}</td></tr>`).join('')}</tbody></table>` : '<div class="empty-state">No sales recorded yet.</div>'}</section><section class="app-card panel"><div class="panel-title"><div><h2>Quick actions</h2><p>Common counter tasks</p></div></div><div class="quick-actions"><button data-goto="pos"><span>▣</span><b>Start checkout</b></button><button data-goto="calendar" data-action="add-calendar-event"><span>＋</span><b>Add reminder</b></button><button data-goto="batches"><span>◷</span><b>Review batches</b></button><button data-goto="receivables"><span>₹</span><b>Log payment</b></button></div></section></div>`;
}
function inventoryRows(list) {
  return list.map((m) => {
    const d = daysUntil(m.ExpiryDate); const expiry = d < 0 ? `<span class="expiry-tag expired">Expired</span>` : d <= 45 ? `<span class="expiry-tag">${d} days</span>` : `<span class="expiry-tag safe">${day(m.ExpiryDate)}</span>`;
    const stock = Number(m.Stock || 0); const fill = Math.min(100, Math.max(4, stock / 300 * 100));
    return `<tr><td><b>${esc(m.Name)}</b><span class="cell-sub">${esc(m.Manufacturer)} · ${esc(m.Category)}</span></td><td>${esc(m.BatchNo)}</td><td><span class="stock-meter ${stock < 30 ? 'low-stock' : ''}"><b>${qty(stock)}</b><i style="--fill:${fill}%;--meter:${stock < 30 ? '#ca725d' : '#388560'}"></i></span></td><td>${money(m.SellingPrice)}</td><td>${expiry}</td><td>${stock < 50 ? statusPill(stock < 30 ? 'Critical' : 'Reorder', 'warn') : statusPill('In stock')}</td><td><button class="row-action" data-action="edit-stock" data-id="${esc(m.MedicineID)}">Adjust</button></td></tr>`;
  }).join('');
}
function renderInventory() {
  const q = inventoryQuery.trim().toLowerCase();
  const filtered = state.medicines.filter((m) => Object.values(m).some((v) => String(v).toLowerCase().includes(q)));
  const recentMoves = [...state.movements].reverse().slice(0, 6);
  const movementTable = recentMoves.length ? `<div class="data-table-wrap"><table class="data-table"><thead><tr><th>DATE</th><th>MEDICINE / BATCH</th><th>CHANGE</th><th>BEFORE → AFTER</th><th>REFERENCE / REASON</th></tr></thead><tbody>${recentMoves.map((m) => `<tr><td>${day(m.Date)}</td><td><b>${esc(state.medicines.find((item) => item.MedicineID === m.MedicineID)?.Name || m.MedicineID)}</b><span class="cell-sub">${esc(m.BatchNo)}</span></td><td>${esc(m.Type)} · ${Number(m.Quantity) > 0 ? '+' : ''}${qty(m.Quantity)}</td><td>${qty(m.Before)} → ${qty(m.After)}</td><td>${esc(m.Reference)}</td></tr>`).join('')}</tbody></table></div>` : `<div class="empty-state">New deliveries, sales, and stock corrections will appear here.</div>`;
  return `${pageHead('Inventory', `${qty(state.medicines.length)} batches · Search by name, manufacturer, ID, or batch number.`, `<button class="app-button" data-action="export" data-file="medicines">↓ Export CSV</button><button class="app-button primary" data-action="add-batch">＋ Receive batch</button>`)}<section class="app-card table-card"><div class="table-toolbar"><label class="search-field"><span>⌕</span><input id="inventory-search" placeholder="Search medicines or batch…" value="${esc(inventoryQuery)}"></label><select class="select-field" id="inventory-filter"><option value="all">All stock</option><option value="low">Needs reorder</option><option value="expiry">Expiring / expired</option></select><span class="toolbar-spacer"></span><span class="cell-sub">Click “Adjust” to record stock received or corrected</span></div><div class="data-table-wrap"><table class="data-table"><thead><tr><th>MEDICINE</th><th>BATCH</th><th>ON HAND</th><th>SELLING PRICE</th><th>BEST BEFORE</th><th>STATUS</th><th></th></tr></thead><tbody id="inventory-rows">${inventoryRows(filtered)}</tbody></table></div><div class="sheet-info"><span>Showing <b>${filtered.length}</b> of ${state.medicines.length} batches</span><span>Stock changes are saved to this browser's demo data.</span></div></section><section class="app-card table-card" style="margin-top:13px"><div class="panel-title" style="padding:14px 14px 0"><div><h2>Recent stock movements</h2><p>Deliveries, sales, and corrections recorded in the demo</p></div></div>${movementTable}</section>`;
}
function renderBatches() {
  const soon = soonBatches();
  const risk = soon.reduce((sum, m) => sum + Number(m.Stock || 0) * Number(m.CostPrice || 0), 0);
  return `${pageHead('Batches & expiry', 'Review time-sensitive stock and decide what to do with each batch.', `<button class="app-button" data-action="export" data-file="medicines">↓ Export list</button>`)}<div class="metric-grid"><div class="app-card metric-card"><div class="metric-card-top">BATCHES TO REVIEW <span>◷</span></div><strong>${soon.length}</strong><small>Expired or expiring in 45 days</small></div><div class="app-card metric-card"><div class="metric-card-top">UNITS INVOLVED <span>▦</span></div><strong>${qty(soon.reduce((n, m) => n + Number(m.Stock || 0), 0))}</strong><small>Across the flagged batches</small></div><div class="app-card metric-card"><div class="metric-card-top">COST VALUE AT RISK <span>₹</span></div><strong>${money(risk)}</strong><small>For review; not a loss estimate</small></div><div class="app-card metric-card"><div class="metric-card-top">DISPENSING ORDER <span>↗</span></div><strong>FEFO</strong><small>First-expiring stock is offered first</small></div></div><section class="app-card table-card" style="margin-top:13px"><div class="batch-strip"><span>✳</span> The demo checkout blocks expired batches and offers the earliest-expiring usable batch first.</div><div class="data-table-wrap"><table class="data-table"><thead><tr><th>MEDICINE / BATCH</th><th>BEST BEFORE</th><th>TIME LEFT</th><th>UNITS LEFT</th><th>COST VALUE</th><th>NEXT STEP</th></tr></thead><tbody>${soon.length ? soon.map((m) => { const d = daysUntil(m.ExpiryDate); return `<tr><td><b>${esc(m.Name)}</b><span class="cell-sub">Batch ${esc(m.BatchNo)} · ${esc(m.Manufacturer)}</span></td><td>${day(m.ExpiryDate)}</td><td>${d < 0 ? `<span class="expiry-tag expired">${Math.abs(d)} days past</span>` : `<span class="expiry-tag">${d} days</span>`}</td><td>${qty(m.Stock)}</td><td>${money(Number(m.Stock || 0) * Number(m.CostPrice || 0))}</td><td><button class="row-action" data-action="edit-stock" data-id="${esc(m.MedicineID)}">Review batch ↗</button></td></tr>`; }).join('') : `<tr><td colspan="6"><div class="empty-state">No batches need a review right now.</div></td></tr>`}</tbody></table></div><div class="sheet-info"><span>Expiry alerts are calculated from each batch's expiry date.</span><span>Use “Review batch” to record a stock correction after action.</span></div></section>`;
}
function renderPOS() {
  const q = productQuery.trim().toLowerCase();
  const products = state.medicines.filter((m) => Number(m.Stock) > 0 && daysUntil(m.ExpiryDate) >= 0 && Object.values(m).some((v) => String(v).toLowerCase().includes(q))).sort((a, b) => daysUntil(a.ExpiryDate) - daysUntil(b.ExpiryDate)).slice(0, 24);
  const subtotal = cart.reduce((sum, x) => sum + Number(x.SellingPrice) * x.quantity, 0);
  return `${pageHead('Checkout', 'Add items to a basket, then complete one sale. Expired batches cannot be sold.', `<button class="app-button" data-goto="inventory">View inventory ↗</button>`)}<div class="pos-layout"><section class="app-card table-card"><div class="table-toolbar"><label class="search-field"><span>⌕</span><input id="product-search" placeholder="Search name, strength, or batch…" value="${esc(productQuery)}"></label><button class="app-button scan-button" data-action="barcode-open">▦ Scan barcode</button><span class="toolbar-spacer"></span><span class="cell-sub">${products.length} products available</span></div><div class="product-grid">${products.map((m) => `<button class="product-card" data-action="cart-add" data-id="${esc(m.MedicineID)}"><span class="product-category">${esc(m.Category)} · ${esc(m.BatchNo)}</span><b>${esc(m.Name)}</b><small>${esc(m.Manufacturer)} · ${qty(m.Stock)} in stock</small><span class="product-bottom"><strong>${money(m.SellingPrice)}</strong><span>EXP ${day(m.ExpiryDate)}</span></span></button>`).join('') || `<div class="empty-state">No matching in-date stock. Check the batches page.</div>`}</div></section><aside class="app-card panel cart-card"><div class="panel-title"><div><h2>Current sale</h2><p>New multi-item receipt</p></div><button data-action="clear-cart">Clear</button></div>${cart.length ? `<div class="cart-items">${cart.map((item) => `<div class="cart-line"><div><b>${esc(item.Name)}</b><small>${esc(item.BatchNo)} · ${money(item.SellingPrice)} each</small></div><div class="qty-control"><button data-action="cart-qty" data-id="${esc(item.MedicineID)}" data-delta="-1">−</button><span>${item.quantity}</span><button data-action="cart-qty" data-id="${esc(item.MedicineID)}" data-delta="1">＋</button></div></div>`).join('')}</div>` : `<div class="cart-empty"><span>▣</span>Choose an item to start a sale.<br>Batch stock will update at checkout.</div>`}<div class="cart-total"><div class="total-row"><span>Items</span><span>${cart.reduce((n, x) => n + x.quantity, 0)}</span></div><div class="total-row grand"><span>Total</span><span>${money(subtotal)}</span></div><button class="app-button primary" data-action="complete-sale" ${cart.length ? '' : 'disabled'}>Complete sale <span>→</span></button></div></aside></div>`;
}
function renderReceivables() {
  const due = state.credits.reduce((n, c) => n + Number(c.BalanceDue || 0), 0);
  const overdue = overdueCredits();
  const payments = [...state.payments].reverse().slice(0, 6);
  const paymentTable = payments.length ? `<div class="data-table-wrap"><table class="data-table"><thead><tr><th>DATE</th><th>ACCOUNT</th><th>AMOUNT</th><th>METHOD</th><th>BALANCE AFTER</th></tr></thead><tbody>${payments.map((p) => `<tr><td>${day(p.Date)}</td><td><b>${esc(p.CustomerName)}</b><span class="cell-sub">${esc(p.CreditID)}</span></td><td>${money(p.Amount)}</td><td>${esc(p.Method)}</td><td>${money(p.BalanceAfter)}</td></tr>`).join('')}</tbody></table></div>` : `<div class="empty-state">Recorded customer payments will appear here.</div>`;
  return `${pageHead('Receivables', 'See open balances and record payments against the right account.', `<button class="app-button" data-action="export" data-file="credits">↓ Export CSV</button><button class="app-button primary" data-action="add-credit">＋ Add account</button>`)}<div class="metric-grid"><div class="app-card metric-card"><div class="metric-card-top">OPEN BALANCE <span>₹</span></div><strong>${money(due)}</strong><small>Across ${state.credits.filter((c) => Number(c.BalanceDue) > 0).length} open accounts</small></div><div class="app-card metric-card"><div class="metric-card-top">OVERDUE <span>◷</span></div><strong>${overdue.length}</strong><small>${money(overdue.reduce((n, c) => n + Number(c.BalanceDue || 0), 0))} past due</small></div><div class="app-card metric-card"><div class="metric-card-top">ACCOUNTS <span>♙</span></div><strong>${state.credits.length}</strong><small>Hospitals, clinics, and customers</small></div><div class="app-card metric-card"><div class="metric-card-top">SETTLED <span>✓</span></div><strong>${state.credits.filter((c) => Number(c.BalanceDue) <= 0).length}</strong><small>Paid in full</small></div></div><section class="app-card table-card" style="margin-top:13px"><div class="table-toolbar"><label class="search-field"><span>⌕</span><input id="credit-search" placeholder="Search account or credit ID…"></label><span class="toolbar-spacer"></span><span class="cell-sub">Payment updates are added to this demo ledger.</span></div><div class="data-table-wrap"><table class="data-table"><thead><tr><th>ACCOUNT</th><th>TYPE</th><th>CONTACT</th><th>BALANCE DUE</th><th>DUE DATE</th><th>STATUS</th><th></th></tr></thead><tbody id="credit-rows">${creditRows(state.credits)}</tbody></table></div><div class="sheet-info"><span>Credit balance and status update together when a payment is recorded.</span><span>Demo data only; no messages are sent.</span></div></section><section class="app-card table-card" style="margin-top:13px"><div class="panel-title" style="padding:14px 14px 0"><div><h2>Payment history</h2><p>Who paid, how much, and what remains</p></div></div>${paymentTable}</section>`;
}
function creditRows(list) {
  return list.map((c) => { const d = daysUntil(c.DueDate); const balance = Number(c.BalanceDue || 0); const settled = balance <= 0; const overdue = !settled && d < 0; return `<tr><td><b>${esc(c.CustomerName)}</b><span class="cell-sub">${esc(c.CreditID)} · ${esc(c.Description)}</span></td><td>${esc(c.AccountType)}</td><td>${esc(c.Contact)}</td><td><b>${money(balance)}</b></td><td>${day(c.DueDate)}</td><td>${statusPill(settled ? 'Settled' : overdue ? 'Overdue' : Number(c.PaidAmount) ? 'Partial' : 'Pending', settled ? '' : overdue ? 'warn' : 'neutral')}</td><td>${settled ? '—' : `<button class="row-action" data-action="payment" data-id="${esc(c.CreditID)}">Record payment</button>`}</td></tr>`; }).join('');
}
function renderAnalytics() {
  const total = totalRevenue(); const byMedicine = new Map(); const byDate = new Map();
  state.sales.forEach((s) => { byMedicine.set(s.Name, (byMedicine.get(s.Name) || 0) + Number(s.Quantity || 0)); const d = String(s.Date || '').slice(0, 10); byDate.set(d, (byDate.get(d) || 0) + Number(s.TotalAmount || 0)); });
  const top = [...byMedicine].sort((a, b) => b[1] - a[1]).slice(0, 6); const max = Math.max(...top.map((x) => x[1]), 1);
  const recent = [...byDate].sort((a, b) => a[0].localeCompare(b[0])).slice(-8); const dmax = Math.max(...recent.map((x) => x[1]), 1);
  const categories = new Map(); state.sales.forEach((s) => categories.set(s.Category, (categories.get(s.Category) || 0) + Number(s.TotalAmount || 0)));
  return `${pageHead('Reports', 'A clear summary of the project sales and stock records.', `<button class="app-button" data-action="export" data-file="sales">↓ Export sales</button>`)}<div class="metric-grid"><div class="app-card metric-card"><div class="metric-card-top">RECORDED REVENUE <span>₹</span></div><strong>${money(total)}</strong><small>${state.sales.length} line items in the sample</small></div><div class="app-card metric-card"><div class="metric-card-top">UNITS SOLD <span>▣</span></div><strong>${qty(state.sales.reduce((n, s) => n + Number(s.Quantity || 0), 0))}</strong><small>Across the sales ledger</small></div><div class="app-card metric-card"><div class="metric-card-top">AVERAGE LINE VALUE <span>↗</span></div><strong>${money(state.sales.length ? total / state.sales.length : 0)}</strong><small>Sales total divided by sale lines</small></div><div class="app-card metric-card"><div class="metric-card-top">CATEGORY MIX <span>⌁</span></div><strong>${categories.size}</strong><small>Categories represented in sales</small></div></div><div class="analytics-grid" style="margin-top:13px"><section class="app-card chart-panel"><div class="panel-title"><div><h2>Revenue by recorded date</h2><p>Latest dates in the sample ledger</p></div></div><div class="chart-bars">${recent.map(([date, value], i) => `<div class="bar-col ${i === recent.length - 1 ? 'today' : ''}"><div style="height:${Math.max(7, value / dmax * 100)}%" title="${money(value)}"></div><span>${day(date).split(' ')[0]}</span></div>`).join('') || `<div class="empty-state">No sales to chart yet.</div>`}</div></section><section class="app-card panel"><div class="panel-title"><div><h2>Fast-moving medicines</h2><p>Ranked by units in the sales file</p></div></div>${top.map(([name, units], i) => `<div class="top-medicine"><span class="rank">${i + 1}</span><div><b>${esc(name)}</b><small>${state.medicines.find((m) => m.Name === name)?.Category || 'Medicine'}</small></div><strong>${qty(units)} units</strong></div>`).join('') || `<div class="empty-state">No sales data to rank.</div>`}</section><section class="app-card panel"><div class="panel-title"><div><h2>Revenue by category</h2><p>Share of recorded sales</p></div></div>${[...categories].sort((a, b) => b[1] - a[1]).slice(0, 6).map(([name, value]) => `<div class="top-medicine"><span class="rank">◦</span><div><b>${esc(name)}</b><small>${total ? `${(value / total * 100).toFixed(1)}% of revenue` : '—'}</small></div><strong>${money(value)}</strong></div>`).join('') || `<div class="empty-state">No category data.</div>`}</section><section class="app-card panel"><div class="panel-title"><div><h2>Data notes</h2><p>Know what this demo is showing</p></div></div><div class="attention-list"><div class="attention-item"><span class="attention-icon green">✓</span><div><b>Sales and medicines are linked by Medicine ID</b><small>Sale lines contain a product snapshot and amount.</small></div></div><div class="attention-item"><span class="attention-icon amber">◷</span><div><b>Batch stock is held on inventory rows</b><small>This demo offers earliest-expiring stock first.</small></div></div><div class="attention-item"><span class="attention-icon violet">▤</span><div><b>Sample records can be edited</b><small>Open CSV Records to inspect or change fields.</small></div></div></div></section></div>`;
}
function renderInsights() {
  const mode = insightChart;
  const cutoff = insightRange === 'all' ? null : new Date(Date.now() - Number(insightRange) * 86400000);
  let title = 'Revenue by day'; let unit = '₹'; let entries = [];
  if (mode === 'revenue' || mode === 'trend') {
    const values = new Map();
    state.sales.forEach((s) => { const date = String(s.Date || '').slice(0, 10); const parsed = dateObj(date); if (!date || (cutoff && parsed < cutoff)) return; const key = mode === 'revenue' ? date : date.slice(0, 7); values.set(key, (values.get(key) || 0) + Number(s.TotalAmount || 0)); });
    entries = [...values].sort((a, b) => a[0].localeCompare(b[0])).slice(-12);
    if (mode === 'trend') title = 'Monthly sales trend';
  } else if (mode === 'stock') {
    title = 'Units in stock by category'; unit = 'units';
    const values = new Map(); state.medicines.forEach((m) => values.set(m.Category || 'Other', (values.get(m.Category || 'Other') || 0) + Number(m.Stock || 0)));
    entries = [...values].sort((a, b) => b[1] - a[1]).slice(0, 12);
  } else {
    title = 'Stock exposure by expiry'; unit = 'units';
    const buckets = [['Expired', 0], ['0–30 days', 0], ['31–90 days', 0], ['90+ days', 0]];
    state.medicines.forEach((m) => { const days = daysUntil(m.ExpiryDate); const i = days < 0 ? 0 : days <= 30 ? 1 : days <= 90 ? 2 : 3; buckets[i][1] += Number(m.Stock || 0); }); entries = buckets;
  }
  const max = Math.max(1, ...entries.map(([, v]) => Number(v)));
  const chart = entries.length ? `<div class="insight-chart" role="group" aria-label="${esc(title)}">${entries.map(([label, value]) => `<button class="insight-bar" type="button" style="--bar-height:${Math.max(3, Number(value) / max * 100)}%" title="${esc(label)}: ${unit === '₹' ? money(value) : `${qty(value)} ${unit}`}" aria-label="${esc(label)}: ${unit === '₹' ? money(value) : `${qty(value)} ${unit}`}"><span class="bar-value">${unit === '₹' ? money(value) : qty(value)}</span><i></i><span class="bar-label">${esc(mode === 'trend' ? label : mode === 'revenue' ? day(label).split(' ')[0] : label)}</span><span class="bar-tip"><b>${esc(label)}</b><small>${unit === '₹' ? money(value) : `${qty(value)} ${unit}`}</small></span></button>`).join('')}</div>` : `<div class="empty-state">No records match this chart yet.</div>`;
  const types = [['revenue', 'Revenue'], ['trend', 'Sales trend'], ['stock', 'Stock by category'], ['expiry', 'Expiry exposure']];
  return `${pageHead('Visual Insights', 'Explore sales and stock patterns. Hover a bar to see its exact value.', `<button class="app-button" data-goto="analytics">↗ Reports</button>`)}<div class="metric-grid"><div class="app-card metric-card"><div class="metric-card-top">TOTAL SALES <span>₹</span></div><strong>${money(totalRevenue())}</strong><small>${state.sales.length} recorded line items</small></div><div class="app-card metric-card"><div class="metric-card-top">UNITS IN STOCK <span>▦</span></div><strong>${qty(state.medicines.reduce((n, m) => n + Number(m.Stock || 0), 0))}</strong><small>${state.medicines.length} medicine batches</small></div><div class="app-card metric-card"><div class="metric-card-top">LOW STOCK <span>!</span></div><strong>${lowStock().length}</strong><small>Below 50 units</small></div><div class="app-card metric-card"><div class="metric-card-top">EXPIRING SOON <span>◷</span></div><strong>${soonBatches().length}</strong><small>Within 45 days or expired</small></div></div><section class="app-card insights-card"><div class="insights-head"><div><h2>Store signals</h2><p>Switch the view to compare activity across your records.</p></div><div class="range-switch">${[['all','All time'],['90','90 days'],['30','30 days']].map(([v,l]) => `<button data-action="insight-range" data-range="${v}" class="${insightRange === v ? 'active' : ''}">${l}</button>`).join('')}</div></div><div class="chart-switch">${types.map(([key, label]) => `<button data-action="insight-chart" data-chart="${key}" class="${mode === key ? 'active' : ''}">${label}</button>`).join('')}</div><div class="chart-heading"><div><h3>${title}</h3><span>Hover any column for its exact value</span></div><span class="chart-unit">${unit === '₹' ? 'RUPEES' : 'UNITS'}</span></div>${chart}<div class="chart-foot"><span>${entries.length} plotted groups</span><span>Based on the current demo records</span></div></section>`;
}
function renderSalesLegacy() {
  const rows = salesInRange(salesRange); const total = rows.reduce((n, s) => n + Number(s.TotalAmount || 0), 0); const units = rows.reduce((n, s) => n + Number(s.Quantity || 0), 0);
  const days = groupedSales(rows, (s) => String(s.Date || '').slice(0, 10), (s) => Number(s.TotalAmount || 0));
  const grouped = new Map(); rows.forEach((sale) => { const key = String(sale.Date || '').slice(0, 10); const item = grouped.get(key) || { date: key, sales: new Set(), lines: 0, units: 0, revenue: 0 }; item.sales.add(sale.SaleID); item.lines++; item.units += Number(sale.Quantity || 0); item.revenue += Number(sale.TotalAmount || 0); grouped.set(key, item); });
  return `${pageHead('Sales', 'A clear daily view of completed transactions and item lines.', `<button class="app-button" data-action="export" data-file="sales">↓ Export CSV</button><button class="app-button primary" data-goto="pos">＋ New sale</button>`)}<div class="metric-grid"><div class="app-card metric-card"><div class="metric-card-top">REVENUE IN RANGE <span>₹</span></div><strong>${money(total)}</strong><small>${rows.length} item lines</small></div><div class="app-card metric-card"><div class="metric-card-top">COMPLETED SALES <span>▤</span></div><strong>${salesCount(rows)}</strong><small>Unique sale receipts</small></div><div class="app-card metric-card"><div class="metric-card-top">UNITS SOLD <span>▣</span></div><strong>${qty(units)}</strong><small>Across selected period</small></div><div class="app-card metric-card"><div class="metric-card-top">AVERAGE SALE <span>↗</span></div><strong>${money(salesCount(rows) ? total / salesCount(rows) : 0)}</strong><small>Per receipt</small></div></div><section class="app-card panel sales-chart-card"><div class="panel-title"><div><h2>Sales by day</h2><p>Hover a day for sales count, units, and revenue</p></div><select id="sales-range" class="select-field"><option value="7" ${salesRange === '7' ? 'selected' : ''}>7 days</option><option value="30" ${salesRange === '30' ? 'selected' : ''}>30 days</option><option value="90" ${salesRange === '90' ? 'selected' : ''}>90 days</option><option value="all" ${salesRange === 'all' ? 'selected' : ''}>All time</option></select></div><div class="sales-mini-chart">${days.slice(-14).map(([date, value]) => { const group = grouped.get(date); return `<button class="sales-mini-bar" style="--bar-height:${Math.max(5, Number(value) / Math.max(1, ...days.map((x) => x[1])) * 100)}%" title="${day(date)} · ${group ? group.sales.size : 0} sales · ${money(value)}"><span class="sales-bar-tip"><b>${day(date)}</b><small>${group ? group.sales.size : 0} sales · ${group?.units || 0} units</small><small>${money(value)}</small></span><i></i><span>${day(date).split(' ')[0]}</span></button>`; }).join('') || '<div class="empty-state">No sales recorded for this period.</div>'}</div></section><section class="app-card table-card sales-table-card"><div class="sales-section-title"><div><h2>Daily totals</h2><p>One row per date, including completed sale count</p></div><span>${grouped.size} days</span></div><div class="data-table-wrap"><table class="data-table"><thead><tr><th>DATE</th><th>COMPLETED SALES</th><th>ITEM LINES</th><th>UNITS SOLD</th><th>REVENUE</th></tr></thead><tbody>${[...grouped.values()].sort((a,b) => b.date.localeCompare(a.date)).map((g) => `<tr><td><b>${day(g.date)}</b></td><td>${g.sales.size}</td><td>${g.lines}</td><td>${qty(g.units)}</td><td><b>${money(g.revenue)}</b></td></tr>`).join('') || '<tr><td colspan="5"><div class="empty-state">No daily records in this date range.</div></td></tr>'}</tbody></table></div></section><section class="app-card table-card sales-table-card"><div class="sales-section-title"><div><h2>Sale line details</h2><p>Every product line with its receipt reference</p></div><span>${rows.length} lines</span></div><div class="data-table-wrap"><table class="data-table"><thead><tr><th>DATE</th><th>SALE ID</th><th>ITEM</th><th>QUANTITY</th><th>PRICE</th><th>LINE TOTAL</th></tr></thead><tbody>${[...rows].reverse().map((s) => `<tr><td>${day(s.Date)}</td><td>${esc(s.SaleID)}</td><td><b>${esc(s.Name)}</b><span class="cell-sub">${esc(s.MedicineID)} · ${esc(s.Category)}</span></td><td>${qty(s.Quantity)}</td><td>${money(s.SellingPrice)}</td><td><b>${money(s.TotalAmount)}</b></td></tr>`).join('') || '<tr><td colspan="6"><div class="empty-state">No sale lines match this period.</div></td></tr>'}</tbody></table></div></section>`;
}
function renderSales() {
  const rows = salesInRange(salesRange); const total = rows.reduce((n, s) => n + Number(s.TotalAmount || 0), 0); const units = rows.reduce((n, s) => n + Number(s.Quantity || 0), 0);
  const days = groupedSales(rows, (s) => String(s.Date || '').slice(0, 10), (s) => Number(s.TotalAmount || 0));
  const grouped = new Map(); rows.forEach((sale) => { const key = String(sale.Date || '').slice(0, 10); const item = grouped.get(key) || { date: key, sales: new Set(), lines: 0, units: 0, revenue: 0 }; item.sales.add(sale.SaleID); item.lines++; item.units += Number(sale.Quantity || 0); item.revenue += Number(sale.TotalAmount || 0); grouped.set(key, item); });
  const dailyRows = [...grouped.values()].sort((a,b) => b.date.localeCompare(a.date)).map((g) => {
    const expanded = expandedSalesDate === g.date;
    const lines = rows.filter((sale) => String(sale.Date || '').slice(0,10) === g.date).reverse();
    return `<tr class="daily-total-row"><td><button class="sales-expand" data-action="toggle-sales-day" data-date="${esc(g.date)}" aria-expanded="${expanded}" aria-label="${expanded?'Hide':'Show'} sale details for ${esc(g.date)}"><span class="sales-expand-arrow ${expanded?'expanded':''}">›</span><b>${day(g.date)}</b></button></td><td>${g.sales.size}</td><td>${g.lines}</td><td>${qty(g.units)}</td><td><b>${money(g.revenue)}</b></td></tr>${expanded?`<tr class="sales-expanded-row"><td colspan="5"><div class="expanded-sales-wrap"><div class="expanded-sales-heading">Sale lines for ${day(g.date)}</div><table class="expanded-sales-table"><thead><tr><th>SALE ID</th><th>ITEM</th><th>QTY</th><th>PRICE</th><th>LINE TOTAL</th></tr></thead><tbody>${lines.map(s=>`<tr><td>${esc(s.SaleID)}</td><td><b>${esc(s.Name)}</b><span class="cell-sub">${esc(s.MedicineID)} · ${esc(s.Category)}</span></td><td>${qty(s.Quantity)}</td><td>${money(s.SellingPrice)}</td><td><b>${money(s.TotalAmount)}</b></td></tr>`).join('')}</tbody></table></div></td></tr>`:''}`;
  }).join('');
  return `${pageHead('Sales', 'Daily totals with expandable receipt details.', `<button class="app-button" data-action="export" data-file="sales">↓ Export CSV</button><button class="app-button primary" data-goto="pos">＋ New sale</button>`)}<div class="metric-grid"><div class="app-card metric-card"><div class="metric-card-top">REVENUE IN RANGE <span>₹</span></div><strong>${money(total)}</strong><small>${rows.length} item lines</small></div><div class="app-card metric-card"><div class="metric-card-top">COMPLETED SALES <span>▤</span></div><strong>${salesCount(rows)}</strong><small>Unique sale receipts</small></div><div class="app-card metric-card"><div class="metric-card-top">UNITS SOLD <span>▣</span></div><strong>${qty(units)}</strong><small>Across selected period</small></div><div class="app-card metric-card"><div class="metric-card-top">AVERAGE SALE <span>↗</span></div><strong>${money(salesCount(rows) ? total / salesCount(rows) : 0)}</strong><small>Per receipt</small></div></div><section class="app-card panel sales-chart-card"><div class="panel-title"><div><h2>Sales by day</h2><p>Hover a day for sales count, units, and revenue</p></div><select id="sales-range" class="select-field"><option value="7" ${salesRange === '7' ? 'selected' : ''}>7 days</option><option value="30" ${salesRange === '30' ? 'selected' : ''}>30 days</option><option value="90" ${salesRange === '90' ? 'selected' : ''}>90 days</option><option value="all" ${salesRange === 'all' ? 'selected' : ''}>All time</option></select></div><div class="sales-mini-chart">${days.slice(-14).map(([date, value]) => { const group = grouped.get(date); return `<button class="sales-mini-bar" style="--bar-height:${Math.max(5, Number(value) / Math.max(1, ...days.map((x) => x[1])) * 100)}%" title="${day(date)} · ${group ? group.sales.size : 0} sales · ${money(value)}"><span class="sales-bar-tip"><b>${day(date)}</b><small>${group ? group.sales.size : 0} sales · ${group?.units || 0} units</small><small>${money(value)}</small></span><i></i><span>${day(date).split(' ')[0]}</span></button>`; }).join('') || '<div class="empty-state">No sales recorded for this period.</div>'}</div></section><section class="app-card table-card sales-table-card"><div class="sales-section-title"><div><h2>Daily totals &amp; sale details</h2><p>Tap the arrow beside a date to expand its item lines</p></div><span>${grouped.size} days</span></div><div class="data-table-wrap"><table class="data-table sales-daily-table"><thead><tr><th>DATE</th><th>SALES</th><th>ITEM LINES</th><th>UNITS</th><th>REVENUE</th></tr></thead><tbody>${dailyRows || '<tr><td colspan="5"><div class="empty-state">No daily records in this date range.</div></td></tr>'}</tbody></table></div></section>`;
}
function renderInsights() {
  const rows = salesInRange(insightRange); const options = [['revenue','Revenue by day','₹'],['count','Completed sales by day','sales'],['category','Units sold by category','units'],['medicine','Top medicines by units','units'],['average','Average sale by day','₹']];
  let [title, unit] = options.find(([key]) => key === insightChart)?.slice(1) || options[0]; let entries;
  if (insightChart === 'revenue' || insightChart === 'average') {
    const values = new Map(); rows.forEach((sale) => { const d = String(sale.Date || '').slice(0,10); const item = values.get(d) || { amount: 0, ids: new Set() }; item.amount += Number(sale.TotalAmount || 0); item.ids.add(sale.SaleID); values.set(d, item); });
    entries = [...values].map(([d,v]) => [d, insightChart === 'average' ? v.amount / Math.max(1,v.ids.size) : v.amount]).sort((a,b) => a[0].localeCompare(b[0])).slice(-14);
  } else if (insightChart === 'count') {
    const ids = new Map(); rows.forEach((sale) => { const d = String(sale.Date || '').slice(0,10); const set = ids.get(d) || new Set(); set.add(sale.SaleID); ids.set(d,set); }); entries = [...ids].map(([d,set]) => [d,set.size]).sort((a,b) => a[0].localeCompare(b[0])).slice(-14);
  } else {
    const byCategory = insightChart === 'category'; const sums = new Map(); rows.forEach((sale) => { const key = byCategory ? sale.Category || 'Other' : sale.Name || 'Unknown'; sums.set(key,(sums.get(key)||0)+Number(sale.Quantity||0)); }); entries = [...sums].sort((a,b) => b[1]-a[1]).slice(0,12);
  }
  const max = Math.max(1, ...entries.map(([,v]) => Number(v))); const labelValue = (v) => unit === '₹' ? money(v) : `${qty(v)} ${unit}`;
  const chart = entries.length ? `<div class="insight-chart" role="group" aria-label="${esc(title)}">${entries.map(([label,value]) => `<button class="insight-bar" type="button" style="--bar-height:${Math.max(3,Number(value)/max*100)}%" title="${esc(label)} · ${labelValue(value)}" aria-label="${esc(label)}: ${labelValue(value)}"><span class="bar-value">${labelValue(value)}</span><i></i><span class="bar-label">${esc(insightChart === 'average' || insightChart === 'revenue' || insightChart === 'count' ? day(label).split(' ')[0] : label)}</span><span class="bar-tip"><b>${esc(insightChart === 'average' || insightChart === 'revenue' || insightChart === 'count' ? day(label) : label)}</b><small>${labelValue(value)}</small></span></button>`).join('')}</div>` : '<div class="empty-state">No records match this date range.</div>';
  return `${pageHead('Visual Insights', 'Every chart uses the selected date range. Hover any bar for exact values.', `<button class="app-button" data-goto="sales">▤ Open sales</button>`)}<div class="metric-grid"><div class="app-card metric-card"><div class="metric-card-top">SALES IN RANGE <span>₹</span></div><strong>${money(rows.reduce((n,s)=>n+Number(s.TotalAmount||0),0))}</strong><small>${salesCount(rows)} receipts</small></div><div class="app-card metric-card"><div class="metric-card-top">UNITS SOLD <span>▣</span></div><strong>${qty(rows.reduce((n,s)=>n+Number(s.Quantity||0),0))}</strong><small>Filtered with the same range</small></div><div class="app-card metric-card"><div class="metric-card-top">ITEM LINES <span>≡</span></div><strong>${rows.length}</strong><small>In current period</small></div><div class="app-card metric-card"><div class="metric-card-top">DAYS WITH SALES <span>◷</span></div><strong>${new Set(rows.map(s=>String(s.Date||'').slice(0,10))).size}</strong><small>Recorded dates</small></div></div><section class="app-card insights-card"><div class="insights-head"><div><h2>Store signals</h2><p>Changing the time period updates every chart here.</p></div><div class="range-switch">${[['all','All time'],['90','90 days'],['30','30 days'],['7','7 days']].map(([v,l]) => `<button data-action="insight-range" data-range="${v}" class="${insightRange===v?'active':''}">${l}</button>`).join('')}</div></div><div class="chart-switch">${options.map(([key,label])=>`<button data-action="insight-chart" data-chart="${key}" class="${insightChart===key?'active':''}">${label.replace(' by day','')}</button>`).join('')}</div><div class="chart-heading"><div><h3>${title}</h3><span>${rows.length} sale lines in this date range</span></div><span class="chart-unit">${unit==='₹'?'RUPEES':unit.toUpperCase()}</span></div>${chart}<div class="chart-foot"><span>${entries.length} plotted groups</span><span>Values come from the sales ledger</span></div></section>`;
}
function renderCalendar() {
  const year = calendarMonth.getFullYear(), month = calendarMonth.getMonth(); const first = new Date(year,month,1); const start = new Date(year,month,1 - ((first.getDay()+6)%7));
  const monthName = calendarMonth.toLocaleDateString('en-IN',{month:'long',year:'numeric'}); const selectedSales = state.sales.filter(s=>String(s.Date||'').slice(0,10)===calendarDate); const selectedEvents = (state.calendarEvents||[]).filter(e=>e.date===calendarDate&&!e.dismissed);
  const cells = Array.from({length:42},(_,i)=>{const d=new Date(start);d.setDate(start.getDate()+i);const iso=`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`;const daySales=state.sales.filter(s=>String(s.Date||'').slice(0,10)===iso);const count=salesCount(daySales);const revenue=daySales.reduce((n,s)=>n+Number(s.TotalAmount||0),0);const events=(state.calendarEvents||[]).filter(e=>e.date===iso&&!e.dismissed);return `<button class="calendar-day ${d.getMonth()===month?'':'outside-month'} ${iso===todayISO()?'calendar-today':''} ${iso===calendarDate?'calendar-selected':''}" data-action="select-calendar-date" data-date="${iso}" title="${count} completed sales · ${money(revenue)}"><span class="calendar-number">${d.getDate()}</span><span class="calendar-hover-detail">${count} sales · ${money(revenue)}</span>${count?`<span class="calendar-sales">${count} sales</span>`:''}<span class="calendar-events">${events.slice(0,2).map(e=>`<span class="calendar-event-pill priority-${esc(e.priority||'medium')} ${e.kind==='bulk'?'bulk-pill':''}">${e.kind==='bulk'?'↗ ':''}${esc(e.title)}</span>`).join('')}${events.length>2?`<small>+${events.length-2} more</small>`:''}</span></button>`;}).join('');
  return `${pageHead('Shop calendar', 'Plan pharmacy tasks and bulk shipments. Hover a date to see its sales count.', `<button class="app-button" data-action="add-calendar-event">＋ Add task or shipment</button>`)}<section class="app-card calendar-card"><div class="calendar-toolbar"><div><button class="calendar-nav" data-action="calendar-prev" aria-label="Previous month">‹</button><button class="calendar-nav" data-action="calendar-next" aria-label="Next month">›</button><button class="calendar-today-button" data-action="calendar-today">Today</button><h2>${monthName}</h2></div><div class="calendar-legend"><span class="priority-high">● Urgent</span><span class="priority-medium">● Important</span><span class="priority-low">● Flexible</span><span class="bulk-legend">◆ Bulk shipment</span></div></div><div class="calendar-weekdays">${['Mon','Tue','Wed','Thu','Fri','Sat','Sun'].map(x=>`<span>${x}</span>`).join('')}</div><div class="calendar-grid">${cells}</div></section><section class="app-card calendar-detail"><div class="calendar-detail-head"><div><span class="calendar-kicker">SELECTED DAY</span><h2>${day(calendarDate)}</h2></div><button class="app-button primary" data-action="add-calendar-event">＋ Add task</button></div><div class="calendar-day-stats"><div><b>${salesCount(selectedSales)}</b><span>completed sales</span></div><div><b>${money(selectedSales.reduce((n,s)=>n+Number(s.TotalAmount||0),0))}</b><span>sales total</span></div><div><b>${selectedSales.length}</b><span>item lines</span></div></div><div class="calendar-event-list">${selectedEvents.length?selectedEvents.map(e=>`<div class="calendar-detail-event priority-${esc(e.priority||'medium')}"><span class="priority-dot"></span><div><b>${e.kind==='bulk'?'Bulk shipment · ':''}${esc(e.title)}</b><small>${e.kind==='bulk'?'Planned shipment date':''}${e.supplier?` · ${esc(e.supplier)}`:''}${e.detail?` · ${esc(e.detail)}`:''}${e.kind==='task'?` · ${priorityName(e.priority)}`:''}</small></div>${e.priority==='high'||e.kind==='bulk'?'<span class="pinned-label">PINNED</span>':`<button class="dismiss-event" data-action="dismiss-event" data-id="${esc(e.id)}" title="Dismiss">×</button>`}<button class="dismiss-event delete-event" data-action="delete-event" data-id="${esc(e.id)}" title="Remove">⌫</button></div>`).join(''):'<div class="empty-state">No tasks or shipments planned for this date.</div>'}</div></section>`;
}
function workbookData(tab) { return tab === 'medicines' ? state.medicines : tab === 'sales' ? state.sales : state.credits; }
function excelCol(index) { let value = index + 1; let out = ''; while (value) { value--; out = String.fromCharCode(65 + value % 26) + out; value = Math.floor(value / 26); } return out; }
function renderWorkbook() {
  const titles = { medicines: 'MEDICINES', sales: 'SALES', credits: 'CREDIT LEDGER' };
  const list = workbookData(workbookTab); const query = workbookQuery.toLowerCase().trim();
  const filtered = list.map((record, index) => ({ record, index })).filter(({ record }) => !query || Object.values(record).some((v) => String(v).toLowerCase().includes(query)));
  const cols = list.length ? Object.keys(list[0]) : [];
  const selected = list[workbookSelection.row] || list[0] || {};
  return `${pageHead('CSV Records', 'A familiar spreadsheet for your pharmacy files. Edit a cell, then export the updated CSV.', `<label class="app-button" for="csv-import">↑ Import CSV</label><input class="import-input" id="csv-import" type="file" accept=".csv,text/csv"><button class="app-button primary" data-action="export" data-file="${workbookTab}">↓ Export ${workbookTab === 'credits' ? 'credit' : workbookTab} CSV</button>`)}<section class="app-card workbook-card"><div class="workbook-top"><div class="panel-title"><div><h2>PharmaTrack workbook</h2><p>${list.length} records · Click a cell to select, double click to edit</p></div><label class="search-field"><span>⌕</span><input id="workbook-search" placeholder="Find a value…" value="${esc(workbookQuery)}"></label></div><div class="workbook-tabs">${Object.keys(titles).map((tab) => `<button data-action="workbook-tab" data-tab="${tab}" class="${workbookTab === tab ? 'active' : ''}">${titles[tab]} <span>${workbookData(tab).length}</span></button>`).join('')}</div><div class="sheet-toolbar"><button class="sheet-tool" data-action="add-sheet-row" title="Add a new row">＋ Row</button><span class="tool-divider"></span><button class="sheet-tool" data-action="sort-sheet" title="Sort by selected column">↕ Sort column</button><span class="tool-divider"></span><span class="sheet-hint">Changes save automatically in this browser</span></div><div class="formula-bar"><span class="name-box" id="sheet-cell-address">A1</span><span class="formula-mark">fx</span><input id="sheet-formula" aria-label="Selected cell value" placeholder="Select a cell to view or edit its value" value="${esc(selected[cols[workbookSelection.col]] ?? '')}"></div></div><div class="sheet-wrap"><table class="sheet-table"><thead><tr><th class="corner-cell">▦</th>${cols.map((col, i) => `<th class="column-head">${excelCol(i)}<small>${esc(col)}</small></th>`).join('')}</tr></thead><tbody>${filtered.map(({ record, index }) => `<tr><th class="row-head">${index + 1}</th>${cols.map((col, i) => `<td tabindex="0" class="sheet-cell ${index === workbookSelection.row && i === workbookSelection.col ? 'selected' : ''}" data-row="${index}" data-col-index="${i}" data-col="${esc(col)}">${esc(record[col])}</td>`).join('')}</tr>`).join('') || `<tr><td colspan="${cols.length + 1}" class="empty-state">No records match that search.</td></tr>`}</tbody></table></div><div class="sheet-info"><span><b>${titles[workbookTab]}</b> · ${filtered.length} of ${list.length} rows · ${cols.length} columns</span><span>Arrow keys move · Enter edits · Escape cancels</span></div></section><p class="workbook-footnote">Each tab maps to a source CSV. Import or export the file to move records outside this demo.</p>`;
}
function selectSheetCell(cell) {
  $$('.sheet-cell').forEach((item) => item.classList.remove('selected'));
  cell.classList.add('selected'); workbookSelection = { row: Number(cell.dataset.row), col: Number(cell.dataset.colIndex) };
  const list = workbookData(workbookTab); const key = Object.keys(list[0] || {})[workbookSelection.col];
  $('#sheet-cell-address').textContent = `${excelCol(workbookSelection.col)}${workbookSelection.row + 1}`;
  $('#sheet-formula').value = String(list[workbookSelection.row]?.[key] ?? '');
}
function editSheetCell(cell) {
  selectSheetCell(cell); const { row, col } = cell.dataset; const list = workbookData(workbookTab); const old = String(list[Number(row)]?.[col] ?? '');
  cell.contentEditable = 'true'; cell.focus();
  const finish = () => { cell.contentEditable = 'false'; const value = cell.textContent.trim(); if (value !== old) { list[Number(row)][col] = value; saveState(); $('#sheet-formula').value = value; notify(`${col} updated in this demo.`); renderNavCounts(); } };
  cell.onblur = finish;
  cell.onkeydown = (event) => { if (event.key === 'Enter') { event.preventDefault(); cell.blur(); } if (event.key === 'Escape') { cell.textContent = old; cell.blur(); } };
}
function moveSheetCell(row, col, direction) {
  const list = workbookData(workbookTab); const next = { ArrowUp: [row - 1, col], ArrowDown: [row + 1, col], ArrowLeft: [row, col - 1], ArrowRight: [row, col + 1] }[direction];
  const cell = $(`.sheet-cell[data-row="${Math.max(0, Math.min(list.length - 1, next[0]))}"][data-col-index="${Math.max(0, Math.min(Object.keys(list[0] || {}).length - 1, next[1]))}"]`); if (cell) { selectSheetCell(cell); cell.focus(); }
}
function updateSelectedCell(value) {
  const list = workbookData(workbookTab); const row = workbookSelection.row; const key = Object.keys(list[0] || {})[workbookSelection.col]; if (!key || !list[row]) return;
  list[row][key] = value; const cell = $(`.sheet-cell[data-row="${row}"][data-col-index="${workbookSelection.col}"]`); if (cell) cell.textContent = value; saveState(); notify(`${key} updated in this demo.`);
}
function bindPageEvents() {
  $$('[data-goto]').forEach((el) => el.addEventListener('click', () => { if (el.dataset.tab) workbookTab = el.dataset.tab; navigate(el.dataset.goto); }));
  $$('[data-action]').forEach((el) => el.addEventListener('click', (event) => { if (['dismiss-event','delete-event'].includes(el.dataset.action)) event.stopPropagation(); handleAction(el); }));
  $('#dashboard-chart')?.addEventListener('change', (event) => { dashboardChart = event.target.value; render(); });
  $('#dashboard-range')?.addEventListener('change', (event) => { dashboardRange = event.target.value; render(); });
  $('#sales-range')?.addEventListener('change', (event) => { salesRange = event.target.value; render(); });
  $('#inventory-search')?.addEventListener('input', (event) => { inventoryQuery = event.target.value; updateInventoryTable(); });
  $('#inventory-filter')?.addEventListener('change', (event) => { updateInventoryTable(event.target.value); });
  $('#product-search')?.addEventListener('input', (event) => { productQuery = event.target.value; const pos = event.target.selectionStart; render(); $('#product-search').focus(); $('#product-search').setSelectionRange(pos, pos); });
  $('#credit-search')?.addEventListener('input', (event) => { const q = event.target.value.toLowerCase(); $('#credit-rows').innerHTML = creditRows(state.credits.filter((c) => [c.CustomerName, c.CreditID, c.AccountType].some((v) => String(v).toLowerCase().includes(q)))); bindActionsOnly(); });
  $('#workbook-search')?.addEventListener('input', (event) => { workbookQuery = event.target.value; const pos = event.target.selectionStart; render(); $('#workbook-search').focus(); $('#workbook-search').setSelectionRange(pos, pos); });
  $$('.sheet-cell').forEach((cell) => {
    cell.addEventListener('click', () => selectSheetCell(cell));
    cell.addEventListener('dblclick', () => editSheetCell(cell));
    cell.addEventListener('keydown', (event) => { if (cell.contentEditable === 'true') return; if (event.key === 'Enter') { event.preventDefault(); editSheetCell(cell); } else if (['ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(event.key)) { event.preventDefault(); moveSheetCell(Number(cell.dataset.row), Number(cell.dataset.colIndex), event.key); } });
  });
  $('#sheet-formula')?.addEventListener('change', (event) => updateSelectedCell(event.target.value));
  $('#sheet-formula')?.addEventListener('keydown', (event) => { if (event.key === 'Enter') { event.preventDefault(); updateSelectedCell(event.target.value); $('.sheet-cell.selected')?.focus(); } });
  $('#csv-import')?.addEventListener('change', importWorkbookCSV);
}
function bindActionsOnly() { $$('[data-action]').forEach((el) => el.addEventListener('click', () => handleAction(el))); }
function renderNavCounts() { $('#low-nav-count').textContent = lowStock().length; $('#expiry-nav-count').textContent = soonBatches().length; }
function updateInventoryTable(filter = $('#inventory-filter')?.value || 'all') {
  const q = inventoryQuery.toLowerCase().trim(); let list = state.medicines.filter((m) => Object.values(m).some((v) => String(v).toLowerCase().includes(q)));
  if (filter === 'low') list = list.filter((m) => Number(m.Stock) < 50);
  if (filter === 'expiry') list = list.filter((m) => daysUntil(m.ExpiryDate) <= 45);
  $('#inventory-rows').innerHTML = inventoryRows(list) || `<tr><td colspan="7"><div class="empty-state">No matching stock found.</div></td></tr>`;
  const info = $('.sheet-info'); if (info) info.innerHTML = `<span>Showing <b>${list.length}</b> of ${state.medicines.length} batches</span><span>Stock changes are saved to this browser's demo data.</span>`;
  bindActionsOnly();
}
function handleAction(button) {
  const { action, id } = button.dataset;
  if (action === 'workbook-tab') { workbookTab = button.dataset.tab; workbookQuery = ''; render(); }
  if (action === 'insight-chart') { insightChart = button.dataset.chart; render(); }
  if (action === 'insight-range') { insightRange = button.dataset.range; render(); }
  if (action === 'toggle-sales-day') { expandedSalesDate = expandedSalesDate === button.dataset.date ? '' : button.dataset.date; render(); }
  if (action === 'calendar-prev') { calendarMonth = new Date(calendarMonth.getFullYear(), calendarMonth.getMonth()-1, 1); render(); }
  if (action === 'calendar-next') { calendarMonth = new Date(calendarMonth.getFullYear(), calendarMonth.getMonth()+1, 1); render(); }
  if (action === 'calendar-today') { calendarMonth = new Date(new Date().getFullYear(),new Date().getMonth(),1); calendarDate = todayISO(); render(); }
  if (action === 'select-calendar-date') { calendarDate = button.dataset.date; render(); }
  if (action === 'add-calendar-event') openCalendarModal();
  if (action === 'dismiss-event') { const event = state.calendarEvents.find((e) => e.id === id); if (event) { event.dismissed = true; saveState(); render(); notify('Reminder dismissed from Overview.'); } }
  if (action === 'delete-event') { state.calendarEvents = state.calendarEvents.filter((e) => e.id !== id); saveState(); render(); notify('Calendar item removed.'); }
  if (action === 'add-sheet-row') {
    const list = workbookData(workbookTab); const row = Object.fromEntries(Object.keys(list[0] || {}).map((key) => [key, '']));
    const idKey = { medicines: 'MedicineID', sales: 'SaleID', credits: 'CreditID' }[workbookTab];
    const prefix = workbookTab === 'medicines' ? 'M' : workbookTab === 'sales' ? 'S' : 'C';
    const next = Math.max(0, ...list.map((item) => Number(String(item[idKey] || '').replace(/\D/g, '')) || 0)) + 1;
    row[idKey] = `${prefix}${String(next).padStart(3, '0')}`; list.push(row); saveState(); workbookSelection = { row: list.length - 1, col: 0 }; render(); notify('New blank row added.');
  }
  if (action === 'sort-sheet') {
    const list = workbookData(workbookTab); const key = Object.keys(list[0] || {})[workbookSelection.col]; if (key) { list.sort((a, b) => String(a[key] ?? '').localeCompare(String(b[key] ?? ''), undefined, { numeric: true }) * (button.dataset.sort === 'desc' ? -1 : 1)); button.dataset.sort = button.dataset.sort === 'desc' ? 'asc' : 'desc'; saveState(); render(); notify(`Sorted by ${key}.`); }
  }
  if (action === 'cart-add') addToCart(id);
  if (action === 'barcode-open') openBarcodeScanner();
  if (action === 'barcode-close') closeBarcodeScanner();
  if (action === 'barcode-find') resolveScannedBarcode($('#barcode-manual')?.value || '');
  if (action === 'cart-qty') changeCart(id, Number(button.dataset.delta));
  if (action === 'clear-cart') { cart = []; render(); }
  if (action === 'complete-sale') completeSale();
  if (action === 'edit-stock') openStockModal(id);
  if (action === 'add-batch') openBatchModal();
  if (action === 'add-credit') openCreditModal();
  if (action === 'payment') openPaymentModal(id);
  if (action === 'export') exportCSV(button.dataset.file);
}
function addToCart(id) {
  const med = state.medicines.find((m) => m.MedicineID === id); if (!med) return;
  if (daysUntil(med.ExpiryDate) < 0) { notify('Expired stock is blocked at checkout.'); return; }
  const current = cart.find((x) => x.MedicineID === id);
  const inCart = current?.quantity || 0;
  if (inCart >= Number(med.Stock)) { notify('Basket quantity cannot exceed available batch stock.'); return; }
  if (current) current.quantity++; else cart.push({ MedicineID: med.MedicineID, Name: med.Name, Category: med.Category, BatchNo: med.BatchNo, SellingPrice: Number(med.SellingPrice), quantity: 1 });
  render();
}
function openBarcodeScanner() {
  $('#modal-root').innerHTML = `<div class="modal-backdrop scanner-backdrop" id="scanner-backdrop"><section class="modal-card scanner-modal" role="dialog" aria-modal="true" aria-labelledby="scanner-title"><div class="scanner-heading"><div><span class="scanner-kicker">CHECKOUT</span><h2 id="scanner-title">Scan a medicine barcode</h2><p>Center the barcode in the frame. You can also enter a code below.</p></div><button class="scanner-close" data-action="barcode-close" aria-label="Close scanner">×</button></div><div class="scanner-view"><video id="barcode-video" autoplay muted playsinline></video><div class="scanner-frame"><i></i><i></i><i></i><i></i><span class="scanner-line"></span></div><div class="scanner-status" id="scanner-status" role="status">Starting camera…</div></div><div class="scanner-manual-row"><label for="barcode-manual">Barcode or internal item code</label><div><input id="barcode-manual" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="Scan with a handheld scanner or type code"><button class="app-button primary" data-action="barcode-find">Find item</button></div></div><p class="scanner-note">Camera access is used only while this scanner is open. For a match, add the product’s barcode in CSV Records first.</p></section></div>`;
  $('.scanner-backdrop').addEventListener('click', (event) => { if (event.target.id === 'scanner-backdrop') closeBarcodeScanner(); });
  $('[data-action="barcode-close"]')?.addEventListener('click', closeBarcodeScanner);
  $('[data-action="barcode-find"]')?.addEventListener('click', () => resolveScannedBarcode($('#barcode-manual')?.value || ''));
  $('#barcode-manual')?.addEventListener('keydown', (event) => { if (event.key === 'Enter') { event.preventDefault(); resolveScannedBarcode(event.target.value); } });
  startBarcodeCamera();
}
async function startBarcodeCamera() {
  const status = $('#scanner-status'); const video = $('#barcode-video');
  const Detector = window.BarcodeDetector;
  if (!Detector) { status.textContent = 'Camera barcode reading is not available in this browser. Use the code field below.'; $('#barcode-manual')?.focus(); return; }
  if (!navigator.mediaDevices?.getUserMedia) { status.textContent = 'This page cannot open a camera here. Use the code field below.'; $('#barcode-manual')?.focus(); return; }
  try {
    const supported = typeof Detector.getSupportedFormats === 'function' ? await Detector.getSupportedFormats() : ['ean_13','ean_8','upc_a','upc_e','code_128','code_39','itf','qr_code'];
    const formats = ['ean_13','ean_8','upc_a','upc_e','code_128','code_39','itf','qr_code'].filter((format) => supported.includes(format));
    if (!formats.length) throw new Error('This browser does not support common barcode formats.');
    const detector = new Detector({ formats });
    const stream = await navigator.mediaDevices.getUserMedia({ audio: false, video: { facingMode: { ideal: 'environment' } } });
    if (!$('#scanner-backdrop')) { stream.getTracks().forEach((track) => track.stop()); return; }
    barcodeStream = stream; video.srcObject = barcodeStream; await video.play(); barcodeActive = true; status.textContent = 'Camera ready · hold the barcode inside the frame';
    while (barcodeActive && $('#barcode-video')) {
      if (video.readyState >= 2) {
        const found = await detector.detect(video);
        if (found.length && found[0].rawValue) { const value = found[0].rawValue; $('#barcode-manual').value = value; barcodeActive = false; barcodeStream?.getTracks().forEach((track) => track.stop()); barcodeStream = null; video.srcObject = null; resolveScannedBarcode(value); return; }
      }
      await new Promise((resolve) => setTimeout(resolve, 120));
    }
  } catch (error) {
    barcodeActive = false; barcodeStream?.getTracks().forEach((track) => track.stop()); barcodeStream = null; if (video) video.srcObject = null;
    const message = error.name === 'NotAllowedError' ? 'Camera permission was declined. Enter a barcode below.' : error.name === 'NotFoundError' ? 'No camera was found. Enter a barcode below.' : `${error.message || 'Camera unavailable.'} Enter a barcode below.`;
    const currentStatus = $('#scanner-status'); if (currentStatus) currentStatus.textContent = message;
    $('#barcode-manual')?.focus();
  }
}
function closeBarcodeScanner() {
  barcodeActive = false;
  barcodeStream?.getTracks().forEach((track) => track.stop()); barcodeStream = null;
  const video = $('#barcode-video'); if (video) video.srcObject = null;
  $('#modal-root').innerHTML = '';
}
function resolveScannedBarcode(raw) {
  const code = String(raw || '').trim(); if (!code) return notify('Scan or enter a barcode first.');
  const normalized = code.toUpperCase().replace(/[^A-Z0-9]/g, '');
  const medicine = state.medicines.find((item) => [item.Barcode, item.BarcodeNumber, item.SKU, item.MedicineID, item.BatchNo].some((candidate) => String(candidate || '').toUpperCase().replace(/[^A-Z0-9]/g, '') === normalized));
  if (!medicine) { $('#scanner-status').textContent = 'No exact match. Add this barcode to the product in CSV Records, then scan again.'; notify('Barcode not assigned to a medicine yet.'); return; }
  closeBarcodeScanner(); addToCart(medicine.MedicineID);
}
function changeCart(id, delta) {
  const item = cart.find((x) => x.MedicineID === id); const med = state.medicines.find((x) => x.MedicineID === id); if (!item || !med) return;
  item.quantity += delta;
  if (item.quantity <= 0) cart = cart.filter((x) => x.MedicineID !== id);
  else if (item.quantity > Number(med.Stock)) { item.quantity = Number(med.Stock); notify('Quantity limited to available stock.'); }
  render();
}
function completeSale() {
  if (!cart.length) return;
  if (cart.some((item) => { const med = state.medicines.find((m) => m.MedicineID === item.MedicineID); return !med || Number(med.Stock) < item.quantity || daysUntil(med.ExpiryDate) < 0; })) { notify('Stock changed. Review the basket before checkout.'); cart = []; render(); return; }
  const next = Math.max(0, ...state.sales.map((s) => Number(String(s.SaleID || '').replace(/\D/g, '')) || 0)) + 1;
  const saleId = `S${String(next).padStart(3, '0')}`;
  const stamp = `${todayISO()} ${new Date().toTimeString().slice(0, 8)}`;
  cart.forEach((item) => {
    const med = state.medicines.find((m) => m.MedicineID === item.MedicineID);
    const before = Number(med.Stock);
    med.Stock = Number(med.Stock) - item.quantity;
    state.sales.push({ SaleID: saleId, Date: stamp, MedicineID: item.MedicineID, Name: item.Name, Category: item.Category, Quantity: item.quantity, SellingPrice: item.SellingPrice, TotalAmount: (item.quantity * item.SellingPrice).toFixed(2) });
    state.movements.push({ Date: stamp, MedicineID: med.MedicineID, BatchNo: med.BatchNo, Type: 'Sale', Quantity: -item.quantity, Before: before, After: Number(med.Stock), Reference: saleId });
  });
  saveState(); cart = []; activePage = 'dashboard'; history.replaceState(null, '', '#dashboard'); render(); notify(`Sale ${saleId} completed. Stock updated with it.`);
}
function openModal(title, subtitle, fields, onSave, saveText = 'Save changes') {
  $('#modal-root').innerHTML = `<div class="modal-backdrop" data-close><form class="modal-card"><h2>${title}</h2><p>${subtitle}</p><div class="modal-fields">${fields}</div><div class="modal-actions"><button type="button" class="app-button" data-modal-cancel>Cancel</button><button class="app-button primary" type="submit">${saveText}</button></div></form></div>`;
  const backdrop = $('.modal-backdrop'); backdrop.addEventListener('click', (e) => { if (e.target === backdrop || e.target.closest('[data-modal-cancel]')) $('#modal-root').innerHTML = ''; });
  $('.modal-card').addEventListener('submit', (e) => { e.preventDefault(); const values = Object.fromEntries(new FormData(e.currentTarget).entries()); const ok = onSave(values); if (ok !== false) $('#modal-root').innerHTML = ''; });
}
function openCalendarModal() {
  openModal('Add to shop calendar', 'Plan a priority task or the expected ship date for a bulk order.', `<label>Type<select name="kind"><option value="task">Pharmacy task</option><option value="bulk">Bulk order shipment</option></select></label><label>Priority<select name="priority"><option value="high">Urgent — red</option><option value="medium" selected>Important — blue</option><option value="low">Flexible — yellow</option></select></label><label class="full">Task or order name<input name="title" required placeholder="e.g. Check refrigerator temperature"></label><label>Date / ship date<input name="date" type="date" value="${esc(calendarDate)}" required></label><label>Supplier<input name="supplier" placeholder="Optional supplier"></label><label class="full">Details<input name="detail" placeholder="Tracking, quantity, or note"></label>`, (v) => {
    if (!v.title.trim()) return notify('Add a short name first.'), false;
    const item = { id: `EV${Date.now()}`, kind: v.kind, priority: v.kind === 'bulk' ? 'high' : v.priority, title: v.title.trim(), date: v.date, supplier: v.supplier.trim(), detail: v.detail.trim(), dismissed: false };
    state.calendarEvents ||= []; state.calendarEvents.push(item); calendarDate = v.date; const d = dateObj(v.date); if (d) calendarMonth = new Date(d.getFullYear(),d.getMonth(),1); saveState(); render(); notify(v.kind === 'bulk' ? 'Shipment date added to the calendar.' : 'Task added to the calendar.');
  }, 'Add to calendar');
}
function openStockModal(id) {
  const m = state.medicines.find((x) => x.MedicineID === id); if (!m) return;
  openModal('Adjust batch stock', `${esc(m.Name)} · batch ${esc(m.BatchNo)} · current stock ${qty(m.Stock)}.`, `<label>Change type<select name="kind"><option value="receive">Receive stock</option><option value="correct">Set corrected quantity</option></select></label><label>Quantity<input name="amount" type="number" min="0" value="0" required></label><label class="full">Reason<input name="reason" required placeholder="e.g. delivery received, count correction"></label>`, ({ kind, amount, reason }) => {
    const amountN = Number(amount); if (!Number.isFinite(amountN) || amountN < 0) return notify('Enter a valid quantity.'), false;
    const before = Number(m.Stock || 0); m.Stock = kind === 'receive' ? before + amountN : amountN;
    state.movements.push({ Date: `${todayISO()} ${new Date().toTimeString().slice(0, 8)}`, MedicineID: m.MedicineID, BatchNo: m.BatchNo, Type: kind === 'receive' ? 'Received' : 'Correction', Quantity: kind === 'receive' ? amountN : amountN - before, Before: before, After: Number(m.Stock), Reference: reason });
    saveState(); render(); notify('Stock adjustment saved to the demo history.');
  }, 'Save adjustment');
}
function openBatchModal() {
  openModal('Receive a new batch', 'Add a separate batch record. The batch stays visible in inventory and expiry review.', `<label class="full">Medicine name<input name="name" required placeholder="e.g. Paracetamol 500 mg"></label><label>Category<input name="category" required placeholder="Painkiller"></label><label>Manufacturer<input name="manufacturer" placeholder="Manufacturer"></label><label>Batch number<input name="batch" required placeholder="B2001"></label><label>Expiry date<input name="expiry" type="date" required></label><label>Cost price (₹)<input name="cost" type="number" min="0" step="0.01" required></label><label>Selling price (₹)<input name="price" type="number" min="0" step="0.01" required></label><label>Quantity received<input name="stock" type="number" min="1" required></label>`, (v) => {
    if (daysUntil(v.expiry) < 0) return notify('The expiry date must be today or later.'), false;
    if (state.medicines.some((m) => m.BatchNo.toLowerCase() === v.batch.trim().toLowerCase())) return notify('That batch number already exists.'), false;
    const max = Math.max(0, ...state.medicines.map((m) => Number(String(m.MedicineID).replace(/\D/g, '')) || 0));
    const newMed = { MedicineID: `M${String(max + 1).padStart(3, '0')}`, Name: v.name.trim(), Category: v.category.trim(), Manufacturer: v.manufacturer.trim() || '—', BatchNo: v.batch.trim(), Barcode: '', MfgDate: todayISO(), ExpiryDate: v.expiry, CostPrice: Number(v.cost).toFixed(2), SellingPrice: Number(v.price).toFixed(2), Stock: Number(v.stock) };
    state.medicines.push(newMed);
    state.movements.push({ Date: `${todayISO()} ${new Date().toTimeString().slice(0, 8)}`, MedicineID: newMed.MedicineID, BatchNo: newMed.BatchNo, Type: 'Received', Quantity: Number(v.stock), Before: 0, After: Number(v.stock), Reference: 'New batch received' });
    saveState(); render(); notify('New batch received and added to inventory.');
  }, 'Receive batch');
}
function openCreditModal() {
  openModal('Add a credit account', 'Add a customer account with an opening balance and due date.', `<label class="full">Customer or organisation<input name="name" required></label><label>Account type<select name="type"><option>Hospital / B2B</option><option>Clinic / Doctor</option><option>Patient / Retail</option></select></label><label>Contact<input name="contact" placeholder="Phone"></label><label class="full">Description<input name="description" placeholder="Invoice or supply note"></label><label>Total amount (₹)<input name="total" type="number" min="0.01" step="0.01" required></label><label>Paid now (₹)<input name="paid" type="number" min="0" step="0.01" value="0" required></label><label class="full">Due date<input name="due" type="date" required></label>`, (v) => {
    const total = Number(v.total), paid = Number(v.paid); if (paid > total) return notify('Payment cannot be greater than the total.'), false;
    const next = Math.max(0, ...state.credits.map((c) => Number(String(c.CreditID || '').replace(/\D/g, '')) || 0)) + 1; const balance = total - paid;
    state.credits.push({ CreditID: `CR${String(next).padStart(3, '0')}`, Date: `${todayISO()} ${new Date().toTimeString().slice(0, 8)}`, CustomerName: v.name.trim(), AccountType: v.type, Contact: v.contact.trim(), Description: v.description.trim(), TotalAmount: total.toFixed(2), PaidAmount: paid.toFixed(2), BalanceDue: balance.toFixed(2), DueDate: v.due, Status: balance <= 0 ? 'SETTLED' : paid > 0 ? 'PARTIAL' : 'PENDING' });
    saveState(); render(); notify('Credit account added to the demo ledger.');
  }, 'Add account');
}
function openPaymentModal(id) {
  const c = state.credits.find((x) => x.CreditID === id); if (!c) return; const balance = Number(c.BalanceDue || 0);
  openModal('Record a payment', `${esc(c.CustomerName)} · outstanding balance ${money(balance)}.`, `<label>Amount received (₹)<input name="amount" type="number" min="0.01" max="${balance}" step="0.01" required></label><label>Payment method<select name="method"><option>Cash</option><option>UPI</option><option>Bank transfer</option><option>Card</option></select></label>`, ({ amount, method }) => {
    const received = Number(amount); if (!(received > 0) || received > balance) return notify('Enter an amount within the open balance.'), false;
    c.PaidAmount = (Number(c.PaidAmount || 0) + received).toFixed(2); c.BalanceDue = (balance - received).toFixed(2); c.Status = Number(c.BalanceDue) <= 0 ? 'SETTLED' : 'PARTIAL';
    state.payments.push({ PaymentID: `PAY-${Date.now()}`, CreditID: c.CreditID, Date: `${todayISO()} ${new Date().toTimeString().slice(0, 8)}`, CustomerName: c.CustomerName, Amount: received.toFixed(2), Method: method, BalanceAfter: c.BalanceDue });
    saveState(); render(); notify(`Payment of ${money(received)} recorded.`);
  }, 'Save payment');
}
function exportCSV(file) {
  const rows = file === 'medicines' ? state.medicines : file === 'sales' ? state.sales : state.credits;
  const columns = rows.length ? Object.keys(rows[0]) : [];
  const csv = [columns, ...rows.map((row) => columns.map((key) => row[key] ?? ''))].map((row) => row.map((value) => { const text = String(value); return /[",\r\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text; }).join(',')).join('\r\n');
  const link = document.createElement('a'); link.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv;charset=utf-8' })); link.download = `${file === 'credits' ? 'credit_ledger' : file}.csv`; link.click(); URL.revokeObjectURL(link.href); notify('CSV export downloaded.');
}
async function importWorkbookCSV(event) {
  const file = event.target.files?.[0]; if (!file) return;
  try {
    const data = parseCSV(await file.text()); if (!data.length) throw new Error('empty');
    const map = { medicines: 'MedicineID', sales: 'SaleID', credits: 'CreditID' }; const key = map[workbookTab];
    if (!data[0][key]) throw new Error('columns');
    if (!confirm(`Replace the ${workbookTab} demo tab with ${data.length} rows from ${file.name}?`)) return;
    state[workbookTab] = data; if (workbookTab === 'medicines') ensureBarcodeFields(); saveState(); render(); notify('CSV imported into this browser demo.');
  } catch { notify('This CSV does not match the selected tab.'); }
}
start();
