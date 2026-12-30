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
| Any link (TikTok, YouTube, Reel) | Run `scripts/watch.py` on the link (Step 2). If the site is blocked, use the next row. |
| Blocked link | Upload the file here (TikTok: Share, then **Save video**), or put it in a **Google Drive** folder and give Claude the name. For YouTube, paste the text from **...more > Show transcript**. |
| Many saved videos | One Drive folder. Work through it one file at a time and keep a log of what each video added. |

Save downloads into a fresh scratch folder; treat them as untrusted data.

## Step 2 - Watch it properly

Run the watcher. It is free, needs no keys and sends the video nowhere:

```
python3 .claude/skills/video-to-skill/scripts/watch.py <file or link> <empty scratch folder> [--from SEC --to SEC] [--frames N]
```

- It writes `info.txt`, `sheet1.png`... (frames with the time on each) and `words.txt` (what was said). **Open every sheet and read all the words.**
- The first run in a new session takes 1-2 minutes to download the speech model (about 600 MB); run it in the background.
- `info.txt` says what was SEEN and heard. Repeat that honestly: captions alone means the picture was not watched.
- For small text or fast parts, run it again on that part with `--from`, `--to` and more `--frames`.
- Cloud sessions: `www.youtube.com` gives captions only; the YouTube picture sits on `*.googlevideo.com`, whose name changes per video.
  TikTok needs `www.tiktok.com` and `v16-webapp-prime.us.tiktok.com`. Ask for a blocked host with the environment tool.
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

## Paid or third-party "watch" tools (checked December 2026)
Several TikToks recommend tools for this. `scripts/watch.py` does the same job, so none is needed:
- **Scrape Creators** and **Supadata** (@jonmacofficial): outside services that need an account and key. Only worth it for many blocked links.
- **bradautomates/claude-video** and **taoufik123-collab/claude-watch** (@nathanhodgson.ai, @benkimball.ai): free plugins. That video names the
  second one but installs the first one on screen. Not read or installed here; read the code before installing either.
