import json
import urllib.request

JSON_URL = "https://raw.githubusercontent.com/ZapprTV/channels/main/it/dtt/national.json"
LOGO_BASE = "https://raw.githubusercontent.com/ZapprTV/channels/main/logos"
GROUP_NAME = "DTT Italia"

# Opzionale: se hai un URL EPG in formato XMLTV (.xml o .xml.gz), inseriscilo qui.
# Lascia vuoto "" se preferisci configurare l'EPG direttamente dentro IPTV Extreme.
EPG_XMLTV_URL = ""

BLOCKED_TYPES = {"iframe", "popup", "redirect", "web", "html"}


def resolve_logo(logo_val):
    if not logo_val or not isinstance(logo_val, str):
        return ""
    if logo_val.startswith(("http://", "https://")):
        return logo_val
    if logo_val.endswith(".svg"):
        return f"{LOGO_BASE}/{logo_val}"
    return f"{LOGO_BASE}/{logo_val}.png"


def is_direct_playable_stream(item):
    if not isinstance(item, dict):
        return False
    if item.get("license"):
        return False
    ch_type = str(item.get("type", "")).lower().strip()
    if ch_type in BLOCKED_TYPES:
        return False
    url = item.get("url")
    if not isinstance(url, str) or not url.startswith(("http://", "https://")):
        return False
    clean_url = url.split("?", 1)[0].lower()
    return clean_url.endswith((".m3u8", ".mpd"))


def sort_key(entry):
    return (entry["lcn_num"], entry["sublcn_num"], entry["name"].lower())


def parse_lcn(lcn_val):
    try:
        return int(lcn_val)
    except (TypeError, ValueError):
        return 999999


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

        if is_direct_playable_stream(ch):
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
            if is_direct_playable_stream(sub):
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
