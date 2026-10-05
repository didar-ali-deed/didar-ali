# Didar Ali — Portfolio

A portfolio covering data analysis, AI/ML engineering, and Python development. Built with Next.js 15, React, TypeScript, and plain CSS.

## Run locally

Use Node.js 20.9 or newer and npm.

```bash
npm ci
npm run dev
```

Open the local URL printed in the terminal (normally `http://localhost:3000`). Next.js selects another port if that one is occupied.

```bash
npm run typecheck   # Check TypeScript
npm run build       # Create the production build
npm start           # Serve that build
npm audit           # Check dependency advisories
```

## Edit the portfolio

- `data.ts`: biography, three downloadable CVs, experience, all eight projects, skills, education, certifications, and publication.
- `app/page.tsx`: page sections, theme switch, project filters, native project dialogs, and contact form.
- `app/globals.css`: theme tokens, typography, component styles, and responsive layouts.
- `app/layout.tsx`, `app/opengraph-image.tsx`, `app/icon.svg`: metadata, social preview, and browser icon.
- `public/profile/`, `public/resumes/`, `public/projects/`, `public/certifications/`: assets served by the site.
- `docs/ASSETS.md`: asset inventory and optional content still needed.

The default theme uses charcoal, slate, soft white, and blue. Visitors can switch to light mode; their choice is saved in browser storage. Projects use three columns from 1024px, two from 640px, and one on smaller screens. Project details support keyboard navigation, Escape to close, and focus restoration.

The contact form creates a `mailto:` draft in the visitor's email application. The visitor sends it from there; the site has no email delivery service.

## Content notes

The portfolio retains projects from the Data Analyst, AI/ML Engineer, and Python Developer CVs, plus the existing job scraper project. BERT and DistilBERT work appears together in Sentiment Analysis Lab. NovaCart figures use synthetic case-study data. Model results are attributed to the corresponding project and are not interchangeable benchmarks.

## Deployment

Import the repository into Vercel using the Next.js framework preset, or run the production build on a supported Node.js host. Set `NEXT_PUBLIC_SITE_URL` to the final public URL before building so social previews use the correct domain. The local fallback is `http://localhost:3000`.

Next.js is pinned to the reviewed 15.5.27 release. A scoped PostCSS 8.5.29 override fixes advisories in its transitive CSS processor; recheck the override and `npm audit` when upgrading the framework. Temporary audit tools, browser screenshots, build output, and TypeScript caches are not committed.
