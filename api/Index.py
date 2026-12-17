
import sys, os, re, json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask, request, jsonify, redirect, Response
import requests

from extractors import youtube, tiktok, instagram, facebook, twitter, terabox, adult

app = Flask(__name__)

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"

# ---------------- auto detect ----------------
def detect(url):
    u = url.lower()
    if "youtube.com/shorts" in u or "youtu.be/shorts" in u:
        return "youtube_short"
    if "youtube.com" in u or "youtu.be" in u:
        return "youtube"
    if "tiktok.com" in u:
        return "tiktok_story" if "/story/" in u or "story" in u and "/video/" not in u else "tiktok"
    if "instagram.com/stories" in u or "/stories/" in u:
        return "instagram_story"
    if "instagram.com" in u:
        return "instagram"
    if "facebook.com" in u or "fb.watch" in u:
        return "facebook"
    if "twitter.com" in u or "x.com" in u:
        return "twitter"
    if "terabox" in u or "1024tera" in u or "4shared" in u:
        return "terabox"
    if "spotify.com" in u:
        return "spotify"
    if "xhamster" in u:
        return "xhamster"
    if "xnxx" in u:
        return "xnxx"
    if "xvideos" in u:
        return "xvideos"
    if "pornhub" in u:
        return "pornhub"
    return None

# ---------------- handlers ----------------
def handle_youtube(url, short=False):
    vid = youtube.extract_id(url)
    if not vid:
        return {"error": "Invalid YouTube URL"}
    return {
        "platform": "youtube_short" if short else "youtube",
        "id": vid,
        "title": youtube.get_title(vid),
        "formats": youtube.get_formats(vid, short=short),
    }

def handle_tiktok(url):
    data = tiktok.extract(url, story=False)
    if not data:
        return {"error": "TikTok extraction failed"}
    return data

def handle_tiktok_story(url):
    data = tiktok.extract(url, story=True)
    if not data:
        return {"error": "TikTok story extraction failed"}
    return data

def handle_instagram(url):
    data = instagram.extract(url, story=False)
    if not data:
        return {"error": "Instagram extraction failed"}
    return data

def handle_instagram_story(url):
    data = instagram.extract(url, story=True)
    if not data:
        return {"error": "Instagram story extraction failed"}
    return data

def handle_facebook(url):
    data = facebook.extract(url)
    if not data:
        return {"error": "Facebook extraction failed"}
    return data

def handle_twitter(url):
    data = twitter.extract(url)
    if not data:
        return {"error": "Twitter extraction failed"}
    return data

def handle_terabox(url):
    data = terabox.extract(url)
    if not data:
        return {"error": "Terabox extraction failed"}
    return data

def handle_spotify(url):
    data = youtube.spotify_extract(url)  # reuse module; implement below
    if not data:
        return {"error": "Spotify extraction failed"}
    return data

def handle_adult(url, site):
    data = adult.extract(url, site=site)
    if not data:
        return {"error": f"{site} extraction failed"}
    return data

# ---------------- routes ----------------
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "api": "VANTHRO",
        "version": "1.0",
        "usage": "/api?url=VIDEO_URL",
        "supported": [
            "YouTube", "YouTube Shorts", "TikTok", "TikTok Story",
            "Instagram", "Instagram Story", "Facebook", "Twitter/X",
            "Terabox", "Spotify", "xHamster", "XNXX", "xVideos", "Pornhub"
        ]
    })

@app.route("/api", methods=["GET"])
@app.route("/api/", methods=["GET"])
def api():
    url = request.args.get("url", "").strip()
    if not url:
        return jsonify({"error": "Missing 'url' parameter"}), 400

    kind = detect(url)
    if not kind:
        return jsonify({"error": "Unsupported URL"}), 400

    try:
        if kind == "youtube":        result = handle_youtube(url, short=False)
        elif kind == "youtube_short":result = handle_youtube(url, short=True)
        elif kind == "tiktok":       result = handle_tiktok(url)
        elif kind == "tiktok_story": result = handle_tiktok_story(url)
        elif kind == "instagram":    result = handle_instagram(url)
        elif kind == "instagram_story": result = handle_instagram_story(url)
        elif kind == "facebook":     result = handle_facebook(url)
        elif kind == "twitter":      result = handle_twitter(url)
        elif kind == "terabox":      result = handle_terabox(url)
        elif kind == "spotify":      result = handle_spotify(url)
        elif kind in ("xhamster","xnxx","xvideos","pornhub"):
            result = handle_adult(url, kind)
        else:
            result = {"error": "Unsupported"}
    except Exception as e:
        return jsonify({"error": str(e), "platform": kind}), 500

    result["api"] = "VANTHRO"
    result["source_url"] = url
    return jsonify(result)

@app.route("/download")
def download():
    """Proxy download: /download?file=ENCODED_URL"""
    f = request.args.get("file")
    if not f:
        return jsonify({"error": "Missing file"}), 400
    headers = {"User-Agent": UA, "Referer": request.args.get("ref", "")}
    r = requests.get(f, headers=headers, stream=True, timeout=60)
    return Response(
        r.iter_content(chunk_size=65536),
        content_type=r.headers.get("Content-Type", "application/octet-stream"),
        headers={"Content-Disposition": "attachment"}
    )

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 3000)))
