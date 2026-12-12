import json
import urllib.request

JSON_URL = "https://raw.githubusercontent.com/ZapprTV/channels/main/it/dtt/national.json"
LOGO_BASE = "https://raw.githubusercontent.com/ZapprTV/channels/main/logos"
GROUP_NAME = "Zappr Nazionale"


def resolve_logo(logo_val):
    if not logo_val or not isinstance(logo_val, str):
        return ""
    if logo_val.startswith(("http://", "https://")):
        return logo_val
    if logo_val.endswith(".svg"):
        return f"{LOGO_BASE}/{logo_val}"
    return f"{LOGO_BASE}/{logo_val}.png"


def is_direct_http_stream(url):
    return isinstance(url, str) and url.startswith(("http://", "https://"))


def emit_entry(lines, name, url, logo, lcn=None):
    clean_name = str(name).replace(",", " ").strip()
    logo_url = resolve_logo(logo)
    tvg_logo = f' tvg-logo="{logo_url}"' if logo_url else ""
    tvg_chno = f' tvg-chno="{lcn}"' if lcn is not None else ""
    lines.append(f'#EXTINF:-1{tvg_chno}{tvg_logo} group-title="{GROUP_NAME}",{clean_name}')
    lines.append(url)


def main():
    req = urllib.request.Request(JSON_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    lines = ["#EXTM3U"]
    channels = data.get("channels", []) if isinstance(data, dict) else []

    for ch in channels:
        if not isinstance(ch, dict):
            continue

        if not ch.get("license") and is_direct_http_stream(ch.get("url")):
            emit_entry(lines, ch.get("name", "Canale"), ch["url"], ch.get("logo"), ch.get("lcn"))

        for sub in ch.get("hbbtv") or []:
            if not isinstance(sub, dict) or "categorySeparator" in sub:
                continue
            if not sub.get("license") and is_direct_http_stream(sub.get("url")):
                parent_name = str(ch.get("name", "")).strip()
                sub_name = str(sub.get("name", "Sub")).strip()
                full_name = f"{parent_name} - {sub_name}" if parent_name else sub_name
                sub_lcn = f"{ch.get('lcn')}.{sub.get('sublcn')}" if ch.get("lcn") and sub.get("sublcn") else None
                emit_entry(lines, full_name, sub["url"], sub.get("logo") or ch.get("logo"), sub_lcn)

    with open("playlist.m3u", "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
