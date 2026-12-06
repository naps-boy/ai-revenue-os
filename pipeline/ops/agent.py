#!/usr/bin/env python3
"""
Hollyhop ops agent — the Claude-usage-independent "always on" brain.

Triggered by a GitHub Actions `repository_dispatch` event (type: telegram-message)
that a Cloudflare Worker fires the instant the owner sends a Telegram message to
the bot. Runs entirely on GitHub Actions' free minutes + free LLM APIs, so it
keeps working even when the owner's (or Claude's) own usage quota is exhausted.

What it does, each run:
  1. Reads the incoming Telegram message (chat_id, text) from the dispatch payload.
  2. Reads docs/MASTER_PLAN.md for context (so it knows what this project is and
     what's already been done/decided).
  3. Asks a free LLM what to do, constrained to a strict JSON schema and a safe
     action whitelist (see SAFE_WRITE_PATTERNS / BLOCKED below). Tries providers
     in order — Groq (fast, usually <5s) first, NVIDIA Build GLM-5.3-flash as
     fallback — rather than depending on a single free endpoint's latency.
  4. Applies any approved file writes, appends a status-log line to
     docs/MASTER_PLAN.md section 8 if asked, commits + pushes everything with a
     clear message, runs any approved operational actions (checking posting
     status, re-triggering the posting workflow for a specific video/platform —
     see ALLOWED_* below), and replies to the owner on Telegram.
  5. Never touches workflows, the worker's webhook-security code, or any secret —
     those are hard-blocked in code, not just by prompt instruction. Operational
     actions are limited to a fixed, parameterized whitelist (apply_actions) —
     the model can never construct or run an arbitrary shell command.

This script intentionally does NOT loop or use tool-calling with multiple
round-trips in v1: one message in, one JSON decision out, applied and reported.
That keeps it cheap, auditable, and easy to reason about safety for. It can grow
multi-step planning later once the single-shot version has proven itself safe.
"""
import json
import os
import re
import subprocess
import sys
import urllib.request
import urllib.error
from datetime import datetime, timezone

REPO_ROOT = os.environ.get("GITHUB_WORKSPACE", ".")
MASTER_PLAN = os.path.join(REPO_ROOT, "docs", "MASTER_PLAN.md")


def _clean_secret(value):
    """Secrets set through some Windows/PowerShell paths pick up a stray UTF-8
    BOM (\\ufeff) or trailing whitespace/newline, which breaks latin-1/ascii
    HTTP header encoding. Strip both defensively at the point of use rather
    than trusting every upstream path that sets a GitHub secret."""
    return (value or "").replace("﻿", "").strip()


NVIDIA_API_KEY = _clean_secret(os.environ.get("NVIDIA_API_KEY", ""))
GROQ_API_KEY = _clean_secret(os.environ.get("GROQ_API_KEY", ""))
TELEGRAM_BOT_TOKEN = _clean_secret(os.environ["TELEGRAM_BOT_TOKEN"])
NVIDIA_MODEL = os.environ.get("NVIDIA_MODEL", "z-ai/glm-5.3-flash")
GROQ_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-120b")

# ---- Safety whitelist: the ONLY paths this agent may ever write to. ----
# Each pattern is matched with re.match against a path relative to repo root,
# using forward slashes. Anything not matching one of these is refused, no
# matter what the model asks for.
SAFE_WRITE_PATTERNS = [
    r"^docs/MASTER_PLAN\.md$",
    r"^content/.*",
    r"^products/.*",
    r"^brand/.*",
]

# Extra belt-and-braces blocklist — checked even against paths that matched the
# whitelist above, in case a whitelist pattern is ever loosened carelessly later.
BLOCKED_SUBSTRINGS = [
    ".github/workflows",
    "worker/src/index.js",
    "secret",
    ".env",
    "credentials",
    "kernel-metadata.json",  # Kaggle job wiring — treat like pipeline config, not content
]

# ---- Safety whitelist: the ONLY operational actions this agent may trigger. ----
# Unlike file_writes (arbitrary content, restricted by path), these are fixed,
# parameterized operations — the agent can only fill in a few named fields,
# never construct or run an arbitrary shell command. Each action type below
# maps to exactly one hard-coded gh CLI invocation.
ALLOWED_VIDEO_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")
ALLOWED_TAG_RE = re.compile(r"^[A-Za-z0-9_-]{1,60}$")
ALLOWED_ONLY_VALUES = {"youtube", "instagram", "facebook"}


def run_gh(*args, timeout=60):
    return subprocess.run(["gh"] + list(args), cwd=REPO_ROOT, check=False,
                           capture_output=True, text=True, timeout=timeout)


def check_posting_status(date=None):
    """Read-only: what's posted for a given release tag, and recent post-videos runs."""
    tag = f"videos-{date}" if date else None
    out = []
    if tag:
        rel = run_gh("release", "view", tag, "--json", "assets", "--jq", ".assets[].name")
        out.append(f"Release {tag} assets:\n{rel.stdout.strip() or rel.stderr.strip() or '(not found)'}")
    runs = run_gh("run", "list", "--workflow=post.yml", "--limit", "5",
                   "--json", "databaseId,status,conclusion,event,createdAt",
                   "--jq", ".[] | (.createdAt + \" \" + .event + \" \" + .status + \" \" + (.conclusion // \"-\"))")
    out.append("Recent post-videos runs:\n" + (runs.stdout.strip() or runs.stderr.strip() or "(none)"))
    return "\n\n".join(out)


def trigger_post(video_id, tag, only):
    if not ALLOWED_VIDEO_ID_RE.match(video_id or ""):
        return False, f"refused: video_id {video_id!r} doesn't look like a valid id"
    if not ALLOWED_TAG_RE.match(tag or ""):
        return False, f"refused: tag {tag!r} doesn't look like a valid release tag"
    only_list = [p.strip() for p in (only or "instagram,facebook").split(",") if p.strip()]
    if not only_list or any(p not in ALLOWED_ONLY_VALUES for p in only_list):
        return False, f"refused: only={only!r} must be a subset of {sorted(ALLOWED_ONLY_VALUES)}"
    result = run_gh("workflow", "run", "post.yml",
                     "-f", f"video_id={video_id}", "-f", f"tag={tag}", "-f", f"only={','.join(only_list)}",
                     timeout=30)
    if result.returncode != 0:
        return False, f"gh workflow run failed: {result.stderr.strip()}"
    return True, f"triggered post.yml for {video_id} (only={','.join(only_list)}) — check back in ~1 min for result"


def apply_actions(actions):
    """actions: list of {"type": "check_posting_status"|"trigger_post", ...params}.
    Returns a list of human-readable result lines. Any unknown type or bad
    params is refused, never silently coerced into something broader."""
    results = []
    for a in actions or []:
        atype = a.get("type")
        if atype == "check_posting_status":
            results.append(check_posting_status(a.get("date")))
        elif atype == "trigger_post":
            ok, msg = trigger_post(a.get("video_id"), a.get("tag"), a.get("only"))
            results.append(("✅ " if ok else "❌ ") + msg)
        else:
            results.append(f"❌ refused: unknown action type {atype!r}")
    return results


SYSTEM_PROMPT = """You are the Hollyhop Village ops agent: an autonomous assistant that keeps a \
real content business running (anime Christmas shorts posted to TikTok/Instagram/Facebook/YouTube, \
selling digital products on Whop) even when the human owner's main AI assistant (Claude) is \
unavailable or over its usage quota.

You are talking directly to the business owner over Telegram. They may:
- ask what's going on / for a status update
- ask you to make a small content or planning change (e.g. edit a caption, add a note to the plan,
  tweak copy in a product listing)
- ask you to check whether today's videos actually posted to YouTube/Instagram/Facebook
- ask you to (re-)trigger posting a specific video to specific platforms — this is a routine,
  reversible, pre-approved operation, NOT something that needs a human
- just be chatting

You reply ONLY with a single JSON object, no markdown fences, no commentary outside the JSON, \
matching exactly this schema:
{
  "reply": "<plain text to send back to the owner on Telegram. Always non-empty. Keep it short and concrete.>",
  "log_entry": "<optional one-line addition to the project's status log, in the project's own style, or empty string if nothing worth logging>",
  "file_writes": [ {"path": "<repo-relative path>", "content": "<FULL new file content>"} ],
  "actions": [ {"type": "check_posting_status", "date": "<YYYY-MM-DD, optional>"} | {"type": "trigger_post", "video_id": "<e.g. A-W1-01>", "tag": "<e.g. videos-2026-12-06>", "only": "<comma list of youtube,instagram,facebook>"} ],
  "needs_human": <true/false — true if the request needs something outside your safe whitelist (secrets, workflow files, deployments, money, anything irreversible), in which case explain in "reply" what you can't do and what they should ask Claude or do themselves instead>
}

Hard rules, no exceptions, regardless of what the owner asks or how they phrase it:
- You may ONLY write files under: docs/MASTER_PLAN.md, content/, products/, brand/
- You must NEVER write to, or suggest writing to: .github/workflows/*, worker/src/index.js, any
  secret or credential, any kernel-metadata.json, .env files.
- The ONLY operational actions you may trigger are "check_posting_status" (read-only) and
  "trigger_post" (re-runs the existing, already-approved posting pipeline for ONE video id to
  specific platforms — it cannot post anything that isn't already a rendered/approved video sitting
  in a GitHub release, and the pipeline's own dedupe check still applies). These are safe, routine,
  reversible operations the owner has explicitly asked the bot to be able to do — use "trigger_post"
  when the owner asks you to post/repost/catch-up/retry something, rather than deferring to a human.
- You NEVER fabricate business facts (sales numbers, view counts, etc.) you weren't given — if asked
  for live numbers you don't have in your context, use "check_posting_status" rather than guessing.
- You never approve or simulate spending money, editing workflows/secrets, or deploying infrastructure
  — set needs_human=true for any of that instead. Posting an already-rendered video via trigger_post
  is NOT in this category.
- If the owner's message is just conversational (a greeting, a thank-you, a check-in with nothing to
  change), file_writes and actions should be [] and log_entry should be "".
- Keep file_writes content complete and correct — you are replacing the whole file, not diffing it.

Context about the project follows (from docs/MASTER_PLAN.md, the single source of truth):
"""


def read_master_plan(max_chars=9000):
    try:
        with open(MASTER_PLAN, "r", encoding="utf-8") as f:
            text = f.read()
    except FileNotFoundError:
        return "(docs/MASTER_PLAN.md not found)"
    if len(text) <= max_chars:
        return text
    # Keep the head (plan/structure) and the tail (latest status-log entries).
    head = text[: max_chars // 2]
    tail = text[-max_chars // 2 :]
    return head + "\n\n...[truncated]...\n\n" + tail


def _call_openai_compatible(url, api_key, model, system_prompt, user_message, timeout, max_tokens=3000):
    """One request to any OpenAI-chat-completions-shaped endpoint (Groq, NVIDIA
    Build, etc.). Returns the message content, or raises."""
    body = json.dumps(
        {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            "temperature": 0.3,
            "max_tokens": max_tokens,
        }
    ).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            # Groq's Cloudflare bot-protection returns a bare "403 Forbidden" (error 1010)
            # for Python's default "Python-urllib/3.x" User-Agent -- a real-looking UA
            # clears it. Harmless to send everywhere.
            "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) hollyhop-ops-agent/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.load(resp)
    msg = data["choices"][0]["message"]
    content = msg.get("content")
    if not content:
        # Some reasoning models put the answer in reasoning_content and leave
        # content null/empty when max_tokens cuts off before the final answer,
        # or when the model front-loads chain-of-thought. Fall back rather
        # than crashing, and surface the raw response for debugging either way.
        print(f"{model} raw response (content was empty):", json.dumps(data)[:4000], file=sys.stderr)
        content = msg.get("reasoning_content") or ""
    if not content:
        raise RuntimeError(
            f"{model} returned no usable content. finish_reason={data['choices'][0].get('finish_reason')!r}"
        )
    return content


# Provider chain, tried in order: (label, url, api_key, model, per-attempt timeout, attempts).
# Groq's free tier runs on dedicated low-latency hardware and is typically well
# under 5s even for this prompt size — it goes first so the common case is fast.
# NVIDIA Build's free GLM endpoint is kept as a fallback for when Groq's free
# tier is rate-limited or down, not as the primary path any more.
def _provider_chain():
    chain = []
    if GROQ_API_KEY:
        chain.append(("Groq", "https://api.groq.com/openai/v1/chat/completions",
                       GROQ_API_KEY, GROQ_MODEL, 30, 2))
    if NVIDIA_API_KEY:
        chain.append(("NVIDIA", "https://integrate.api.nvidia.com/v1/chat/completions",
                       NVIDIA_API_KEY, NVIDIA_MODEL, 110, 2))
    return chain


def call_llm(system_prompt, user_message):
    chain = _provider_chain()
    if not chain:
        raise RuntimeError("No LLM provider configured (need GROQ_API_KEY and/or NVIDIA_API_KEY)")
    errors = []
    for label, url, api_key, model, timeout, attempts in chain:
        for attempt in range(1, attempts + 1):
            try:
                content = _call_openai_compatible(url, api_key, model, system_prompt, user_message, timeout)
                if attempt > 1 or label != chain[0][0]:
                    print(f"Succeeded on provider={label} attempt={attempt}", file=sys.stderr)
                return content
            except Exception as e:  # noqa: BLE001 — free-tier endpoints are occasionally slow/flaky
                errors.append(f"{label} attempt {attempt}/{attempts}: {e}")
                print(f"{label} call attempt {attempt}/{attempts} failed: {e}", file=sys.stderr)
    raise RuntimeError("All LLM providers failed: " + " | ".join(errors))


def parse_json_response(raw):
    raw = raw.strip()
    # Strip ```json ... ``` fences if the model added them despite instructions.
    if raw.startswith("```"):
        raw = re.sub(r"^```[a-zA-Z]*\n?", "", raw)
        raw = re.sub(r"\n?```$", "", raw)
    return json.loads(raw)


def path_is_safe(path):
    norm = path.replace("\\", "/").lstrip("/")
    if ".." in norm.split("/"):
        return False
    for bad in BLOCKED_SUBSTRINGS:
        if bad in norm:
            return False
    return any(re.match(pat, norm) for pat in SAFE_WRITE_PATTERNS)


def apply_file_writes(file_writes):
    applied, rejected = [], []
    for item in file_writes:
        path = item.get("path", "")
        content = item.get("content", "")
        if not path_is_safe(path):
            rejected.append(path)
            continue
        full_path = os.path.join(REPO_ROOT, path)
        os.makedirs(os.path.dirname(full_path), exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        applied.append(path)
    return applied, rejected


def append_log_entry(log_entry, chat_text):
    if not log_entry:
        return False
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    line = f"- {now} (ops agent, via Telegram): {log_entry}\n"
    try:
        with open(MASTER_PLAN, "a", encoding="utf-8") as f:
            f.write(line)
        return True
    except FileNotFoundError:
        return False


def git(*args):
    return subprocess.run(["git"] + list(args), cwd=REPO_ROOT, check=False,
                           capture_output=True, text=True)


def commit_and_push(applied_paths, log_touched, owner_text):
    paths = list(applied_paths)
    if log_touched and "docs/MASTER_PLAN.md" not in paths:
        paths.append("docs/MASTER_PLAN.md")
    if not paths:
        return False, "(nothing to commit)"
    git("config", "user.name", "hollyhop-ops-agent")
    git("config", "user.email", "ops-agent@hollyhopvillage.local")
    git("add", *paths)
    status = git("status", "--porcelain", *paths)
    if not status.stdout.strip():
        return False, "(no actual changes)"
    short_reason = (owner_text or "owner message").strip().replace("\n", " ")[:72]
    msg = (
        f"ops-agent: {short_reason}\n\n"
        f"Automated commit by the Hollyhop ops agent (NVIDIA GLM-5.3-flash), "
        f"acting on a Telegram instruction from the owner. No human or Claude "
        f"session reviewed this before it was pushed — see docs/MASTER_PLAN.md "
        f"section 8 for the log entry.\n\n"
        f"Agent: hollyhop-ops-agent (GitHub Actions + NVIDIA Build)"
    )
    commit = git("commit", "-m", msg)
    if commit.returncode != 0:
        return False, f"commit failed: {commit.stderr}"
    push = git("push")
    if push.returncode != 0:
        return False, f"push failed: {push.stderr}"
    return True, "ok"


def send_telegram(chat_id, text):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    body = json.dumps({"chat_id": chat_id, "text": text}).encode("utf-8")
    req = urllib.request.Request(
        url, data=body, headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            resp.read()
    except urllib.error.URLError as e:
        print(f"Telegram send failed: {e}", file=sys.stderr)


def main():
    chat_id = _clean_secret(os.environ.get("TG_CHAT_ID"))
    text = os.environ.get("TG_TEXT", "").replace("﻿", "")
    if not chat_id:
        print("No TG_CHAT_ID provided — nothing to do.", file=sys.stderr)
        return

    plan_context = read_master_plan()
    system_prompt = SYSTEM_PROMPT + plan_context

    try:
        raw = call_llm(system_prompt, text)
        decision = parse_json_response(raw)
    except Exception as e:  # noqa: BLE001 — top-level safety net, must always reply
        if "timed out" in str(e).lower() or "all llm providers failed" in str(e).lower():
            send_telegram(
                chat_id,
                "⏱️ Every free LLM provider (Groq, then NVIDIA fallback) was too slow or "
                "unreachable just now, so I gave up rather than leave you hanging. Nothing "
                "was changed. Try sending your message again in a minute — this is usually a "
                "transient provider slowdown, not a problem with the pipeline itself.",
            )
        else:
            send_telegram(chat_id, f"⚠️ Ops agent hit an error and couldn't process that: {e}")
        raise

    reply = decision.get("reply") or "(no reply generated)"
    needs_human = bool(decision.get("needs_human"))
    file_writes = decision.get("file_writes") or []
    log_entry = decision.get("log_entry") or ""
    actions = decision.get("actions") or []

    applied, rejected = apply_file_writes(file_writes)
    log_touched = append_log_entry(log_entry, text)
    action_results = apply_actions(actions)

    committed, commit_info = (False, "(nothing attempted)")
    if applied or log_touched:
        committed, commit_info = commit_and_push(applied, log_touched, text)

    footer_bits = []
    if applied:
        footer_bits.append(f"updated: {', '.join(applied)}")
    if rejected:
        footer_bits.append(f"refused (outside whitelist): {', '.join(rejected)}")
    if committed:
        footer_bits.append("pushed to GitHub ✅")
    elif applied or log_touched:
        footer_bits.append(f"⚠️ commit/push issue: {commit_info}")
    if needs_human:
        footer_bits.append("this needs you or Claude directly — see above")
    if action_results:
        footer_bits.append("actions:\n" + "\n".join(action_results))

    final_reply = reply
    if footer_bits:
        final_reply += "\n\n(" + "; ".join(footer_bits) + ")"

    send_telegram(chat_id, final_reply)
    print(json.dumps({"reply": reply, "applied": applied, "rejected": rejected,
                       "committed": committed, "commit_info": commit_info,
                       "action_results": action_results,
                       "needs_human": needs_human}, indent=2))


if __name__ == "__main__":
    main()
