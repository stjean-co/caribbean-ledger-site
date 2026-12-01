# Big Read: Nevis reads the fine print on Destiny (December 1, 2026)

Staged for review. Nothing here is wired into the live site yet.

## Suggested commit message

Stage Nevis Destiny Big Read (Dec 1, 2026): split cover, photos, charts

Adds the Big Read article object, cover, inline photos, and sourced graphics
for review. The article object is not yet inserted into content/articles-*.json,
so nothing publishes until that step is done.

Co-Authored-By: Claude Haiku 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01VEEF26z8DQZxoh4245mPfP

## Files (copy into the repo at the same paths)

- content/big-read/20261201-destiny/article.json: full article object (id 20261201-politics-nevis-destiny-big-read), with the split cover and all inline images and graphics embedded as data URIs. Insert into content/articles-2.json (or the file that holds today's stories) to publish.
- content/big-read/20261201-destiny/images/: source files for each image, for reference and re-use.
- content/big-read/20261201-destiny/preview.html: standalone preview, justified text, not published.

## Before the article goes live

- Confirm the source of the Nevis map (currently "Source to confirm before publication" on the graphic).
- Confirm the Parliament photo caption ("Nevis Island Assembly").
- Artist's impression renders are labeled as such; keep the label.
- The grey-suit quote card is a small image (602 by 361 pixels). Replace with a larger original if available.
- Verify the Premier's quotes against the source before publication.

## Repo status found while staging

- git HEAD in the working copy reports "bad object HEAD", so git status and log could not be read.
- gh auth failed (GH_TOKEN rejected), so a push could not run from this session.
- The working tree was not modified. Only this staging folder was created.
