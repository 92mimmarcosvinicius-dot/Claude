# Instagram Follower Tracker

Lista os `@` que voce segue mas nao te seguem de volta no Instagram.

## Aviso

Este script usa a API privada do Instagram (via `instagrapi`). Isso **viola os
Termos de Uso** do Instagram e pode resultar em bloqueio temporario ou
permanente da conta. Use com moderacao:

- nao rode varias vezes ao dia
- contas muito recentes sao mais propensas a "challenge"
- se for desfollow em massa, faca aos poucos (ex: 20-30 por dia)

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edite .env com seu user e senha
```

## Uso

```bash
python non_followers.py
```

Saida:
- console com a lista
- arquivo `nao_seguem_de_volta.txt` com um `@` por linha

Na primeira execucao o Instagram pode pedir codigo 2FA (digite no terminal) ou
abrir um "challenge" (confirmar o login no app do celular). Depois disso a
sessao fica salva em `session.json` e voce nao precisa logar de novo.

## Whitelist

Edite `whitelist.txt` com perfis que voce quer manter seguindo mesmo sem
follow-back (ex: contas de noticias, artistas). Um por linha.

## Desfollow automatico?

**Nao incluido de proposito.** Desfollow em massa e o que mais aciona
bloqueios. Recomendacao: pegue a lista e faca manualmente em lotes pequenos.

Se mesmo assim quiser automatizar, adicione algo como:

```python
import random, time
for u in nao_seguem[:20]:  # max ~20 por dia
    cl.user_unfollow(u.pk)
    time.sleep(random.uniform(30, 90))
```
