# Publishing cadence: pillar and island routing

Every story goes to one pillar (`sec`). A story about an island also carries that island in `sub`, so the island view picks it up.

1. Pillar: `sec` must be one of Economy, Politics, Lifestyle, Global Lens, Sport, Policy, Finance, Companies, Markets, Climate, Work and Careers, Islands, Opinion, Ledger Investigations. A Ledger Investigations item is a report: it carries `format` set to "report" and is listed on the Investigations page only. Non-Caribbean news goes to Global Lens, Politics, Economy or Finance as fits.
2. Island: a story with `sec` "Islands" names its island in `sub` (for example "Jamaica", "Saint Lucia"). The eyebrow reads "Islands · <island>". A story that is not about an island must not name one in `sub`.
3. Island view: `islandArticles(name)` in app/index.html matches headline, eyebrow, sub and standfirst. `route_check.py` runs the same alias test, so a story that would not appear on its island page fails the check.
4. Style: no em dashes or en dashes. The word "flag" appears only inside a direct quote from a named speaker.
5. Length: 600 to 800 words for feature pieces. Shorter pieces are allowed but noted.
6. Before a push: add the id to content/manifest.json, run `python3 route_check.py content/articles.json <new ids>`, then `python3 build.py`. The build refuses if a manifest id is missing.
7. Push only when the checks pass. Cloudflare rebuilds from main.

## Versions: latest only (added 2026-11-09)
8. One version is live. The file marked LATEST in its folder (app/index.html) is the only version to build, publish or circulate. Every update starts from that file.
9. Older versions move to an archive folder as SUPERSEDED with the date and a one-line note. Archived files are reference only. They are never copied back into app/ and never published on the Ledger.
10. Each update records the date and what changed in the LATEST marker before it is shipped.
11. Navigation: a pillar dropdown must open the same page as the matching sidebar entry. The sidebar is the reference. Route checks cover both.

## Single source of truth (added 2026-11-09)
12. Stories and the Big Read are set in `content/articles.json` only. `app/index.html` is the design template: its article list is regenerated on every build, so a story added only to `app/index.html` is refused by the build (SINGLE SOURCE GUARD in `build.py`), and more than one `bigRead` story is refused too.
13. Exactly one story carries `"bigRead": true`, and it must be the story the home page shows in the Big Read band. Before a push, build locally with `python3 build.py`, serve `dist/` over HTTP, and check the Big Read band in a browser. Compare that screenshot with the live site before saying it is done.

## Latest column (added 2026-11-11)
14. The Latest list in the left column beside the Ledger TV panel on the home page shows four stories, not five. The home band takes the first four stories not already used in the Ledger TV feature (`pool` filtered, then `slice(0,4)`). Section landing pages (Economy, Policy, Global Lens and the island and pillar pages) take items 3 to 6 (`slice(3,7)`) for their Latest column. A fifth item leaves dead space under the Ledger TV panel. The remaining stories still appear in the rails and lists below.
15. LOCKED. The Latest column beside the Ledger TV panel is a four-story format. Do not add a fifth story, and do not change `slice(0,4)` in the home band or `slice(3,7)` in the section Latest lists. A fifth item breaks the layout, leaves dead space under the Ledger TV panel, and pushes the column out of line with the Ledger TV panel. Any future change to this format needs a written instruction from Fletcher St. Jean first, recorded in this file with the date.

## Africa pillar (added 2026-11-11)
16. Africa is a pillar in the sidebar and a tab under Global Lens. A story joins the Africa pillar by carrying `"sub": "Africa"`. It keeps its own `sec` (for example Global Lens or Economy), so it appears in its own section and on the Africa pillar. One record serves both places; never copy a story into a second record.
17. Under Global Lens, the horizontal tabs are: The World, Africa, Rest of the World, Markets, Economy, Sports. Africa shows stories tagged Africa. Rest of the World shows Global Lens stories that are not tagged Africa. Neither tab pads its list with unrelated stories; a thin tab shows fewer items, not others.
18. The sidebar menu lists Africa directly after Global Lens. The header and footer dropdowns match the sidebar (rule 11).
