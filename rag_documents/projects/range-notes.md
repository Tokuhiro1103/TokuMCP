# Poker Hand Range Notes (Range Notes): Toku's Poker Pre-flop Range Manager (Personal Project)

## What Range Notes Is

Poker Hand Range Notes (Range Notes, レンジノート) is a personal web app Toku built in October 2026, over about one week, to study poker. It records pre-flop hand ranges on the standard 13×13 hand grid and compares a reference range (for example a GTO chart) with his own range, hand by hand. He built it to have his own study tool instead of relying on paid range viewers, and to see exactly where his ranges differ from the reference. It is a single-user app used for review away from the table, never during play.

Toku wrote a requirements document first and implemented the app from it, updating the document as the design changed.

## Features of Range Notes

- Situations: each range belongs to a situation built from the game type (tournament or cash), table size (6, 8 or 9 players), his position, the action (raise first in, facing an open, a 3-bet, a 4-bet or an all-in), the opponent's position, any players who called in between (multi-way pots), the stack depth in big blinds, and antes.
- Range editor: pick an action and a frequency as a "brush" and paint cells by tapping or dragging. Frequencies go down to 0.1%, with presets such as 25%, 33.3%, 50% and 75%; the rest of each hand is automatically a fold. Raises can be stored per bet size. Undo and redo cover up to 100 steps, and there are keyboard shortcuts on PC.
- Range view: each cell is coloured in bands by action frequency, with totals and combo counts per action. You can step between ranges for the same situation at different stack depths.
- Comparison: three grids side by side (reference, his own, and the difference). Each difference is marked as too much (+), too little (−) or a different action (≠), and graded as a match, a small gap (under 25%) or a large gap. A list of differing hands can be sorted by size of the gap, and there is an overall match rate weighted by the number of combos.
- Copying ranges between situations, and JSON export and import with validation.

## Technology Behind Range Notes

- TypeScript with Next.js 16 (App Router) and React 19. All server-side work goes through Server Actions, so there is no separate API server.
- Tailwind CSS 4 and Radix UI (unstyled components, so the app could have its own design).
- Zustand for the editor state and undo/redo, and Zod for validating input and imported files.
- Drizzle ORM with PostgreSQL: Docker locally, and designed for Vercel with Neon (serverless PostgreSQL) in production.
- Its own simple authentication for a single user, with security headers such as a Content Security Policy.
- Tests in three layers: unit tests and database integration tests with Vitest, and end-to-end tests with Playwright against a production build, about 100 in total (October 2026).

## Design Decisions in Range Notes

- Frequencies are stored as integers in units of 0.1% (0 to 1000 per hand), which removes floating-point rounding errors.
- Hands that are 100% fold are not stored at all; a missing hand means fold. Saving a range replaces its cells in one transaction, since there are at most 169 rows.
- Impossible situations cannot be entered: the app simulates the order of action at the table and only offers valid choices in the form.
- Multi-way pots are modelled precisely: each caller records which action they called (a limp, an open, a 3-bet and so on), so spots such as squeezes can be represented.
- Undo and redo are stored as a history of differences (before and after) per tap or drag, and the app knows whether there are unsaved changes and warns before leaving.
- The poker logic (hands, frequencies, comparison and situation rules) is kept separate from the UI as pure functions, so it can be tested on its own.
- On phones, only the grid captures touch for painting, so the rest of the page still scrolls; Pointer Events make dragging work the same with a mouse or a finger. On a wide screen the three comparison grids sit side by side, and on a phone they become tabs.
- The look is his own: the 13×13 grid is the standard notation in poker, but the layout and colours do not copy existing tools, and differences are shown with marks and numbers as well as colour. Reference ranges are entered by hand; the app has no scraping or sharing features, out of respect for the terms of commercial tools.

## What Toku Learned from Range Notes

Toku practised writing the requirements first and keeping them in step with the code, Next.js 16 Server Actions and route groups, data representations that avoid whole classes of bugs, undo/redo as a history of differences, drag painting that works on both PC and phone, database migrations with Drizzle (including moving data when a design changed), and testing logic separately from the database and the browser. He developed it together with an AI coding assistant (Claude), keeping the specification, scope and final checks for himself.
