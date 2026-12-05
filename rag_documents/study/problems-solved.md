# Technical Problems Toku Solved and What He Learned

## Deploying the MCP Server to Cloud Run: 421 Invalid Host and Missing Data

When Toku first deployed his MCP server to Google Cloud Run, it worked locally but returned 421 Invalid Host in production. FastMCP checks the Host header against localhost as protection against DNS rebinding, and the Cloud Run domain was not allowed. He fixed it at the time by rewriting the Host header in middleware; the cleaner option is to configure the allowed hosts. His lesson: MCP transports include protections that assume local use, so when publishing remotely, check Host and Origin validation first.

In the container, RAG search also returned nothing, because the vector store was git-ignored and never existed in the image. He made the Docker build run the ingest script to generate it. Lesson: when you ignore a generated file, decide at the same time where in the build it is regenerated. He also learned that Streamable HTTP needs a session (initialize first, then reuse the mcp-session-id), so a single curl request cannot list the tools.

## Bluetooth Problems in the TPro Project

In the TPro project the real sensor's characteristics did not match the UUIDs in the specification. The app listed all characteristics and fell back step by step: exact UUID, partial match, then properties (write and notify). Toku's lesson: hardware may not match its specification, choosing by properties is more robust than hard-coded UUIDs, but too many fallbacks hide why something works, so the real configuration should be confirmed and fixed. Background Bluetooth was also not working because the setting existed only in a backup Info.plist and never reached the build; "configured" and "actually effective" are different, so check the built output.

## Data and API Problems Toku Solved

- Research: a stratified train/test split failed after filtering data to one condition, because some participants had only one sample left. He dropped classes below a minimum count, first in a throwaway script, then as a reusable option the second time it was needed. Lesson: after slicing data, count it again.
- Job Application Tracker: the API returned 500 because entities referenced each other in a cycle during JSON serialisation. Ignoring cycles fixed it quickly but made the JSON shape unpredictable, so he returned DTOs instead, which also keeps fields such as password hashes out of responses. Lesson: separate the quick fix from the real fix and be able to explain why.
- My Future: a Cookie header set manually on fetch is not sent by browsers; tokens should go in the Authorization header.
