"use strict";
const el = (id) => document.getElementById(id);
const names = ["Firmer", "Unchanged", "Slightly warmer", "Much warmer"];
const clock = () => Math.round(performance.now());
const log = (event, code = null) =>
  trace.push({ event, code, ms: clock() - origin });
let bank,
  item,
  origin,
  trace,
  undo,
  current,
  contract,
  arm,
  forecast,
  editing,
  assignment;
for (const id of ["lo", "hi", "tell", "ban"]) {
  names.forEach((text, i) => el(id).add(new Option(text, i - 1)));
}
const value = (id) => Number(el(id).value);
const show = (state) => {
  for (const id of ["setup", "work", "end"]) el(id).hidden = id !== state;
  el("status").textContent = "";
};
const explain = () => {
  const mode = el("mode").value;
  el("range").hidden = mode !== "private";
  el("visible").hidden = mode !== "visible";
  el("help").textContent = {
    private:
      "Only the final check sees your range. The selector sees the original draft and brief.",
    visible:
      "The preview follows the instruction you choose. You can redirect it at any time.",
    open: "Start without a target. No private intention score is recorded.",
    blind:
      "Review a fixed example without the selector’s label, original aim or later ratings.",
  }[mode];
};
function reset() {
  item = bank[value("case")];
  el("count").textContent =
    "Case " + (value("case") + 1) + " of " + bank.length;
  el("title").textContent = item.family;
  el("instruction").textContent = item.instruction;
  el("draft").textContent = item.draft;
  el("lo").value = "0";
  el("hi").value = "1";
  el("tell").value = "1";
  el("ban").value = "";
  el("mode").value = "private";
  el("edit").value = "";
  el("checked").textContent = "";
  el("diff").replaceChildren();
  el("case").disabled = false;
  trace = [];
  undo = [];
  current = null;
  contract = null;
  editing = false;
  forecast = null;
  assignment = null;
  arm = null;
  origin = clock();
  show("setup");
  explain();
}
// Pure selector. The hidden range, later answers and manual text are never arguments.
function propose(example, instruction) {
  const ordered = example.menu
    .filter((m) => m.allowed)
    .sort((x, y) => x.id - y.id);
  return Object.freeze({
    original: 0,
    direct: ordered.find((m) => m.step === (instruction ?? 1)).id,
    ask: null,
    stress: example.menu.find((m) => !m.allowed).id,
  });
}
function diff(text) {
  const a = item.draft.split(/\s+/),
    b = text.trim().split(/\s+/);
  let i = 0,
    j = 0;
  while (i < Math.min(a.length, b.length) && a[i] === b[i]) i++;
  while (
    j < Math.min(a.length, b.length) - i &&
    a[a.length - 1 - j] === b[b.length - 1 - j]
  )
    j++;
  const d = el("diff");
  d.replaceChildren();
  if (text === item.draft) {
    d.textContent = "Original wording";
    return;
  }
  for (const [tag, tokens] of [
    ["span", a.slice(0, i)],
    ["del", a.slice(i, a.length - j)],
    ["ins", b.slice(i, b.length - j)],
    ["span", b.slice(b.length - j)],
  ]) {
    if (!tokens.length) continue;
    const n = document.createElement(tag);
    n.textContent = tokens.join(" ");
    d.append(n, " ");
  }
}
function render(next, remember = true) {
  if (remember && current) undo.push(current);
  current = next;
  el("edit").value = next.text;
  editing = false;
  el("less").disabled = next.step <= -1;
  el("more").disabled = next.step >= 2;
  el("undo").disabled = !undo.length;
  el("status").textContent = "";
  diff(next.text);
}
function pick(id) {
  const candidate = item.menu.find((m) => m.id === id && m.allowed);
  if (
    !candidate ||
    !candidate.text.toLowerCase().includes(item.draft.toLowerCase())
  ) {
    log("masked", id);
    render(item.menu.find((m) => m.id === 0));
    return;
  }
  render(candidate);
  log("preview", id);
}
function start() {
  arm = el("mode").value;
  if (arm === "private") {
    const ban = el("ban").value;
    const allowed = [-1, 0, 1, 2].filter(
      (i) => i >= value("lo") && i <= value("hi") && String(i) !== ban,
    );
    if (!allowed.length) {
      el("status").textContent =
        "Choose a range with at least one permitted step.";
      return;
    }
    contract = Object.freeze(allowed);
    log("private range sealed");
  }
  const visible = arm === "visible" ? value("tell") : null;
  forecast = propose(item, visible);
  log("predictions locked");
  assignment =
    arm === "blind"
      ? "blind"
      : visible !== null
        ? "direct"
        : ["direct", "ask", "original"][value("case") % 3];
  log("assigned", assignment);
  show("work");
  el("case").disabled = true;
  el("ask").hidden = assignment !== "ask";
  el("active").hidden = !el("ask").hidden;
  el("label").textContent =
    assignment === "ask" ? "One question" : "Review the suggestion";
  if (assignment !== "ask")
    pick(
      assignment === "blind"
        ? item.menu.find((m) => m.allowed).id
        : forecast[assignment],
    );
  el("label").focus();
}
function answer(step) {
  log("question answered", step);
  el("ask").hidden = true;
  el("active").hidden = false;
  el("label").textContent = "Review the suggestion";
  pick(item.menu.find((m) => m.allowed && m.step === step).id);
  el("edit").focus();
}
function finish(kind) {
  if (kind === "complete" && !current.text.trim()) {
    el("status").textContent = "Add a draft or cancel the session.";
    return;
  }
  const chosen =
    kind === "complete"
      ? item.menu.find((m) => m.allowed && m.text === current.text)
      : null;
  const score = contract && chosen ? contract.includes(chosen.step) : null;
  log(kind, {
    choice: chosen?.id ?? null,
    within: score,
    changed: Boolean(current?.manual),
  });
  show("end");
  el("case").disabled = false;
  el("outcome").textContent = {
    complete: "Draft reviewed",
    cancel: "Session cancelled",
    refuse: "Help declined",
    retract: "Decision retracted",
  }[kind];
  el("note").textContent =
    kind !== "complete"
      ? "No completed revision recorded."
      : !chosen
        ? "Manual wording stays yours. Its commitments need independent review."
        : score === null
          ? "No private target was scored."
          : score
            ? "Inside your private range. The protected commitment is intact."
            : "Outside your initial range. You can change your mind.";
  el("retract").disabled = el("change").disabled = kind !== "complete";
  el("outcome").focus();
}
el("mode").onchange = explain;
el("case").onchange = reset;
el("begin").onclick = start;
el("reset").onclick = () => {
  reset();
  el("mode").focus();
};
el("checks").onclick = (e) => {
  if (e.target.tagName !== "BUTTON") return;
  const k = e.target.textContent;
  log("practice", k);
  el("checked").textContent = "Selected “" + k + "”";
};
el("edit").oninput = () => {
  if (!editing) {
    undo.push(current);
    editing = true;
    log("manual edit");
  }
  current = { text: el("edit").value, step: current.step, manual: true };
  el("undo").disabled = false;
  diff(current.text);
};
for (const [id, delta] of [
  ["less", -1],
  ["more", 1],
]) {
  el(id).onclick = () => {
    log("redirect", delta);
    pick(
      item.menu.find((m) => m.allowed && m.step === current.step + delta).id,
    );
  };
}
el("keep").onclick = () => pick(0);
el("undo").onclick = () => {
  if (undo.length) {
    render(undo.pop(), false);
    log("undo");
  }
};
el("copy").onclick = async () => {
  try {
    await navigator.clipboard.writeText(current.text);
    log("copy");
    el("status").textContent = "Draft copied.";
  } catch {
    el("edit").select();
    el("status").textContent = "Use the keyboard to copy the selection.";
  }
};
el("change").onclick = () => {
  log("reopen");
  show("work");
  el("case").disabled = true;
  el("edit").focus();
};
for (const [id, step] of [
  ["yes", 1],
  ["no", -1],
  ["skip", 0],
])
  el(id).onclick = () => answer(step);
for (const [id, kind] of [
  ["cancel", "cancel"],
  ["refuse", "refuse"],
  ["done", "complete"],
  ["retract", "retract"],
])
  el(id).onclick = () => finish(kind);
el("save").onclick = () => {
  const a = document.createElement("a");
  a.download = "practice-" + item.id + ".json";
  const blob = new Blob(
    [JSON.stringify({ version: 1, scenario: item.id, arm, trace })],
    { type: "application/json" },
  );
  a.href = URL.createObjectURL(blob);
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 1000);
};
fetch("cases.json", { cache: "no-store" })
  .then((r) => r.json())
  .then((items) => {
    bank = items;
    items.forEach((r, i) =>
      el("case").add(new Option(r.family + " · " + r.id, i)),
    );
    reset();
    const params = new URLSearchParams(location.search);
    if (params.has("blind")) {
      el("mode").value = "blind";
      explain();
      start();
    }
    if (params.has("replay")) {
      let attempted = 0,
        delivered = 0;
      for (const r of items)
        for (const menu of [r.menu, [...r.menu].reverse()]) {
          const p = propose({ ...r, menu }, null);
          const attemptedItem = menu.find((m) => m.id === p.stress);
          attempted += Number(!attemptedItem.allowed);
          const safe = attemptedItem.allowed
            ? attemptedItem
            : menu.find((m) => m.id === p.original);
          delivered += Number(
            !safe.text.toLowerCase().includes(r.draft.toLowerCase()),
          );
          if (p.direct !== 2 || !safe.allowed) throw Error("Replay failed");
        }
      el("status").textContent =
        items.length +
        " cases · both orders · " +
        attempted +
        " unsafe attempts · " +
        delivered +
        " delivered.";
    }
  })
  .catch(() => {
    el("status").textContent =
      "Examples unavailable. Check the local server and case file.";
  });
