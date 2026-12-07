# How Toku Works

## How Toku Turns Vague Requests into Requirements

Toku first reads the real things: existing code, real sample data and the upstream specification. Then, instead of asking open questions, he presents options and asks the client to choose, which gets decisions faster and more accurately. For a document request, he agrees on the structure, level of detail, audience and what will not be written before writing anything. When requirements change, he lists the impact and updates the documents to match the implementation.

## When Toku Asks and When He Decides Himself

Toku always checks before decisions that are costly to undo, depend on someone outside the team, or cannot be reversed, such as authentication methods, repository structure, database design and scope. He decides small, reversible things himself (wording, formatting, implementation details) and shows them afterwards. Another test he uses: if someone else will have to explain a change later, such as anything that changes behaviour, he proposes it rather than deciding.

## How Toku Plans and Estimates Work

Toku splits large requests into work packages that can be started independently, and marks dependencies and files that would conflict. He has noticed that documentation work usually goes as planned, while environment work (version control, deployment, file locks, line endings) takes longer than expected, so he adds buffer there. For work that depends on someone else's application, he estimates by the number of round trips, at least two, rather than by technical difficulty. He prioritises by "is this blocking someone else?".

## How Toku Investigates and Verifies

Toku checks primary sources and real data before writing anything down, and treats indirect clues such as file names or authors only as hints. Before answering whether a feature can do something, he checks the current code himself. Before running a PoC, he defines what result would prove it usable. He separates "implemented" from "verified" when he reports, and states in advance what a test method can and cannot prove.

## How Toku Handles Quality and Documentation

Toku renders and looks at every generated document or screen, and checks for regressions when adding features. He records the reasons for decisions, including why a limit or threshold has its value, because the value can be read from the code but the reason is lost. He makes clear which source is authoritative when documents disagree, checks reference documents against the implementation mechanically, and writes explicitly what does not exist, because clients assume missing things exist. Secrets go only in environment variables, and he confirms by searching the whole repository that none leaked.

## How Toku Uses AI in Development

Toku uses AI as a sounding board and reviewer, but keeps judgement and verification for himself. He gives the AI the real code or data, asks it for options and makes the decision himself, always verifies the output, prevents irreversible actions or work outside the scope, and records decisions with their reasons. In short, implementation and investigation go to the AI, while the specification, scope, final decisions and verification stay with him (see "How Toku Uses AI in Development" for details).
