import json
import os
import re
import time
import urllib.parse
import urllib.request

TOKEN = os.environ.get("PANDASCORE_TOKEN", "").strip()
if not TOKEN:
    raise SystemExit("ERRO: Variável PANDASCORE_TOKEN não configurada nos Secrets do GitHub.")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Accept": "application/json",
    "User-Agent": "CS2-Pro-Manager/1.0",
}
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


def api_get_json(endpoint: str, params: dict):
    query = urllib.parse.urlencode(params)
    url = f"https://api.pandascore.co/{endpoint}?{query}"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8"))
    except Exception:
        pass
    return []


def download_image(url: str, dest: str) -> bool:
    req = urllib.request.Request(url, headers={"User-Agent": "CS2-Pro-Manager/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            content = resp.read()
            if resp.status == 200 and len(content) > 500:
                with open(dest, "wb") as f:
                    f.write(content)
                return True
    except Exception:
        pass
    return False


def fetch_team_logo(name: str, tag: str) -> bool:
    dest = os.path.join(LOGOS_DIR, f"{tag}.png")
    if os.path.exists(dest):
        return True

    for q in [name, tag]:
        data = api_get_json("csgo/teams", {"search[name]": q, "per_page": 10})
        if data:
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
        time.sleep(0.35)
    return False


def fetch_player_photo(nick: str) -> bool:
    slug = slugify_player(nick)
    dest = os.path.join(PLAYERS_DIR, f"{slug}.png")
    if os.path.exists(dest):
        return True

    data = api_get_json("csgo/players", {"search[name]": nick, "per_page": 10})
    if data:
        data.sort(key=lambda p: (p.get("name") or "").lower() != nick.lower())
        for p in data:
            img = p.get("image_url")
            if img and download_image(img, dest):
                print(f"  [OK FOTO] {nick} -> {slug}.png")
                return True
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
