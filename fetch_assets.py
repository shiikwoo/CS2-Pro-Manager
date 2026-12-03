import os
import re
import time
import requests

TOKEN = os.environ.get("PANDASCORE_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("ERRO: Variável PANDASCORE_TOKEN não configurada nos Secrets do GitHub.")

HEADERS = {"Authorization": f"Bearer {TOKEN}", "Accept": "application/json"}
LOGOS_DIR = "assets/logos"
PLAYERS_DIR = "assets/players"
os.makedirs(LOGOS_DIR, exist_ok=True)
os.makedirs(PLAYERS_DIR, exist_ok=True)

def slugify_player(name: str) -> str:
    return re.sub(r"[^a-z0-9_-]", "", name.lower())

def parse_index_html(path="index.html"):
    with open(path, "r", encoding="utf-8") as f:
        html = f.read()

    m_rt = re.search(r"const REAL_TEAMS_DATA = \[(.*?)\];", html, re.DOTALL)
    if not m_rt:
        raise SystemExit("ERRO: REAL_TEAMS_DATA não encontrado em index.html")

    teams = []
    players = set()
    for line in m_rt.group(1).splitlines():
        s = line.strip()
        if s.startswith("{ name:'"):
            name = re.search(r"name:'([^']+)'", s).group(1)
            tag = re.search(r"tag:'([^']+)'", s).group(1).upper()
            teams.append((name, tag))
            for nm in re.findall(r"\['([^']+)','[A-Z]{2}',\d+,\d+", s):
                players.add(nm)

    m_fa = re.search(r"const REAL_FREE_AGENTS_DATA = \[(.*?)\];", html, re.DOTALL)
    if m_fa:
        for nm in re.findall(r"\['([^']+)','[A-Z]{2}',\d+,\d+", m_fa.group(1)):
            players.add(nm)

    return teams, sorted(players, key=lambda x: x.lower())

def download_image(url: str, dest: str) -> bool:
    try:
        r = requests.get(url, timeout=20)
        if r.status_code == 200 and len(r.content) > 500:
            with open(dest, "wb") as f:
                f.write(r.content)
            return True
    except Exception:
        pass
    return False

def fetch_team_logo(name: str, tag: str) -> bool:
    dest = os.path.join(LOGOS_DIR, f"{tag}.png")
    if os.path.exists(dest):
        return True

    for q in [name, tag]:
        try:
            r = requests.get(
                "https://api.pandascore.co/csgo/teams",
                headers=HEADERS,
                params={"search[name]": q, "per_page": 10},
                timeout=20,
            )
            if r.status_code == 200:
                data = r.json()
                # Prioriza match exato de nome ou sigla
                data.sort(
                    key=lambda t: (
                        (t.get("name") or "").lower() != name.lower(),
                        (t.get("acronym") or "").upper() != tag,
                    )
                )
                for t in data:
                    img = t.get("image_url")
                    if img and download_image(img, dest):
                        print(f"  [OK LOGO] {tag} ({name}) <- {t.get('name')}")
                        return True
        except Exception:
            pass
        time.sleep(0.35)
    return False

def fetch_player_photo(nick: str) -> bool:
    slug = slugify_player(nick)
    dest = os.path.join(PLAYERS_DIR, f"{slug}.png")
    if os.path.exists(dest):
        return True

    try:
        r = requests.get(
            "https://api.pandascore.co/csgo/players",
            headers=HEADERS,
            params={"search[name]": nick, "per_page": 10},
            timeout=20,
        )
        if r.status_code == 200:
            data = r.json()
            data.sort(key=lambda p: (p.get("name") or "").lower() != nick.lower())
            for p in data:
                img = p.get("image_url")
                if img and download_image(img, dest):
                    print(f"  [OK FOTO] {nick} -> {slug}.png")
                    return True
    except Exception:
        pass
    time.sleep(0.35)
    return False

def main():
    teams, players = parse_index_html("index.html")
    print(f"Lidos do index.html: {len(teams)} times e {len(players)} jogadores.")

    missing_logos = []
    for name, tag in teams:
        if not fetch_team_logo(name, tag):
            missing_logos.append(f"{tag}.png ({name})")

    missing_players = []
    for nick in players:
        if not fetch_player_photo(nick):
            missing_players.append(f"{slugify_player(nick)}.png ({nick})")

    print("\n================ RESUMO ================")
    print(f"Logos faltantes ({len(missing_logos)}):")
    for m in missing_logos:
        print(f"  - {m}")

    print(f"\nFotos de jogadores faltantes ({len(missing_players)}):")
    for m in missing_players:
        print(f"  - {m}")

if __name__ == "__main__":
    main()
