---
name: claude-code-power-kit
description: Recommend, safety-check, install and explain five popular Claude Code add-ons - Playwright MCP (browser eyes and hands), OmniRoute (model fallback when you hit usage limits), Headroom (compress context to cut tokens), Humanizer (remove AI-writing tells), and Marketing Skills (30+ marketing skills). Use when the user asks how to make Claude Code better, which plugins to install, wants Claude to see or test a web page, keeps hitting usage limits, wants to spend fewer tokens, wants writing to sound less like AI, or needs marketing help (copywriting, SEO, ads, email).
---

# Claude Code power kit

Learned from a short video ("Never use Claude Code until you install these 5 plugins", @promptifex)
and checked against each project's own README. The idea: out of the box Claude Code
can't see your app, stops when you hit a usage limit, pays for every noisy token, writes
in a recognisable AI voice, and has no marketing know-how. One add-on fixes each.

## The five add-ons

| # | Add-on | Problem it solves | Type | Source |
|---|---|---|---|---|
| 1 | **Playwright MCP** | Claude can't see your screen, so it guesses at UI bugs | MCP server | `microsoft/playwright-mcp` |
| 2 | **OmniRoute** | You hit your usage limit mid-task and the session stops | Local model router | `cheaper-inference/OmniRoute` |
| 3 | **Headroom** | Claude reads every log, JSON blob and file in full, and you pay for all of it | Local compression proxy | `headroomlabs-ai/headroom` |
| 4 | **Humanizer** | Writing has obvious AI tells | Skill (plugin) | `blader/humanizer` |
| 5 | **Marketing Skills** | No marketing playbooks | Skill library (plugin) | `coreyhaines31/marketingskills` |

### 1. Playwright MCP: eyes and hands in the browser
- **What it does:** Claude opens a real browser, clicks, types, takes snapshots and reads the
  page, so it can test and fix its own UI work instead of guessing.
- **Use it for:** "the button doesn't work", visual bugs, checking a deploy, filling forms, scraping a page.
- **Install:** `claude mcp add playwright npx @playwright/mcp@latest`
- **Check:** `claude mcp list` shows `playwright`. Ask Claude to "open localhost:3000 and take a snapshot".
- **Undo:** `claude mcp remove playwright`
- **Needs:** Node.js / npx and a browser on the machine.

### 2. OmniRoute: keep working past usage limits
- **What it does:** A local, OpenAI-compatible router (dashboard at `http://localhost:20128`) that
  sends requests to other providers and models when one hits its quota, so the session keeps going.
- **Use it for:** long refactors that keep dying at "limit reached".
- **Install:** `npm install -g omniroute`, run `omniroute`, connect providers and create a key in the dashboard.
- **Run Claude Code through it:** `omniroute run claude --model <provider/model>` (this sets the URL and key
  for that launch only and writes nothing to disk).
- **⚠ Warn the user:** your prompts and code go to whichever third-party providers you connect.
  Answers from other models can be weaker. Check your plan's and each provider's terms before
  routing Claude Code traffic elsewhere. Don't recommend it for private or client code without saying this.

### 3. Headroom: same answers, fewer tokens
- **What it does:** Runs locally between Claude Code and the model. It compresses tool output, logs, JSON
  and files *before* they reach the LLM. The README claims about 20% fewer tokens for coding agents and
  60-95% for JSON, with the same answers.
- **Use it for:** big logs, lockfiles, API dumps, long debugging sessions, lowering cost.
- **Install:** `uv tool install --python 3.13 "headroom-ai[all]"` (or `pip install "headroom-ai[all]"`)
- **Run:** `headroom wrap claude`. Use this to launch each session; the proxy stops when the session ends.
- **Undo:** `headroom unwrap claude`
- **Note:** savings vary by workload. Compare token use on a real task before and after.

### 4. Humanizer: make writing sound like you
- **What it does:** A skill built from Wikipedia's "Signs of AI writing" guide (26 patterns, for
  example staged run-ups like "I'm thrilled to announce", "not X but Y", sayings that only sound
  deep, and em-dash overuse). It marks the tells, strongest first, and rewrites them.
- **Use it for:** posts, emails, README intros, anything people will read.
- **Install (interactive CLI):** `/plugin marketplace add blader/humanizer`, then `/plugin install humanizer@humanizer`
  (needs Claude Code 2.1.142+). Fallback: `npx skills add blader/humanizer --global --agent claude-code`
- **Use:** `/humanizer` on a file or pasted text.

### 5. Marketing Skills (Corey Haines): a marketing team on call
- **What it does:** A library of 30+ marketing skills (the repo shows about 53): CRO, copywriting, SEO,
  ads, email, pricing, launch, referrals, analytics, social, video and more.
- **Install (interactive CLI):** `/plugin marketplace add coreyhaines31/marketingskills`, then `/plugin install marketing-skills`
- **Install (web, cloud or non-interactive):** `npx skills add coreyhaines31/marketingskills -a claude-code`
  (only some skills: `--skill cro copywriting`; see them all: `--list`)

## How to run this skill

1. **Diagnose first.** Ask, or infer from the conversation, which problem the user actually has, and
   recommend only the matching add-ons. Don't install all five by default.
2. **Check what's already installed:** `claude mcp list`, `claude plugin list`, `command -v omniroute headroom`.
3. **Safety-check before installing.** These are third-party code. For anything not yet installed:
   - Confirm the exact repository (owner/name above). Look-alike forks exist.
   - Skim the README and any hooks or scripts for what runs automatically, what it sends where, and
     what keys it wants. Plugins with a `hooks/` folder run code on their own.
   - Say plainly what data leaves the machine (OmniRoute: prompts to other providers; Playwright: the pages you open).
4. **Pick the install path that works in this environment:**
   - `/plugin ...` only works in an interactive Claude Code CLI. In Claude Code on the web or in cloud sessions,
     use `claude plugin marketplace add <repo> --scope project` and `claude plugin install <name>@<marketplace> --scope project`,
     or `npx skills add ...`.
   - Project scope writes `.claude/settings.json`, so the add-on comes back in every new session of the repo.
     Commit that file.
   - In cloud sessions, tools installed with npm, pip or uv disappear when the container is replaced.
     Offer to save them in the environment's setup script.
   - If a network host is blocked, say which one. Don't work around it.
5. **Verify** each install with its check command, then show one tiny demo.
6. **Report** what was installed, where (user or project scope), how to undo it, and any warnings.

## Quick picker

| User says... | Recommend |
|---|---|
| "Claude can't see my page / UI bug / test my site" | Playwright MCP |
| "I keep hitting my limit" | OmniRoute (with the data warning), or Headroom to stretch the limit |
| "Too expensive / too many tokens / huge logs" | Headroom |
| "This sounds like AI wrote it" | Humanizer |
| "Write my landing page / SEO / ads / emails" | Marketing Skills (+ Humanizer to polish) |

## Caveats
- GitHub star counts in the video (39.9k, 89k, 80.2k, 71.4k, 61.6k) were current at recording time and change.
- Commands come from each README as of December 2026. If one fails, re-read that repo's README instead of guessing.
