// PreToolUse (Bash|PowerShell): `netlify deploy` and `git push` only while a marker file made by YOU is fresh.
// Create it yourself when you want Claude to deploy or push:   ! touch ~/.claude-deploy-ok
// (the ! prefix runs the command in your prompt, outside Claude). Valid for DEPLOY_OK_HOURS (default 12).
// Best effort: it catches the usual forms (git with options, netlify / ntl, npx, the Netlify deploy API)
// and any command that names the marker; it is a lock against mistakes, not against a determined script.
const fs = require("fs"), path = require("path");
const { run, deny } = require("./_io");
const MARKER = path.join(process.env.USERPROFILE || process.env.HOME || "", ".claude-deploy-ok");
const TTL = (Number(process.env.DEPLOY_OK_HOURS) || 12) * 36e5;
const GATED = [
  /\bgit\b[^|;&\n]*\bpush\b/i,
  /\b(netlify|ntl)\b[^|;&\n]*\bdeploy\b/i,
  /api\.netlify\.com\/api\/v1\/(sites\/[^/\s]+\/)?deploys/i,
  /\$\(|`/, // command substitution could assemble either of the above; checked only together with the words below
];
run((input) => {
  const cmd = String((input.tool_input && input.tool_input.command) || "");
  const flat = cmd.replace(/["'`+\s]/g, "").toLowerCase();
  if (flat.includes("claude-deploy") || flat.includes("deploy-ok")) return deny("Deploy gate: only the user creates the marker file.");
  const hit = GATED.slice(0, 3).some((r) => r.test(cmd)) || (GATED[3].test(cmd) && /push|deploy/i.test(cmd));
  if (!hit) return;
  let fresh = false;
  try { fresh = Date.now() - fs.statSync(MARKER).mtimeMs < TTL; } catch (e) {}
  if (!fresh) deny("Deploy gate: deploy and push are locked. Tell the user what you want to deploy or push; they unlock it with `! touch ~/.claude-deploy-ok`.");
});
