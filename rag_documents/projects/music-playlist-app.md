# API Development (Music Playlist Full-stack App): Toku's QUT IFN666 Project

## What the Music Playlist App Is

The Music Playlist app ("API Development" on Toku's portfolio) is a full-stack project from IFN666 Web and Mobile App Development at QUT, built by Toku in three steps:

- Assignment 1: a basic REST API with Express and in-memory data.
- Assignment 2: a full-stack app with an Express + MongoDB (Mongoose) back end and a React web client, deployed on a VPS behind Caddy.
- Assignment 3: a React Native (Expo) mobile app that uses the same API.

Users register and log in with JWT, then create, edit and delete playlists, and browse artists and songs.

Toku says this is the project he put the most effort into: IFN666 felt like the most practical course of his degree, he enjoyed building the app, and he received a 7, the highest grade.

## Back End and Web Client of the Music Playlist App

The back end uses Express with Mongoose models for playlists, songs, artists and users. Passwords are hashed with bcrypt, input is validated with express-validator, Helmet sets security headers, and express-rate-limit allows 100 requests a minute. Lists are paginated with page links in the HTTP Link header, and the owner of a playlist always comes from the JWT, never from the request body.

The web client uses React 19, Vite, Mantine UI and React Router. Toku added rate limiting on both sides for different reasons: the server limit stops abusive traffic, and debouncing in the client prevents accidental double clicks.

## Mobile Features of the Music Playlist App (React Native)

The mobile app uses React Navigation (stack and bottom tabs) and stores the JWT in AsyncStorage. Extra features include: a push notification when a playlist is created; shaking the phone to create a playlist of five random songs (detected with the accelerometer, with the cooldown raised from 1.5 to 4 seconds after too many false detections); swipe to delete and drag to reorder playlists, with swiping disabled while dragging to avoid gesture conflicts; and sharing a playlist with the system share sheet. Toku used useRef for the shake timestamp so updating it does not re-render and re-register the sensor listener.

This project gave Toku the React foundations (component structure, hooks, the JWT flow on both server and client) that he later carried into TypeScript and Next.js.
