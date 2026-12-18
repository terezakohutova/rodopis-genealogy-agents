# Parallel long-running sessions

A large tree has several streams of work that move at different speeds: entering verified facts into the tree, building the family website, making portrait badges, working the match queue. One Claude Code session doing all of them gets long, expensive and slow. This file describes how the owner runs them instead: one long session per stream, side by side, each handing over to a fresh successor when it gets long. It is a working practice, not a tool; any terminal and any way of starting a session will do.

## Streams

Typical streams, each in its own session:

| Stream | Writes to | Reads |
|---|---|---|
| Tree entry | the tree (the only session that does) | status files, research files, crops |
| Matches | match decisions in the tree platform | the tree, the match queue |
| Website | the family website source and its deploy | the tree, status files, crops, portraits |
| Portraits | portrait files (packages) | photos, the tree |

Research members (`rod-*`) still work inside a stream's session as usual. Run only as many streams as the shared resources allow; two (tree entry and website) is a good default.

## Rules

1. **One writer per shared resource.** Exactly one stream writes to the tree, exactly one deploys the website. A stream that produces something for another resource (a portrait for the tree, a page for the site) hands it over as a file and a short message; the owning stream uploads or deploys it.
2. **Two writers on the same platform only on different people.** If a second session must write to the tree (for example matches next to tree entry), each tells the other which people it is working on, and neither touches the other's people.
3. **The browser is shared carefully.** All sessions use one browser and one logged in account. Each session works in its own tabs and never closes, reloads or navigates another session's tabs. A platform's daily limit counts for the account, across all sessions.
4. **Share facts at once.** A fact one stream learns that another needs (a corrected name, a new photo, a person who turned out to be living) is passed on right away, not left for the handover.
5. **Each session ends by writing its successor's prompt.** Before it stops, a session writes a prompt file for a fresh session of the same stream: exact resume point, decisions in force, what not to touch. Then the successor is started from that file, so the stream keeps going without waiting for the owner.
6. **When the loop stops.** A successor is not started when the owner says stop, when the platform's daily limit is reached, or when nothing is left that can be done without the owner's decision. Then the prompt is still written, and the owner gets one line: what waits for them.
7. **Quiet hours.** Late in the day sessions may keep working, but collect questions for the owner into the handover instead of asking.
8. **The usual rules hold in every stream:** deceased people only, sources for every fact, nothing sent or published without the owner, one screenshot per page ([rules.md](rules.md)).

## Successor prompt template

Saved next to the stream's other files, one file per handover, numbered so the latest is obvious (`<stream>-<n>.md`).

```
Stream: <tree entry / matches / website / portraits>, session <n+1>

Goal of this stream: <one sentence>

Where session <n> stopped:
- last finished unit: <person, page or batch>
- half done: <at most one item, with what is missing>

Next steps, in order:
1. <step>
2. <step>

Read first (small reads only):
- <status file or queue, from which line>
- <decisions of the owner that are in force, with date>

Shared resources:
- this stream writes: <resource>
- other streams running: <stream: what it owns, which people it is on>
- do not touch: <tabs, people, files owned by others>

Known technique for this stream: <short pointers, or "see rodopis/backends/myheritage.md">

Before you stop: write `<stream>-<n+2>.md` from this template with the current state, then start the successor, unless a stop condition holds (owner said stop, daily limit, nothing left without the owner).
```
