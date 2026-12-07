# Toku's Work at Knowledge On Demand (AI Software Engineer)

## Toku's Freelance Role at Knowledge On Demand

Since February 2026 Toku has worked as an AI Software Engineer at Knowledge On Demand on a freelance contract, fully remote from Brisbane, Australia. Knowledge On Demand is a Japanese company that provides a platform for producing product manuals, mainly for manufacturers. Its focus is the problem that manual writing know-how depends on individual writers and that wording drifts between versions.

Toku's freelance work covers AI Proof of Concept (PoC) projects (designing the evaluation, implementing, assessing results, organising issues, proposing improvements and reporting), building RAG systems and MCP servers, front-end development, and technical research. Since autumn 2026 he has worked on two client projects in parallel: an automated proofreading web app for technical documents, and the automation of desktop publishing (DTP, 組版).

From September to December 2026 his role on both projects grew from building individual features to design, client-facing work and coordinating other developers. On the proofreading app he became the owner of the integration API, implemented proofreading rules and ran the releases; on the publishing automation he built the progress-management agent, designed and integrated the verification agent, redesigned the workflow, and presented to the client. He wrote roughly 60% and 70% of the commits on the two projects over that period.

## Toku's First AI Proof of Concept: A Local Multimodal RAG System

Toku's first assignment at Knowledge On Demand (February 2026) was a RAG (retrieval-augmented generation) system that runs entirely on a local machine. He built it with LM Studio, the gemma-3-4b model and LangChain, with Chroma as the vector store and a multilingual sentence-transformers embedding model. It reads PDF, text and Markdown files.

For images inside PDFs, Toku added OCR with Tesseract and automatic image captions with BLIP, so that image content is embedded and searched together with the text, and used CLIP to detect duplicate images. He exposed the system through FastAPI endpoints (text queries and image queries) so other computers on the same LAN could use it.

## How Toku's RAG Design Comparison Led Him to MCP

While building the local RAG, Toku compared two architectures. In the first, clients call his own RAG API, which then calls the local LLM. In the second, the LLM server is the gateway and calls the RAG as a tool. He compared them for extensibility, since new features might be added later. Treating retrieval as a tool that the LLM calls is the idea behind the Model Context Protocol (MCP), and this comparison led directly to his interest in MCP and to building his own MCP server for his portfolio.

## Toku's MCP Server Verification for InDesign and Trados

In March 2026 Toku verified whether MCP servers that automate Adobe InDesign and the translation tool Trados were practical for a manual writing and translation workflow. Another team member had built the servers on their own machine, and Toku received only the files and had to make them run in his environment, rewriting the MCP client configuration to fit his directory layout. He tested three servers (two for InDesign, one for Trados), and created a test translation memory in Trados himself to check the export behaviour. This was the project where he first studied MCP from the ground up.

## Toku's Technical Research on LangChain and LangGraph Use Cases

As technical research for the company, Toku investigated two questions: are there real cases of using LangChain for AI-assisted coding, and of using RAG for writing SQL? He studied examples such as an open-source coding agent built with LangGraph (manager, planner, programmer and reviewer roles), text-to-SQL with RAG on AWS, and an internal SQL assistant at a large tech company. For each example he checked whether a primary source actually confirmed that RAG or LangChain was used, rather than trusting summaries.

## Toku's Confluence Maintenance and Debugging Work

Toku also worked on Confluence (Atlassian) related tasks. He set up a Confluence plugin development environment with the Atlassian SDK, Java, Maven and PostgreSQL, and maintained an HTML template for a Confluence app, upgrading jQuery from 1.12 to 3.7.1 and investigating the bugs that followed.

He debugged the version-history search mode of a CQL search tool and fixed endpoint compatibility with a gateway proxy. When draw.io diagrams were displayed incorrectly, he analysed the browser's Network tab and identified the cause as a revision mismatch.

## Toku's Technical Validation of Sakana AI's Doc-to-LoRA

In April and May 2026 Toku was asked to validate Doc-to-LoRA, a technique from Sakana AI that turns a document into LoRA weights so a model can answer from it without the text in the prompt. He worked on a company GPU machine over remote desktop, with WSL, Docker and uv, loaded pretrained models from Hugging Face, and compared Gemma and Llama as base models. He ran into CUDA out-of-memory errors and worked around them.

He then compared Doc-to-LoRA's answers with Claude's answers to the same questions about the product's features. Before starting, he researched LoRA, fine-tuning, context distillation, KV caching and supervised fine-tuning, and wrote an internal explainer document on them.
