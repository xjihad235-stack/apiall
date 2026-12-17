import re, json, requests

UA_HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
            "Referer": "https://www.tiktok.com/"}

def _sid(url):
    m = re.search(r"(?:video|photo|story)/(\d+)", url)
    return m.group(1) if m else None

def extract(url, story=False):
    r = requests.get(url, headers=UA_HEAD, timeout=30, allow_redirects=True)
    html = r.text

    # __UNIVERSAL_DATA_FOR_REHYDRATION__
    m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>',
                  html, re.S)
    if not m:
        return None
    try:
        data = json.loads(m.group(1))
    except Exception:
        return None

    item = None
    scope = data.get("__DEFAULT_SCOPE__", {})
    if story:
        item = scope.get("webapp.video-detail", {}).get("itemInfo", {}).get("itemStruct")
    else:
        item = scope.get("webapp.video-detail", {}).get("itemInfo", {}).get("itemStruct")
    if not item:
        # try story scope
        item = scope.get("webapp.story-detail", {}).get("itemInfo", {}).get("itemStruct")
    if not item:
        return None

    video = item.get("video", {}) or {}
    formats = []
    for k in ("playAddr", "downloadAddr"):
        u = video.get(k)
        if u:
            u = u.replace("&amp;", "&")
            formats.append({"type": "video", "quality": "hd", "ext": "mp4", "url": u})
    if video.get("playAddr"):
        formats.append({"type": "video", "quality": "sd", "ext": "mp4",
                        "url": video["playAddr"]})

    music = item.get("music", {}) or {}
    if music.get("playUrl"):
        formats.append({"type": "audio", "quality": "original",
                        "ext": "mp3", "url": music["playUrl"]})

    # images (photo slideshow)
    for img in (item.get("imagePost", {}) or {}).get("images", []):
        url_ = img.get("imageURL", {}).get("urlList", [None])[-1]
        if url_:
            formats.append({"type": "image", "quality": "hd",
                            "ext": "jpg", "url": url_})

    return {
        "platform": "tiktok_story" if story else "tiktok",
        "id": item.get("id"),
        "title": (item.get("desc") or "")[:120],
        "author": (item.get("author", {}) or {}).get("uniqueId"),
        "thumbnail": (video.get("cover") or ""),
        "formats": formats,
    }
