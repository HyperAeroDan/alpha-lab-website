# ALPHA Lab website

Plain HTML, CSS and one small script. No subscription, framework or database.

- `data/` holds the content that changes: `people.json`, `publications.json`, `news.json`, `research.json`, `equipment.json` (the equipment list on Capabilities), `site.json` (lab name, contact details, address).
- `pages/` holds the text of Capabilities, Teaching and About.
- `assets/` holds photos, videos, the font and the styles.
- `docs/` is the finished website. Never edit it by hand, because each build replaces it.

## Update the site
1. Edit a file in `data/` or `pages/`. Copy an existing entry and change it.
2. Run `python3 build.py` (Python 3, nothing to install).
3. Commit and push. The site updates in a minute or two.

**A student graduates:** in `people.json`, move the entry from `current` to `alumni`, and replace `started` with `completed`. Add `now` for their job. Add `thesis_url` to link their thesis or dissertation on OhioLINK (leave out any `session=` part). On a current student it shows as their MS thesis.
**A new photo:** put a square JPEG in `assets/img/` and add `"photo": "name.jpg"` to the person.
**A new paper:** add a line to `publications.json`. The research pages and home page pick it up. `areas` can be `aeroacoustics`, `combustion`, `high-speed-flow` or `diagnostics`.
**A different lab name:** change `name`, `full_name` and `short_name` in `site.json`, then search `pages/` and `build.py` for the old name.

`python3 build.py --preview` makes a copy that search engines ignore. Run it without `--preview` before going live.

**The web address:** when drcuppoletti.com is pointed at GitHub Pages, set `domain_connected` to `true` in `site.json` and rebuild. That adds the `docs/CNAME` file GitHub needs.

**Image protection:** before adding a photo or video, run `python3 tools/watermark.py original.jpg assets/img/name.jpg`. It adds a small corner credit, ownership and "no AI training" details inside the file, and a hidden watermark if TrustMark is installed. Keep clean originals out of this repository, because it is public.
