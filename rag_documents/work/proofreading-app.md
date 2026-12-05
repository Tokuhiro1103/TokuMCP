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
- Runtime: Docker and Docker Compose on a cloud Linux VM, in a monorepo.

This was Toku's first professional use of FastAPI, PostgreSQL and SQLAlchemy.

## Toku's Responsibilities on the Proofreading App

Toku is responsible for the whole web UI, including the front end and the BFF layer: lists, input screens, result views, admin screens and authentication UI. He also built the PDF preprocessing that removes noise after text extraction, designed the integration API for structured XML and reviewed it against existing code and the external specification, and wrote the requirements, architecture, decision log and deployment documentation. He also acts as a sounding board and reviewer for the overall design.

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
