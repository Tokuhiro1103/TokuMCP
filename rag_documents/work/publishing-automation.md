# Toku's Freelance Project: Automating a Desktop Publishing Application

## What the Desktop Publishing Automation Project Is

Toku's second client project at Knowledge On Demand automates a commercial desktop publishing (DTP, 組版) application that is normally operated by hand through its GUI. The system drives the application from outside to produce print layouts, triggered from a web browser or by feeding in structured data. A plugin inside the application runs code sent from the outside, which raises distributed-system problems: communication across processes, serialised execution, timeouts and passing state.

The first phase was delivered in September 2026. The core engine was designed by another team member; Toku works on the parts that users touch and the parts delivered to the client.

## How the Publishing System Is Built

The web app and processing engine use server-side JavaScript, with a single-page front end served as static files. The app talks to the desktop application over localhost only, through HTTP and WebSocket, falling back to HTTP polling where WebSocket is unavailable. Between the manuscript and the printed page there is an intermediate representation in YAML, separating meaning from appearance, similar to the front end / back end split in a compiler. Images are measured on the server before placement to check print resolution, and after layout the system reads the real coordinates of elements back from the application and compares them with expected values.

## Why the Publishing System Keeps the LLM Out of the Layout Path

The path that lays out pages from structured data never uses an LLM; only the natural-language path lets an LLM decide which tools to call. There are three reasons: the same input always produces the same page (reproducibility the client can rely on), routine work stays free of LLM usage fees, and the intermediate data can be reused for other outputs. Measuring real usage showed that LLM costs grow with the number of human conversations, not with document size, which changed how the team estimates costs.

## Other Design Decisions in the Publishing Automation Project

- The system is deliberately not containerised, for three independent reasons: it drives a GUI application, the licence allows one instance per machine, and it must use the user's local file paths. Toku learned that independent reasons make a "this cannot be done" conclusion hold up.
- The intermediate representation has three layers (style definitions, a role-to-style mapping, and the manuscript, which names only roles), so renaming a style changes one line, not the manuscript.
- Generated code is split into small units with state passed as identifiers, because the application has short timeouts and discards scope after each run.

## Toku's Responsibilities on the Publishing Automation Project

Toku implemented parts of the browser UI, such as the dialog for importing external files. He wrote the specification, the environment setup guide and the meeting minutes delivered to the client. Because the specification had to describe what the system actually does, he effectively reverse-engineered it by reading the code: first listing every definition and counting them mechanically, then checking each number. He also built a tool that generates Word documents by writing the XML inside the .docx package directly (table of contents fields, heading outline levels, bookmarks, page references and table row splitting). The second phase assigns him pre-delivery checks and turning existing scripts into tools.

## Two LLM Projects, Opposite Design Choices

Working on both projects in parallel showed Toku that "development using LLMs" can lead to opposite design decisions:

- In the proofreading app the LLM output is the product, and its non-determinism is managed with evaluation data. In the publishing automation, keeping the LLM out of the main path is the core value.
- Quality is a statistical match with human judgement in one, and a strict pass/fail check of physical positions on the page in the other.
- One runs entirely on systems the team owns and can be tested automatically; the other ends inside another company's desktop application, so feedback takes a round trip with the client.
- Costs grow with document volume in one, and with the number of conversations in the other.

Toku uses this comparison to explain how he decides where an LLM belongs.

## Toku's Role on the Publishing Automation Project from September to December 2026

In the second sprint (late September to early December 2026) the project grew into a set of agents that run together on one machine: a translation agent (owned by a colleague), a progress-management agent and a verification agent. Toku's role grew from one feature to the design of the verification agent and the whole workflow, coordinating other developers' work, and facing the client. Over this period (excluding merge commits) he wrote about 70% of the sprint's commits.

- He designed and built almost all of the new progress-management agent, server and screens.
- He wrote the requirements and design for the verification agent and split the work for another developer, who built the first version; Toku then integrated it, wrote the change instructions for the second version and implemented them.
- He redesigned the workflow stages with the client's real operations in mind.
- He presented progress and demos in the regular client meetings, and wrote the reports, minutes and setup guides.
- When a change touched a colleague's area, he documented it and shared it, and listed decisions that needed that owner's confirmation instead of deciding alone.

## The Progress-Management Agent Toku Built

Its purpose is to show the progress of each job by language, stage (translation, layout, verification, proofreading, delivery and so on) and file, to tell people what to do next and by when, to keep an audit trail, and to produce productivity metrics.

- Event-sourcing style design: the translation agent writes events to an append-only log, and the progress agent only reads that log and builds its state from it, so the translation code is untouched. It remembers how far it has read, skips half-written lines, saves in batches of 500 lines in one transaction so it can resume after a crash, and detects when a log has been recreated.
- Rules map each event type to a function, and only the rules write the state tables (a single writer). The state can always be rebuilt from the records, and a replay tool and tests check that replaying gives the same result.
- The audit records are append-only: database triggers reject updates and deletes.
- It uses the SQLite built into Node.js 22, to avoid adding dependencies, with WAL mode, busy timeouts and write locks taken up front. Excel export writes the .xlsx ZIP format directly, and a small launcher starts all three processes together.
- The screens (home, job list, job board with tabs per stage, metrics and notifications) were built against a fake progress API and sample data first, so the UI could be developed in parallel.
- It is locked down to the machine it runs on, and checks where each request comes from so that other websites cannot call it.

## The Verification Agent and the Workflow Redesign

- The verification agent first collects facts from the publishing application and from PDFs, then judges them with pure functions that take only the facts and the settings. This makes the judgement testable with table-driven tests and lets the system re-judge from saved facts when someone approves a difference.
- In the second version Toku added, among others: checks for missing or extra paragraphs and for the table of contents, approving an accepted difference from the Japanese version only within that job (it reappears if the difference changes), detecting paragraphs left untranslated, and a delivery checklist.
- He redesigned the workflow so translation and layout became separate stages, added a stage for producing delivery data after final proof (print PDF, its verification, web PDF and the package, completing automatically), and moved final acceptance to the end.
- Some requirements changed so the system runs fully on a single machine; Toku compared the options and rewrote the requirements for that setup. He proposed dropping e-mail notifications after listing the concerns (a mail server, account registration, and only sending while the PC is on), and the client agreed.

## Testing on the Publishing Automation Project (Autumn 2026)

The progress-management and verification agents have roughly 300 automated tests (December 2026), using Node's built-in test runner. They run without the publishing application, the network or translation tools, by swapping in fake APIs and fake fact collectors, and a generated event log that imitates a real job checks that the counts match the mock-ups and that rebuilding gives the same numbers. He also wrote manual test procedures and checked them on real machines.

