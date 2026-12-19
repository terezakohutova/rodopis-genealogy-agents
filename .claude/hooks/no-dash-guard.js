// PreToolUse (Write|Edit|NotebookEdit): no long dashes in anything Claude writes, as characters or as HTML
// entities. They are the most visible sign of machine text on a family page. This applies to every file,
// data and transcriptions included (write year ranges as 1914-1918). Built from char codes so this file
// cannot trip itself.
const { run, deny } = require("./_io");
const RE = new RegExp("[" + [8210, 8211, 8212, 8213].map((c) => String.fromCharCode(c)).join("") + "]|&(mdash|ndash|horbar|#821[0-3]|#x201[2-5]);", "i");
run((input) => {
  const ti = input.tool_input || {};
  const text = [ti.content, ti.new_string, ti.new_source].map((x) => (Array.isArray(x) ? x.join("") : x || "")).join("\n");
  const m = RE.exec(text);
  if (m) deny("No-dash guard: replace the long dash with a comma, colon or hyphen. Near: \"" + text.slice(Math.max(0, m.index - 30), m.index + 30) + "\"");
});
