# JARVIS: Toku's AI Student Assistant from a QUT Hackathon (Front End)

## What JARVIS Is

J.A.R.V.I.S. ("Just A Rather Very Intelligent System") is an agent-style AI assistant for QUT students, built at the QUT AI/ML Club hackathon over about two days, 10-12 April 2026. The idea: students juggle Canvas for assignments, a separate timetable app and separate reminders, and no single system knows who they are and what they need now. It had four features: a Scheduling Agent that reads the QUT timetable and Canvas calendar feeds, detects clashes and sends reminders; an Assignment Tracker that warns 7, 3 and 1 days before deadlines; Meal Buddy, an AI social dining feature that matches students to eat together; and an International Student Guide for students new to Brisbane.

## Toku's Role in the JARVIS Team

The team had five members from different countries, with roles such as AI architect, AI engineers and a design engineer. Toku was the front-end developer. He built every screen of the Meal Buddy feature (welcome onboarding, dining preferences, availability, discovering places and match details: about 1,600 lines in React), and worked with teammates on the idea and requirements of the social dining matcher. He also merged ten pull requests during integration.

To be precise about his part: the API connection and the voice features were built by teammates, and his Meal Buddy screens were a prototype that was rewritten to connect to the back end when the branches were merged. The team's AI work included voice conversation with the OpenAI Realtime API over WebRTC (the back end only issues short-lived tokens, so the API key never reaches the browser) and an always-on wake word using the Web Speech API.

## Front-end Design in JARVIS: Synchronised Preferences State

Toku's screens were built with React 19, Vite, Tailwind CSS 4 and React Router. The designs were generated with Google Stitch, and his job was to turn them into React components with real state management rather than pasting the generated HTML.

The interesting problem: the onboarding screen and the preferences screen handled the same food preferences in different forms (display labels on one, internal ids on the other). If a choice on one screen did not appear on the other, users would have to set it twice. Toku used React Context with useReducer so that a change from either screen updates both representations. The budget works the same way: the 0-100 slider and the budget / value / premium levels convert both ways, so the state is consistent whichever control the user touches. Updates go through a Set to avoid duplicates, actions are wrapped in useCallback and the context value in useMemo to avoid unnecessary re-renders, and using the hook outside its provider throws a clear error. He judged that Context and useReducer were enough at this size, without a state library.

## What Toku Learned from the JARVIS Hackathon

The team had a written branch strategy: one branch per member, no direct pushes to main, at least one review per pull request and Conventional Commits. Separate branches made parallel work easy, but integration piled up on the morning of the final day, the final build ended up on a separate integration branch, and individual commit history was lost. Toku sees this as a trade-off between easy parallel work and postponed integration cost; next time he would merge small pieces into main early and often. JARVIS was his second hackathon, after My Future in 2025.
