import re
import urllib.request

STREAMS_M3U_URL = "https://raw.githubusercontent.com/iptv-org/iptv/refs/heads/master/streams/it.m3u"
EPG_XMLTV_URL = "https://www.open-epg.com/files/italy.xml.gz"

# Mappa LCN (Nazionali + Calabria): chiave normalizzata -> (lcn, gruppo)
LCN_MAP = {
    "rai 1": (1, "Nazionali"),
    "rai 2": (2, "Nazionali"),
    "rai 3": (3, "Nazionali"),
    "rai 3 tgr calabria": (3, "Calabria"),
    "rete 4": (4, "Nazionali"),
    "rete4": (4, "Nazionali"),
    "canale 5": (5, "Nazionali"),
    "canale5": (5, "Nazionali"),
    "italia 1": (6, "Nazionali"),
    "italia1": (6, "Nazionali"),
    "la7": (7, "Nazionali"),
    "tv8": (8, "Nazionali"),
    "nove": (9, "Nazionali"),
    "20": (20, "Nazionali"),
    "mediaset 20": (20, "Nazionali"),
    "rai 4": (21, "Nazionali"),
    "iris": (22, "Nazionali"),
    "rai 5": (23, "Nazionali"),
    "rai movie": (24, "Nazionali"),
    "rai premium": (25, "Nazionali"),
    "cielo": (26, "Nazionali"),
    "twentyseven": (27, "Nazionali"),
    "27": (27, "Nazionali"),
    "tv2000": (28, "Nazionali"),
    "la7d": (29, "Nazionali"),
    "la7 cinema": (29, "Nazionali"),
    "real time": (31, "Nazionali"),
    "qvc": (32, "Nazionali"),
    "food network": (33, "Nazionali"),
    "giallo": (38, "Nazionali"),
    "super": (47, "Nazionali"),
    "rai news 24": (48, "Nazionali"),
    "italia 2": (49, "Nazionali"),
    "mediaset italia 2": (49, "Nazionali"),
    "sky tg24": (50, "Nazionali"),
    "tgcom24": (51, "Nazionali"),
    "dmax": (52, "Nazionali"),
    "rai storia": (54, "Nazionali"),
    "mediaset extra": (55, "Nazionali"),
    "hgtv": (56, "Nazionali"),
    "rai scuola": (57, "Nazionali"),
    "rai sport": (58, "Nazionali"),
    "sportitalia": (60, "Nazionali"),
    "il sole 24 ore tv": (63, "Nazionali"),
    "supertennis": (64, "Nazionali"),
    "deejay tv": (69, "Nazionali"),
    "radio italia tv": (70, "Nazionali"),
    # Emittenti / riferimenti area Calabria
    "calabria tv": (13, "Calabria"),
    "video calabria": (10, "Calabria"),
    "lac tv": (11, "Calabria"),
    "lac news 24": (111, "Calabria"),
    "telemia": (12, "Calabria"),
    "rtc telecalabria": (14, "Calabria"),
    "ten tv": (15, "Calabria"),
    "esperienzatv": (17, "Calabria"),
    "esperienza tv": (17, "Calabria"),
}


def normalize_name(name: str) -> str:
    s = name.lower().strip()
    s = re.sub(r"\b(hd|fhd|sd|it|italia|tv)\b", " ", s)
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def match_lcn(channel_name: str, tvg_id: str):
    for raw in (channel_name, tvg_id):
        if not raw:
            continue
        norm = normalize_name(raw)
        if norm in LCN_MAP:
            return LCN_MAP[norm]
        for key, val in LCN_MAP.items():
            if re.search(rf"\b{re.escape(key)}\b", norm):
                return val
    return (9000, "Altri Canali IT")


def parse_streams_m3u(content: str):
    items = []
    current_extinf = None
    for line in content.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF:"):
            current_extinf = line
        elif line.startswith(("http://", "https://")) and current_extinf:
            parts = current_extinf.split(",", 1)
            attrs_part = parts[0]
            title = parts[1].strip() if len(parts) > 1 else "Canale"

            tvg_id_m = re.search(r'tvg-id="([^"]*)"', attrs_part)
            tvg_logo_m = re.search(r'tvg-logo="([^"]*)"', attrs_part)

            tvg_id = tvg_id_m.group(1).strip() if tvg_id_m else ""
            tvg_logo = tvg_logo_m.group(1).strip() if tvg_logo_m else ""

            lcn_num, group_name = match_lcn(title, tvg_id)
            items.append({
                "lcn": lcn_num,
                "group": group_name,
                "tvg_id": tvg_id,
                "tvg_logo": tvg_logo,
                "title": title.replace(",", " ").strip(),
                "url": line,
            })
            current_extinf = None
    return items


def main():
    req = urllib.request.Request(STREAMS_M3U_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw_m3u = resp.read().decode("utf-8", errors="replace")

    items = parse_streams_m3u(raw_m3u)
    items.sort(key=lambda x: (x["lcn"], x["title"].lower()))

    header = "#EXTM3U"
    if EPG_XMLTV_URL.strip():
        header = f'#EXTM3U x-tvg-url="{EPG_XMLTV_URL.strip()}"'

    out_lines = [header]
    for it in items:
        tvg_id_attr = f' tvg-id="{it["tvg_id"]}"' if it["tvg_id"] else ""
        tvg_logo_attr = f' tvg-logo="{it["tvg_logo"]}"' if it["tvg_logo"] else ""
        chno_attr = f' tvg-chno="{it["lcn"]}"'
        out_lines.append(
            f'#EXTINF:-1{tvg_id_attr}{chno_attr}{tvg_logo_attr} group-title="{it["group"]}",{it["title"]}'
        )
        out_lines.append(it["url"])

    with open("playlist.m3u", "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
