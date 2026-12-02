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
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json",
    "User-Agent": "CS2ProManager-AssetFetcher/1.0"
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

def slugify_player(name: str) -> str:
    return re.sub(r"[^a-z0-9_-]", "", name.lower())

def api_get(path: str, params: dict):
    qs = urllib.parse.urlencode(params)
    url = f"{BASE_URL}{path}?{qs}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"  [API warn] {path} {params}: {e}")
        return []

def download_image(url: str, dest: str) -> bool:
    if not url:
        return False
    req = urllib.request.Request(url, headers={"User-Agent": HEADERS["User-Agent"]})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = resp.read()
        if len(data) < 200:
            return False
        with open(dest, "wb") as f:
            f.write(data)
        return True
    except Exception as e:
        print(f"  [DL warn] {url}: {e}")
        return False

def main():
    os.makedirs("assets/logos", exist_ok=True)
    os.makedirs("assets/players", exist_ok=True)
    os.makedirs("assets/newgens", exist_ok=True)

    # Keep assets/newgens tracked in git
    gitkeep = os.path.join("assets/newgens", ".gitkeep")
    if not os.path.exists(gitkeep):
        with open(gitkeep, "w", encoding="utf-8") as f:
            f.write("")

    logos_ok = 0
    players_ok = 0

    for tag, name, roster in TEAMS:
        logo_dest = os.path.join("assets/logos", f"{tag.upper()}.png")
        if not os.path.exists(logo_dest):
            search_name = name.split("/")[0].strip()
            results = api_get("/teams", {"search[name]": search_name, "per_page": 5})
            img_url = None
            for item in results:
                if (item.get("acronym") or "").upper() == tag.upper() or (item.get("name") or "").lower() == search_name.lower():
                    img_url = item.get("image_url")
                    if img_url:
                        break
            if not img_url and results:
                img_url = next((x.get("image_url") for x in results if x.get("image_url")), None)
            if download_image(img_url, logo_dest):
                logos_ok += 1
                print(f"[LOGO OK] {tag} -> {logo_dest}")
            else:
                print(f"[LOGO MISS] {tag} ({name})")
            time.sleep(0.25)

        for pname in roster:
            slug = slugify_player(pname)
            p_dest = os.path.join("assets/players", f"{slug}.png")
            if os.path.exists(p_dest):
                continue
            results = api_get("/players", {"search[name]": pname, "per_page": 5})
            img_url = None
            for item in results:
                if (item.get("name") or "").lower() == pname.lower() and item.get("image_url"):
                    img_url = item.get("image_url")
                    break
            if not img_url and results:
                img_url = next((x.get("image_url") for x in results if x.get("image_url")), None)
            if download_image(img_url, p_dest):
                players_ok += 1
                print(f"  [PLAYER OK] {pname} -> {p_dest}")
            else:
                print(f"  [PLAYER MISS] {pname}")
            time.sleep(0.25)

    print(f"\nConcluido! Novos logos: {logos_ok} | Novas fotos de jogadores: {players_ok}")

if __name__ == "__main__":
    main()
