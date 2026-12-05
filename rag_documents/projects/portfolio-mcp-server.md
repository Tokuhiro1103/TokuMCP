# Portfolio MCP Server (Toku MCP): The Server Behind Toku's Portfolio Chatbot

## What the Portfolio MCP Server Does

The Portfolio MCP Server ("Toku MCP") is an MCP (Model Context Protocol) server Toku built in Python with FastMCP so that an AI can answer questions about him. The chatbot on his portfolio site uses it: the site sends visitors' questions to Claude, and Claude calls this server's tools to look up facts about Toku before answering. He first built it in April - May 2026.

It provides tools (semantic search over documents about Toku, projects with technology and category filters, project details, skills, work history, and checking which of his skills a job description mentions), resources (profile, resume and per-project data at portfolio:// URIs), and prompt templates (interview simulation, job fit evaluation and profile summary). It runs over stdio for Claude Desktop and over Streamable HTTP for the website.

## How the Portfolio MCP Server's RAG Search Works

Documents about Toku are written in English, split at their headings so each chunk is one self-contained topic, and embedded with the multilingual model intfloat/multilingual-e5-base into ChromaDB with cosine similarity. Because the model is multilingual, Japanese questions find English documents. Following the E5 model's rules, documents are embedded with a "passage:" prefix and questions with a "query:" prefix.

Structured facts (projects, skills, work history) are kept in JSON files that the tools read directly, and a script checks that they stay consistent with the portfolio site's data. The portfolio fetches the tool definitions from the server itself (tools/list), so the server is the single source of truth for what the tools do.

## Security and Privacy in the Portfolio MCP Server

Over HTTP, every request needs a Bearer API key (compared in constant time), requests are rate-limited per client per minute, and access is logged as JSON lines. Responses pass through a filter that masks anything that looks like contact details, such as email addresses.

Since the documents are written from Toku's private notes, the build process starts with a safety check: if any document contains contact details, key-like strings or words for topics Toku has decided never to publish, the index is not built. Every build also writes out the full text of every chunk for review.

## How Toku Measured and Improved the Portfolio MCP Server's Search

In December 2026 Toku reworked the server. He first created an evaluation set of questions in English and Japanese, each with the text the correct answer must contain, and a script that measures Hit@1, Hit@3 and MRR. He also added privacy questions about topics he keeps private, which must never return sensitive content. With measurements in place, he fixed the E5 prefixes, switched to cosine similarity, rebuilt the index from scratch on each ingest, and changed chunking from fixed 700-character windows to headings. Rewriting the documents around clear headings raised Hit@1 from 0.68 to 0.84. He also made skill matching precise (whole-phrase matching with aliases instead of a misleading match percentage), stopped error messages from leaking internal details, and grew the tests from 3 to about 70.

## How the Portfolio MCP Server Started: TokuChat

The server grew out of TokuChat, a practice project Toku built in one day in March 2026: a RAG chatbot using a local LLM in LM Studio, LangChain and Chroma, with a small FastAPI API and a Next.js chat page. He started with a local model to learn the structure of RAG (split, embed, search, inject into the prompt) without API keys or costs, and told the model to answer only from the retrieved information or say it does not know.

When he rebuilt it as a public MCP server, he removed LangChain (MCP tools only need to return raw search results, so the retriever abstraction was unnecessary and dropping it made the container lighter: add abstractions only when needed), switched the embedding model from a small MiniLM model to multilingual-e5-base for better Japanese and English quality, and moved answer generation out of the server: the server only searches, and the portfolio site calls Claude. A local LLM could not run on Cloud Run anyway.

## Portfolio MCP Server: Design Plan Versus Implementation

Toku's design planned five tools; get_project_detail was added during implementation so the project list stays small and details are fetched one at a time. A summarize_toku prompt was added so profile summaries can be produced in Japanese or English. Remote access was planned with SSE, but the MCP specification replaced SSE with Streamable HTTP, so he implemented that. The concept is "Toku as an API": any MCP client, such as Claude Desktop, can connect and ask about him. Because he was worried about privacy when publishing, he chose layered protection from the start: only curated public documents, plus a filter on every response.
