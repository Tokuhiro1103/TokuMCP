# Toku's Freelance Project: Automated Proofreading Web App for Technical Documents

## What the Automated Proofreading App Does

At Knowledge On Demand, Toku works on a web application that automatically proofreads technical documents such as product manuals. It checks typos, consistent terminology and compliance with documentation standards. Documents arrive in two ways: PDF files with layout are uploaded directly, and structured XML (based on an industry standard) is received from another vendor's structured content platform through an API. The key design difficulty is that the two inputs locate text in completely different ways: page coordinates for PDF, and paths in the document structure for XML.

## Design: Combining Rule-based Checks and an LLM

The proofreading engine has two layers. Rules catch what can be checked mechanically (keyword matches, dictionary lookups, character counts, formatting), and an LLM judges what needs context. The LLM is called through LangChain with temperature 0 for reproducibility, and its output is forced into a schema with Pydantic.

The policy is to avoid missed errors (false negatives) by catching broadly first, then remove false positives in a later step. Every finding must come with evidence: where it is, why it is a problem, and a suggested fix. A registry manages which checks run in which pipeline, so wiring is defined in one place. Toku sees this as a lesson in not using an LLM for everything, but separating what rules can do from what needs judgement.

## Tech Stack of the Proofreading App

- Back end: Python and FastAPI, with background jobs on threads so heavy checks do not block requests.
- Document parsing: PyMuPDF for PDF text, coordinates and tables; ElementTree for XML.
- Data: PostgreSQL with SQLAlchemy and Alembic migrations; files on local storage behind an abstraction that can be swapped for cloud storage.
- Front end: Next.js (App Router), TypeScript, Tailwind CSS and shadcn/ui, with Next.js Route Handlers as a BFF (backend for frontend).
- Auth: JWT in httpOnly cookies for people using the screens, and a separate token-based machine-to-machine (M2M) authentication for system integration.
- Runtime: Docker and Docker Compose in a monorepo, first on a cloud Linux VM and, from autumn 2026, on the client's on-premises server.

This was Toku's first professional use of FastAPI, PostgreSQL and SQLAlchemy.

## Toku's Responsibilities on the Proofreading App (Until September 2026)

Until September 2026 Toku was responsible for the whole web UI, including the front end and the BFF layer: lists, input screens, result views, admin screens and authentication UI. He also built the PDF preprocessing that removes noise after text extraction, designed the integration API for structured XML and reviewed it against existing code and the external specification, and wrote the requirements, architecture, decision log and deployment documentation. He also acted as a sounding board and reviewer for the overall design.

## Key Technical Decisions on the Proofreading App

- A thin BFF layer puts the UI and API on the same origin, so no cross-origin setup is needed, and keeps authentication on the server. No business logic lives there.
- Authentication is split by caller: people get user identification, and system-to-system calls get a separate gate.
- PDF preprocessing errs on the side of never deleting real text, because missing text is worse than leftover noise in proofreading.
- Findings in XML documents are located with document paths (XPath), so the editing platform can focus the exact node.
- For PDFs without structure tags, headings are detected by treating the most common font size on a page as body text and lines in other sizes as boundaries: recovering structure from visual attributes.

## How Toku Handled Unclear Requirements on the Proofreading App

When an API change was only partly reflected in the requirements document, Toku split the work into stages: first what was already in the document, then what had been agreed in meetings once the updated document arrived. For a priority-execution field whose behaviour was not yet designed, he implemented only the contract (accept, store and echo the value back) and told the other side in advance that it had no effect yet. This kept integration testing possible without waiting for the final behaviour. He also made the list of available rules match exactly what the system accepts and can run.

## Performance and UX Lessons from the Proofreading App

- Unavoidable waiting time is designed around perceived speed: disable the controls, show progress and an estimated time. Progress bars do not make things faster, but they reduce anxiety and mistaken clicks.
- Heavy transfers are done once and reused by ID, and large payloads are streamed instead of buffered.
- One preprocessing step was secretly scanning the whole input and was very slow; limiting heavy work to the requested range fixed it.
- Before changing shared wiring, list everything affected mechanically.

## Toku's Role on the Proofreading App from September to December 2026

From late September to early December 2026 Toku's role grew from the web UI to three more areas: he became the owner of the integration API used by an external XML editor, he implemented proofreading rules in the engine, and he ran the production and test releases himself after deployment moved to the client's on-premises server. He also wrote the minutes of the regular meetings with the client and with the vendor of the integrated editor, and prepared material for the next year's estimate. Over this period (late September to early December 2026, excluding merge commits) he wrote about 60% of the project's commits, which made him its main implementer.

## The Integration API Toku Owns on the Proofreading App

The integration API is a job-based API: the external structured-XML editor sends a document, the system proofreads it in the background, and the editor polls for progress and results.

- Toku built it as a separate sub-package added next to the existing API, so the PDF proofreading path was not touched. The existing job table is reused, and the internal job states are translated into the contract's three states (processing, done, failed) only when the API responds.
- He kept it in line with the editor vendor's requirements spreadsheet as it changed: echoing back request values, progress as "done/total", job lists, an OK/NG flag (1 or 0) on every result, and replacement suggestions in a "before → list of after" form.
- His rule for the result format was "the same fields and types for every rule; only the content differs by rule". Only dictionary rules fill in replacement suggestions, and other rules return an empty list.
- Some rules check that something is present, so finding it means OK; others look for violations, so finding something means NG. He kept this direction in a table per rule type.
- Whether a rule can run on XML is decided in one place (whether the rule has an XML configuration file), so the rule list, what the API accepts and what actually runs always match, and an unsupported rule can never silently return an empty result.
- He fixed cancel and delete: a cancelled job could later be overwritten as "done" while processing continued. Cancellation is now checked inside long LLM processing (using Python's ContextVar), the result is saved only after confirming the job state can still change, and a failed cancellation check no longer brings the whole job down.

## Proofreading Rules Toku Implemented in the Engine

The client's checklist has about 75 criteria. Toku implemented XML versions of several of them:

- Keyword-based checks, and LLM-based checks such as whether plain terms are used or whether the manual describes machine stability, with prompts refined through several rounds of client review. He narrowed the LLM output to just the IDs of matching paragraphs, and made extracted text match the source exactly so the editor can highlight it.
- A new rule-based "pattern extraction" mode (for example, sentences that start with a numeral), with regular expressions and exclusions in configuration so other rules can reuse it. He chose the pattern's scope by counting matches in real data first.
- He made the reading of LLM output tolerant: unexpected ID formats, "null" strings or out-of-range numbers are treated as "no match" instead of crashing the job.

## Testing and Problem Solving on the Proofreading App (Autumn 2026)

- Fast unit tests that use neither the database nor the LLM, including 63 cases for converting engine output into the API result format (December 2026).
- A test that parses the source code (AST) to catch duplicate keys in the rule wiring table, where a later definition would silently overwrite an earlier one, and a tool that outputs function-level dependencies to check the impact of a change.
- Every bug fix came with a regression test.
- When the editor vendor reported empty results, he reproduced the request against the engine locally and showed the cause was a mismatch between the test data and the rule's target settings, not the API. When an XPath pointed at the wrong element, he isolated the cause to the engine and passed it to its owner.

