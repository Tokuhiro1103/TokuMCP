# Video Transcoder: Toku's First Cloud Project (QUT CAB432 Assignment 1)

## What the Video Transcoder Does

The Video Transcoder is a REST API service Toku built for Assignment 1 of CAB432 Cloud Computing at QUT. Users log in with JWT (an admin role can access all videos, a normal user only their own), upload videos, and convert them with ffmpeg. Transcoding options include resolution, quality (CRF), encoding preset, grayscale, blur and trimming. Files can be listed with search, filtering, sorting and pagination, and a lightweight web client uses the API.

## How the Video Transcoder Was Built and Deployed

The service uses Node.js and Express. The first prototype stored metadata in SQLite; the submitted version simplified this to a JSON file. Toku packaged it in a Docker image (Node 20 with ffmpeg), pushed it to Amazon ECR and ran it on an EC2 instance.

The assignment required showing that the server could stay above 80% CPU for more than five minutes. Toku wrote a load test that ran six parallel transcoding jobs for 420 seconds with the heaviest settings (1080p, the highest quality CRF and the slowest preset), and achieved the requirement. This project was the starting point of his cloud work, which continued with the Voicemail Audio Manager (Assignments 2 and 3) and later his own docu-cast app.
