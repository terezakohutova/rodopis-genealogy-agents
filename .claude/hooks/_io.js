// Shared helpers for the hooks: read the hook input from stdin, answer allow / deny / add context.
// Hooks fail open on their own errors (exit 0, no output), except those marked failClosed
// (archive-send-gate.js), which refuse on any error, unreadable input included.
exports.run = (main) => {
  let buf = "";
  process.stdin.on("data", (d) => (buf += d));
  process.stdin.on("end", () => {
    try { main(JSON.parse(buf || "{}")); }
    catch (e) { if (main.failClosed) exports.deny("hook error, refused: " + e.message); }
    process.exit(0);
  });
};
exports.deny = (reason) =>
  console.log(JSON.stringify({ hookSpecificOutput: { hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: reason } }));
exports.note = (text) =>
  console.log(JSON.stringify({ hookSpecificOutput: { hookEventName: "PreToolUse", additionalContext: text } }));
