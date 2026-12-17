import re, requests

UA_HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

def extract(url):
    r = requests.get(url, headers=UA_HEAD, timeout=30)
    html = r.text
    formats = []

    # HD / SD
    for q, pat in [("hd", r'"playable_url_quality_hd":"([^"]+)"'),
                   ("sd", r'"playable_url":"([^"]+)')]:
        m = re.search(pat, html)
        if m:
            url_ = m.group(1).replace("\\/", "/").replace("\\u0025", "%")
            formats.append({"type": "video", "quality": q,
                            "ext": "mp4", "url": url_})

    # title
    t = re.search(r'<title>(.*?)</title>', html)
    title = t.group(1) if t else "Facebook video"

    if not formats:
        return None
    return {
        "platform": "facebook",
        "title": title,
        "formats": formats
    }