/* The same steps as permits.py. tests/test_dashboard.py compares the two. */
"use strict";

const permitChanges = (prices) => prices.slice(1).map((price, i) => price / prices[i]).slice(-DATA.permits.history);
function quantile(values, share) {
  const ordered = [...values].sort((a, b) => a - b);
  const place = share * (ordered.length - 1);
  const low = Math.floor(place);
  const high = Math.min(low + 1, ordered.length - 1);
  return ordered[low] + (ordered[high] - ordered[low]) * (place - low);
}
function nextRange(prices) {
  const moves = permitChanges(prices);
  return [prices.at(-1) * quantile(moves, 0.1), prices.at(-1) * quantile(moves, 0.9)];
}
function winningChanges(prices, bid) {
  return permitChanges(prices).filter((move) => prices.at(-1) * move <= bid).length;
}

const monthName = (month) => new Date(`${month}-15`).toLocaleDateString("en-GB", { month: "long", year: "numeric" });
const dollars = (n) => `S$${Math.round(n).toLocaleString("en-GB")}`;
const nearest = (n) => dollars(Math.round(n / 1000) * 1000);
const COLORS = { A: "var(--series-1)", B: "var(--series-3)" };
const permitColumns = [{ key: "label", name: "Round" }, { key: "a", name: "Category A price", format: dollars },
  { key: "b", name: "Category B price", format: dollars }, { key: "permits", name: "Permits, A and B", format: (n) => n.toLocaleString("en-GB") },
  { key: "bids", name: "Bids, A and B", format: (n) => n.toLocaleString("en-GB") }];
const permitRows = DATA.permits.labels.map((label, i) => ({ label, a: DATA.permits.A.price[i], b: DATA.permits.B.price[i],
  permits: DATA.permits.A.permits[i] + DATA.permits.B.permits[i], bids: DATA.permits.A.bids[i] + DATA.permits.B.bids[i] }));

function permitHeadline() {
  const move = (c) => DATA.permits[c].price.at(-1) / DATA.permits[c].price.at(-2) - 1;
  const c = Math.abs(move("B")) >= Math.abs(move("A")) ? "B" : "A";
  const size = Math.round(Math.abs(move(c)) * 100);
  const now = dollars(DATA.permits[c].price.at(-1));
  $("permit-headline").textContent = size < 1 ? `Category ${c} permits held at ${now}`
    : `Category ${c} permits ${move(c) < 0 ? "fell" : "rose"} ${size}% in one round, to ${now}`;
  $("permit-lead").textContent = `Singapore sells a limited number of car permits twice a month, and every new car needs one. This was round ${DATA.permits.labels.at(-1).slice(-1)} of ${monthName(DATA.permits.labels.at(-1).slice(0, 7))}.`;
}

function drawBid() {
  const category = document.querySelector("input[name=category]:checked").value;
  const { price: prices, test } = DATA.permits[category];
  const [low, high] = nextRange(prices);
  figures($("permit-figures"), [
    ["Last price", dollars(prices.at(-1)), `Category ${category}`],
    ["Next round, likely range", `${nearest(low)} to ${nearest(high)}`, `held ${whole(test.range_covered * test.rounds)} times in ${test.rounds} past rounds`],
  ]);
  const bid = Number($("bid").value);
  const moves = permitChanges(prices).length;
  if (!(bid > 0)) { $("bid-result").textContent = "Enter a bid above zero."; return; }
  const won = winningChanges(prices, bid);
  $("bid-result").replaceChildren(el("strong", {}, `About ${Math.round((won / moves) * 100)}% likely to be enough.`),
    ` The price moved in each of the last ${moves} rounds. If it moves like that again, ${won} of those ${moves} moves would leave it at or below ${dollars(bid)}.`);
  dataTable($("chance-table"), `Category ${category}: what this method said, and what happened, on ${whole(test.chance_check.reduce((n, b) => n + b.bids, 0))} test bids`,
    [{ key: "told", name: "Average chance given", format: percent }, { key: "won", name: "Bids that were enough", format: percent }, { key: "bids", name: "Test bids", format: whole }], test.chance_check);
}

function drawPermits() {
  permitHeadline();
  const since = $("permit-since").value;
  const start = DATA.permits.labels.findIndex((label) => label >= since);
  const cut = (values) => values.slice(start);
  lineChart($("permit-trend"), { labels: cut(DATA.permits.labels), title: "Permit price by bidding round",
    tickEvery: undefined, tickText: (label) => label.slice(0, 7),
    series: ["A", "B"].map((c) => ({ name: `Category ${c}`, color: COLORS[c], values: cut(DATA.permits[c].price), exact: dollars })) });
  drawBid();

  const { sales } = DATA.permits;
  const counted = sumBy(market, "month", (r) => r.count);
  const official = (m) => counted.get(m) ?? sales.later.counts[m] ?? null;
  const months = [...DATA.market.month.filter((m) => m >= "2023-01"), ...Object.keys(sales.estimates)];
  lineChart($("estimate"), { labels: months, title: "New cars registered each month",
    series: [{ name: "Official count", color: "var(--accent)", exact: whole, values: months.map(official) },
      { name: "Estimate from permits", color: COLORS.B, exact: (v) => `about ${whole(Math.round(v / 100) * 100)}`, values: months.map((m) => sales.estimates[m] ?? null) }] });
  const lastYear = months.at(-1).slice(0, 4);
  const year = Object.entries(sales.estimates).filter(([m]) => m.startsWith(lastYear));
  const { later } = sales;
  $("estimate-note").textContent = `Permits on offer suggest about ${whole(Math.round(total(year, ([m, n]) => official(m) ?? n) / 1000) * 1000)} new cars in ${year.length === 12 ? "" : `the first ${year.length} months of `}${lastYear}. The official count so far ends in ${monthName(Object.keys(later.counts).at(-1))}. `
    + `The estimate used counts up to ${monthName(DATA.market.month.at(-1))}. Over the next ${Object.keys(later.counts).length} months it said ${whole(later.estimated)} cars and ${whole(later.actual)} were registered. It missed single months by ${Math.round(later.miss * 100)}% on average, against ${Math.round(later.miss_same_month_last_year * 100)}% for using the same month a year earlier.`;
  const test = DATA.permits.B.test;
  dataTable($("method-table"), `Average miss over ${test.rounds} rounds since 2017`,
    [{ key: "name", name: "Guess for the next price" }, { key: "a", name: "Category A", format: dollars }, { key: "b", name: "Category B", format: dollars }],
    [["last", "Same as the last price"], ["average_3", "Average of the last 3"], ["trend", "Last price plus half its change"], ["average_6", "Average of the last 6"]]
      .map(([key, name]) => ({ name, a: DATA.permits.A.test.average_miss[key], b: test.average_miss[key] })));
  dataTable($("permit-table"), "The latest 24 rounds", permitColumns, permitRows.slice(-24).reverse());
}
