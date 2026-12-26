"use strict";

// Model text only ever goes through textContent, so it is never run as HTML.
const $ = (id) => document.getElementById(id);
const POLL = 2000;
let configurations = [];
let shown = null; // the id of the run on the page
let timer = null;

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

function folded(title, content, className = "") {
  return el("details", [el("summary", title), ...content], className);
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

function cost(amount, missing) {
  const note = missing ? ` (${missing} call${missing === 1 ? "" : "s"} did not report a cost)` : "";
  return (amount === null ? "not reported" : "$" + amount) + note;
}

const figure = (value) => (value === null ? "not reported" : value);

// --- Start a run -----------------------------------------------------------

function showModels() {
  const chosen = configurations.find((c) => c.id === $("configuration").value);
  $("models").hidden = !chosen;
  if (chosen) {
    $("models").lastElementChild.replaceChildren(table(["Agent", "Model"], [
      ...Object.entries(chosen.models), ["Compliance check (not a panel member)", chosen.checker || "none"]]));
  }
}

async function loadConfigurations() {
  const data = await api("configs");
  configurations = data.configurations;
  $("configuration").replaceChildren(...configurations.map((c) => {
    // Without a compliance check a configuration is a record of an earlier stage.
    const option = el("option", c.title + (c.checker ? "" : " (record only)"));
    option.value = c.id;
    option.disabled = !c.checker;
    return option;
  }));
  const ready = configurations.find((c) => c.checker);
  if (ready) $("configuration").value = ready.id;
  showModels();

  const local = ["localhost", "127.0.0.1", "[::1]"].includes(location.hostname);
  let problem = "";
  if (!ready) problem = "No model configuration can be run yet.";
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
      body: JSON.stringify({ configuration: $("configuration").value }),
    });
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

function ruling(judge, role, fields) {
  const parts = [el("h3", judge), el("p", role)];
  if (!fields) return el("article", [...parts, el("p", "No valid ruling.")], "ruling");
  for (const [name, text] of Object.entries(fields)) {
    parts.push(el("h4", name), el("div", text, name === "Verdict" ? "text verdict" : "text"));
  }
  return el("article", parts, "ruling");
}

function argument(agent, fields) {
  const parts = fields
    ? Object.entries(fields).flatMap(([name, text]) => [el("h4", name), el("div", text, "text")])
    : [el("p", "No valid argument.")];
  return folded(`${agent.Agent} (${agent.Role})`, parts);
}

function usage(totals) {
  const row = (name, t) => [name, t.calls, figure(t.prompt_tokens), figure(t.completion_tokens),
    figure(t.total_tokens), cost(t.cost_usd, t.calls_not_reporting.cost_usd)];
  const columns = (first) => [first, "Calls", "Input tokens", "Output tokens", "Total tokens", "Cost"];
  const group = (first, items) => table(columns(first), Object.entries(items).map(([n, t]) => row(n, t)));
  return [
    table(columns("Total"), [row("Whole run", totals.run)]),
    el("h4", "By model"), group("Model", totals.by_model),
    el("h4", "By role"), group("Role", totals.by_role),
    el("h4", "By agent"), group("Agent", totals.by_agent),
  ];
}

function downloads(id) {
  const links = ["protocol.md", "budget.json"].map((name) => {
    const link = el("a", "Download " + name);
    link.href = `api/runs/${id}/files/${name}`;
    return link;
  });
  return el("p", [links[0], " · ", links[1]]);
}

function showRun({ id, running, protocol, budget }) {
  const open = new Set([...document.querySelectorAll("#run-content details[open] > summary")]
    .map((summary) => summary.textContent));
  const { record, agents, rejected, checks } = protocol;
  const done = agents.filter((agent) => agent.Result === "valid answer").length;
  let status = `${record.Status}: ${done} of 7 agents gave a valid answer.`;
  if (running) status = `RUNNING: ${done} of 7 agents have answered.`;
  else if (record["Finished (UTC)"] === "not finished") status += " The run was interrupted.";
  $("run-status").textContent = status;

  const judges = agents.filter((agent) => agent.Agent in protocol.rulings);
  const advocates = agents.filter((agent) => agent.Agent in protocol.arguments);
  const parts = [
    el("p", record.Question),
    downloads(id),
    el("h3", "The three rulings"),
    el("p", "Each judge ruled separately. The rulings are never combined."),
    el("div", judges.map((j) => ruling(j.Agent, j.Role.replace("Judge, ", ""), protocol.rulings[j.Agent])), "rulings"),
    el("h3", "The four arguments"),
    ...advocates.map((a) => argument(a, protocol.arguments[a.Agent])),
    el("h3", "Agents"),
    table(Object.keys(agents[0]), agents.map((agent) => Object.values(agent))),
    el("h3", "Usage and cost"),
    ...usage(budget.totals),
  ];
  if (rejected.length) {
    parts.push(folded("Rejected answers (not valid, not used)", [
      el("p", "Kept only for review. These are not arguments or rulings of this Tribunal, and any verdict inside them does not count."),
      table(Object.keys(rejected[0]), rejected.map((row) => Object.values(row))),
    ], "rejected"));
  }
  if (checks && checks.results.length) {
    parts.push(folded("Compliance checks", [
      el("p", "A checker model compared every answer with the case pack's rules for its author. It is a gate, not a member of the panel, has no view on the verdict and can be wrong."),
      table(Object.keys(checks.results[0]), checks.results.map((row) => Object.values(row))),
    ]));
  }
  $("run-content").replaceChildren(...parts);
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
    if (!again) await loadSaved();
  } catch (error) {
    if (shown !== id) return;
    $("run-status").textContent = error.message;
    again = error instanceof TypeError; // no connection: try again
  }
  if (again && shown === id) timer = setTimeout(follow, POLL, id);
}

function openFromAddress() {
  clearTimeout(timer);
  shown = /^#[0-9]{8}-[0-9]{6}-[0-9a-f]{4}$/.test(location.hash) ? location.hash.slice(1) : null;
  $("run").hidden = !shown;
  if (!shown) return;
  $("run-title").textContent = "Run " + shown;
  $("run-status").textContent = "Loading…";
  $("run-content").replaceChildren();
  follow(shown);
}

$("start").addEventListener("submit", startRun);
$("configuration").addEventListener("change", showModels);
window.addEventListener("hashchange", openFromAddress);
loadConfigurations().catch((error) => say(error.message, true));
loadSaved().catch((error) => { $("saved").textContent = error.message; });
openFromAddress();
