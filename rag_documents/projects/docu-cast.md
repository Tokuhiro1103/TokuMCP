# docu-cast: Toku's AWS Microservices App That Turns Documents into Podcast-style Audio

## What docu-cast Is

docu-cast is a personal project Toku completed in August 2026. A user uploads a PDF or submits the URL of a web article, and the app produces a summary and a podcast-style audio reading of it. Summaries are generated with Amazon Bedrock (Claude Haiku 4.5), about 300 Japanese characters or 150 English words, and the audio is synthesised with Amazon Polly neural voices.

The app has a library screen with search, sorting and live status updates, a detail screen that plays the audio and remembers the playback position, sign-up and login with Amazon Cognito, and a Japanese / English UI switch. It is not running publicly: Toku deleted all AWS resources after verifying it, to keep costs at zero.

## Why Toku Built docu-cast

The goal was not the app itself. Toku wanted to rebuild, alone and on a more practical subject, the AWS services he had used in the CAB432 Cloud Computing course at QUT, where he had worked in a pair, and to make that understanding his own. He followed real-world steps: requirements definition, basic design and detailed design before implementation, and wrote architecture decision records, a learning log, cost records and a code review. He built it in about five and a half weeks (July - August 2026).

## docu-cast Architecture

The front end, the synchronous API and the heavy asynchronous processing are separate services:

- CloudFront serves everything from one distribution with path-based routing: the static Next.js front end from S3, audio files from S3 through Origin Access Control, and the API through an Application Load Balancer.
- The API service (authentication, CRUD, presigned URL issuing) and the Worker service (extract text -> summarise -> synthesise speech) run as separate containers on ECS Fargate, connected by an SQS queue with a dead-letter queue.
- Three Lambda functions do event-driven glue work: one enqueues a job when a PDF upload to S3 completes, one marks jobs as failed from the dead-letter queue, and one cleans up old failed jobs every day via EventBridge.
- Data lives in DynamoDB (four on-demand tables), playback positions are cached in ElastiCache (Valkey) with a write-behind pattern, secrets in Secrets Manager and settings in Parameter Store.

The front end is Next.js (App Router, static export), TypeScript and shadcn/ui; the back end is Express and TypeScript in npm workspaces (api, worker, shared types).

## docu-cast Design Decisions

- Cognito: a managed AWS sign-in service. Toku created a confidential client and a public client for the browser, and one API middleware accepts tokens from both.
- Presigned URLs: the browser uploads PDFs straight to S3, so file bytes never pass through the API server, and the API only needs permission to sign uploads (least privilege).
- ECS Fargate rather than Lambda or EC2: the API and the worker run continuously, and Fargate scales by task without managing servers.
- No API Gateway: ALB plus CloudFront path routing were enough for an internal authenticated API at this scale.
- Auto scaling on SQS queue depth, not CPU: the worker mostly waits for Bedrock and Polly, so CPU stays near 0% even under load.
- The Lambda-to-API call is signed with HMAC-SHA256 over the raw request body and compared in constant time.
- Other users' resources return 404, not 403, so the API does not reveal that they exist.

## docu-cast Infrastructure as Code with Terraform

Toku deliberately built the resources by hand in the AWS console first, to understand them, and then brought them into Terraform. In the end all 106 resources were imported with declarative import blocks, and terraform plan showed no changes. The import uncovered two real configuration drifts: a security group reference changed by an editing mistake, and an auth flow enabled only in the console and missing from code. He also recovered the code of console-created Lambda functions into files. The modules are network, storage, cache, identity, secrets, messaging, lambda, compute and cdn.

## docu-cast Costs and Lessons

Toku compared his cost estimate with actual billing. A simple per-time estimate came out about 34% higher than the real Cost Explorer figures, confirming that such estimates err on the safe side. He also found that avoiding a NAT Gateway by giving ECS tasks public IPs had quietly created a different charge for public IPv4 addresses: avoiding one cost had created another.

Known limitations he recorded honestly: no CI/CD (deployment was manual, since the resources were meant to be deleted), language auto-detection not implemented, a dead authentication route left after switching to direct Cognito sign-in, and the worker pipeline not being idempotent. WAF, private subnets and audit logging were left out for cost and would be needed for production.
