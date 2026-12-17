import re, json, requests, urllib.parse

UA_HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

def extract(url, story=False):
    # 1) Try graphql shortcode endpoint (public, no login)
    code = None
    m = re.search(r"/(?:p|reel|tv)/([A-Za-z0-9_-]+)", url)
    if m:
        code = m.group(1)

    if code:
        api = "https://www.instagram.com/api/v1/media/{}_".format(numeric_id_from_code(code))
        headers = {**UA_HEAD,
                   "x-ig-app-id": "936619743392459",
                   "Referer": "https://www.instagram.com/"}
        r = requests.get(api, headers=headers, timeout=30)
        if r.status_code == 200:
            d = r.json()
            return _parse_api(d, code)

    # 2) Fallback: Page JSON in HTML
    r = requests.get(url, headers=UA_HEAD, timeout=30)
    m = re.search(r'"video_url":"([^"]+)"', r.text)
    if m:
        return {
            "platform": "instagram",
            "id": code,
            "title": "Instagram media",
            "formats": [{"type": "video", "ext": "mp4",
                         "url": m.group(1).replace("\\u0026", "&")}]
        }
    m = re.search(r'"display_url":"([^"]+)"', r.text)
    if m:
        return {
            "platform": "instagram",
            "id": code,
            "title": "Instagram media",
            "formats": [{"type": "image", "ext": "jpg",
                         "url": m.group(1).replace("\\u0026", "&")}]
        }
    return None

def numeric_id_from_code(code):
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
    return str(sum(alphabet.index(c) * (64 ** i) for i, c in enumerate(reversed(code))))

def _parse_api(d, code):
    item = d.get("items", [{}])[0] if d.get("items") else d
    formats = []
    if item.get("video_versions"):
        for v in item["video_versions"]:
            formats.append({"type": "video", "quality": v.get("type", "hd"),
                            "ext": "mp4", "url": v.get("url")})
    if item.get("image_versions2"):
        for c in item["image_versions2"].get("candidates", []):
            formats.append({"type": "image", "width": c.get("width"),
                            "ext": "jpg", "url": c.get("url")})
    return {
        "platform": "instagram" if not (item.get("product_type") == "story") else "instagram_story",
        "id": code,
        "title": (item.get("caption") or {}).get("text", "Instagram"),
        "formats": formats
    }