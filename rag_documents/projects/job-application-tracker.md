# Job Application Tracker: Toku's .NET and React Full-stack App with an AI Service

## What the Job Application Tracker Is

The Job Application Tracker (a career CRM) is a personal full-stack project Toku built in May 2026 to manage job applications, companies and technology tags. The back end is ASP.NET Core 9 with Entity Framework Core and SQL Server, with JWT authentication and BCrypt password hashing; the front end is React with TypeScript; everything runs in Docker. A separate Python FastAPI microservice sends a job description to Claude and gets back a summary and technology tags as JSON. Toku chose the Microsoft stack (.NET, SQL Server, Azure) because it appears often in job postings in both Australia and Japan, and he wanted to show practical full-stack ability with it.

He wrote a requirements document first and developed two versions in parallel: a quick prototype and a cleaner main version following the document (Controller, Service and DbContext layers, DTOs, typed settings). The prototype went further: it gained notes, the AI feature and a README with architecture diagrams.

## Design Decisions in the Job Application Tracker

- No repository pattern on top of EF Core: DbSet is already a repository and DbContext a unit of work, and another layer would block query composition (filters, paging, includes).
- Enums are stored as strings in the database, readable and safe when values are added, and the API rejects integer values.
- The many-to-many link between applications and tags is an explicit entity, so deleting an application removes its links but never the tags; a company with applications cannot be deleted (the API returns 409).

## Security and AI Decisions in the Job Application Tracker

- Unique constraints on (user, name) for companies and tags; the AI prompt also asks for standard tag names so tags do not multiply through spelling variants. The service strips code fences that the model sometimes wraps around its JSON.
- JWTs last seven days because there are no refresh tokens yet, with clock skew reduced from five minutes to one; the app refuses to start with a signing key shorter than 32 characters, and registration can be turned off in production.

Toku tried CI/CD and deployment to Azure but stopped when it got stuck, and moved on to the AI feature the next day instead of dragging the blocked work. He admits that, for the current features, the AI service did not need to be separate; he split it to leave room for Python RAG work later.
