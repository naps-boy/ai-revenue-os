"""Post finished videos to YouTube Shorts, Instagram Reels and Facebook Reels.

TikTok: the API only allows private posts for unaudited apps, so TikTok videos are posted
by hand from the phone (the workflow uploads them to the daily "tiktok" folder / release).

Usage: python post.py dist/A-W1-01.json [--only youtube,instagram,facebook] [--dry-run]

Secrets (GitHub Actions secrets -> env):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN      (OAuth for the brand's YouTube channel)
  META_PAGE_TOKEN, META_PAGE_ID, META_IG_USER_ID       (Page token from our own Meta app in dev mode)
All network calls use only the official APIs.
"""
import json, os, sys, time, argparse
import requests

GRAPH = "https://graph.facebook.com/v25.0"


def caption_text(meta):
    return f"{meta['caption']}\n\n{' '.join(meta['hashtags'])}"


# ---------------- YouTube ----------------
def youtube(meta, dry):
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload
    if dry:
        return "dry-run"
    creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
                        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"])
    yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
    body = {
        "snippet": {"title": f"{meta['title']} #shorts"[:100], "description": caption_text(meta)[:4900],
                    "tags": [h.lstrip('#') for h in meta["hashtags"]], "categoryId": "1"},  # Film & Animation
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False,
                   "containsSyntheticMedia": True},  # AI label ("altered or synthetic content")
    }
    req = yt.videos().insert(part="snippet,status", body=body, media_body=MediaFileUpload(meta["file"], resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    return resp["id"]


# ---------------- Instagram Reels ----------------
def _ig_container(ig, tok, meta, **extra):
    r = requests.post(f"{GRAPH}/{ig}/media", data={
        "media_type": "REELS", "caption": caption_text(meta)[:2200],
        "share_to_feed": "true", "is_ai_generated": "true", "access_token": tok, **extra}).json()
    if "id" not in r:
        raise RuntimeError(f"container: {r}")
    return r


def _hosted_url(meta):
    """Public download link of the original file in this repo's release (the repo is public)."""
    tag, repo = os.environ.get("TAG"), os.environ.get("GITHUB_REPOSITORY")
    return f"https://github.com/{repo}/releases/download/{tag}/{meta['id']}.mp4" if tag and repo else None


def instagram_carousel(meta, dry):
    """Photo carousel (2-10 JPEGs at public URLs in meta['images'])."""
    if dry:
        return "dry-run"
    ig, tok = os.environ["META_IG_USER_ID"], os.environ["META_PAGE_TOKEN"]
    kids = []
    for url in meta["images"][:10]:
        r = requests.post(f"{GRAPH}/{ig}/media", data={"image_url": url, "is_carousel_item": "true",
                                                      "access_token": tok}).json()
        if "id" not in r:
            raise RuntimeError(f"carousel item {url}: {r}")
        kids.append(r["id"])
    r = requests.post(f"{GRAPH}/{ig}/media", data={"media_type": "CAROUSEL", "children": ",".join(kids),
                                                  "caption": caption_text(meta)[:2200], "access_token": tok}).json()
    if "id" not in r:
        raise RuntimeError(f"carousel container: {r}")
    cid = r["id"]
    for _ in range(30):
        st = requests.get(f"{GRAPH}/{cid}", params={"fields": "status_code", "access_token": tok}).json()
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError(st)
        time.sleep(5)
    pub = requests.post(f"{GRAPH}/{ig}/media_publish", data={"creation_id": cid, "access_token": tok}).json()
    if "id" not in pub:
        raise RuntimeError(f"publish: {pub}")
    return pub["id"]


def instagram(meta, dry):
    if meta.get("images"):
        return instagram_carousel(meta, dry)
    if dry:
        return "dry-run"
    ig, tok = os.environ["META_IG_USER_ID"], os.environ["META_PAGE_TOKEN"]
    body = open(meta["file"], "rb").read()  # send as bytes (a file stream got HTTP 400 from rupload)
    cid, why = None, []
    for attempt in range(2):  # rupload sometimes answers ProcessingFailedError for no clear reason: retry once
        r = _ig_container(ig, tok, meta, upload_type="resumable")
        up = requests.post(r["uri"], data=body, headers={"Authorization": f"OAuth {tok}", "offset": "0",
                                                          "file_size": str(len(body)), "Content-Type": "application/octet-stream"})
        if up.status_code == 200:
            cid = r["id"]
            break
        why.append(f"upload {up.status_code}: {up.text[:200]}")
        time.sleep(15)
    if cid is None and _hosted_url(meta):  # last resort: let Instagram fetch the file from the public release
        print("instagram: byte upload failed twice, trying video_url", why, flush=True)
        cid = _ig_container(ig, tok, meta, video_url=_hosted_url(meta))["id"]
    if cid is None:
        raise RuntimeError("; ".join(why))
    for _ in range(60):  # wait for processing
        st = requests.get(f"{GRAPH}/{cid}", params={"fields": "status_code,status", "access_token": tok}).json()
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError(st)
        time.sleep(10)
    if os.environ.get("NO_PUBLISH") == "1":  # test mode: upload + process only
        return f"uploaded-not-published {cid}"
    pub = requests.post(f"{GRAPH}/{ig}/media_publish", data={"creation_id": cid, "access_token": tok}).json()
    if "id" not in pub:
        raise RuntimeError(f"publish: {pub}")
    return pub["id"]


# ---------------- Facebook Page Reels ----------------
def facebook_photos(meta, dry):
    """Multi-photo Page post from public image URLs in meta['images']."""
    if dry:
        return "dry-run"
    page, tok = os.environ["META_PAGE_ID"], os.environ["META_PAGE_TOKEN"]
    ids = []
    for url in meta["images"][:10]:
        r = requests.post(f"{GRAPH}/{page}/photos", data={"url": url, "published": "false", "access_token": tok}).json()
        if "id" not in r:
            raise RuntimeError(f"photo {url}: {r}")
        ids.append(r["id"])
    data = {"message": caption_text(meta)[:5000], "access_token": tok}
    for i, pid in enumerate(ids):
        data[f"attached_media[{i}]"] = json.dumps({"media_fbid": pid})
    r = requests.post(f"{GRAPH}/{page}/feed", data=data).json()
    if "id" not in r:
        raise RuntimeError(f"feed: {r}")
    return r["id"]


def facebook(meta, dry):
    if meta.get("images"):
        return facebook_photos(meta, dry)
    if dry:
        return "dry-run"
    page, tok = os.environ["META_PAGE_ID"], os.environ["META_PAGE_TOKEN"]
    start = requests.post(f"{GRAPH}/{page}/video_reels", data={"upload_phase": "start", "access_token": tok}).json()
    vid, url = start["video_id"], start["upload_url"]
    body = open(meta["file"], "rb").read()
    up = requests.post(url, data=body, headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(len(body)),
                                                "Content-Type": "application/octet-stream"})
    if up.status_code != 200:
        raise RuntimeError(f"upload {up.status_code}: {up.text[:300]}")
    fin = requests.post(f"{GRAPH}/{page}/video_reels", data={
        "upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
        "description": caption_text(meta)[:5000], "access_token": tok}).json()
    return fin


def account_report():
    """Public numbers only (followers, recent posts, views) - printed in the run log; never prints tokens."""
    out = {}
    tok = os.environ.get("META_PAGE_TOKEN", "")
    def g(path, **kw):
        kw["access_token"] = tok
        r = requests.get(f"{GRAPH}/{path}", params=kw, timeout=60).json()
        return r
    try:
        ig = os.environ["META_IG_USER_ID"]
        out["instagram"] = g(ig, fields="username,name,biography,website,followers_count,follows_count,media_count,profile_picture_url")
        media = g(f"{ig}/media", fields="caption,timestamp,like_count,comments_count,media_product_type", limit=25).get("data", [])
        rows = []
        for m in media:
            ins = g(f"{m['id']}/insights", metric="views,reach,saved,shares,total_interactions")
            vals = {d["name"]: d["values"][0]["value"] for d in ins.get("data", [])} if "data" in ins else {"err": str(ins.get("error", {}).get("message", ""))[:80]}
            if len(rows) < 3:  # length of the newest posts, to tell which video the owner posted by hand
                try:
                    import subprocess
                    u = g(m["id"], fields="media_url").get("media_url")
                    vals["secs"] = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", u], capture_output=True, text=True, timeout=60).stdout.strip() if u else None
                except Exception:  # noqa: BLE001
                    vals["secs"] = "?"
            rows.append({"t": m.get("timestamp"), "type": m.get("media_product_type"), "likes": m.get("like_count"),
                         "comments": m.get("comments_count"), **vals, "cap": (m.get("caption") or "")[:50]})
        out["instagram_recent"] = rows
        acc = g(f"{ig}/insights", metric="reach,follower_count", period="day")
        out["instagram_daily"] = acc.get("data", acc.get("error"))
    except Exception as e:  # noqa: BLE001
        out["instagram_error"] = repr(e)[:300]
    try:
        page = os.environ["META_PAGE_ID"]
        out["facebook"] = g(page, fields="name,about,website,link,category,followers_count,fan_count")
        vids = g(f"{page}/videos", fields="title,description,created_time,length", limit=25).get("data", [])
        rows = []
        for v in vids:
            ins = g(f"{v['id']}/video_insights", metric="total_video_views,blue_reels_play_count,post_impressions_unique")
            vals = {d["name"]: d["values"][0]["value"] for d in ins.get("data", [])} if "data" in ins else {"err": str(ins.get("error", {}).get("message", ""))[:80]}
            rows.append({"t": v.get("created_time"), **vals, "cap": (v.get("title") or v.get("description") or "")[:50]})
        out["facebook_recent"] = rows
    except Exception as e:  # noqa: BLE001
        out["facebook_error"] = repr(e)[:300]
    try:
        from google.oauth2.credentials import Credentials
        from googleapiclient.discovery import build
        creds = Credentials(None, refresh_token=os.environ["YT_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
                            client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"])
        yt = build("youtube", "v3", credentials=creds, cache_discovery=False)
        out["youtube"] = yt.channels().list(part="snippet,statistics,status", mine=True).execute().get("items", [{}])[0].get("statistics")
    except Exception as e:  # noqa: BLE001
        out["youtube_error"] = repr(e)[:400]
    return out


TARGETS = {"youtube": youtube, "instagram": instagram, "facebook": facebook}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("meta"); ap.add_argument("--only", default="youtube,instagram,facebook"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    meta = json.load(open(a.meta))
    if meta.get("report"):  # release "account-report" holds a stub; run: gh workflow run post.yml -f video_id=REPORT -f tag=account-report
        print("ACCOUNT REPORT", json.dumps(account_report(), indent=1, default=str))
        json.dump({}, open(a.meta.replace(".json", ".posted.json"), "w"))
        sys.exit(0)
    results = {}
    pf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paused.txt")
    paused = {l.split("#")[0].strip() for l in open(pf, encoding="utf-8-sig")} - {""} if os.path.exists(pf) else set()
    for name in a.only.split(","):
        if name in paused:
            results[name] = "PAUSED"  # see pipeline/posting/paused.txt
            continue
        try:
            results[name] = TARGETS[name](meta, a.dry_run)
        except Exception as e:  # one platform failing must not stop the others
            results[name] = f"ERROR: {e!r}"[:500]
    print(json.dumps({"id": meta["id"], "results": results}, indent=2, default=str))
    json.dump(results, open(a.meta.replace(".json", ".posted.json"), "w"), indent=2, default=str)
