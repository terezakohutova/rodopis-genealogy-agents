// PreToolUse (Read|Edit|Write|NotebookEdit|Glob|Grep): Claude's file tools stay inside the project folder.
// Relative paths and ~ are resolved first. Shell commands are not covered (best effort, not a sandbox).
const path = require("path"), os = require("os");
const { run, deny } = require("./_io");
const norm = (p) => path.resolve(p).replace(/\\/g, "/").toLowerCase();
const ROOT = norm(process.env.CLAUDE_PROJECT_DIR || process.cwd());
run((input) => {
  const ti = input.tool_input || {};
  for (let p of [ti.file_path, ti.notebook_path, ti.path, ti.pattern && /[\\/]/.test(ti.pattern) && (path.isAbsolute(ti.pattern) || /^\.\.|^~/.test(ti.pattern)) ? ti.pattern.split(/[*?{[]/)[0] : ""]) {
    if (!p) continue;
    p = String(p).replace(/^~(?=$|[\\/])/, os.homedir());
    const r = norm(path.isAbsolute(p) ? p : path.join(ROOT, p));
    if (r !== ROOT && !r.startsWith(ROOT + "/")) return deny("Scope guard: only files inside the project folder (" + ROOT + "). Outside: " + p);
  }
});
