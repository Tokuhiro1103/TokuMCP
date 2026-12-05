# This Portfolio Site: Toku's Next.js Portfolio with an AI Chatbot

## What This Portfolio Site Is

This portfolio site is Toku's current personal site, built with Next.js (App Router), TypeScript and Tailwind CSS. It has a profile, career and skills sections, a timeline of his life with photos ("My History"), an archive of projects with a detail page for each, a contact form, and an AI chatbot at /chat. The chatbot sends visitors' questions to Claude, and Claude looks up facts about Toku through his own MCP server (the Portfolio MCP Server) before answering.

Toku planned the new portfolio and the AI chatbot together in March 2026, when he felt his engineering experience had grown enough to deserve a new portfolio. He first studied many published portfolios of engineers, including Japanese ones.

## How the Design of This Portfolio Site Was Chosen

The first direction was a Japanese-style RPG theme (scrolls, ukiyo-e colours, quest logs). In May 2026 Toku decided the content was good but the design should start over, and reset it. He then generated several designs with Google Stitch, an AI design tool he chose after comparing it with Uizard, Visily and Penpot, and picked a cyberpunk "system interface" look: a dark base with neon cyan accents and game-like UI parts such as status panels, a quest log, skill calibration bars and a project archive. The goal of telling his personality and story moved into the life timeline and the chatbot.

## The December 2026 Update of This Portfolio Site

In December 2026 Toku updated the site and the MCP server together. He refactored the site (cleaned up unused files and compressed images from 37 MB to about 10 MB, unified animation components, separated data from UI, replaced 15 hand-written project pages with one template driven by data files, split the chat API and page by responsibility, renamed project URLs with permanent redirects), fixed security issues (trusting only the right client IP header for rate limiting, constant-time key comparison), stopped the chat from retrying requests that cannot succeed, kept project data consistent with the MCP server through a checking script, and made the site fetch tool definitions from the MCP server. He planned to move hosting to Vercel's free tier with the MCP server on Cloud Run, to keep costs low.
