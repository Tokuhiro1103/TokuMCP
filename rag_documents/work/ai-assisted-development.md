# How Toku Uses AI in Development (AI-Assisted Development)

## Toku's Division of Work with AI Coding Assistants

Toku develops with AI coding assistants such as Claude Code, both at work and in personal projects. In his freelance projects from September to December 2026, nearly all of his commits were co-authored with an AI assistant, and so were the main commits of his personal apps Range Notes and the Power Number Trainer.

His rule is a clear division of work: implementation and investigation go to the AI, while the specification, the scope, final decisions and verification stay with him.

- The AI does: implementing from a design or instructions, writing tests, investigating existing code (where something happens and why), reproducing bugs with real data, and drafting procedures, reports, pull request descriptions and messages.
- Toku keeps: what to build and what not to build, priorities, the boundaries of each person's area (he does not let the AI change a colleague's code), the wording of LLM prompts in the product, the branch and pull request route and merges, production and release operations, checking the result on real screens and data, and how things are explained to the client and the team.

## How Toku Gives Instructions to an AI Assistant

- He writes instructions in a fixed shape: background, working assumptions (such as the branch rules), what to implement, what must not be done, how to test, and what to report afterwards.
- He moves in small steps and stops to check each one: he asks for the plan and the diff first, looks at which files changed, and only then says to continue.
- He asks about anything he does not understand on the spot ("why?", "how does this work?"), so that he can explain every change to reviewers and colleagues himself.
- For production work, he asks the AI for the procedure, runs it himself, and pastes the output back for checking.
- He sometimes has a second AI review documents and brings its comments back for fixes.

## How Toku Verifies AI Output

- He checks the result on real screens and real data, for example comparing a count he worked out in advance with the count in the output. Most UI bugs in the publishing project were found by his own checks on a real machine.
- He narrows the scope when the AI proposes too much ("that is not needed", "keep that part").
- Examples where he did not accept the AI's direction: he stopped a pull request that skipped the team's agreed route and sent it back through the integration branch; he showed with a screenshot that a display the AI said was fixed was still broken; he questioned whether a character range used to detect Japanese text was correct; and he allowed a timeout change only as a clearly reversible, temporary fix.
- In the publishing project, every changed block carried a comment with the task ID, date and reason, so each line could be traced to a decision.

## Why Toku Works with AI This Way

Toku sees AI as a fast implementer and researcher, but the responsibility for what ships stays with the engineer. Keeping the specification, scope and verification himself lets him move quickly without losing the ability to explain and defend every change. This is the same approach he used to build this portfolio and its MCP server.
