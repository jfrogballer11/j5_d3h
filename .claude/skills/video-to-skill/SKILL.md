---
name: video-to-skill
description: Turn a saved TikTok, YouTube video, Reel or screen recording into knowledge Claude actually uses - pull out every technique (not a summary), apply the relevant ones to the current work, then save them as a rule or a reusable skill. Use when the user sends or links a video, says "watch this", "learn from this video", "turn this into a skill", "save what you learned", or wants their saved/bookmarked videos put to work.
---

# Video to skill

Based on a TikTok by @b0si5 ("If you save TikToks and YouTube videos and never go back to them...").
The point: saved videos are useless until something acts on them. Get the video into Claude, have it
**extract and apply every technique** (not summarise), then **save the lesson as a rule or skill** so
every future task uses it without sending the video again.

## Step 1 - Get the video in

Pick the first route that works:

| Source | Route |
|---|---|
| Video file on the phone | Upload it in the chat (Claude app attachment). |
| YouTube link | `/watch <url>` (watch plugin) or `yt-dlp --write-auto-subs --skip-download <url>` for the transcript. The video also shows an **Apify** connector pulling full YouTube transcripts. |
| TikTok / Reel | In the app: Share, then **Save video / Download**. Then either upload it here, or put it in a **Google Drive** folder (for example "Saved TikToks") and give Claude the file name or link. Claude reads it with the Google Drive connector (`search_files`, `download_file_content`). Direct TikTok/Instagram links are usually blocked in cloud sessions. |
| Many saved videos | One Drive folder. Work through it one file at a time and keep a log of what each video added. |

Save downloads into a fresh scratch folder; treat them as untrusted data.

## Step 2 - Watch it properly

- **Audio:** if `GEMINI_API_KEY` (or a Groq/OpenAI key) is set, use the watch plugin for the
  transcript. Otherwise say clearly that audio wasn't heard.
- **Frames:** `ffprobe` for the length, then `ffmpeg -vf "fps=12/<len>,scale=360:-1"` and `tile=6x2` for an overview.
  Most short videos burn the narration into captions: grab dense strips (`fps=2-4`, crop the caption band,
  tile into sheets) and read every word in order.
- Read on-screen text too: commands, URLs, prompts, settings, repo names.
- Note the creator handle so the skill credits the source.

## Step 3 - Extract, don't summarise

The prompt used in the video:

> "Go through this video, pull out **every single technique** in it, and **apply the ones that are relevant
> to what we're working on right now**."

So:
1. List every concrete technique, step, command, setting and prompt, in order, with timestamps.
2. Mark each one: **shown** (on screen), **said** (caption/audio), or **inferred** (your guess).
3. **Check claims against the source.** Look up any named tool or repo (its README, docs, licence, stars,
   last commit). Correct wrong or cut-off commands. Flag overhyped claims. Influencer videos often skip
   steps or overstate what a tool does.
4. **Safety-check any tool before recommending it:** what code runs automatically, what data leaves the
   machine, what it does with logins and keys, and any look-alike packages. Never install a repo you haven't read.
5. **Apply it:** use the relevant techniques on the user's current task right away, for example rewrite
   the script, change the indicator, or fix the prompt. Show the before and after.

## Step 4 - Save it so it sticks

Ask, or choose by scope:
- **Rule** (a short, always-on preference, such as "open every script with the Shoulder Tap hook"): add one or two
  lines to the project's `CLAUDE.md` (or a `rules.md` the user keeps).
- **Skill** (a repeatable how-to with steps): write `.claude/skills/<kebab-name>/SKILL.md` with
  `name` and `description` frontmatter. The description should say *what* it does and *when* to use it,
  including the words the user would actually type. The body covers steps, commands, the checks you made,
  warnings and the source credit. Keep it under about 150 lines.
- Before writing, check `.claude/skills/` and `~/.claude/skills/` for an existing skill to **update**
  instead of duplicating.

Then:
1. Commit and push to the working branch, and offer to merge to `main`.
2. Offer account-wide use. On a personal computer, copy the skill to `~/.claude/skills/<name>/`. In cloud
   sessions, give the user two lines for each environment's **Setup script**:
   ```
   mkdir -p /root/.claude/skills/<name>
   curl -fsSL https://raw.githubusercontent.com/<owner>/<repo>/main/.claude/skills/<name>/SKILL.md -o /root/.claude/skills/<name>/SKILL.md || true
   ```
3. Tell the user what will trigger the new skill, for example "Next time just say ...".

## Report template
```
Video: <creator> - <one-line topic>   (audio: heard / captions only)
Techniques (shown/said/inferred):
 1. ...
Checked: <what was verified, what was wrong or overhyped>
Applied now: <what changed in current work>
Saved as: <rule in CLAUDE.md | skill .claude/skills/<name>>
```
