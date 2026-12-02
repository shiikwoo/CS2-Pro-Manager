import gzip
import json
import os
import re
import time
import urllib.parse
import urllib.request

TOKEN = os.environ.get("PANDASCORE_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("Erro: defina a variavel de ambiente PANDASCORE_TOKEN.")

BASE_URL = "https://api.pandascore.co/csgo"
LIQUIPEDIA_API = "https://liquipedia.net/counterstrike/api.php"

UA_PANDA = "CS2ProManager-AssetFetcher/2.0"
UA_LIQUIPEDIA = "CS2ProManager-AssetFetcher/2.0 (https://github.com/CS2-Pro-Manager; non-commercial fan project)"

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

# Nomes alternativos para melhorar a busca em casos especificos
TEAM_ALIASES = {
    "NAVI": ["Natus Vincere", "NAVI"],
    "AUR": ["Aurora Gaming", "Eternal Fire", "Aurora"],
    "BB": ["BetBoom Team", "BetBoom"],
    "PAIN": ["paiN Gaming", "paiN"],
    "IMP": ["Imperial Esports", "Imperial"],
    "MGLZ": ["The MongolZ", "TheMongolz"],
    "SHK": ["Sharks Esports", "Sharks"],
    "SNG": ["Sangal Esports", "Sangal"],
    "LVG": ["Lynn Vision Gaming", "Lynn Vision"],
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
    global _last_liqui_call
    # Respeita o limite de requisicoes da Liquipedia (~2.2s entre chamadas)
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
    except Exception as e:
        print(f"  [Liquipedia warn] {params.get('titles') or params.get('search')}: {e}")
        return {}


def is_valid_image_url(url: str, is_player: bool) -> bool:
    if not url:
        return False
    low = url.lower()
    if low.endswith(".svg"):
        return False
    bad_tokens = ["flag", "placeholder", "silhouette", "default", "no_photo", "cs2_icon", "csgo_icon"]
    if is_player:
        bad_tokens.extend(["allmode", "darkmode", "lightmode", "team_logo", "_logo"])
    return not any(tok in low for tok in bad_tokens)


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
        if len(data) < 800:
            return False
        with open(dest, "wb") as f:
            f.write(data)
        return True
    except Exception as e:
        print(f"  [DL warn] {url}: {e}")
        return False


def liquipedia_find_image(title: str, is_player: bool) -> str | None:
    # 1. Tenta busca direta pelo titulo (com redirecionamento automatico)
    data = liqui_get({
        "action": "query",
        "titles": title,
        "redirects": "1",
        "prop": "pageimages",
        "piprop": "original|thumbnail",
        "pithumbsize": "400",
        "format": "json",
    })
    pages = (data.get("query") or {}).get("pages") or {}
    for pid, pinfo in pages.items():
        if str(pid) == "-1":
            continue
        orig = (pinfo.get("original") or {}).get("source")
        thumb = (pinfo.get("thumbnail") or {}).get("source")
        for candidate in (orig, thumb):
            if is_valid_image_url(candidate, is_player):
                return candidate

    # 2. Se nao encontrou a pagina exata, usa opensearch para achar o titulo correto (ex: maiusculas/minusculas)
    search_data = liqui_get({
        "action": "opensearch",
        "search": title,
        "limit": "5",
        "namespace": "0",
        "format": "json",
    })
    if isinstance(search_data, list) and len(search_data) >= 2 and search_data[1]:
        matches = search_data[1]
        best_title = next((m for m in matches if m.lower() == title.lower()), matches[0])
        if best_title.lower() != title.lower():
            data2 = liqui_get({
                "action": "query",
                "titles": best_title,
                "redirects": "1",
                "prop": "pageimages",
                "piprop": "original|thumbnail",
                "pithumbsize": "400",
                "format": "json",
            })
            pages2 = (data2.get("query") or {}).get("pages") or {}
            for pid, pinfo in pages2.items():
                if str(pid) == "-1":
                    continue
                orig = (pinfo.get("original") or {}).get("source")
                thumb = (pinfo.get("thumbnail") or {}).get("source")
                for candidate in (orig, thumb):
                    if is_valid_image_url(candidate, is_player):
                        return candidate
    return None


def fetch_panda_team_and_roster(tag: str, name: str):
    queries = TEAM_ALIASES.get(tag.upper(), [name.split("/")[0].strip()])
    best_team = None

    for q in queries:
        results = panda_get("/teams", {"search[name]": q, "per_page": 10})
        time.sleep(0.20)
        for item in results:
            acr = (item.get("acronym") or "").upper()
            nm = (item.get("name") or "").lower()
            if acr == tag.upper() or nm == q.lower():
                best_team = item
                if item.get("image_url"):
                    return best_team
        if not best_team and results:
            best_team = next((x for x in results if x.get("image_url")), results[0])
        if best_team and best_team.get("image_url"):
            break

    return best_team


def find_panda_player_photo(pname: str, roster_map: dict) -> str | None:
    low = pname.lower()
    # 1. Prioridade maxima: foto ja veio no elenco oficial do time na PandaScore!
    if low in roster_map and roster_map[low]:
        return roster_map[low]

    # 2. Filtro exato por nome (resolve nicks curtos como jL, b1t, PR, try, max, 910)
    exact_res = panda_get("/players", {"filter[name]": pname, "per_page": 10})
    time.sleep(0.20)
    for item in exact_res:
        if (item.get("name") or "").lower() == low and item.get("image_url"):
            return item.get("image_url")

    # 3. Busca ampla (25 resultados) priorizando correspondencia exata
    search_res = panda_get("/players", {"search[name]": pname, "per_page": 25})
    time.sleep(0.20)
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

    logos_ok = 0
    players_panda_ok = 0
    players_liqui_ok = 0
    missing_players = []
    missing_logos = []

    for tag, name, roster in TEAMS:
        logo_dest = os.path.join("assets/logos", f"{tag.upper()}.png")
        need_logo = not os.path.exists(logo_dest)
        need_any_player = any(
            not os.path.exists(os.path.join("assets/players", f"{slugify_player(p)}.png"))
            for p in roster
        )

        # Se logo e todos os 5 jogadores ja existem, pula o time inteiro
        if not need_logo and not need_any_player:
            continue

        roster_photo_map = {}
        team_obj = fetch_panda_team_and_roster(tag, name)
        if team_obj:
            for pl in team_obj.get("players") or []:
                nm = (pl.get("name") or "").lower()
                if nm and pl.get("image_url"):
                    roster_photo_map[nm] = pl.get("image_url")

        # 1. Logo do clube (PandaScore -> fallback Liquipedia)
        if need_logo:
            got_logo = False
            if team_obj and team_obj.get("image_url"):
                got_logo = download_image(team_obj["image_url"], logo_dest, use_liqui_ua=False)
            if not got_logo:
                search_title = TEAM_ALIASES.get(tag.upper(), [name.split("/")[0].strip()])[0]
                liqui_logo = liquipedia_find_image(search_title, is_player=False)
                if liqui_logo:
                    got_logo = download_image(liqui_logo, logo_dest, use_liqui_ua=True)
            if got_logo:
                logos_ok += 1
                print(f"[LOGO OK] {tag} -> {logo_dest}")
            else:
                missing_logos.append(f"{tag} ({name})")
                print(f"[LOGO MISS] {tag} ({name})")

        # 2. Fotos dos jogadores (Elenco PandaScore -> Filtro Exato PandaScore -> Fallback Liquipedia)
        for pname in roster:
            slug = slugify_player(pname)
            p_dest = os.path.join("assets/players", f"{slug}.png")
            if os.path.exists(p_dest):
                continue

            img_url = find_panda_player_photo(pname, roster_photo_map)
            if img_url and download_image(img_url, p_dest, use_liqui_ua=False):
                players_panda_ok += 1
                print(f"  [PANDA OK] {pname} -> {p_dest}")
                continue

            liqui_url = liquipedia_find_image(pname, is_player=True)
            if liqui_url and download_image(liqui_url, p_dest, use_liqui_ua=True):
                players_liqui_ok += 1
                print(f"  [LIQUI OK] {pname} -> {p_dest}")
                continue

            missing_players.append(f"{pname} ({tag})")
            print(f"  [PLAYER MISS] {pname} ({tag})")

    print("\n" + "=" * 50)
    print(f"Concluido!")
    print(f"Novos logos baixados: {logos_ok}")
    print(f"Novas fotos via PandaScore: {players_panda_ok}")
    print(f"Novas fotos via Liquipedia: {players_liqui_ok}")
    if missing_logos:
        print(f"Logos ainda ausentes ({len(missing_logos)}): " + ", ".join(missing_logos))
    if missing_players:
        print(f"Jogadores ainda ausentes ({len(missing_players)}): " + ", ".join(missing_players))
    print("=" * 50)


if __name__ == "__main__":
    main()
