# BFB FIT: Toku's First Client Website for a Personal Trainer

## What BFB FIT Is

BFB FIT ("Brothers from Brisbane") is a bilingual (Japanese and English) one-page website Toku built for a Japanese personal trainer working in Brisbane, to help the trainer attract new clients. It has a hero image, profile, training introduction, selling points (menus, indoor and outdoor sessions, prices), an FAQ for beginners, a link to the trainer's blog, a contact form and an Instagram link. The tech stack is TypeScript, React 19, Vite, Tailwind CSS and React Router, with EmailJS for the form and GitHub Pages for hosting. Toku built it alone in about two weeks in July 2025, and it is live at https://tokuhiro1103.github.io/BFB_FIT/.

Toku took this on as a side project to gain real engineering experience. He interviewed the client, organised the requirements (who the main audience is, that first-time customers should feel safe booking, the mood the site should give) and built the site from them. It was his first TypeScript project.

## Design Decisions in BFB FIT

- No back end: a promotional site with no dynamic data. GitHub Pages hosting (deployed by GitHub Actions on every push) and EmailJS for the contact form keep the running cost at zero for a small business client.
- Instead of building a blog, the site links to the trainer's existing blog, so the client has nothing extra to maintain.
- Language switching uses a hand-written dictionary object instead of an i18n library: with one page and a few dozen strings, a library cost more than it gave, and TypeScript catches a key missing in one language.
- The form tracks submitting / success / error states, disables the button while sending to prevent double submission and shows the result in both languages.
- Serving from a GitHub Pages sub-path meant aligning three places: Vite's base, the router's basename and image paths.

Weaknesses Toku names himself: the text lives inside the component, so the client cannot edit it; the language choice is not saved; image paths are hard-coded to the repository name; the EmailJS form has no domain restriction. On his next site for the same client he changed the approach (see the Practitioner Website).
