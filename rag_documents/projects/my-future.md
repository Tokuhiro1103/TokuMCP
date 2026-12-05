# My Future: Toku's First Hackathon Project (Code Network Winter Hackathon 2025)

## What My Future Is

My Future was built at the Code Network Winter Hackathon at QUT in August 2025, Toku's first hackathon. The theme was "Reimagine the Future". The team believed that solving future social problems needs governments and citizens to work together, so they built a platform where governments share the progress of public projects with citizens. Citizens can evaluate projects and donate money, businesses can donate goods, and citizens earn contribution points. The team did everything from the idea and a Figma design to implementing and integrating the front end and back end.

## Toku's Role and the Tech Stack of My Future

Toku implemented the front end with React and TypeScript, including authentication screens, sidebar navigation and profile editing. The front end used React 19, Vite, TypeScript, Tailwind CSS 4, shadcn/ui with Radix UI, lucide icons and date-fns, and was deployed to Cloudflare Pages; the back end was a separate service on Render, with JWT authentication.

Design decisions: shadcn/ui copies components into the project, which kept the design consistent and customisable under hackathon time pressure. API calls were centralised in a React Context that adds the base URL and token, with endpoint paths typed so they must start with "/". Images were stored as Base64 to save the time of setting up storage; for real use he would move them to object storage such as S3.

What did not work: the app tried to send the token by setting a Cookie header manually on fetch, which browsers do not allow, so authentication did not work in the browser. Toku's lesson is that it should have used an Authorization: Bearer header.
