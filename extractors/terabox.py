import re, requests, json

UA_HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}

def extract(url):
    # Terabox public API used by third-party (no-login) services
    surl = re.search(r"/s/([A-Za-z0-9_-]+)", url)
    if not surl:
        return None
    share_id = surl.group(1)

    api = "https://www.terabox.com/share/list"
    params = {"app_id": "250528", "shorturl": share_id, "root": "1"}
    r = requests.get(api, params=params, headers=UA_HEAD, timeout=30)
    if r.status_code != 200:
        return None
    try:
        d = r.json()
    except Exception:
        return None
    list_ = d.get("list", [])
    if not list_:
        return None

    formats = []
    title = None
    for f in list_:
        title = title or f.get("server_filename")
        dlink = f.get("dlink")
        if dlink and "?fid=" not in dlink:
            dlink += f"?fid={f.get('fs_id')}"
        if dlink:
            formats.append({
                "type": "video" if f.get("server_filename","").lower().endswith(
                    (".mp4",".mkv",".mov",".webm")) else "file",
                "ext": f.get("server_filename","").split(".")[-1],
                "quality": "original",
                "url": dlink,
                "size": f.get("size")
            })
    return {
        "platform": "terabox",
        "title": title,
        "formats": formats
    }