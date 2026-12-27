"use strict";

// Model text only ever goes through textContent, so it is never run as HTML.
const $ = (id) => document.getElementById(id);
const POLL = 2000;
let agents = []; // the panel: id, name, role and default model
let shown = null; // the id of the run on the page
let started = null; // the run this page started, until it ends
let timer = null;
let drawn = ""; // the data now on the page, so that an open card is not redrawn for nothing

function el(tag, content = "", className = "") {
  const node = document.createElement(tag);
  if (Array.isArray(content)) node.append(...content);
  else node.textContent = content;
  if (className) node.className = className;
  return node;
}

function table(columns, rows) {
  const head = el("tr", columns.map((name) => el("th", name)));
  const body = rows.map((row) => el("tr", row.map((cell) =>
    el("td", cell instanceof Node ? [cell] : String(cell)))));
  return el("div", [el("table", [el("thead", [head]), el("tbody", body)])], "scroll");
}

// A card that starts closed and opens on its own.
function card(title, content, className = "") {
  return el("details", [el("summary", title), el("div", content)], className);
}

async function api(path, options) {
  const response = await fetch("api/" + path, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.error || "The server could not answer.");
  return data;
}

function say(text, isError = false) {
  $("message").textContent = text;
  $("message").className = isError ? "error" : "";
}

const without = (missing, what) =>
  (missing ? ` (${missing} call${missing === 1 ? "" : "s"} did not report ${what})` : "");
const cost = (amount, missing) =>
  (amount === null ? "not reported" : "$" + amount) + without(missing, "a cost");
const tokens = (count, missing) => (count === null ? "not reported" : count) + without(missing, "it");

// --- Start a run -----------------------------------------------------------

const priceOf = (model) => (model.free ? "Free" : `$${model.input_price} in / $${model.output_price} out`);

// The price of the selected model stands under its menu, where a long name cannot hide it.
function select(menu, id) {
  menu.value = id;
  menu.nextElementSibling.textContent = menu.selectedOptions[0]?.dataset.price || "";
}

function fillMenu(menu, models, chosen) {
  const group = (label, free) => {
    const node = el("optgroup");
    node.label = label;
    node.append(...models.filter((model) => model.free === free).map((model) => {
      const option = el("option", `${model.name.replace(/ *\(free\)$/, "")} – ${priceOf(model)}`);
      option.dataset.price = priceOf(model);
      option.value = model.id;
      option.title = model.id;
      return option;
    }));
    return node;
  };
  menu.replaceChildren(group("Free models", true), group("Paid models", false));
  menu.onchange = () => select(menu, menu.value);
  select(menu, chosen);
}

async function loadModels() {
  const data = await api("models");
  agents = data.agents;
  const first = data.models.length ? data.models[0].id : "";
  $("agents").replaceChildren(...agents.map((agent) => {
    const menu = el("select");
    menu.id = "model-" + agent.id;
    const label = el("label", [`${agent.name} (${agent.role})`, menu, el("small")]);
    fillMenu(menu, data.models, agent.default || first);
    return label;
  }));

  const local = ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname);
  let problem = "";
  if (!data.models.length) problem = "OpenRouter's model list could not be loaded. Reload the page in a minute.";
  else if (!data.key_set) problem = "No OpenRouter API key is set on the server.";
  else if (location.protocol !== "https:" && !local) problem = "Open this page over HTTPS to start a run.";
  $("start-button").disabled = Boolean(problem);
  if (problem) say(problem + " Saved runs can still be viewed.");
}

async function startRun(event) {
  event.preventDefault();
  $("start-button").disabled = true;
  say("Starting…");
  try {
    const { id } = await api("runs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        models: Object.fromEntries(agents.map((agent) => [agent.id, $("model-" + agent.id).value])),
      }),
    });
    started = id;
    say("The run has started. It continues even if you close this page.");
    location.hash = id;
    await loadSaved();
  } catch (error) {
    say(error.message, true);
  }
  $("start-button").disabled = false;
}

// --- Saved runs ------------------------------------------------------------

async function loadSaved() {
  const { runs } = await api("runs");
  if (!runs.length) {
    $("saved").replaceChildren(el("p", "There are no saved runs yet."));
    return;
  }
  $("saved").replaceChildren(table(
    ["Run", "Started (UTC)", "Configuration", "Status", "Cost"],
    runs.map((run) => {
      const link = el("a", run.id);
      link.href = "#" + run.id;
      return [link, run.started || "", run.configuration || "", run.running ? "RUNNING" : run.status,
        run.cost_usd === undefined ? "" : cost(run.cost_usd, run.calls_without_cost)];
    }),
  ));
}

// --- One run ---------------------------------------------------------------

function verdict(judge, fields, running) {
  const text = fields ? fields.Verdict : running ? "Not ruled yet" : "No valid ruling";
  return el("article", [el("h4", judge.Agent), el("p", judge.Role.replace("Judge, ", ""), "note"),
    el("div", text, fields ? "verdict" : "note")]);
}

function answer(title, fields, missing) {
  return card(title, fields
    ? Object.entries(fields).flatMap(([name, text]) => [el("h4", name), el("div", text, "text")])
    : [el("p", missing)]);
}

const pairs = (item) => table(["Item", "Value"], Object.entries(item));
const rows = (items) => table(Object.keys(items[0]).map((name) => name.replaceAll("_", " ")),
  items.map((item) => Object.values(item).map((value) => value ?? "not reported")));

function tokenTable(first, items) {
  const kinds = ["prompt_tokens", "completion_tokens", "total_tokens"];
  return table([first, "Input tokens", "Output tokens", "Total tokens"], Object.entries(items).map(
    ([name, t]) => [name, ...kinds.map((kind) => tokens(t[kind], t.calls_not_reporting[kind]))]));
}

function costTable(first, items) {
  return table([first, "Calls", "Cost"], Object.entries(items).map(
    ([name, t]) => [name, t.calls, cost(t.cost_usd, t.calls_not_reporting.cost_usd)]));
}

// The buttons belong to the run on the page. Each one appears only if its file exists.
async function showDownloads(id) {
  const files = [["Download Protocol", "protocol.md"], ["Download Budget", "budget.json"]];
  const links = await Promise.all(files.map(async ([title, name]) => {
    const link = el("a", title, "download");
    link.href = `api/runs/${id}/files/${name}`;
    const response = await fetch(link.href, { method: "HEAD" }).catch(() => null);
    return response && response.ok ? link : null;
  }));
  if (shown !== id) return; // another run was opened meanwhile
  const found = links.filter(Boolean);
  $("downloads").replaceChildren(...found, ...(found.length ? [el("small", "Run " + id)] : []));
}

function showRun(run) {
  if (JSON.stringify(run) === drawn) return;
  drawn = JSON.stringify(run);
  const { running, protocol, budget } = run;
  const { record, agents, rejected, checks } = protocol;
  const { totals, calls } = budget;
  const open = new Set([...document.querySelectorAll("#run-content details[open] > summary")]
    .map((summary) => summary.textContent));

  const done = agents.filter((agent) => agent.Result === "valid answer").length;
  let text = `${done} of 7 agents gave a valid answer.`;
  if (running) text = `${done} of 7 agents have answered.`;
  else if (record["Finished (UTC)"] === "not finished") text += " The run was interrupted.";
  const status = running ? "RUNNING" : record.Status;
  $("run-status").replaceChildren(el("span", status, "badge " + status.toLowerCase()), text);

  const judges = agents.filter((agent) => agent.Agent in protocol.rulings);
  const advocates = agents.filter((agent) => agent.Agent in protocol.arguments);
  const technical = [card("Run record", [pairs(record)]), card("Agents and models", [rows(agents)])];
  if (calls.length) technical.push(card("Attempts", [rows(calls)]));
  if (rejected.length) {
    technical.push(card("Rejected answers (not valid, not used)", [
      el("p", "Kept only for review. These are not arguments or rulings of this Tribunal, and any verdict inside them does not count."),
      rows(rejected),
    ], "rejected"));
  }
  if (checks && checks.results.length) {
    // Only runs made with the former compliance gate have these.
    technical.push(card("Compliance checks", [
      el("p", "A checker model compared every answer with the case pack's rules for its author. It is a gate, not a member of the panel, has no view on the verdict and can be wrong."),
      pairs(checks.checker), rows(checks.results),
    ]));
  }

  $("run-content").replaceChildren(
    el("p", ["Total run cost: ", el("strong", cost(totals.run.cost_usd, totals.run.calls_not_reporting.cost_usd))], "cost"),
    el("h3", "Three separate verdicts"),
    el("div", judges.map((j) => verdict(j, protocol.rulings[j.Agent], running)), "verdicts"),
    el("h3", "Judges' detailed reasoning"),
    el("div", judges.map((j) => answer(j.Agent, protocol.rulings[j.Agent], "No valid ruling.")), "three"),
    el("h3", "Advocates' arguments"),
    el("div", advocates.map((a) =>
      answer(`${a.Agent} (${a.Role.replace("Advocate, ", "")})`, protocol.arguments[a.Agent], "No valid argument.")), "two"),
    el("h3", "Tokens and cost"),
    el("div", [
      card("Token usage", [tokenTable("Total", { "Whole run": totals.run }), tokenTable("Agent", totals.by_agent),
        tokenTable("Model", totals.by_model), tokenTable("Category", totals.by_role)]),
      card("Cost by agent", [costTable("Agent", totals.by_agent)]),
      card("Cost by model", [costTable("Model", totals.by_model)]),
      card("Cost by category", [costTable("Category", totals.by_role), costTable("Total", { "Whole run": totals.run })]),
    ], "two"),
    el("h3", "Technical details"),
    el("div", technical, "one"),
  );
  for (const details of document.querySelectorAll("#run-content details")) {
    details.open = open.has(details.firstElementChild.textContent);
  }
}

async function follow(id) {
  let again = false;
  try {
    const run = await api("runs/" + id);
    if (shown !== id) return; // another run was opened meanwhile
    showRun(run);
    again = run.running;
    if (!again && id === started) {
      started = null;
      say("");
    }
    if (!again) await Promise.all([showDownloads(id), loadSaved()]);
  } catch (error) {
    if (shown !== id) return;
    $("run-status").textContent = error.message;
    drawn = "";
    again = error instanceof TypeError; // no connection: try again
    if (!again) await showDownloads(id); // a damaged run may still have a file
  }
  if (again && shown === id) timer = setTimeout(follow, POLL, id);
}

function openFromAddress() {
  clearTimeout(timer);
  shown = /^#[0-9]{8}-[0-9]{6}-[0-9a-f]{4}$/.test(location.hash) ? location.hash.slice(1) : null;
  $("run").hidden = !shown;
  $("downloads").replaceChildren();
  if (!shown) return;
  $("run-title").textContent = "Run " + shown;
  $("run-status").textContent = "Loading…";
  drawn = "";
  $("run-content").replaceChildren();
  follow(shown);
}

$("start").addEventListener("submit", startRun);
window.addEventListener("hashchange", openFromAddress);
loadModels().catch((error) => say(error.message, true));
loadSaved().catch((error) => { $("saved").textContent = error.message; });
openFromAddress();
