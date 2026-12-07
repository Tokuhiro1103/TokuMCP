# Power Number Trainer: Toku's Poker Push-or-Fold Study App (Personal Project)

## What the Power Number Trainer Is

The Power Number Trainer (パワーナンバー暗記アプリ) is a personal web app Toku built in October 2026 to practise push-or-fold decisions in poker tournaments. A "power number" chart gives each starting hand a number; when the stack is short and everyone before you has folded, you go all-in if the hand's number is at least a threshold calculated from your stack and the number of players behind you. The app helps him memorise his chart and make that decision quickly. Its tagline is "オールインの判断を、表の暗記で素早く" (fast all-in decisions by memorising the chart). It is a single-user study tool and does not ship any chart values: he enters his own.

The calculation it trains: the M value is the stack in big blinds divided by 1.5 (or by 2.5 with antes), rounded down, and the threshold is M multiplied by the number of players behind, including the blinds. A tie goes to all-in.

## Features of the Power Number Trainer

- Chart editor: enter values on a 13×13 hand grid (Enter moves to the next hand) and set colour bands for ranges of values.
- Memorise mode: view the coloured chart, or use flashcards that hide the numbers, filtered by hand group (pairs, suited, offsuit, connectors and so on). A threshold slider highlights every hand that can go all-in, and each hand can have its own memory note.
- Quiz with five formats: guess the number, calculate M, a realistic push-or-fold spot with a table diagram, find the weakest hand that can go all-in, and select every hand that can go all-in. There is an optional countdown timer, and after each answer the app explains the calculation step by step.
- Review of recent mistakes, and statistics: streaks, a per-hand accuracy heat map, and charts of accuracy and answer time over the last 60 days.
- A quick-reference mode that shows the M value, threshold and all-in hands for any stack and table.

## Technology Behind the Power Number Trainer

- TypeScript with Next.js 16 (App Router, Server Components and Server Actions) and React 19.
- Tailwind CSS v4 with a dark, minimal theme and small shared UI components.
- PostgreSQL: Docker locally and Neon (serverless PostgreSQL) in production.
- Its own login for a single user, and hand-made SVG charts and table diagrams instead of a chart library.

## Design Decisions in the Power Number Trainer

- Learning design: spaced repetition per hand (the next review moves out 1, 3, 7, 14 and then 30 days after correct answers), hands that are due are asked first, and a missed hand comes back three questions later.
- The realistic quiz favours hard questions: it generates many candidates and usually picks the one closest to the threshold, including exact ties.
- Explanations are generated from the numbers, for example "15bb ÷ 1.5 = 10 → M=10, 3 players behind: 10 × 3 = 30 … so fold".
- One database layer covers both environments: the same query and transaction functions work with Neon's serverless HTTP driver in production and a normal connection pool locally.
- Every Server Action checks the login and validates its input on the server (allowed hand names, value ranges and text length), rather than trusting the browser.
- Study days and review dates are counted in Japan time.
- Mobile-friendly: the 13×13 chart scales to narrow screens, number inputs open the numeric keyboard on phones, and the text colour on each cell is chosen automatically from the background brightness.

## What Toku Learned from the Power Number Trainer

Toku practised the split between Server Components and Client Components in Next.js 16, Server Actions with pending states, PostgreSQL queries for learning data (for example finding mistakes that have not been answered correctly since), switching database drivers behind one interface, drawing charts with SVG, fixing a hydration mismatch so the server and browser render the same text, and designing practice logic such as spaced repetition. He built it with an AI coding assistant (Claude), first getting all the features working and then redoing the UI, in a short time.
