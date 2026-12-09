# Guanyu Zou · Materials Research & Engineering

Guanyu Zou’s professional and technical portfolio runs as static HTML, CSS and JavaScript on GitHub Pages. [English](https://guanyuzooou.github.io/guanyu-zou-portfolio-public/) · [简体中文](https://guanyuzooou.github.io/guanyu-zou-portfolio-public/zh-cn/)

## Preview and build

Run from the checkout root with Python 3.10 or newer.

```text
python scripts/build.py
python scripts/build.py --check
python scripts/verify.py
python -m http.server 8770 --bind 127.0.0.1
```

Open <http://127.0.0.1:8770/>. The build writes both editions, the localised conceptual diagrams and the sitemap. Commit source and generated files together. The verifier also uses Git history to check saved routes and anchors, public assets, the approved English research body and the exact CV file.

## Maintain both editions

- Edit `content/home.html` for the shared homepage structure and `content/locale.en.json` and `content/locale.zh-CN.json` for homepage and shared interface copy. The two editions use the same page and section IDs.
- Keep project and section IDs stable in `content/projects.en.json`. Shared records there include project grouping, pinned evidence targets and media provenance. Translate the corresponding fields in `content/projects.zh-CN.json`. Use the same evidence order for the translated labels.
- Use the project site or README on `main` for the current entry. Record the reviewed full `main` SHA separately from the earlier evidence SHA. Claims based on a particular result or test should link to its fixed source.
- The existing English legacy pages supply their approved body markup. `content/legacy.zh-CN.json` translates the text and diagram labels. The builder applies those translations to the same legacy structure and fails if a new visible string needs a translation.
- Add an image only after checking its source and publication rights. Record the source, licence, captions and alt text. Use the full-size link to make technical labels easier to read on narrow screens.

## Review and publish

Read the [current integration record and evidence inventory](docs/project-evidence.md), [media notices](docs/media-notices.md), [earlier design review](docs/v2.1-review.md) and [changelog](CHANGELOG.md). Confirm each new public claim and asset. Check all page pairs, keyboard navigation, saved links, the CV download, desktop and mobile layouts, and representative outward journeys in a browser. GitHub Pages publishes the repository root from `main`.

`output/` is ignored and holds local review captures and verification logs. Both homepages use the approved `assets/guanyu-zou-cv.pdf`. Contact details come from `site-config.js`. Changes to the approved CV, contact details or research disclosure require review.
