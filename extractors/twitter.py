import re, requests, json

UA_HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

def extract(url):
    # Use fxtwitter API (public, no auth)
    api = "https://api.fxtwitter.com/i/status/" + url
    r = requests.get(api, headers=UA_HEAD, timeout=30)
    if r.status_code != 200:
        return None
    d = r.json()
    tweets = d.get("tweet", {})
    media = tweets.get("media", {})
    formats = []
    for v in media.get("videos", []):
        formats.append({"type": "video", "quality": "hd",
                        "ext": "mp4", "url": v.get("url")})
    for p in media.get("photos", []):
        formats.append({"type": "image", "ext": "jpg", "url": p.get("url")})
    return {
        "platform": "twitter",
        "title": (tweets.get("text") or "")[:120],
        "author": (tweets.get("author") or {}).get("screen_name"),
        "formats": formats
    }