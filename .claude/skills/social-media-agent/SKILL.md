---
name: social-media-agent
description: Let Claude read and post on social media safely - research competitors and content on TikTok, Instagram, YouTube, X and Reddit, and schedule or publish posts through the Post Bridge connector. Use when the user asks Claude to check a Reel/TikTok/tweet link, research competitors or trends on social media, "post this to my TikTok/Instagram", schedule a week of posts, check post views, or mentions Agent Reach or Post Bridge.
---

# Social media agent

Built from two TikToks:
- **@benkimball.ai: Agent Reach.** Claude normally gets "I can't access that page" on Instagram, TikTok, X
  and Reddit. The open-source tool `Panniantong/Agent-Reach` gives the agent access. You install it with
  one prompt, then ask for things like "research my top 5 competitors on Instagram and analyze their
  most successful content".
- **@frikitdotnet: Post Bridge.** "Claude can now post to your TikTok and Instagram." You connect the
  Post Bridge connector, link your accounts, and Claude schedules posts and tracks views.

Both claims were checked against the source, and both are narrower than the videos suggest. Read the
caveats below before setting either up.

## Part A - Reading social media (research)

Use the first route that works, in this order:
1. **What already works with no install:** YouTube (the `/watch` plugin or `yt-dlp` for transcripts and
   frames), ordinary web pages, public Reddit threads where the network allows them, and **files the user
   gives you** (uploaded videos or screenshots, or a Google Drive folder through the Drive connector). For
   TikTok and Reels, ask the user to **Save/Download** the post and upload it or drop it in Drive, then
   follow the `video-to-skill` method.
2. **Agent Reach (only on the user's own computer, only after they agree):**
   - Install by telling the agent: `Help me install Agent Reach: https://raw.githubusercontent.com/Panniantong/Agent-Reach/main/docs/install.md`
     It installs `uv`, then runs `uv tool install https://github.com/Panniantong/Agent-Reach/releases/latest/download/agent-reach.zip` and `agent-reach setup`.
   - Usage: `agent-reach channels`, `agent-reach <channel> <action> [args]`, `agent-reach read <url>`.
   - **Caveats to tell the user first:**
     - It's built mainly for Chinese sites (Bilibili, Xiaohongshu, V2EX). Instagram, X and Facebook
       are marked **experimental** and may break at any time. **There is no TikTok channel.**
     - For login sites it **copies the user's Chrome login cookies for that site** into its own browser
       and browses as them. Scraping can get the account flagged, so **use a spare account**.
     - Ordinary web pages are fetched through third parties (r.jina.ai, Exa), so the URLs go to them.
     - The `agent-reach` package on **PyPI is a different project**. Install only from the GitHub URL.
     - It does nothing useful in cloud sessions: there are no Chrome logins there, and the social sites are blocked.
3. **If none of these work,** say so plainly. Don't pretend you saw a page you couldn't open.

**Competitor research output:** for each account, the top posts (hook, format, length, caption, CTA,
posting time, views/likes if visible), the patterns they share, and 3-5 ideas the user can copy
in their own voice. Mark each item as **seen** or **guessed**.

## Part B - Posting and scheduling (Post Bridge)

**Setup (the user does this; Claude can't sign in for them):**
1. claude.ai → **Customize → Connectors** → search **"post bridge"** → **Connect**.
2. Sign in to Post Bridge (Google sign-in works) and connect the accounts: TikTok, Instagram, YouTube, X,
   LinkedIn, Facebook, Pinterest, Threads, Bluesky, Google Business.
3. Start a **new** chat or session so the connector's tools load.

**Caveats:**
- It's a **Community** connector, **not verified by Anthropic**, and it gets permission to **post as the user**.
- Post Bridge is a separate service with its own pricing. Have the user check it before signing up.

**Rules when posting (always):**
1. **Never publish or schedule without an explicit yes for that exact post.** Show the platform and
   account, the media file, the caption, hashtags, the time **with time zone**, and public or private.
2. **Start with a test:** a private post or a single scheduled post, before any bulk scheduling. The video's
   first prompt: *"schedule a test post to my TikTok for tomorrow 9am with the last video, caption: hello new confirmation"*.
3. If several accounts match (for example 6 TikTok accounts connected), **ask which one**. Never guess.
4. Media has to be a public URL or an upload through the connector. Check the file type and size limits first.
5. For bulk work ("schedule a week of posts"), show the whole calendar as a table first, get one
   approval for that table, then schedule it, and report each post's dashboard link.
6. Analytics ("how did my posts do?"): report views, likes, comments and shares per post and the best
   time and format. Then feed what you learn into the next captions.

## Quick decision
| User says | Do |
|---|---|
| "Check this Reel/TikTok" (link) | Ask them to save/upload it or put it in Drive, then `video-to-skill` |
| "Research my competitors on IG" | Part A. Offer Agent Reach on their computer with the caveats, otherwise work from uploads and screenshots |
| "Post / schedule this" | Part B, following the posting rules |
| "Is Agent Reach / Post Bridge safe?" | Give the caveats above. Never install a repo without reading it first |
