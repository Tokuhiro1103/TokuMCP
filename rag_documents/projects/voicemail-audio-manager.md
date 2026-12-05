# Voicemail Audio Manager: Toku's Pair Project on AWS (QUT CAB432 Assignments 2 and 3)

## What the Voicemail Audio Manager Does

The Voicemail Audio Manager is a cloud application built for Assignments 2 and 3 of CAB432 Cloud Computing at QUT. Users upload voicemail audio through a REST API; the app converts it to MP3 with ffmpeg, generates waveform and spectrogram images, tracks processing status and metadata, and sends progress updates to the client.

This was pair work: Toku was responsible for the application code, and his partner for the infrastructure provisioning. The university AWS account did not allow changes to IAM, which was a constraint on the design.

## Toku's Part of the Voicemail Audio Manager (Assignment 2)

Toku implemented the application side of the AWS integration: sign-up, confirmation and login with Amazon Cognito and JWT-protected routes, uploads with S3 presigned URLs, metadata and status in DynamoDB, progress updates with Server-Sent Events (SSE) that resume after reconnecting, a stateless design with no writes to local disk (temporary files only in /tmp, recoverable from S3), caching of message lists in ElastiCache (Memcached) with invalidation on upload, processing and deletion, and running the process with pm2. Settings were in SSM Parameter Store and secrets in Secrets Manager, with a Route 53 subdomain.

## Microservices Version of the Voicemail Audio Manager (Assignment 3)

In Assignment 3 the app became microservices on ECS Fargate: an API service and a processor service for the CPU-heavy ffmpeg work, behind an Application Load Balancer with HTTPS and path-based routing (processing and progress requests go to the processor). The processor scales between one and three tasks, targeting 70% CPU. Background jobs are received from Amazon SQS with long polling (up to three messages, 20-second wait, two-minute visibility timeout); failed messages return to the queue and go to a dead-letter queue after the retry limit. Lambda handles background tasks and triggers, CloudWatch handles logging, and part of the infrastructure is managed with Terraform.

Toku later rebuilt these ideas on his own, with more services and everything in Terraform, in his docu-cast project.
