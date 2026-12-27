/* Small SVG chart helpers. Every value drawn here also appears in a table on the page. */
"use strict";

const SVG = "http://www.w3.org/2000/svg";

function el(tag, attributes = {}, ...children) {
  const node = document.createElement(tag);
  for (const [name, value] of Object.entries(attributes)) {
    if (name === "class") node.className = value;
    else if (name.startsWith("on")) node.addEventListener(name.slice(2), value);
    else if (value !== undefined && value !== false) node.setAttribute(name, value === true ? "" : value);
  }
  node.append(...children.filter((child) => child !== undefined && child !== null));
  return node;
}

function svg(tag, attributes = {}, text) {
  const node = document.createElementNS(SVG, tag);
  for (const [name, value] of Object.entries(attributes)) node.setAttribute(name, value);
  if (text !== undefined) node.textContent = text;
  return node;
}

function niceStep(max, count = 4) {
  if (max <= 0) return 1;
  const rough = max / count;
  const power = 10 ** Math.floor(Math.log10(rough));
  return [1, 2, 2.5, 5, 10].map((m) => m * power).find((step) => step >= rough);
}

function short(value) {
  const size = Math.abs(value);
  const sign = value < 0 ? "-" : "";
  const cut = (n) => n.toFixed(n < 10 ? 1 : 0).replace(/\.0$/, "");
  if (size >= 1e9) return `${sign}${cut(size / 1e9)}B`;
  if (size >= 1e6) return `${sign}${cut(size / 1e6)}M`;
  if (size >= 1e4) return `${sign}${cut(size / 1e3)}K`;
  return Math.round(value).toLocaleString("en-GB");
}

/* One line per series, one shared y axis, and a readout that follows the pointer or arrow keys. */
function lineChart(host, { labels, series, format = short, title, tickEvery, tickText = (label) => label }) {
  const width = Math.max(300, host.clientWidth);
  const height = width < 480 ? 230 : 280;
  const named = series.length > 1;
  const margin = { top: 14, right: 16, bottom: 30, left: 48 };
  const inner = { w: width - margin.left - margin.right, h: height - margin.top - margin.bottom };
  const highest = Math.max(1e-9, ...series.flatMap((s) => s.values));
  const step = niceStep(highest);
  const max = Math.ceil(highest / step - 1e-9) * step;
  const x = (i) => margin.left + (labels.length < 2 ? inner.w / 2 : (i / (labels.length - 1)) * inner.w);
  const y = (v) => margin.top + inner.h - (v / max) * inner.h;

  const root = svg("svg", { viewBox: `0 0 ${width} ${height}`, width: "100%", role: "img", tabindex: "0",
    "aria-label": `${title}. Use the left and right arrow keys to read values.` });
  for (let v = 0; v <= max + step / 2; v += step) {
    root.append(svg("line", { x1: margin.left, x2: width - margin.right, y1: y(v), y2: y(v), class: "grid" }));
    root.append(svg("text", { x: margin.left - 8, y: y(v) + 4, "text-anchor": "end", class: "tick" }, format(v)));
  }
  const every = tickEvery || Math.max(1, Math.ceil(labels.length / (inner.w / 64)));
  labels.forEach((label, i) => {
    if (i % every === 0) {
      root.append(svg("text", { x: x(i), y: height - 8, "text-anchor": "middle", class: "tick" },
        tickEvery ? label.slice(0, 4) : tickText(label)));
    }
  });
  series.forEach((s) => {
    /* A null is a month with no figure, so the line stops there. */
    const path = s.values.map((v, i) => (v === null ? ""
      : `${i && s.values[i - 1] !== null ? "L" : "M"}${x(i).toFixed(1)} ${y(v).toFixed(1)}`)).join("");
    if (!named) {
      root.append(svg("path", { d: `${path}L${x(labels.length - 1)} ${y(0)}L${x(0)} ${y(0)}Z`, fill: s.color,
        "fill-opacity": 0.1 }));
    }
    root.append(svg("path", { d: path, class: "line", stroke: s.color }));
  });
  const cursor = svg("line", { y1: margin.top, y2: y(0), class: "cursor", visibility: "hidden" });
  const dots = series.map((s) => svg("circle", { r: 4.5, fill: s.color, class: "dot", visibility: "hidden" }));
  root.append(cursor, ...dots);
  const readout = el("p", { class: "readout", "aria-live": "polite" });

  let current = labels.length - 1;
  function show(i, visible = true) {
    current = Math.min(labels.length - 1, Math.max(0, i));
    cursor.setAttribute("x1", x(current));
    cursor.setAttribute("x2", x(current));
    cursor.setAttribute("visibility", visible ? "visible" : "hidden");
    series.forEach((s, k) => {
      const known = s.values[current] !== null;
      dots[k].setAttribute("visibility", known ? "visible" : "hidden");
      if (!known) return;
      dots[k].setAttribute("cx", x(current));
      dots[k].setAttribute("cy", y(s.values[current]));
    });
    readout.replaceChildren(el("strong", {}, labels[current]),
      ...series.map((s) => el("span", {}, el("i", { class: "key", style: `background:${s.color}` }),
        s.values[current] === null ? s.name : `${s.name} ${(s.exact || format)(s.values[current])}`)));
  }
  root.addEventListener("pointermove", (event) => {
    const box = root.getBoundingClientRect();
    const at = ((event.clientX - box.left) / box.width) * width;
    show(Math.round(((at - margin.left) / inner.w) * (labels.length - 1)));
  });
  root.addEventListener("pointerleave", () => show(labels.length - 1, false));
  root.addEventListener("keydown", (event) => {
    if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
    event.preventDefault();
    show(current + (event.key === "ArrowLeft" ? -1 : 1));
  });
  host.replaceChildren(readout, root);
  if (labels.length) show(labels.length - 1, false);
}

/* Ranked bars. With onPick, each row is a button that filters or compares. */
function barChart(host, rows, { format = short, onPick, picked = [], color = "var(--accent)", colors = {} } = {}) {
  const largest = Math.max(1e-9, ...rows.map((row) => Math.abs(row.value)));
  host.replaceChildren(...rows.map((row) => {
    const isPicked = picked.includes(row.label);
    const fill = row.value < 0 ? "var(--loss)" : colors[row.label] || color;
    const content = [
      el("span", { class: "bar-name" }, row.label),
      el("span", { class: "bar-track" }, el("span", { class: "bar-fill",
        style: `width:${(Math.abs(row.value) / largest) * 100}%;background:${fill}` })),
      el("span", { class: "bar-value" }, format(row.value)),
    ];
    if (!onPick) return el("div", { class: "bar-row", title: row.note }, ...content);
    return el("button", { type: "button", class: "bar-row", title: row.note, "aria-pressed": String(isPicked),
      onclick: () => onPick(row.label) }, ...content);
  }));
}

function dataTable(host, caption, columns, rows) {
  host.replaceChildren(el("table", {}, el("caption", {}, caption),
    el("thead", {}, el("tr", {}, ...columns.map((c) => el("th", { scope: "col" }, c.name)))),
    el("tbody", {}, ...rows.map((row) => el("tr", {}, ...columns.map((c, i) =>
      el(i ? "td" : "th", i ? {} : { scope: "row" }, c.format ? c.format(row[c.key]) : String(row[c.key]))))))));
}

function downloadCsv(name, columns, rows) {
  const quote = (value) => `"${String(value ?? "").replaceAll('"', '""')}"`;
  const lines = [columns.map((c) => quote(c.name)), ...rows.map((row) => columns.map((c) => quote(row[c.key])))];
  const url = URL.createObjectURL(new Blob([lines.map((l) => l.join(",")).join("\n")], { type: "text/csv" }));
  el("a", { href: url, download: name }).click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}
