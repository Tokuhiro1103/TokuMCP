# Tokkun no Blog (Tokkunのブログ): Toku's Self-built Next.js Blog

## What Tokkun no Blog Is

Tokkun no Blog is a personal blog Toku built from scratch in July - August 2025 with Next.js (App Router), TypeScript and Tailwind CSS, hosted on Vercel at https://my-blog-9veg.vercel.app/. It had two goals: sharing information about studying abroad in Australia, and practising web development. He deliberately did not use a blogging service or a CMS, because building it himself was the point. He published two posts, including a long article about whether people without an IT background can get into an IT master's programme.

## Design Decisions in Tokkun no Blog

- Posts are Markdown files read at build time: gray-matter parses the front matter and remark converts Markdown to HTML. No MDX, because posts did not need React components.
- Every post page is generated statically at build time, so it is fast and free on Vercel.
- Search runs in the browser across titles, body text, categories and tags, because there are few posts; the search term is kept in the URL so results can be shared. Toku notes it would need an index beyond about 100 posts.
- Separate images for the list thumbnail (square) and the article header (wide).

Problems he solved: components using search parameters must be wrapped in Suspense for the App Router build, and Japanese tags must be URL-encoded and decoded explicitly. His biggest lesson was not technical: keeping up writing is the hardest part, and the blog stopped at two posts.
