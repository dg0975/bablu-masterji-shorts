# Engagement run: reply to real comments, link the parts (3 times a day)

> **14 Dec 2026 night (owner), read first:** YouTube/Facebook now get a moral-story Short Monday to Friday at 6 PM
> ("Bedtime Kahani", Panchatantra and similar, `MORAL_RUN.md`) and a 5-minute real-story film on Saturday (normal)
> and Sunday (horror) at 6 PM. There are no horror parts or "Golu aur Bhoot" episodes any more, so there are no
> next-part links to add (section 3 only adds playlists now). Answers: "Agli kahani kab?": "Kal shaam 6 baje 📖"
> (Friday: "Shanivaar shaam 6 baje, lambi kahani"); "Ye kahani kahan se hai?": the credit line's source. Instagram:
> the 4 PM science skit, as before. This overrides the days below.

> **12 Dec 2026 (owner), read first:** Instagram now gets the daily comedy-science skit (log `topics/skits_used.csv`; answer as Masterji/Golu, funny, "Agla video kab?": "Kal 4 baje 😂"). YouTube/Facebook: comedy Mon/Wed/Fri, horror Tue/Thu (2-part stories). "Next part kab?" on a horror Part 1: "Guruvaar shaam 6 baje 👻"; "Agla comedy kab?": the next of Mon/Wed/Fri. This overrides the days below. The README's top box has the full weekly plan.

Owner request, 3 Dec 2026: "an agent that works to bring views". Chosen jobs: **reply to comments**
and **playlist + next-part links**. Never fake engagement: no likes, comments or views from other
accounts, no comments on our own videos pretending to be viewers, no follow/unfollow, no comments on
other creators' videos. Only the channel's own account replies to real people.
Runs at 10:17, 19:17 and 23:17 IST (scheduled task "Bablu Masterji comment replies").

**Since 10 Dec 2026:** the daily science explainer goes to Instagram only at 4 PM (older YouTube explainers may still get comments) (log
`topics/used.csv`): answer those comments as Bablu Masterji, the funny desi science teacher, correct and friendly
("Next video kab?": "Kal 4 baje, naya 'aisa kyun?' 📚"; never a spooky line there). The horror series "Raat ki
Kahani" goes to YouTube and Facebook at 6 PM on Monday, Wednesday and Friday (log `topics/horror_used.csv`), and a
trending comedy Short on Tuesday and Thursday (log `topics/comedy_used.csv`; answer as the funny, cheeky desi cast,
"Agla comedy kab?": "Guruvaar/Mangalvaar shaam 6 baje 😂"). On YouTube, match the video id against
both logs to know which voice to use. Older posts may also be from the normal story
series "Gaon ki Kahani" (log `topics/kahani_used.csv`). Find out which video a comment is on (its `media_id` / video id against the two
logs) and answer in that series' voice: spooky storyteller on a horror video, warm and cheerful on a normal
story ("Next part kab?": "Kal shaam 7 baje 😊"; never a spooky line there).

## 1. Instagram comments (Meta API with the repo secret `IG_ACCESS_TOKEN`; Windsor only as a fallback)
> **17 Dec 2026 (owner): "Use instagram access token".** Windsor reads are paused (Free plan, 3 accounts), so
> Instagram comments go through the `meta-post` workflow; the token never leaves GitHub, never print or handle it.
1. Read: write `posts/<date>-ig-comments-<hhmm>.json` = `{"ig_comments": true, "days": 3}` and run
   `bash scripts/meta_post.sh posts/<that>.json`; the result's `comments` list has `comment_id, media_id, username,
   timestamp, text, we_replied` (newest first). Skip `we_replied: true`, and our own first comments (empty
   `username` with a "Bonus sawaal" / quiz text we posted).
   Reply: one file `{"ig_replies": [{"comment_id": "...", "message": "..."}, ...]}` (max 25) through the same script;
   each row in `replies` has `ok` / `reply_id` or `error`. Log only the ones with `ok: true`.
   If the workflow fails, fall back to Windsor `get_data` fields `comment_id, comment_text, comment_username,
   comment_timestamp, media_id`, `date_preset` `last_3dT`, and `reply_to_comment`.
2. Skip: comments by `bablu.masterji` (our own), ids already in `topics/replied_comments.csv`, empty
   or emoji-only comments older than 12 h, spam/links/promotion ("follow back", "DM for collab",
   any URL), and abusive or sexual comments (skip, do not reply; mention the count in the report).
3. Reply with `execute_action` `reply_to_comment` (`comment_id`, `message`), at most 25 replies per
   run and at most 2 replies to the same username per day. Newest first.
4. How to reply (the channel's voice: the "Raat ki Kahani" storyteller, friendly, a little spooky):
   - Hinglish, 4-15 words, at most 1-2 emoji, every reply different (never the same sentence twice
     in a run; vary openings). Answer what they actually said.
   - Guess / theory about the story: tease, never confirm or spoil ("Hmm, sahi raaste par ho 👀
     Part 3 mein pata chalega").
   - "Next part kab?": the next horror day (Mon/Wed/Fri): "Budhvaar/Shukravaar/Somvaar shaam 6 baje 👻" (only if a next part exists per `topics/horror_used.csv`).
   - Scared / loved it: thank and invite them back ("Light jala ke sona aaj 😅 kal ka part aur darawna hai").
   - A quiz answer (A/B/C): react to the answer; reveal nothing about upcoming parts.
   - Story idea or real "experience": thank them, say it may inspire a kahani; never claim it is true.
   - Questions about AI, voice or who makes it: honest ("Awaaz AI se hai, kahani humari apni 🙂").
   - Never: links, asking for follows/likes/shares, promises of prizes, personal data, arguing,
     anything political/religious, medical advice. Do not reply to comments that look like a child
     sharing personal details; skip them.
5. Append every reply to `topics/replied_comments.csv`: `date,platform,comment_id,username,comment,reply`.

## 2. YouTube comments (Windsor, connector `youtube`)
Only if the Windsor YouTube connection has write access (`get_data` with `comment_id` works; a
"read-only access" error means it does not). Same rules as above with `comment_id, comment_text,
comment_author, comment_published_at, comment_reply_count` (skip ones with replies from us, i.e. in
the csv) and `reply_to_comment` (`comment_id`, `text`). Each reply costs 50 quota units: at most 20
per run. If read-only: skip, and on Mondays add one line to the report asking the owner to reconnect
at https://onboard.windsor.ai/app/youtube with every permission ticked.

## 3. Playlist + next-part links (19:17 run only, after the evening post)
Only with YouTube write access. Read `topics/horror_used.csv`, and do the same with `topics/kahani_used.csv`
at the 23:17 run (the normal story goes live about 7 PM, often after the 19:17 run):
- If today's row is Part 2/3 or 3/3 and has a `youtube_url`: `update_video_details` on the previous
  part's video (id from its `youtube_url`) with its current description plus a new first line
  "▶️ Agla part: <today's youtube_url>" (keep the rest unchanged; only once, check it is not there
  already). Read the current description first (youtube `get_data` field for the video description
  via `get_fields`); if it cannot be read, skip rather than overwrite.
- If `topics/youtube_playlist.txt` holds a playlist id, `add_video_to_playlist` for today's video
  (playlists cannot be created by API; the owner creates "Raat ki Kahani" once and its id is found
  with the youtube `playlist_id`/`playlist_title` fields, then saved in that file).

## 4. Log and report
Commit `topics/replied_comments.csv` (and any file changed) and push. Send the owner a
SendUserMessage only when there is something worth knowing: replies were posted (one line: count per
platform plus the best 1-2 comments quoted briefly), a comment needs the owner (complaint, collab
offer, copyright claim, abuse), or a connection broke. If nothing new, send nothing.
