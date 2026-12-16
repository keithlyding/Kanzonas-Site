# Kanzonas-Site: rules for every change (all AI agents and people)

Static sites, no build step. Each folder is its own Cloudflare Pages project, deployed from
`main` (see README.md): `home/` is kanzonas.com, `pdf/` is pdf.kanzonas.com, `cad/` is
cad.kanzonas.com, `svg/` is svg.kanzonas.com.

- **Push straight to `main`.** A push to `main` goes live within a minute or two. Don't push
  working branches: Cloudflare builds a preview of every site for every branch push.
- Before pushing, open the changed pages in a browser at desktop and phone width (about
  390 px): no sideways scrolling, no console errors.
- `style.css` and `_headers` (in all four folders), and `download.js` and `gallery.js` (in
  `pdf/`, `cad/` and `svg/`) are copies: change every copy the same way.
- Screenshots (`pdf/shots/`, `cad/shots/`, `svg/shots/`) follow the apps' READMEs by themselves: every hour
  `.github/workflows/screenshots.yml` runs `tools/update_screenshots.py`, which takes the
  screenshots each README shows (`docs/screenshot-NAME.png`, or `docs/screenshot.png`), in its order and with its
  descriptions, makes the 600 px thumbnails, writes the gallery between the `gallery:start` and
  `gallery:end` markers in `index.html`, and pushes only when something changed. Don't edit
  those files or that part of the page by hand; to change a screenshot or its description,
  change the app's README. The short label under each thumbnail is in `screenshots.json`.
- **Website and GitHub data live in the private repository keithlyding/Kanzonas-Site-Data**
  (the owner's decision, 21 Nov 2026): every day's website visitors (saved nightly while
  Cloudflare still has them exactly), downloads, other people's issues and pull requests, the
  weekly summary (posted as an issue there, which GitHub emails) and all the history, for graphs.
  Never copy visitor numbers, summaries or private notes into this public repository; it keeps only
  the public download and request counts in `docs/stats/` for the morning report. Only the
  websites' own analytics and GitHub's public numbers are collected: nothing inside the apps (the
  owner's promise: no telemetry, ever).
- **Daily traffic report:** `tools/morning_report.py OUT_DIR` (read only; needs matplotlib) prints
  yesterday's visitors in detail (US Eastern day: sites, pages, sources, countries, devices, hours,
  the last 14 days and the weeks it can count exactly; days older than about a week come from the private archive's exact counts when a `kanzonas-site-data` checkout sits beside this one, or `--archive DIR`, read on that computer only), the downloads from the nightly snapshots and the requests, and
  draws its graphs into OUT_DIR, never into this repo; a scheduled task runs it every morning and
  sends the owner the summary and graphs. (`tools/daily_traffic.py` is the short version.) **Nightly download snapshot:**
  `.github/workflows/download-snapshot.yml` runs `tools/download_snapshot.py` on GitHub every evening
  (22:37 UTC; GitHub often starts it hours late) and saves each app's download totals in `docs/stats/downloads-latest.json` and a line
  per night in `downloads-daily.json`, plus the issues and pull requests other people opened
  (`requests.json`: feature requests, bug reports, contributions; not published), because a scheduled Claude session can't read
  GitHub's release counts itself.
- `_headers` sets the security headers, including a Content-Security-Policy: only the site's
  own files run, plus Cloudflare Web Analytics, the download buttons may call
  api.github.com, and the AlternativeTo badge (pdf/, cad/, svg/) is a picture from alternativeto.net. A new outside script, font, picture or API needs adding there, or the
  browser blocks it. Keep pages free of inline scripts, inline styles and `on...=` handlers.
- `download.js` links only to files in the app's own GitHub releases (`isOwnRelease`).
- "What's new" on the PDF, CAD and SVG pages is the newest release's own notes (the part between
  `<!-- ...-notes -->` and `<!-- /...-notes -->` in its GitHub release text), filled in by
  `download.js` from the same request as the download buttons, as text only. Hidden until it
  loads. If an app changes how it marks its notes, update `showNotes`.
- kanzonas.com also has `about.html` (/about: the owner's own words; change it only as he
  asks), `help.html` (/help), `privacy.html` (/privacy) and `press.html` (/press: the press kit,
  its logos copied into `home/press/` by `brand/make_logos.py`), and the menu and footer of every
  page link them (Press in the footer). Their statements come from the apps' READMEs: when an
  app changes how it installs, updates, keeps settings or goes online, update them (and the
  date on the privacy page).
- Each app site has a "free alternative to..." page (`pdf/bluebeam-alternative.html`,
  `cad/autocad-electrical-alternative.html`, `svg/vectorizer-alternative.html`), linked from its
  main page: keep their features, comparisons and sources as true as the main page's, and
  update them with it. Drafts of posts for sharing the apps are in `docs/outreach/`.
- Each site has a `404.html` (Cloudflare Pages serves it, with status 404, for any unknown
  address, at any depth): its stylesheet, icon and pictures use root paths (`/style.css`),
  never relative ones. Change its header and footer along with the site's `index.html`.
- The download buttons find the newest installer through GitHub's API; don't replace them
  with fixed links (release file names carry the version).
- American spelling in all visible text.

## The help template: this repo is the single source of truth
- The window every Kanzonas app shows its user manual in (Help > User manual, F1) is
  `help/help_window.py`, and how to use it and write a manual for it is `help/SPEC.md` (the
  owner's decisions, Dec 2026). Each app copies the window in unchanged and records the commit and
  SHA-256 (`help/README.md`); the manual's contents are the app's. Change it only here, with the
  owner's approval, try it on both apps' manuals (`help/try_window.py`), then tell each app's
  session the commit; each copies it in the next time it changes its own help, or when the
  owner asks (the owner, 10 Dec 2026), not right away. As with the logos, this session never
  edits the app repositories.
- Every change to an app's help (its manual, All commands, command list) is checked with this
  session before it merges (the owner, 10 Dec 2026): check it against `help/SPEC.md`, and ask
  the owner when the template itself would change.
- What that check may require is only what `help/SPEC.md` and the template set (structure, ids,
  where/shortcut/tip lines, menu names as the menu shows them, working links, American
  spelling). The help's content is the app's: notes on wording or on what to say are
  suggestions, never conditions for merging, and how a feature works is for the app and the
  owner, not this session (the owner, 10 Dec 2026).

## Updates inside the apps: this repo is the single source of truth
- How every Kanzonas app checks for updates and updates itself is `updates/SPEC.md` (the owner,
  10 Dec 2026), and when it checks (the first start of the day and 8 AM, in the user's time zone)
  is `updates/update_schedule.py`, which each app copies in unchanged and records the commit and
  SHA-256 (`updates/README.md`). Change them only here, with the owner's approval, run
  `python3 updates/test_update_schedule.py`, then tell each app's session the commit; each
  builds it in with its next release that fixes or upgrades something anyway, never as a
  release of its own (the owner, 10 Dec 2026).
- Every change to an app's update behavior is checked with this session before it merges:
  check it against `updates/SPEC.md`, and ask the owner when the standard itself would change.

## Logos: this repo is the single source of truth
- Every Kanzonas logo (kanzonas.com's, KanzonasPDF's, KanzonasCAD's, KanzonasSVG's) is made here, by
  `brand/make_logos.py` from `brand/artwork/` and `brand/fonts/`. Change a logo only here,
  never in KanzonasPDF or KanzonasCAD.
- **Work on this repo stays in this repo** (the owner's decision): a session working on the
  website and logos does not build, branch or open pull requests in KanzonasPDF or
  KanzonasCAD; those are handled in their own sessions. When a logo changes, say which files
  in `brand/out/` go where (`brand/README.md`) so the app's own session copies them in.
- Never edit a logo PNG by hand: change the script or the artwork and run it again.
