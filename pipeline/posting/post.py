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
def instagram(meta, dry):
    if dry:
        return "dry-run"
    ig, tok = os.environ["META_IG_USER_ID"], os.environ["META_PAGE_TOKEN"]
    r = requests.post(f"{GRAPH}/{ig}/media", data={
        "media_type": "REELS", "upload_type": "resumable", "caption": caption_text(meta)[:2200],
        "share_to_feed": "true", "is_ai_generated": "true", "access_token": tok}).json()
    cid, uri = r["id"], r["uri"]
    body = open(meta["file"], "rb").read()  # send as bytes (a file stream got HTTP 400 from rupload)
    up = requests.post(uri, data=body, headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(len(body)),
                                                 "Content-Type": "application/octet-stream"})
    if up.status_code != 200:
        raise RuntimeError(f"upload {up.status_code}: {up.text[:300]}")
    for _ in range(60):  # wait for processing
        st = requests.get(f"{GRAPH}/{cid}", params={"fields": "status_code", "access_token": tok}).json()
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") == "ERROR":
            raise RuntimeError(st)
        time.sleep(10)
    if os.environ.get("NO_PUBLISH") == "1":  # test mode: upload + process only
        return f"uploaded-not-published {cid}"
    pub = requests.post(f"{GRAPH}/{ig}/media_publish", data={"creation_id": cid, "access_token": tok}).json()
    return pub.get("id", pub)


# ---------------- Facebook Page Reels ----------------
def facebook(meta, dry):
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


TARGETS = {"youtube": youtube, "instagram": instagram, "facebook": facebook}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("meta"); ap.add_argument("--only", default="youtube,instagram,facebook"); ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    meta = json.load(open(a.meta))
    results = {}
    for name in a.only.split(","):
        try:
            results[name] = TARGETS[name](meta, a.dry_run)
        except Exception as e:  # one platform failing must not stop the others
            results[name] = f"ERROR: {e!r}"[:500]
    print(json.dumps({"id": meta["id"], "results": results}, indent=2, default=str))
    json.dump(results, open(a.meta.replace(".json", ".posted.json"), "w"), indent=2, default=str)
