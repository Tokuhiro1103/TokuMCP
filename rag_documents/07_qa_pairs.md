# Frequently Asked Questions about Toku

## Who is Toku?

Toku Sakemi is a software engineer from Osaka, Japan, based in Brisbane, Australia. He moved into software after working in sales and customer experience in Japan, completed a Master of Information Technology (Computer Science) at QUT in 2025, and has worked as a freelance AI software engineer since February 2026.

## What does Toku do now? (Toku's Current Job)

Since February 2026 Toku has worked as a freelance AI software engineer for Knowledge On Demand, on two client projects in parallel: an automated proofreading web app for technical documents (rules plus an LLM, Next.js and FastAPI) and the automation of a desktop publishing application. He has also built proofs of concept with local RAG and verified MCP servers there.

## What experience does Toku have with AI?

At work: RAG proofs of concept with local LLMs, MCP server verification, an LLM-based proofreading system and research on new AI techniques. In his own projects: the Portfolio MCP Server (RAG with ChromaDB and multilingual embeddings, with measured retrieval quality), this site's Claude chatbot, docu-cast (summaries with Amazon Bedrock and speech with Polly) and a Claude-based job description analyser. At QUT: machine learning research on breath-sound authentication.

## What are Toku's strongest areas?

Front end with React, Next.js and TypeScript is his original and strongest area; on top of that he now has practical AI experience (RAG, LLM apps, MCP) and full-stack and AWS cloud experience. Outside technology, his strengths are researching and building in unfamiliar areas, explaining technical things to non-technical people, and turning vague requests into clear requirements.

## Which project did Toku put the most effort into?

Toku says the project he put the most effort into is the Music Playlist full-stack app ("API Development" on his portfolio), built in QUT IFN666 in three stages: a REST API with Express and MongoDB, a React web client, and a React Native mobile app with push notifications, shake-to-create playlists, swipe and drag gestures and sharing. He felt IFN666 was the most practical course of his degree and found building the app genuinely interesting, and he received a 7, the highest grade.

## What has Toku built recently in his own time? (最近の個人開発)

In October 2026 Toku built two personal poker study apps with Next.js 16, TypeScript and PostgreSQL. Poker Hand Range Notes (Range Notes, レンジノート) records pre-flop ranges on a 13×13 grid and compares a reference range with his own, hand by hand, with a combo-weighted match rate; it has about 100 automated tests. The Power Number Trainer (パワーナンバー暗記アプリ) drills push-or-fold decisions with five quiz formats, spaced repetition and step-by-step explanations. Both were built with an AI coding assistant, with Toku owning the specification and checks.

## What kind of design work does Toku do at work? (業務での設計)

In autumn 2026 Toku designed and built a progress-management agent for the publishing automation project in an event-sourcing style: it reads another agent's append-only event log, builds its state with rules, keeps tamper-proof audit records and can rebuild its state at any time. He designed the verification agent so that collecting facts and judging them (as pure functions) are separate. On the proofreading app he designed the integration API so the rule list, what is accepted and what runs always match, kept the result format the same for every rule, and made job cancellation safe against races.

## How does Toku use AI in development? (AI を使った開発)

Toku develops with AI coding assistants such as Claude Code, and nearly all of his recent work commits are co-authored with AI. He gives implementation and investigation to the AI, and keeps the specification, scope, final decisions and verification himself. He writes structured instructions (background, assumptions, what not to do, tests, report), moves in small steps checking the plan and diff each time, asks about anything he does not understand, and checks results on real screens and data.

## How has Toku's role changed in his current job? (役割の変化)

Toku started at Knowledge On Demand in February 2026 building individual features, such as the web UI of the proofreading app. From September to December 2026 his role grew to owning an integration API, implementing proofreading rules, running releases, designing whole agents and workflows, writing change instructions for other developers, and presenting to the client with reports and minutes. Over that period he wrote roughly 60% and 70% of the commits on his two projects.

## Does Toku have cloud experience?

Yes, mainly AWS. He learned it in the QUT Cloud Computing course (EC2, ECS, S3, DynamoDB, Cognito, SQS and more, with Terraform), then built docu-cast alone with ECS Fargate, SQS, Lambda, CloudFront, Bedrock and Terraform, and passed AWS Solutions Architect - Associate in November 2026. He also deployed his MCP server to Google Cloud Run.

## Has Toku worked in a team?

Yes: a QUT industry project with GravityFit where he owned the Bluetooth connection and built a sensor simulator when the hardware was late, two hackathons (My Future and JARVIS) as a front-end developer, a pair project on AWS (Voicemail Audio Manager), and client work in his sales and freelance jobs. He also mentored junior staff at DMM Boost.

## Why did Toku become a software engineer?

While selling machinery at Ishida he handled technical topics and felt he needed real technical knowledge, and through product development he found he had an aptitude for requirements definition. He took a Java course in 2022 and then studied computer science at QUT, starting with no IT degree.

## Why did Toku choose Australia and QUT?

He believed people who combine IT skills, English and an international outlook are rare and in demand, and QUT is strong in IT with practical, industry-focused programmes that accept students from other fields. He also wanted to study with people from diverse backgrounds, and Brisbane's warm climate seemed a good place to study.

## Can Toku work in English?

Yes. He holds IELTS Academic 6.5 (December 2025), completed his two-year master's in English, worked in an English-speaking team with an industry partner, and uses English at work. His native language is Japanese.

## Does Toku have certifications?

Toku passed AWS Certified Solutions Architect - Associate (SAA-C03) in November 2026. He also holds IELTS Academic 6.5.

## What does Toku do outside work?

He plays guitar (Japanese rock), plays poker tournaments in Brisbane (he once finished second), does cosplay, plays Genshin Impact, enjoys puns and improv comedy, and writes on note about studying abroad and IT.

## Is this chatbot multilingual?

Yes, this chatbot about Toku supports Japanese and English queries. The documents are written in English, and a multilingual embedding model finds them for questions in either language.
