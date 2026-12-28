# CWRU Girls Who Code — Chapter Website

Live at **[www.cwrugirlswhocode.com](https://www.cwrugirlswhocode.com)**

A static React site. There is no backend. Content lives in a Google Sheet, so most
updates need no code change and no deploy.

---

## Updating the site without touching code

Most of what changes semester to semester lives in the content spreadsheet. Edit the
sheet, and the site picks it up on the next page load — no deploy, no pull request.

| What you want to change | Where |
|---|---|
| Session dates, times, locations | `Semester Info` tab |
| Sign-up and interest-form links | `Links` tab |
| Facilitator names, bios, photos | `Facilitator Pics` and `Links` tabs |
| FAQ questions and answers | `Parent Questions` and `Student Questions` tabs |
| Footer links | `Links` tab |

Everything else — page copy, the About page, the Resources page — is in the code and
needs a pull request.

> **Before you rename or reorder anything in that spreadsheet, read
> [Spreadsheet contract](#spreadsheet-contract) below.** The code depends on exact tab
> and column names, and currently on row order too.

---

## Running it locally

You need [Node.js 20+](https://nodejs.org).

```bash
git clone https://github.com/cwru-girlswhocode/cwru-gwc-website.git
cd cwru-gwc-website
cp .env.example .env     # then fill in the five values
npm install
npm run dev              # http://localhost:5173
```

The five values in `.env` are the same ones stored in
**Settings → Secrets and variables → Actions**. Ask the current website lead for them.

| Script | What it does |
|---|---|
| `npm run dev` | Local dev server with hot reload |
| `npm run build` | Production build into `dist/` |
| `npm run preview` | Serve the built site locally |
| `npm run lint` | ESLint over `src/` |

---

## How it's deployed

Every push to `main` triggers [`.github/workflows/main.yml`](.github/workflows/main.yml),
which runs `npm ci`, builds with the repository secrets injected, and publishes to
GitHub Pages. There is nothing to run by hand.

`dist/` is build output. It is **not** committed — don't add it back.

---

## Spreadsheet contract

The code reads the spreadsheet by exact names. These are the things that will silently
break the site if changed:

- **Tab names** must stay exactly: `Semester Info`, `Links`, `Facilitator Pics`,
  `Parent Questions`, `Student Questions`.
- **Column headers** are read by name. Renaming a column breaks whatever reads it.
- **Row order matters in `Semester Info`.** The code currently assumes Python is the
  first row and Arduino the second. Reordering them swaps the two courses on the site.
- The `Links` tab is read from its **first data row only**.

If the site goes blank or a section is empty, a renamed tab or column is the first thing
to check.

---

## Architecture

```
Push to main -> GitHub Actions (npm ci, vite build + secrets) -> GitHub Pages
                                                                   |
Browser: index.html -> main.jsx (HashRouter) -> App.jsx (theme) <--+
                                                  |- Header
                                                  |- Routes -> one page
                                                  |- Footer
                                                       |
               +-----------------------+---------------+--------+
          Google Sheets            EmailJS                Google Drive
          (via src/api.jsx)        (contact form)         (some images)
```

**Stack:** React 18, Vite 4, MUI 5, React Router 6, Framer Motion.

| Route | Page | Data source |
|---|---|---|
| `/` | `src/pages/Home.jsx` | `Semester Info` |
| `/about` | `src/pages/About.jsx` | Hardcoded |
| `/about/facilitators` | `src/pages/Facilitators.jsx` | `Facilitator Pics`, `Links` |
| `/sessions` | `src/pages/Sessions.jsx` | `Semester Info` |
| `/resources` | `src/pages/Resources.jsx` | Hardcoded |
| `/contact` | `src/pages/Contact.jsx` | `Links`, EmailJS |
| `/contact/faqs` | `src/pages/FAQ.jsx` | `Parent Questions`, `Student Questions` |

Routing uses `HashRouter`, which is why URLs look like `/#/about` — GitHub Pages can't
rewrite paths for client-side routes.

`src/api.jsx` has the two functions that talk to Sheets: `getSheet(name)` fetches one
tab, `getLinks(names)` pulls named columns from the first row of `Links`.

---

## A note on the environment variables

Every `VITE_*` value is compiled into the public JavaScript bundle and is readable by
anyone who visits the site. **They are not secrets.** The Google API key is protected by
HTTP-referrer and API restrictions configured in Google Cloud — not by being hidden. If
you rotate the key, update it in both `.env` and the repository secrets.

---

## Known rough edges

- `getLinks` swallows its errors and returns `undefined` on failure, so a bad `Links`
  tab shows an empty section rather than an error.
- There are no tests.
- `Menu`, `CustomButton`, `AnimatedRoutes` and `FadeIn` are unused.
- The Python and Arduino cards, button styles and page wrappers are duplicated across
  several files.
