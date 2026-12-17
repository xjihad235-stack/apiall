import re, json, requests

UA_HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

# ------------------ xHamster ------------------
def _xhamster(url):
    r = requests.get(url, headers=UA_HEAD, timeout=30)
    html = r.text
    m = re.search(r'"h264":\{"[^"]*":"([^"]+)"', html)
    if not m:
        m = re.search(r'"url":"(https://[^"]+\.mp4[^"]*)"', html)
    if not m:
        return None
    t = re.search(r'<title>(.*?)</title>', html)
    return {
        "platform": "xhamster",
        "title": t.group(1) if t else "",
        "formats": [{"type": "video", "ext": "mp4", "quality": "hd",
                     "url": m.group(1).replace("\\/", "/")}]
    }

# ------------------ XNXX ------------------
def _xnxx(url):
    r = requests.get(url, headers=UA_HEAD, timeout=30)
    html = r.text
    m = re.search(r'URL_MP4\s*=\s*"([^"]+)"', html)
    if not m:
        m = re.search(r'html5player\.setVideoUrlHigh\(\s*\'([^\']+)\'', html)
    if not m:
        return None
    t = re.search(r'<title>(.*?)</title>', html)
    return {
        "platform": "xnxx",
        "title": t.group(1) if t else "",
        "formats": [{"type": "video", "ext": "mp4", "quality": "hd",
                     "url": m.group(1)}]
    }

# ------------------ xVideos ------------------
def _xvideos(url):
    r = requests.get(url, headers=UA_HEAD, timeout=30)
    html = r.text
    m = re.search(r'html5player\.setVideoUrlHigh\(\s*"([^"]+)"', html)
    if not m:
        m = re.search(r'setVideoUrlLow\(\s*"([^"]+)"', html)
    if not m:
        return None
    t = re.search(r'<title>(.*?)</title>', html)
    return {
        "platform": "xvideos",
        "title": t.group(1) if t else "",
        "formats": [{"type": "video", "ext": "mp4", "quality": "hd",
                     "url": m.group(1)}]
    }

# ------------------ Pornhub ------------------
def _pornhub(url):
    r = requests.get(url, headers=UA_HEAD, timeout=30)
    html = r.text
    m = re.search(r'"quality":"1080p","videoUrl":"([^"]+)"', html) or \
        re.search(r'"quality":"720p","videoUrl":"([^"]+)"', html) or \
        re.search(r'"videoUrl":"([^"]+)"', html)
    if not m:
        return None
    t = re.search(r'<title>(.*?)</title>', html)
    return {
        "platform": "pornhub",
        "title": t.group(1) if t else "",
        "formats": [{"type": "video", "ext": "mp4", "quality": "hd",
                     "url": m.group(1).replace("\\/", "/")}]
    }

def extract(url, site):
    if site == "xhamster": return _xhamster(url)
    if site == "xnxx":     return _xnxx(url)
    if site == "xvideos":  return _xvideos(url)
    if site == "pornhub":  return _pornhub(url)
    return None