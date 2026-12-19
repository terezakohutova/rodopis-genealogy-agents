// PreToolUse (mcp__claude-in-chrome__computer|browser_batch|navigate|tabs_create_mcp): at most one
// screenshot per page and tab. Screenshots are the biggest token cost of browser work; check a page with
// find / read_page / get_page_text instead. A navigation, a click or Return on that tab resets its count.
// SCREENSHOT_GUARD_MODE=warn (default) only reminds; =deny refuses the second screenshot.
const fs = require("fs"), os = require("os"), path = require("path");
const { run, deny, note } = require("./_io");
const MODE = process.env.SCREENSHOT_GUARD_MODE || "warn";
run((input) => {
  const tool = input.tool_name || "", ti = input.tool_input || {};
  const dir = path.join(os.tmpdir(), "claude-screenshot-guard");
  fs.mkdirSync(dir, { recursive: true });
  const f = path.join(dir, (String(input.session_id || "x") + "-" + String(input.agent_id || "main")).replace(/[^\w-]/g, "_") + ".json");
  let st = {};
  try { st = JSON.parse(fs.readFileSync(f, "utf8")); } catch (e) {}
  const kind = (a, t) => a === "screenshot" ? "shot" : /click$/.test(a) || (a === "key" && /enter|return/i.test(t || "")) ? "nav" : "";
  let acts = [];
  if (/__(navigate|tabs_create_mcp)$/.test(tool)) acts = [["nav", ti.tabId]];
  else if (tool.endsWith("__computer")) acts = [[kind(String(ti.action || ""), ti.text), ti.tabId]];
  else if (tool.endsWith("__browser_batch"))
    for (const a of ti.actions || ti.steps || []) {
      const name = String((a && (a.tool || a.name)) || ""), inp = (a && (a.input || a.args)) || {};
      acts.push([/navigate|tabs_create/.test(name) ? "nav" : kind(String(inp.action || ""), inp.text), inp.tabId || ti.tabId]);
    }
  let over = 0;
  for (const [a, tab] of acts) {
    const k = String(tab || "t");
    if (a === "nav") st[k] = 0; else if (a === "shot" && (st[k] = (st[k] || 0) + 1) > 1) over++;
  }
  fs.writeFileSync(f, JSON.stringify(st));
  if (!over) return;
  const msg = "Screenshot guard: this page already had a screenshot. Check it with find / read_page / get_page_text or zoom on a region.";
  MODE === "deny" ? deny(msg) : note(msg);
});
