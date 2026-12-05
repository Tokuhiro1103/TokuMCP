# Practitioner Website (hijiri-seitai.com): Toku's Second Client Website

## What the Practitioner Website Is and Its Result for the Client

The Practitioner Website is a bilingual business website for a bodywork practitioner and personal trainer, live at https://hijiri-seitai.com/. The client is the same person as BFB FIT, who had moved from Brisbane to New Zealand by the time this site was built. Toku built it alone over ten days, from 30 December 2025 to 8 January 2026 (48 commits), just before starting his freelance AI work. It has a concept section, prices, customer reviews, an FAQ, a hamburger menu, scroll animations and links for contact.

The result of this client work: the client was happy with it and reported that it helped bring in new customers. The simple design was the client's request.

## How Toku Improved on BFB FIT in the Practitioner Website

- Internationalisation: BFB FIT kept the text in a dictionary inside one component. This site has three pages and fourteen components, so Toku switched to react-i18next with separate Japanese and English JSON files (101 keys each, fully matching). Text is separated from layout, translations can be reviewed as files, and Japanese is the fallback if an English key is missing. He solved the same problem twice and changed approach the second time.
- Scroll animation: instead of adding an animation library, he wrote a 34-line hook with IntersectionObserver that fades sections in once, slightly after they enter the screen, without growing the bundle.
- Static hosting: a redirect rule sends every path to the single-page app, so opening a sub-page directly does not return 404.

The tech stack is TypeScript, React 19, Vite, Tailwind CSS and react-i18next. Things left to improve include the page title and language attribute, meta tags for sharing, and image optimisation.
