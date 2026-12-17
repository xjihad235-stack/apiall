import re, json, requests

UA_HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

def extract_id(url):
    patterns = [
        r"(?:v=|/shorts/|youtu\.be/|/embed/|/live/)([A-Za-z0-9_-]{11})"
    ]
    for p in patterns:
        m = re.search(p, url)
        if m: return m.group(1)
    return None

def _player_response(vid):
    """Pull the JSON directly from YouTube watch page (no yt-dlp)."""
    url = f"https://www.youtube.com/watch?v={vid}&hl=en&bpctr=9999999999&has_verified=1"
    r = requests.get(url, headers=UA_HEAD, timeout=30)
    if r.status_code != 200: return None
    m = re.search(r"ytInitialPlayerResponse\s*=\s*(\{.+?\});", r.text, re.S)
    if not m: return None
    return json.loads(m.group(1))

def get_title(vid):
    pr = _player_response(vid)
    if not pr: return None
    return pr.get("videoDetails", {}).get("title")

def _pick_formats(pr, short=False):
    streaming = pr.get("streamingData", {})
    formats = streaming.get("formats", []) + streaming.get("adaptiveFormats", [])
    out = []

    for f in formats:
        mime = f.get("mimeType", "")
        url = f.get("url")
        if not url:
            continue
        if "video/mp4" in mime:
            out.append({
                "type": "video",
                "quality": f.get("qualityLabel") or f.get("quality") or "unknown",
                "ext": "mp4",
                "has_audio": f.get("audioQuality") is not None,
                "url": url,
                "size": f.get("contentLength")
            })
        elif "audio/mp4" in mime or "audio/webm" in mime:
            out.append({
                "type": "audio",
                "quality": f.get("audioQuality", "unknown"),
                "ext": "mp4" if "mp4" in mime else "webm",
                "url": url,
                "size": f.get("contentLength")
            })
    # sort videos by height
    out.sort(key=lambda x: (x["type"], x["quality"] or ""), reverse=True)
    return out

def get_formats(vid, short=False):
    pr = _player_response(vid)
    if not pr:
        return []
    return _pick_formats(pr, short=short)

# ---------------- Spotify ----------------
def spotify_extract(url):
    """Spotify public open.spotify.com track/album/playlist → use oEmbed + track id.
    Provides a preview MP3 URL through the public embed endpoint."""
    m = re.search(r"(track|album|playlist)/([A-Za-z0-9]+)", url)
    if not m:
        return None
    kind, sid = m.group(1), m.group(2)

    oembed = requests.get("https://open.spotify.com/oembed",
                          params={"url": url}, timeout=20).json()
    result = {
        "platform": "spotify",
        "type": kind,
        "id": sid,
        "title": oembed.get("title"),
        "thumbnail": oembed.get("thumbnail_url"),
        "author": oembed.get("author_name"),
        "formats": []
    }

    if kind == "track":
        # fetch embed page -> preview mp3 stored in JSON
        emb = requests.get(f"https://open.spotify.com/embed/track/{sid}",
                           headers=UA_HEAD, timeout=20).text
        m2 = re.search(r'"audioPreview":\{"url":"(https:[^"]+)"', emb)
        if m2:
            result["formats"].append({
                "type": "audio",
                "quality": "preview",
                "ext": "mp3",
                "url": m2.group(1).replace("\\u0026", "&")
            })
    return result