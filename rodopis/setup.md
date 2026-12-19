# Setup: hooks, settings, sessions

The agents follow their rules from text. A few rules matter so much that the original setup also enforces them in code, with Claude Code hooks: small scripts Claude Code runs before a tool call or when a session wants to stop. They are in [../.claude/hooks/](../.claude/hooks/) and need Node.js.

## Switch them on

1. Install Node.js (any current version).
2. Copy `.claude/settings.example.json` to `.claude/settings.json` (or merge it into yours). Claude Code asks once whether to trust the project's hooks.
3. Edit `.claude/hooks/archive-domains.json`: the archives and offices you write to (see "Archives" below).
4. Create `genealogy/LOG.md` (one dated entry per session) and `genealogy/handoffs/` (successor prompts).

## What each hook does

| Hook | When | What it stops |
|---|---|---|
| `scope-guard.js` | file tools | Claude's file tools reading or writing outside the project folder (relative paths and `~` resolved; shell commands are not covered) |
| `no-dash-guard.js` | writing a file | long dashes and their HTML entities, the most visible sign of machine text on a family page; in every file, so write year ranges as 1914-1918 |
| `screenshot-guard.js` | browser tools | a second screenshot on the same page (warns; `SCREENSHOT_GUARD_MODE=deny` refuses). Screenshots are the biggest cost of browser work; `find` and `read_page` are cheaper |
| `deploy-gate.js` | shell commands | `netlify deploy` and `git push` unless you created the marker file yourself in the last 12 hours: `! touch ~/.claude-deploy-ok` (the `!` runs it in your prompt, outside Claude) |
| `archive-send-gate.js` | sending e-mail | any recipient that is not one plain address on a domain of `archive-domains.json`, every free mail address, and a send without recipients (prepared drafts you send yourself); refuses on any error |
| `closeout-guard.js` | session stop | ending a session that changed files under `genealogy/` (its own or its subagents' file tools) without a log entry of today written after the change (blocks once, never twice) |

`settings.example.json` also denies a few tools outright: reading `.env` and secrets folders, replying to or forwarding e-mail, trashing mail or Drive files, sharing Drive files. A deny cannot be talked around; a hook can carry an exception (like the archive list).

Why code and not only text: in auto mode the only lock on a deploy or a sent letter would otherwise be a sentence in a prompt. A hook still works when a long session has forgotten the sentence. The hooks are locks against mistakes, best effort, not a sandbox: a determined script can get around a pattern match, which is why the deny list and your own review stay.

## Sessions and the log

- One session per stream (tree entry, website, portraits, matches), rules in [tab-loop.md](tab-loop.md).
- Before stopping, a session writes a dated entry in `genealogy/LOG.md` (done, left, where to start) and its successor's prompt in `genealogy/handoffs/<stream>-<n>.md`, then may open the successor: `powershell -NoProfile -File rodopis/tools/open-tab.ps1 -Name "Tree entry 5" -Prompt genealogy/handoffs/tree-entry-5.md` (Windows Terminal; on macOS or Linux the script's header gives the one line to run in a new tab).
- The status of each person stays in `genealogy/people/<slug>/status.md` ([templates/person-status.md](templates/person-status.md)) with the 12 point "fully done" checklist; `rod-auditor` checks it at the start and end of every run on a person.

## Archives

Letters are always drafted first ([templates/archive-letter.md](templates/archive-letter.md)), with every institution's own way of taking requests in the archive register ([templates/archive-registers.md](templates/archive-registers.md)). Sending is yours: `rod-archivy` drafts only and has no send tool. If you ever give a session a send tool (in its tools list), `archive-send-gate.js` lets it reach only the domains you put on `archive-domains.json`; add a domain only after you checked the address on the institution's own website.
