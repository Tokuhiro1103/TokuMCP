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
