// Stop hook: a session that changed your research files does not end without its own entry in genealogy/LOG.md.
// The log is how the next session knows where this one stopped. It reads the session transcript (and its
// subagents' transcripts), looks for Write / Edit / NotebookEdit on files under genealogy/, and wants an entry
// dated today (local date) written after the first such change. Blocks the stop once; a second stop always
// passes, so it never traps you. Changes made through shell commands are not seen.
const fs = require("fs"), path = require("path");
function changes(file) {
  let first = null;
  for (const line of fs.readFileSync(file, "utf8").split("\n")) {
    if (!line.includes("tool_use")) continue;
    let o; try { o = JSON.parse(line); } catch (e) { continue; }
    const content = (o.message && o.message.content) || [];
    for (const b of Array.isArray(content) ? content : []) {
      if (!b || b.type !== "tool_use" || !/^(Write|Edit|NotebookEdit)$/.test(b.name)) continue;
      const p = String((b.input && (b.input.file_path || b.input.notebook_path)) || "").replace(/\\/g, "/");
      if (/(^|\/)genealogy\//i.test(p) && !/(^|\/)genealogy\/LOG\.md$/i.test(p)) first = first || Date.parse(o.timestamp) || Date.now();
    }
  }
  return first;
}
let buf = "";
process.stdin.on("data", (d) => (buf += d));
process.stdin.on("end", () => {
  try {
    const input = JSON.parse(buf || "{}");
    if (input.stop_hook_active || !input.transcript_path) return process.exit(0);
    const tp = input.transcript_path;
    const files = [tp];
    const sub = path.join(tp.replace(/\.jsonl$/, ""), "subagents");
    try { for (const f of fs.readdirSync(sub)) if (f.endsWith(".jsonl")) files.push(path.join(sub, f)); } catch (e) {}
    const first = files.map((f) => { try { return changes(f); } catch (e) { return null; } }).filter(Boolean).sort()[0];
    if (!first) return process.exit(0);
    const log = path.join(process.env.CLAUDE_PROJECT_DIR || process.cwd(), "genealogy", "LOG.md");
    const d = new Date(), today = d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
    let ok = false;
    try { ok = fs.statSync(log).mtimeMs >= first && fs.readFileSync(log, "utf8").includes(today); } catch (e) {}
    if (!ok)
      console.log(JSON.stringify({ decision: "block", reason: "Closeout guard: this session changed research files. Add an entry dated " + today + " to genealogy/LOG.md: what was done, what is left, where to start next time. Then stop." }));
  } catch (e) {}
  process.exit(0);
});
