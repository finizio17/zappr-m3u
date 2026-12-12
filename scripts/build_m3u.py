import json
import urllib.request
from urllib.parse import urlparse

JSON_URL = "https://raw.githubusercontent.com/ZapprTV/channels/refs/heads/main/it/dtt/national.json"
LOGO_BASE = "https://raw.githubusercontent.com/ZapprTV/channels/main/logos"
GROUP_NAME = "DTT Italia"

# Opzionale: inserisci qui un URL EPG in formato XMLTV (.xml o .xml.gz) se lo usi.
EPG_XMLTV_URL = ""

# Tipi che rappresentano pagine web, embed o popup (non flussi video diretti)
HTML_PAGE_TYPES = {"iframe", "popup", "redirect", "web", "html"}

# Domini noti di pagine web/embed che restituiscono HTML al player
HTML_PAGE_HOSTS = {
    "wbd.zappr.stream",
    "www.discoveryplus.com",
    "discoveryplus.com",
}


def resolve_logo(logo_val):
    if not logo_val or not isinstance(logo_val, str):
        return ""
    if logo_val.startswith(("http://", "https://")):
        return logo_val
    if logo_val.endswith(".svg"):
        return f"{LOGO_BASE}/{logo_val}"
    return f"{LOGO_BASE}/{logo_val}.png"


def is_html_or_webpage_stream(item):
    if not isinstance(item, dict):
        return True

    ch_type = str(item.get("type", "")).lower().strip()
    if ch_type in HTML_PAGE_TYPES:
        return True

    url = item.get("url")
    if not isinstance(url, str) or not url.strip().startswith(("http://", "https://")):
        return True

    parsed = urlparse(url.strip())
    host = (parsed.hostname or "").lower()
    path = (parsed.path or "").lower()

    if host in HTML_PAGE_HOSTS:
        return True

    if path.endswith((".html", ".htm")):
        return True

    return False


def parse_lcn(lcn_val):
    try:
        return int(lcn_val)
    except (TypeError, ValueError):
        return 999999


def sort_key(entry):
    return (entry["lcn_num"], entry["sublcn_num"], entry["name"].lower())


def main():
    req = urllib.request.Request(JSON_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    entries = []
    channels = data.get("channels", []) if isinstance(data, dict) else []

    for ch in channels:
        if not isinstance(ch, dict):
            continue

        base_lcn = ch.get("lcn")
        base_lcn_num = parse_lcn(base_lcn)

        # Mantiene anche i flussi con "license" (es. clearkey), escludendo solo pagine/embed HTML
        if not is_html_or_webpage_stream(ch):
            entries.append({
                "lcn_num": base_lcn_num,
                "sublcn_num": 0,
                "chno": str(base_lcn) if base_lcn is not None else "",
                "name": str(ch.get("name", "Canale")).replace(",", " ").strip(),
                "url": ch["url"].strip(),
                "logo": resolve_logo(ch.get("logo")),
            })

        for sub in ch.get("hbbtv") or []:
            if not isinstance(sub, dict) or "categorySeparator" in sub:
                continue
            if not is_html_or_webpage_stream(sub):
                sub_lcn = sub.get("sublcn")
                sub_lcn_num = parse_lcn(sub_lcn) if sub_lcn is not None else 1
                parent_name = str(ch.get("name", "")).strip()
                sub_name = str(sub.get("name", "Sub")).strip()
                full_name = f"{parent_name} - {sub_name}" if parent_name else sub_name
                chno = f"{base_lcn}.{sub_lcn}" if base_lcn is not None and sub_lcn is not None else ""
                entries.append({
                    "lcn_num": base_lcn_num,
                    "sublcn_num": sub_lcn_num,
                    "chno": chno,
                    "name": full_name.replace(",", " ").strip(),
                    "url": sub["url"].strip(),
                    "logo": resolve_logo(sub.get("logo") or ch.get("logo")),
                })

    entries.sort(key=sort_key)

    header = "#EXTM3U"
    if EPG_XMLTV_URL.strip():
        header = f'#EXTM3U x-tvg-url="{EPG_XMLTV_URL.strip()}"'

    lines = [header]
    for item in entries:
        tvg_chno = f' tvg-chno="{item["chno"]}"' if item["chno"] else ""
        tvg_logo = f' tvg-logo="{item["logo"]}"' if item["logo"] else ""
        lines.append(f'#EXTINF:-1{tvg_chno}{tvg_logo} group-title="{GROUP_NAME}",{item["name"]}')
        lines.append(item["url"])

    with open("playlist.m3u", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
