// PreToolUse (mcp__*Gmail__send_message): e-mail goes out only to archives and offices on your own list.
// Every recipient must be one plain address (optionally "Name <address>") whose whole domain is in
// archive-domains.json and is not a free mail service. Anything else is refused, and so is any error
// (fails closed). A send without recipients (for example sending a prepared draft by its id) is refused
// too: you send drafts yourself. Add a domain only after you checked the institution's address.
const fs = require("fs"), path = require("path");
const { run, deny } = require("./_io");
const FREEMAIL = /^(gmail|googlemail|seznam|email|post|centrum|volny|atlas|outlook|hotmail|live|yahoo|icloud|me|gmx|azet|zoznam|proton|protonmail)\.[a-z.]+$/i;
const ADDR = /^(?:[^<>@,;]*<\s*([^\s<>@,;]+@[a-z0-9.-]+)\s*>|([^\s<>@,;]+@[a-z0-9.-]+))$/i;
function main(input) {
  const ti = input.tool_input || {};
  const data = JSON.parse(fs.readFileSync(path.join(__dirname, "archive-domains.json"), "utf8"));
  if (!Array.isArray(data.domains)) throw new Error("domains must be a list");
  const list = data.domains.map((d) => String(d).toLowerCase());
  const field = (v) => (v == null ? [] : Array.isArray(v) ? v : [v]);
  const all = [].concat(field(ti.to), field(ti.cc), field(ti.bcc));
  if (!field(ti.to).length) return deny("Archive send gate: no recipient. Prepared drafts are sent by the user.");
  for (const raw of all) {
    const m = ADDR.exec(String(raw).trim());
    const dom = m && (m[1] || m[2]).split("@")[1].toLowerCase();
    if (!dom || FREEMAIL.test(dom) || !list.includes(dom))
      return deny("Archive send gate: \"" + raw + "\" is not one address of an archive or office on archive-domains.json. Leave the letter as a draft for the user.");
  }
}
main.failClosed = true;
run(main);
