# Seng's Martial Arts: website options

Website proposals for Seng's Martial Arts School and Ape Jiu Jitsu, 47 Pearl St East, Kingsville, Ontario.

Open `index.html` for the cover page. It walks through three options, and each one is a full static site:

| Folder | What it is |
|---|---|
| `current/` | Option 1. The existing sengsmma.ca design with SEO and AI-search fixes and PushPress hooks. |
| `option-2/` | Option 2. The same pages in a black, white and red "fight card" look. |
| `option-3/` | Option 3. The night poster look, with a brand kit at `option-3/brand-kit.html`. |
| `brand-kit/` | The brand kit as a standalone page, plus the crest as SVG and PNG in `brand-kit/downloads/`. |
| `_source/` | The Python generator for options 1 and 2 (`build.py`, `THEME=fight` for option 2). |

## PushPress

Every option reads `js/config.js`. Fill in `pushpressSubdomain` to show the live class calendar with waitlists. Add `growTrialCalendarUrl` to send free-class buttons to PushPress Grow. Empty values keep the inquiry form.

## Still to confirm before launch

- Hours: the site and Facebook show different hours, so they need to match.
- Program card photos look like stock images. Replace them or confirm the licence.
- The crest was traced from a small web image. Check it against the original artwork.
- Pan Am gold badge: confirm the athlete, year and division.

## Hosting

This is plain HTML with no build step. It works on Vercel, Netlify or GitHub Pages as is.
