"""Lista os @ que voce segue mas nao te seguem de volta no Instagram.

Uso:
    pip install -r requirements.txt
    cp .env.example .env  # e edite com suas credenciais
    python non_followers.py

Saida:
    - Imprime no console
    - Salva em nao_seguem_de_volta.txt
    - Reusa session.json para nao logar toda vez (reduz risco de bloqueio)
"""
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from instagrapi import Client
from instagrapi.exceptions import (
    BadPassword,
    ChallengeRequired,
    LoginRequired,
    TwoFactorRequired,
)

SESSION_FILE = Path("session.json")
OUTPUT_FILE = Path("nao_seguem_de_volta.txt")
WHITELIST_FILE = Path("whitelist.txt")  # @ que voce quer manter mesmo sem follow back


def login(cl: Client, username: str, password: str) -> None:
    """Faz login reusando sessao se possivel; lida com 2FA via input no terminal."""
    if SESSION_FILE.exists():
        try:
            cl.load_settings(SESSION_FILE)
            cl.login(username, password)
            cl.get_timeline_feed()  # valida sessao
            print("[ok] sessao reusada")
            return
        except (LoginRequired, json.JSONDecodeError, Exception) as e:
            print(f"[aviso] sessao invalida ({e}), refazendo login")
            SESSION_FILE.unlink(missing_ok=True)

    try:
        cl.login(username, password)
    except TwoFactorRequired:
        code = input("Codigo 2FA: ").strip()
        cl.login(username, password, verification_code=code)
    except ChallengeRequired:
        print("[erro] Instagram pediu desafio (challenge). Abra o app, confirme o login e rode de novo.")
        sys.exit(1)
    except BadPassword:
        print("[erro] senha incorreta")
        sys.exit(1)

    cl.dump_settings(SESSION_FILE)
    print("[ok] login feito, sessao salva")


def load_whitelist() -> set[str]:
    if not WHITELIST_FILE.exists():
        return set()
    return {
        line.strip().lstrip("@").lower()
        for line in WHITELIST_FILE.read_text().splitlines()
        if line.strip() and not line.startswith("#")
    }


def main() -> None:
    load_dotenv()
    username = os.getenv("IG_USERNAME")
    password = os.getenv("IG_PASSWORD")
    if not username or not password:
        print("[erro] defina IG_USERNAME e IG_PASSWORD no .env")
        sys.exit(1)

    cl = Client()
    cl.delay_range = [2, 5]  # delay aleatorio entre requests para parecer humano
    login(cl, username, password)

    user_id = cl.user_id_from_username(username)
    print(f"[info] coletando seguidores e seguindo de @{username}...")

    followers = cl.user_followers(user_id)  # dict {id: UserShort}
    print(f"[info] {len(followers)} seguidores")
    time.sleep(3)

    following = cl.user_following(user_id)
    print(f"[info] seguindo {len(following)}")

    follower_ids = set(followers.keys())
    nao_seguem = [
        u for uid, u in following.items() if uid not in follower_ids
    ]
    nao_seguem.sort(key=lambda u: u.username.lower())

    whitelist = load_whitelist()
    if whitelist:
        antes = len(nao_seguem)
        nao_seguem = [u for u in nao_seguem if u.username.lower() not in whitelist]
        print(f"[info] whitelist removeu {antes - len(nao_seguem)} contas")

    print(f"\n=== {len(nao_seguem)} contas que nao te seguem de volta ===\n")
    linhas = [f"@{u.username}" for u in nao_seguem]
    for linha in linhas:
        print(linha)

    OUTPUT_FILE.write_text("\n".join(linhas) + "\n", encoding="utf-8")
    print(f"\n[ok] salvo em {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
