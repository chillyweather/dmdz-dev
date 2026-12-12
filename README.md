# dmdz.dev

Portfolio site and the record it is built from.

- `portfolio.json`: the single source of truth. Headline, target roles, projects with numbers and proof links, skills.
- `brag/entries/`: one win per file.
- `site-src/`: the Python builder, stylesheet, favicon and local assets. No dependencies.
- `docs/`: the built site. GitHub Pages serves this folder at https://dmdz.dev.

## Update the site

1. Fix the fact in `portfolio.json` (or the page text in `site-src/build.py`).
2. Run `python3 site-src/build.py`.
3. Commit and push. The site updates in about a minute.

Raw notes go in `brag/inbox/`, which is git-ignored. Resume files stay out of this repo.

### Public CV

The Hire page links to the `Dmitri-Dmitriev-CV.pdf` asset on the `cv` GitHub release.
Publish the phone-free copy there before deploying a new download link.
Keep the application CV, editable source and original reference letters outside Git.
