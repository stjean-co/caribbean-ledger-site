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

## Locked layouts and retired pages (added 2026-11-11)
19. Retired pages and layouts are locked. A retired page moves to the archive folder, read-only, with a LOCKED note, the date it was retired, and a copy of the approved file. Nothing in the archive is linked, republished, restored or edited without a written instruction from Fletcher St. Jean.
20. Only Fletcher St. Jean authorizes changes to the look of any page. That covers the homepage, the weather page, the pillar and section pages, the masthead, the ad slots (including any leaderboard), the markets ticker, and the navigation. No agent or contributor adds, removes or moves an ad slot, ticker or hero element on its own initiative. Each approved change is written into this file, with the date, before it is built.
21. Before any push that touches app/index.html or any page layout, the builder captures screenshots of the homepage, the weather page and one pillar page, at desktop width and at phone width. The builder compares them with the approved baseline in the BASELINE folder, lists every visible change in the commit description, and does not push if a change is missing from that list.
22. The approved baseline lives in the BASELINE folder: the approved commit id of app/index.html and the screenshots taken at that commit. The baseline changes only with Fletcher's written approval, recorded here.
23. If a layout breaks, the fix is to restore the last approved version of the file from GitHub history. A builder does not rebuild a page from memory, and if the approved version cannot be found, the builder says so and stops.

## Island listings: Table photos and reservations (added 2026-11-11)
24. Photo cadence for every island listing: publish with at least 7 photos (IV_GAL_MIN=7) and show no more than 15 (IV_GAL_MAX=15). The popup gallery enforces the maximum.
25. Saint Lucia Table: Treetop Restaurant & Bar is the first listing, with eight photos. It uses the restaurant desk (date, time and party size), built the same way as the Stay listings. Its booking link is still to come from the restaurant; until then the Book button reads "Booking link to come from the partner". The other two Table slots remain Desk opening placeholders.
Approved by Fletcher St. Jean, 2026-11-11.
26. Saint Lucia Table: Dasheene at Ladera Resort is the second listing. It is published with five distinct photos, so it is below the seven-photo minimum in item 24. Two more distinct photos are needed to meet the standard; duplicates do not count. The booking link is still to come from the restaurant. Approved by Fletcher St. Jean, 2026-11-11.
27. Saint Lucia Table: Rabot Restaurant & The Cacao Bar is the third listing, published as one venue with ten distinct photos (restaurant first, then The Cacao Bar). Two uploaded photos were identical to others and were left out. The booking link is still to come from the venue. Photo assignments were made by eye and should be confirmed. Approved by Fletcher St. Jean, 2026-11-11.
28. Saint Lucia Table: The Coal Pot Restaurant is the fourth listing, with ten distinct photos. One photo is a still from a video. The booking link is still to come from the restaurant. Photo order and the video still should be confirmed. Approved by Fletcher St. Jean, 2026-11-11.
29. Saint Lucia Table: The Cliff at Cap is the fifth listing, with eleven distinct photos. The booking link is still to come from the restaurant. Photo order should be confirmed. Approved by Fletcher St. Jean, 2026-11-11.
30. Saint Lucia Table: The Harvest & Table is the sixth listing, with ten distinct photos. The booking link is still to come from the restaurant. Photo order should be confirmed. Approved by Fletcher St. Jean, 2026-11-11.

31. Saint Lucia Table: The Pink Plantation House is the seventh listing, with seven distinct photos, which meets the minimum in item 24. One uploaded photo was identical to another and was left out. One of the seven is a guest room photo rather than dining, which should be confirmed for the Table section or moved to Stay. The booking link is still to come from the restaurant. Photo order should be confirmed.

32. Saint Lucia Table: The Naked Fisherman is the eighth listing, with twelve distinct photos. One uploaded photo was identical to another and was left out. The booking link is still to come from the restaurant. Photo order should be confirmed. Several photos appear to come from other websites, so photo rights and permission should be confirmed before publishing.

33. Saint Lucia Table: Keebes Sports Bar & Grill is the ninth listing, with 7 distinct photos. Two of the uploaded photos, the buffet by the pool and the family dining scene with a chef, do not appear to show Keebes and should be confirmed or replaced before publishing. If they are removed, the count falls below the seven-photo minimum in item 24. The booking link is still to come from the restaurant. Photo order and photo rights should be confirmed.

34. Saint Lucia Do & See: The Pitons is the first listing on the Do & See desk, with 7 distinct photos. It is a sight to visit rather than a booking, so the card opens the gallery and shows no date or reservation controls. The listing is titled The Pitons, and the title and description should be confirmed. Most photos appear to come from other websites, so photo rights and permission should be confirmed before publishing.

35. Saint Lucia Do & See: Sulphur Springs & Drive-in Volcano is the second listing on the Do & See desk, with 10 distinct photos. It is a sight to visit rather than a booking, so the card opens the gallery with no date or reservation controls. Several photos appear to come from other websites, and one aerial view is taken from a different angle of the same pools, so photo rights, permission and photo order should be confirmed before publishing.

36. Saint Lucia Do & See: Tet Paul Nature Trail is the third listing on the Do & See desk, with 8 distinct photos. It is a walk to visit rather than a booking, so the card opens the gallery with no date or reservation controls. Most photos appear to come from other websites, and two show the same lookout from similar angles, so photo rights, permission and photo order should be confirmed before publishing.

37. Saint Lucia Do & See: Pigeon Island National Landmark is the fourth listing on the Do & See desk, with 9 distinct photos. It is a place to visit rather than a booking, so the card opens the gallery with no date or reservation controls. The description and the title should be confirmed. Several photos appear to come from other websites, and one shows a ruin with a plaque that should be confirmed as part of Pigeon Island before publishing. Photo order and photo rights should be confirmed.

38. Saint Lucia Do & See: Diamond Falls Botanical Gardens & Mineral Baths is the fifth listing on the Do & See desk, with 9 distinct photos. It is a place to visit rather than a booking, so the card opens the gallery with no date or reservation controls. The description and the title should be confirmed. Several photos appear to come from other websites, and one photo shows a different pool setting that should be checked against the site. Photo order and photo rights should be confirmed.

39. All island pages: the Culture and Festivals & What's On desks are combined into one Lifestyle & Arts desk. Existing pictures and stories are kept. Where the Festivals photo differed from the Culture photo, it now sits as a card in the same desk. On pages built on the approved Antigua layout, the two blocks sit under one Lifestyle & Arts heading. The text on the new festival photo card ("Festival and event listings for [island] appear here as they are sourced") should be reviewed before publishing.

40. Saint Lucia Do & See: Marigot Bay is the sixth listing on the Do & See desk, with 7 distinct photos, which meets the minimum in item 24. One uploaded photo was identical to another and was left out. It is a place to visit rather than a booking, so the card opens the gallery with no date or reservation controls. The description and the title should be confirmed. Several photos appear to come from other websites, and two are low-resolution copies, so photo rights, permission and photo order should be confirmed before publishing.

41. Saint Lucia Do & See: Reduit Beach is the seventh listing on the Do & See desk, with 9 distinct photos. The title came from the request as "Reduit Beach & Anse Chastanet" with Reduit Beach named as the item to publish, so only Reduit Beach is listed. Anse Chastanet is not on the page yet and can be added as its own listing if Fletcher St. Jean wants it. It is a beach to visit rather than a booking, so the card opens the gallery with no date or reservation controls. The description and the title should be confirmed. Several photos appear to come from other websites, and some are low-resolution copies, so photo rights, permission and photo order should be confirmed before publishing.
