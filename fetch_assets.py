import gzip
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

TOKEN = os.environ.get("PANDASCORE_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("Erro: defina a variavel de ambiente PANDASCORE_TOKEN.")

BASE_URL = "https://api.pandascore.co/csgo"
LIQUIPEDIA_API = "https://liquipedia.net/counterstrike/api.php"

UA_PANDA = "CS2ProManager-AssetFetcher/3.0"
UA_LIQUIPEDIA = "CS2ProManager-AssetFetcher/3.0 (https://github.com/shiikwoo/CS2-Pro-Manager; non-commercial fan project)"

PANDA_HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json",
    "User-Agent": UA_PANDA,
}

LIQUI_HEADERS = {
    "Accept": "application/json",
    "Accept-Encoding": "gzip",
    "User-Agent": UA_LIQUIPEDIA,
}

# Nomes exatos na PandaScore (resolve Vitality, Spirit, FaZe, G2, Liquid, 9z)
PANDA_TEAM_ALIASES = {
    "VIT":  ["Vitality", "Team Vitality"],
    "SPR":  ["Spirit", "Team Spirit"],
    "FAZE": ["FaZe", "FaZe Clan"],
    "G2":   ["G2", "G2 Esports"],
    "TL":   ["Liquid", "Team Liquid"],
    "9Z":   ["9z", "9z Team"],
    "NAVI": ["Natus Vincere", "NAVI"],
    "AUR":  ["Aurora Gaming", "Eternal Fire", "Aurora"],
    "BB":   ["BetBoom Team", "BetBoom"],
    "PAIN": ["paiN Gaming", "paiN"],
    "IMP":  ["Imperial Esports", "Imperial"],
    "MGLZ": ["The MongolZ", "TheMongolz"],
    "SHK":  ["Sharks Esports", "Sharks"],
    "SNG":  ["Sangal Esports", "Sangal"],
    "LVG":  ["Lynn Vision Gaming", "Lynn Vision"],
}

# Titulos exatos na Liquipedia Counter-Strike
LIQUI_TEAM_TITLES = {
    "VIT":  "Team Vitality",
    "SPR":  "Team Spirit",
    "FAZE": "FaZe Clan",
    "G2":   "G2 Esports",
    "TL":   "Team Liquid",
    "9Z":   "9z Team",
    "NAVI": "Natus Vincere",
    "AUR":  "Aurora Gaming",
    "BB":   "BetBoom Team",
    "PAIN": "paiN Gaming",
    "IMP":  "Imperial Esports",
    "MGLZ": "The MongolZ",
}

# Nicks com pagina desambiguada na Liquipedia
LIQUI_PLAYER_TITLES = {
    "snow":   "Snow (Brazilian player)",
    "max":    "Max (Uruguayan player)",
    "hadesM": "Hades (Polish player)",
    "jottA":  "JottAAA",
    "ryu":    "Ryu (Lithuanian player)",
    "PR":     "PR",
    "try":    "Try",
    "doc":    "Doc (Brazilian player)",
}

TEAMS = [
  [
    "VIT",
    "Team Vitality",
    [
      "apEX",
      "ZywOo",
      "flameZ",
      "ropz",
      "mezii"
    ]
  ],
  [
    "SPR",
    "Team Spirit",
    [
      "chopper",
      "sh1ro",
      "donk",
      "zont1x",
      "magixx"
    ]
  ],
  [
    "MOUZ",
    "MOUZ",
    [
      "Brollan",
      "torzsi",
      "xertioN",
      "Spinx",
      "Jimpphat"
    ]
  ],
  [
    "FLC",
    "Team Falcons",
    [
      "kyxsan",
      "m0NESY",
      "NiKo",
      "TeSeS",
      "Magisk"
    ]
  ],
  [
    "NAVI",
    "NAVI",
    [
      "Aleksib",
      "w0nderful",
      "jL",
      "b1t",
      "iM"
    ]
  ],
  [
    "MGLZ",
    "The MongolZ",
    [
      "bLitz",
      "910",
      "Senzu",
      "Techno",
      "mzinho"
    ]
  ],
  [
    "FUR",
    "FURIA",
    [
      "FalleN",
      "molodoy",
      "YEKINDAR",
      "KSCERATO",
      "yuurih"
    ]
  ],
  [
    "FAZE",
    "FaZe Clan",
    [
      "karrigan",
      "broky",
      "EliGE",
      "frozen",
      "rain"
    ]
  ],
  [
    "G2",
    "G2 Esports",
    [
      "Snax",
      "hades",
      "malbsMd",
      "HeavyGod",
      "huNter-"
    ]
  ],
  [
    "AUR",
    "Aurora / Eternal Fire",
    [
      "MAJ3R",
      "woxic",
      "XANTARES",
      "Wicadia",
      "jottAAA"
    ]
  ],
  [
    "TL",
    "Team Liquid",
    [
      "siuhy",
      "ultimate",
      "NertZ",
      "Twistzz",
      "NAF"
    ]
  ],
  [
    "AST",
    "Astralis",
    [
      "HooXi",
      "device",
      "jabbi",
      "stavn",
      "Staehr"
    ]
  ],
  [
    "VP",
    "Virtus.pro",
    [
      "electroNic",
      "ICY",
      "FL1T",
      "fame",
      "FL4MUS"
    ]
  ],
  [
    "PAIN",
    "paiN Gaming",
    [
      "biguzera",
      "nqz",
      "snow",
      "dav1deuS",
      "dgt"
    ]
  ],
  [
    "3DM",
    "3DMAX",
    [
      "Maka",
      "Lucky",
      "Graviti",
      "Ex3rcice",
      "bodyy"
    ]
  ],
  [
    "HERO",
    "HEROIC",
    [
      "LNZ",
      "SunPayus",
      "tN1R",
      "yxngstxr",
      "xfl0ud"
    ]
  ],
  [
    "COL",
    "Complexity",
    [
      "JT",
      "hallzerk",
      "Grim",
      "cxzi",
      "nicx"
    ]
  ],
  [
    "GL",
    "GamerLegion",
    [
      "ztr",
      "sl3nd",
      "PR",
      "REZ",
      "Tauson"
    ]
  ],
  [
    "MIBR",
    "MIBR",
    [
      "exit",
      "saffee",
      "insani",
      "Lucaozy",
      "brnz4n"
    ]
  ],
  [
    "SAW",
    "SAW",
    [
      "MUTiRiS",
      "story",
      "ag1l",
      "cej0t",
      "AZUWU"
    ]
  ],
  [
    "BIG",
    "BIG",
    [
      "tabseN",
      "hyped",
      "JDC",
      "Krimbo",
      "kyuubii"
    ]
  ],
  [
    "BB",
    "BetBoom",
    [
      "Boombl4",
      "zorte",
      "Ax1Le",
      "Magnojez",
      "S1ren"
    ]
  ],
  [
    "B8",
    "B8",
    [
      "npl",
      "headtr1ck",
      "alex666",
      "esenthial",
      "kensizor"
    ]
  ],
  [
    "M80",
    "M80",
    [
      "s1n",
      "slaxz-",
      "Lake",
      "Swisher",
      "reck"
    ]
  ],
  [
    "WC",
    "Wildcard",
    [
      "stanislaw",
      "phzy",
      "Sonic",
      "JBa",
      "susp"
    ]
  ],
  [
    "IMP",
    "Imperial",
    [
      "VINI",
      "try",
      "noway",
      "decenty",
      "chayJESUS"
    ]
  ],
  [
    "LGC",
    "Legacy",
    [
      "lux",
      "saadzin",
      "dumau",
      "latto",
      "n1ssim"
    ]
  ],
  [
    "NEM",
    "Nemiga",
    [
      "1eeR",
      "khaN",
      "zweih",
      "riskyb0b",
      "Xant3r"
    ]
  ],
  [
    "NIP",
    "Ninjas in Pyjamas",
    [
      "Snappi",
      "r1nkle",
      "sjuush",
      "ewjerkz",
      "arrozdoce"
    ]
  ],
  [
    "FNC",
    "fnatic",
    [
      "fear",
      "jambo",
      "MATYS",
      "blameF",
      "KRIMZ"
    ]
  ],
  [
    "ENCE",
    "ENCE",
    [
      "gla1ve",
      "podi",
      "xKacpersky",
      "Neityu",
      "sdy"
    ]
  ],
  [
    "PUA",
    "Passion UA",
    [
      "Topa",
      "Woro2k",
      "Kvem",
      "jackasmo",
      "zeRRoFIX"
    ]
  ],
  [
    "9Z",
    "9z Team",
    [
      "max",
      "martinezSa",
      "HUASOPEEK",
      "adamS",
      "buda"
    ]
  ],
  [
    "RED",
    "RED Canids",
    [
      "coldzera",
      "hen1",
      "venomzera",
      "felps",
      "nython"
    ]
  ],
  [
    "FLX",
    "Fluxo",
    [
      "arT",
      "history",
      "kye",
      "piriajr",
      "mlhzin"
    ]
  ],
  [
    "NRG",
    "NRG",
    [
      "nitr0",
      "oSee",
      "HexT",
      "Jeorge",
      "br0"
    ]
  ],
  [
    "OG",
    "OG",
    [
      "Chr1zN",
      "nicoodoz",
      "spooke",
      "Buzz",
      "F1KU"
    ]
  ],
  [
    "MNT",
    "Monte",
    [
      "hadesM",
      "Gizmy",
      "DemQQ",
      "ryu",
      "legoo"
    ]
  ],
  [
    "LVG",
    "Lynn Vision",
    [
      "Westmelon",
      "z4kr",
      "Starry",
      "EmiliaQAQ",
      "C4LLM3SU3"
    ]
  ],
  [
    "SNG",
    "Sangal",
    [
      "jottA",
      "danistzz",
      "yxng",
      "SaMey",
      "L00m1"
    ]
  ],
  [
    "SHK",
    "Sharks",
    [
      "gafolo",
      "doc",
      "rdnzao",
      "koala",
      "peu"
    ]
  ],
  [
    "BST",
    "BESTIA",
    [
      "Noktse",
      "tomaszin",
      "luchov",
      "naz",
      "cass1n"
    ]
  ]
]

_last_liqui_call = 0.0
_liqui_blocked = False


def slugify_player(name: str) -> str:
    return re.sub(r"[^a-z0-9_-]", "", name.lower())


def read_response_bytes(resp) -> bytes:
    raw = resp.read()
    if resp.headers.get("Content-Encoding", "").lower() == "gzip":
        return gzip.decompress(raw)
    return raw


def panda_get(path: str, params: dict):
    qs = urllib.parse.urlencode(params)
    url = f"{BASE_URL}{path}?{qs}"
    req = urllib.request.Request(url, headers=PANDA_HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(read_response_bytes(resp).decode("utf-8"))
    except Exception as e:
        print(f"  [PandaScore warn] {path} {params}: {e}")
        return []


def liqui_get(params: dict):
    global _last_liqui_call, _liqui_blocked
    if _liqui_blocked:
        return {}
    elapsed = time.time() - _last_liqui_call
    if elapsed < 2.2:
        time.sleep(2.2 - elapsed)
    qs = urllib.parse.urlencode(params)
    url = f"{LIQUIPEDIA_API}?{qs}"
    req = urllib.request.Request(url, headers=LIQUI_HEADERS)
    _last_liqui_call = time.time()
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            return json.loads(read_response_bytes(resp).decode("utf-8"))
    except urllib.error.HTTPError as e:
        print(f"  [Liquipedia HTTP {e.code}] {params.get('titles') or params.get('search')}")
        if e.code in (403, 429):
            _liqui_blocked = True
            print("  [Liquipedia] Bloqueio/Rate-Limit detectado — encerrando consultas Liquipedia nesta execucao.")
        return {}
    except Exception as e:
        print(f"  [Liquipedia warn] {e}")
        return {}


def download_image(url: str, dest: str, use_liqui_ua: bool = False) -> bool:
    if not url:
        return False
    headers = {"User-Agent": UA_LIQUIPEDIA if use_liqui_ua else UA_PANDA}
    req = urllib.request.Request(url, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            ctype = (resp.headers.get("Content-Type") or "").lower()
            if ctype and "image" not in ctype and "octet-stream" not in ctype:
                return False
            data = resp.read()
        if len(data) < 600:
            return False
        with open(dest, "wb") as f:
            f.write(data)
        return True
    except Exception as e:
        print(f"  [DL warn] {url}: {e}")
        return False


def extract_infobox_image(wikitext: str, is_player: bool):
    if not wikitext:
        return None
    # Para times, prioriza imagedark (fica otimo no tema escuro do jogo) ou image
    keys = ["image"] if is_player else ["imagedark", "image", "image_dark"]
    for key in keys:
        pattern = r"\|\s*" + key + r"\s*=\s*([^\n|{}]+)"
        m = re.search(pattern, wikitext, re.IGNORECASE)
        if m:
            val = m.group(1).strip()
            val = re.sub(r"<!--.*?-->", "", val).strip()
            if val and "." in val and not val.lower().startswith("http"):
                val = val.replace("File:", "").replace("Image:", "").strip()
                return val
    return None


def liquipedia_batch_fetch_images(title_items: list, is_player: bool) -> dict:
    """
    title_items: lista de tuplas (key_id, liquipedia_title)
    Retorna dict: key_id -> image_url (PNG/JPG ja redimensionado)
    """
    if not title_items or _liqui_blocked:
        return {}

    # Passo 1: Buscar wikitext em lotes de 20 paginas por requisicao
    key_to_file = {}
    batch_size = 20
    for i in range(0, len(title_items), batch_size):
        if _liqui_blocked:
            break
        batch = title_items[i : i + batch_size]
        titles_str = "|".join(t for _, t in batch)
        data = liqui_get({
            "action": "query",
            "titles": titles_str,
            "redirects": "1",
            "prop": "revisions",
            "rvprop": "content",
            "rvslots": "main",
            "format": "json",
        })
        q = data.get("query") or {}
        norm_map = {x["from"]: x["to"] for x in q.get("normalized") or []}
        redir_map = {x["from"]: x["to"] for x in q.get("redirects") or []}

        pages_by_title = {}
        for pid, pinfo in (q.get("pages") or {}).items():
            if str(pid) == "-1":
                continue
            revs = pinfo.get("revisions") or []
            if not revs:
                continue
            slot = (revs[0].get("slots") or {}).get("main") or revs[0]
            content = slot.get("*") or slot.get("content") or ""
            pages_by_title[(pinfo.get("title") or "").lower()] = content

        for key_id, raw_title in batch:
            t = norm_map.get(raw_title, raw_title)
            for _ in range(3):
                if t in redir_map:
                    t = redir_map[t]
                else:
                    break
            wt = pages_by_title.get(t.lower()) or pages_by_title.get(raw_title.lower())
            fname = extract_infobox_image(wt, is_player=is_player)
            if fname:
                key_to_file[key_id] = fname

    if not key_to_file or _liqui_blocked:
        return {}

    # Passo 2: Resolver File:<nome> para URL real via imageinfo (em lotes de 20)
    # iiurlwidth=400 faz o MediaWiki devolver PNG mesmo se o logo original for SVG!
    file_to_url = {}
    unique_files = list(set(key_to_file.values()))
    for i in range(0, len(unique_files), batch_size):
        if _liqui_blocked:
            break
        fbatch = unique_files[i : i + batch_size]
        ftitles = "|".join(f"File:{fn}" for fn in fbatch)
        data = liqui_get({
            "action": "query",
            "titles": ftitles,
            "prop": "imageinfo",
            "iiprop": "url|mime",
            "iiurlwidth": "400" if is_player else "300",
            "format": "json",
        })
        q = data.get("query") or {}
        norm_map = {x["from"]: x["to"] for x in q.get("normalized") or []}
        url_by_title = {}
        for pid, pinfo in (q.get("pages") or {}).items():
            if str(pid) == "-1":
                continue
            ii = (pinfo.get("imageinfo") or [{}])[0]
            u = ii.get("thumburl") or ii.get("url")
            if u and not u.lower().endswith(".svg"):
                url_by_title[(pinfo.get("title") or "").lower()] = u

        for fn in fbatch:
            ft = norm_map.get(f"File:{fn}", f"File:{fn}")
            u = url_by_title.get(ft.lower()) or url_by_title.get(f"file:{fn}".lower())
            if u:
                file_to_url[fn] = u

    result = {}
    for key_id, fn in key_to_file.items():
        if fn in file_to_url:
            result[key_id] = file_to_url[fn]
    return result


def fetch_panda_team_and_roster(tag: str, name: str):
    queries = PANDA_TEAM_ALIASES.get(tag.upper(), [name.split("/")[0].strip()])
    best_team = None

    for q in queries:
        # 1. Tenta filtro exato primeiro (evita pegar time Academy!)
        exact = panda_get("/teams", {"filter[name]": q, "per_page": 10})
        time.sleep(0.18)
        for item in exact:
            if item.get("image_url"):
                return item
        if exact and not best_team:
            best_team = exact[0]

        # 2. Busca ampla ignorando times Academy/Fe/Young
        results = panda_get("/teams", {"search[name]": q, "per_page": 15})
        time.sleep(0.18)
        for item in results:
            nm = (item.get("name") or "").lower()
            if any(bad in nm for bad in ("academy", " fe", "female", "young", "rising", "nxt", "weplay")):
                continue
            acr = (item.get("acronym") or "").upper()
            if (acr == tag.upper() or nm == q.lower()) and item.get("image_url"):
                return item
        for item in results:
            nm = (item.get("name") or "").lower()
            if any(bad in nm for bad in ("academy", " fe", "female", "young", "rising")):
                continue
            if item.get("image_url"):
                best_team = item
                break
        if best_team and best_team.get("image_url"):
            break

    return best_team


def find_panda_player_photo(pname: str, roster_map: dict):
    low = pname.lower()
    if low in roster_map and roster_map[low]:
        return roster_map[low]

    exact_res = panda_get("/players", {"filter[name]": pname, "per_page": 10})
    time.sleep(0.18)
    for item in exact_res:
        if (item.get("name") or "").lower() == low and item.get("image_url"):
            return item.get("image_url")

    search_res = panda_get("/players", {"search[name]": pname, "per_page": 25})
    time.sleep(0.18)
    for item in search_res:
        if (item.get("name") or "").lower() == low and item.get("image_url"):
            return item.get("image_url")

    return None


def main():
    os.makedirs("assets/logos", exist_ok=True)
    os.makedirs("assets/players", exist_ok=True)
    os.makedirs("assets/newgens", exist_ok=True)

    gitkeep = os.path.join("assets/newgens", ".gitkeep")
    if not os.path.exists(gitkeep):
        with open(gitkeep, "w", encoding="utf-8") as f:
            f.write("")

    logos_panda_ok = 0
    logos_liqui_ok = 0
    players_panda_ok = 0
    players_liqui_ok = 0

    still_missing_logos = []    # (tag, name, dest)
    still_missing_players = []  # (pname, tag, dest)

    # FASE 1: PandaScore (com aliases corretos p/ Vitality, Spirit, FaZe, G2, Liquid, 9z)
    for tag, name, roster in TEAMS:
        logo_dest = os.path.join("assets/logos", f"{tag.upper()}.png")
        need_logo = not os.path.exists(logo_dest)
        need_any_player = any(
            not os.path.exists(os.path.join("assets/players", f"{slugify_player(p)}.png"))
            for p in roster
        )
        if not need_logo and not need_any_player:
            continue

        roster_photo_map = {}
        team_obj = fetch_panda_team_and_roster(tag, name)
        if team_obj:
            for pl in team_obj.get("players") or []:
                nm = (pl.get("name") or "").lower()
                if nm and pl.get("image_url"):
                    roster_photo_map[nm] = pl.get("image_url")

        if need_logo:
            if team_obj and team_obj.get("image_url") and download_image(team_obj["image_url"], logo_dest, use_liqui_ua=False):
                logos_panda_ok += 1
                print(f"[PANDA LOGO OK] {tag} -> {logo_dest}")
            else:
                still_missing_logos.append((tag, name, logo_dest))

        for pname in roster:
            slug = slugify_player(pname)
            p_dest = os.path.join("assets/players", f"{slug}.png")
            if os.path.exists(p_dest):
                continue
            img_url = find_panda_player_photo(pname, roster_photo_map)
            if img_url and download_image(img_url, p_dest, use_liqui_ua=False):
                players_panda_ok += 1
                print(f"  [PANDA PLAYER OK] {pname} -> {p_dest}")
            else:
                still_missing_players.append((pname, tag, p_dest))

    # FASE 2: Liquipedia em Lotes (Infobox wikitext -> imageinfo -> download)
    final_missing_logos = []
    if still_missing_logos:
        logo_queries = [
            (tag, LIQUI_TEAM_TITLES.get(tag.upper(), name.split("/")[0].strip()))
            for tag, name, _ in still_missing_logos
        ]
        liqui_logo_urls = liquipedia_batch_fetch_images(logo_queries, is_player=False)
        for tag, name, dest in still_missing_logos:
            u = liqui_logo_urls.get(tag)
            if u and download_image(u, dest, use_liqui_ua=True):
                logos_liqui_ok += 1
                print(f"[LIQUI LOGO OK] {tag} -> {dest}")
            else:
                final_missing_logos.append(f"{tag} ({name})")
                print(f"[LOGO MISS] {tag} ({name})")

    final_missing_players = []
    if still_missing_players:
        player_queries = [
            (f"{pname}|{tag}", LIQUI_PLAYER_TITLES.get(pname, pname))
            for pname, tag, _ in still_missing_players
        ]
        liqui_player_urls = liquipedia_batch_fetch_images(player_queries, is_player=True)
        for pname, tag, dest in still_missing_players:
            key = f"{pname}|{tag}"
            u = liqui_player_urls.get(key)
            if u and download_image(u, dest, use_liqui_ua=True):
                players_liqui_ok += 1
                print(f"  [LIQUI PLAYER OK] {pname} -> {dest}")
            else:
                final_missing_players.append(f"{pname} ({tag})")
                print(f"  [PLAYER MISS] {pname} ({tag})")

    print("\n" + "=" * 55)
    print("Concluido (v3)!")
    print(f"Novos logos via PandaScore: {logos_panda_ok} | via Liquipedia: {logos_liqui_ok}")
    print(f"Novas fotos via PandaScore: {players_panda_ok} | via Liquipedia: {players_liqui_ok}")
    if final_missing_logos:
        print(f"Logos ainda ausentes ({len(final_missing_logos)}): " + ", ".join(final_missing_logos))
    if final_missing_players:
        print(f"Jogadores ainda ausentes ({len(final_missing_players)}): " + ", ".join(final_missing_players))
    print("=" * 55)


if __name__ == "__main__":
    main()
