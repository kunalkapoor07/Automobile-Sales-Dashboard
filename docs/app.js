"use strict";

const $ = (id) => document.getElementById(id);
const whole = (n) => Math.round(n).toLocaleString("en-GB");
const percent = (n) => `${(n * 100).toFixed(1)}%`;
const total = (list, pick) => list.reduce((sum, item) => sum + pick(item), 0);
const COMPARE = ["var(--series-1)", "var(--series-2)", "var(--series-3)"];
const FIRST_FULL_FUEL_YEAR = 2023;

function fill(select, values, everything) {
  if (everything) select.append(el("option", { value: "" }, everything));
  values.forEach((value) => select.append(el("option", { value }, String(value))));
}

function sumBy(rows, key, value) {
  const totals = new Map();
  rows.forEach((row) => totals.set(row[key], (totals.get(row[key]) || 0) + value(row)));
  return totals;
}

const ranked = (totals) => [...totals].map(([label, value]) => ({ label, value })).sort((a, b) => b.value - a.value);

function figures(host, items) {
  host.replaceChildren(...items.map(([name, value, detail]) =>
    el("div", {}, el("dt", {}, name), el("dd", {}, value, detail && el("small", {}, detail)))));
}

/* ---------- New car market ---------- */
const market = [];
for (let i = 0; i < DATA.market.rows.length; i += 5) {
  const [month, make, fuel, body, count] = DATA.market.rows.slice(i, i + 5);
  market.push({ month: DATA.market.month[month], year: Number(DATA.market.month[month].slice(0, 4)),
    make: DATA.market.make[make], fuel: DATA.market.fuel[fuel], body: DATA.market.body[body], count });
}
const years = [...new Set(DATA.market.month.map((m) => Number(m.slice(0, 4))))];
const lastMonth = DATA.market.month.at(-1);
const partialYear = lastMonth.endsWith("-12") ? null : Number(lastMonth.slice(0, 4));
let compared = [];
let marketRows = [];

fill($("from"), years);
fill($("to"), years);
fill($("body"), DATA.market.body, "All");
fill($("fuel"), DATA.market.fuel, "All");
$("to").value = years.at(-1);

/* A make keeps its colour while it is picked, whatever else is added or removed. */
function pickMake(make) {
  const slot = compared.indexOf(make);
  if (slot >= 0) compared[slot] = undefined;
  else {
    const free = [0, 1, 2].find((i) => !compared[i]);
    if (free === undefined) {
      $("market-note").textContent = "Three makes are already picked. Remove one to add another.";
      return;
    }
    compared[free] = make;
  }
  drawMarket();
  [...$("makes").children].find((row) => row.firstChild.textContent === make)?.focus();
}

function drawMarket() {
  const from = Number($("from").value);
  const to = Number($("to").value);
  const empty = from > to;
  const matches = market.filter((r) => (!$("body").value || r.body === $("body").value)
    && (!$("fuel").value || r.fuel === $("fuel").value));
  const rows = empty ? [] : matches.filter((r) => r.year >= from && r.year <= to);
  const count = total(rows, (r) => r.count);
  const months = empty ? [] : DATA.market.month.filter((m) => m >= `${from}-01` && m <= `${to}-12`);
  const picks = compared.map((make, i) => ({ make, color: COMPARE[i] })).filter((p) => p.make);

  $("market-note").textContent = empty ? "Choose a From year that is not later than the To year."
    : !count ? "No registrations match these filters."
      : partialYear && to === partialYear ? `${partialYear} covers January to May only.` : "";

  const latest = Math.max(from, partialYear === to ? to - 1 : to);
  const inYear = (year) => total(matches.filter((r) => r.year === year), (r) => r.count);
  const change = latest > years[0] && inYear(latest - 1) ? inYear(latest) / inYear(latest - 1) - 1 : null;
  const makes = ranked(sumBy(rows, "make", (r) => r.count));
  figures($("market-figures"), [
    ["New registrations", whole(count), `${from} to ${to}`],
    [`Change in ${latest}`, change === null || latest === partialYear ? "Not available" : `${change > 0 ? "+" : ""}${percent(change)}`, "compared with the year before"],
    ["Leading make", makes[0]?.label || "None", makes[0] && `${percent(makes[0].value / count)} of these registrations`],
    ["Makes sold", whole(makes.length), "with at least one registration"],
  ]);

  const monthly = (list) => {
    const totals = sumBy(list, "month", (r) => r.count);
    return months.map((m) => totals.get(m) || 0);
  };
  $("trend-title").textContent = picks.length ? `${picks.map((p) => p.make).join(", ")} by month` : "New registrations by month";
  if (months.length) {
    lineChart($("trend"), { labels: months, title: $("trend-title").textContent,
      tickEvery: months.length > 24 ? 12 * Math.ceil(months.length / 12 / ($("trend").clientWidth / 60)) : undefined,
      series: picks.length
        ? picks.map((p) => ({ name: p.make, color: p.color, values: monthly(rows.filter((r) => r.make === p.make)), exact: whole }))
        : [{ name: "Registrations", color: "var(--accent)", values: monthly(rows), exact: whole }] });
  } else $("trend").replaceChildren();

  const shown = makes.slice(0, 12);
  picks.forEach((p) => { if (!shown.some((r) => r.label === p.make)) shown.push(makes.find((r) => r.label === p.make) || { label: p.make, value: 0 }); });
  barChart($("makes"), shown, { onPick: pickMake, picked: picks.map((p) => p.make),
    colors: Object.fromEntries(picks.map((p) => [p.make, p.color])), color: picks.length ? "var(--quiet-bar)" : "var(--accent)" });
  barChart($("bodies"), ranked(sumBy(rows, "body", (r) => r.count)));

  /* The electric chart ignores the fuel filter, which would make every share 0% or 100%. */
  const shareRows = empty ? [] : market.filter((r) => r.year >= Math.max(from, FIRST_FULL_FUEL_YEAR) && r.year <= to
    && (!$("body").value || r.body === $("body").value));
  const all = sumBy(shareRows, "month", (r) => r.count);
  const electric = sumBy(shareRows.filter((r) => r.fuel === "Electric"), "month", (r) => r.count);
  const shareMonths = [...all.keys()].sort();
  if (shareMonths.length) {
    lineChart($("electric"), { labels: shareMonths, title: "Share of new registrations that are electric",
      format: (v) => `${Math.round(v * 100)}%`,
      series: [{ name: "Electric", color: "var(--accent)", exact: percent, values: shareMonths.map((m) => (electric.get(m) || 0) / all.get(m)) }] });
  } else $("electric").replaceChildren(el("p", { class: "empty" }, "Include 2023 or later to see this chart."));

  marketRows = makes.map((r) => ({ make: r.label, registrations: r.value, share: r.value / count }));
  dataTable($("market-table"), `Registrations by make, ${from} to ${to}`, marketColumns, marketRows);
}
const marketColumns = [{ key: "make", name: "Make" }, { key: "registrations", name: "Registrations", format: whole },
  { key: "share", name: "Share", format: percent }];

/* ---------- Classic car dealer ---------- */
const classic = DATA.classic.map((r) => ({ ...r, year: r.month.slice(0, 4), margin: r.sale - r.cost - r.extras }));
const unique = (key) => [...new Set(classic.map((r) => r[key]))].sort();
fill($("c-year"), unique("year"), "All");
fill($("c-country"), unique("country"), "All");
fill($("c-vehicle"), unique("vehicle"), "All");
let classicRows = [];
const classicColumns = [{ key: "make", name: "Make" }, { key: "cars", name: "Cars", format: whole },
  { key: "sales", name: "Sales", format: whole }, { key: "margin", name: "Margin", format: whole },
  { key: "rate", name: "Margin rate", format: percent }, { key: "losses", name: "Sold at a loss", format: whole }];

function drawClassic() {
  const rows = classic.filter((r) => ["year", "country", "vehicle"].every((k) => !$(`c-${k}`).value || r[k] === $(`c-${k}`).value));
  const sales = total(rows, (r) => r.sale);
  const margin = total(rows, (r) => r.margin);
  const losses = rows.filter((r) => r.margin < 0);
  $("classic-note").textContent = !rows.length ? "No sales match these filters." : "";
  figures($("classic-figures"), [
    ["Sales", short(sales), `${whole(rows.length)} cars`],
    ["Margin", short(margin), sales ? `${percent(margin / sales)} of sales` : undefined],
    ["Sold at a loss", whole(losses.length), rows.length ? `${percent(losses.length / rows.length)} of cars` : undefined],
    ["Lost on those cars", short(-total(losses, (r) => r.margin)), "before any profit elsewhere"],
  ]);
  const byMonth = sumBy(rows, "month", (r) => r.sale);
  const months = [];
  const year = $("c-year").value;
  for (let y = Number(year || 2012); y <= Number(year || 2015); y += 1) {
    for (let m = 1; m <= 12; m += 1) months.push(`${y}-${String(m).padStart(2, "0")}`);
  }
  lineChart($("classic-trend"), { labels: months, title: "Sales by month", tickEvery: year ? undefined : 12,
    series: [{ name: "Sales", color: "var(--accent)", values: months.map((m) => byMonth.get(m) || 0), exact: whole }] });
  barChart($("classic-makes"), ranked(sumBy(rows, "make", (r) => r.margin)));
  barChart($("classic-countries"), ranked(sumBy(rows, "country", (r) => r.sale)));
  dataTable($("losses"), "The ten sales that lost the most", [
    { key: "car", name: "Car" }, { key: "month", name: "Month" }, { key: "country", name: "Country" },
    { key: "sale", name: "Sale price", format: whole }, { key: "spent", name: "Total cost", format: whole }, { key: "margin", name: "Margin", format: whole },
  ], [...losses].sort((a, b) => a.margin - b.margin).slice(0, 10).map((r) => ({ ...r, car: `${r.make} ${r.model}`, spent: r.cost + r.extras })));
  classicRows = ranked(sumBy(rows, "make", (r) => r.sale)).map(({ label, value }) => {
    const cars = rows.filter((r) => r.make === label);
    const made = total(cars, (r) => r.margin);
    return { make: label, cars: cars.length, sales: value, margin: made, rate: made / value, losses: cars.filter((r) => r.margin < 0).length };
  });
  dataTable($("classic-table"), "Sales and margin by make", classicColumns, classicRows);
}
const allLosses = classic.filter((r) => r.margin < 0).length;
const belowCost = classic.filter((r) => r.margin < 0 && r.sale < r.cost).length;
$("classic-reason").textContent = `${belowCost} of the ${allLosses} were priced below what the dealer paid for the car. Only ${allLosses - belowCost} were tipped into a loss by delivery, parts and labour, so the fix is the asking price, not the workshop.`;
$("classic-headline").textContent = `${allLosses} of ${classic.length} cars were sold for less than they cost`;

/* ---------- Permit prices ---------- */
fill($("permit-since"), [...new Set(DATA.permits.labels.map((label) => label.slice(0, 4)))].slice(0, -1));
$("permit-since").value = "2016";
$("permit-since").addEventListener("change", drawPermits);
const suggestBid = () => { $("bid").value = Math.round(DATA.permits[document.querySelector("input[name=category]:checked").value].price.at(-1) / 1000) * 1000; };
suggestBid();
$("bid-form").addEventListener("submit", (event) => event.preventDefault());
$("bid").addEventListener("input", drawBid);
document.querySelectorAll("input[name=category]").forEach((input) => input.addEventListener("change", () => { suggestBid(); drawBid(); }));
$("permit-csv").addEventListener("click", () => downloadCsv("permit-rounds.csv", permitColumns, permitRows));

/* ---------- Page ---------- */
const tabs = [$("tab-permits"), $("tab-market"), $("tab-classic")];
const drawings = { permits: drawPermits, market: drawMarket, classic: drawClassic };
function openTab(tab, focus, first) {
  tabs.forEach((t) => {
    const on = t === tab;
    t.setAttribute("aria-selected", String(on));
    t.tabIndex = on ? 0 : -1;
    $(t.getAttribute("aria-controls")).hidden = !on;
  });
  if (focus) tab.focus();
  /* Not on the first load, where the browser would scroll past the header. */
  if (!first) history.replaceState(null, "", `#${tab.getAttribute("aria-controls")}`);
  draw();
}
const draw = () => drawings[Object.keys(drawings).find((name) => !$(name).hidden)]();
tabs.forEach((tab, i) => {
  tab.addEventListener("click", () => openTab(tab));
  tab.addEventListener("keydown", (e) => { const step = { ArrowLeft: -1, ArrowRight: 1 }[e.key];
    if (step) openTab(tabs[(i + step + tabs.length) % tabs.length], true);
  });
});
["market", "classic"].forEach((name) => {
  const form = $(`${name}-filters`);
  form.addEventListener("change", draw);
  form.addEventListener("reset", () => setTimeout(() => {
    if (name === "market") { compared = []; $("to").value = years.at(-1); }
    draw();
  }));
});
$("market-csv").addEventListener("click", () => downloadCsv("registrations-by-make.csv", marketColumns, marketRows));
$("classic-csv").addEventListener("click", () => downloadCsv("classic-sales-by-make.csv", classicColumns, classicRows));
let lastWidth = window.innerWidth;
window.addEventListener("resize", () => {
  if (window.innerWidth === lastWidth) return;
  lastWidth = window.innerWidth;
  requestAnimationFrame(draw);
});
openTab(tabs.find((tab) => `#${tab.getAttribute("aria-controls")}` === location.hash) || tabs[0], false, true);
