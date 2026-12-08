#!/usr/bin/env python3
"""Simulador Brasileirão 2027 em Python, mesma conta de sim.js.

Lê forcas-2027.json ao lado deste arquivo. Com os mesmos parâmetros, o resultado
é idêntico ao do sim.js (mesmo gerador mulberry32, mesma ordem de sorteios).

Uso: python3 simular.py [temporadas] [semente] [mando] [coeficiente]
Padrão: 10000 20261208 1 0.68
"""
import json
import math
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "forcas-2027.json"
CLUBES = 20


def u32(x):
    return x & 0xFFFFFFFF


def to_i32(x):
    x &= 0xFFFFFFFF
    return x - 0x100000000 if x >= 0x80000000 else x


def imul(a, b):
    return u32(to_i32(a) * to_i32(b))


def mulberry32(seed):
    a = u32(seed)

    def rnd():
        nonlocal a
        a = u32(a + 0x6D2B79F5)
        t = a
        t = imul(t ^ (t >> 15), t | 1)
        t = u32(t ^ u32(t + imul(t ^ (t >> 7), t | 61)))
        t = u32(t ^ (t >> 14))
        return t / 4294967296

    return rnd


def exp_det(x):
    """e^x só com soma, multiplicação e divisão, igual ao expDet de sim.js."""
    y = x / 1024
    term = 1.0
    total = 1.0
    for i in range(1, 21):
        term = (term * y) / i
        total += term
    for _ in range(10):
        total = total * total
    return total


def poisson(limit, rnd):
    """Knuth: multiplica uniformes até ficar abaixo de limit = e^(-lambda)."""
    k = 0
    p = 1.0
    while True:
        k += 1
        p *= rnd()
        if p <= limit:
            return k - 1


def round1(x):
    return math.floor(x * 10 + 0.5) / 10


def model(coef):
    data = json.loads(DATA.read_text(encoding="utf-8"))
    teams = data["times"]
    jogos = data["jogos_por_time"]
    avg_a = data["gols_serie_a_2026"] / CLUBES
    avg_b = data["gols_serie_b_2026"] / CLUBES
    gpg = data["gols_serie_a_2026"] / (CLUBES * jogos)
    attack, defense = [], []
    for t in teams:
        avg = avg_b if t["liga_2026"] == "B" else avg_a
        at = t["gols_pro"] / avg
        df = t["gols_contra"] / avg
        if t["liga_2026"] == "B":
            at = at * coef
            df = df / coef
        attack.append(at)
        defense.append(df)
    n = len(teams)
    lam = [[attack[a] * defense[b] * gpg for b in range(n)] for a in range(n)]
    return teams, attack, defense, lam


def run(n, seed=20261208, home=1.0, coef=0.68):
    teams, attack, defense, lam = model(coef)
    names = [t["time"] for t in teams]
    nt = len(names)
    pairs = [(i, j) for i in range(nt) for j in range(i + 1, nt)]
    exp_home = [[exp_det(-(lam[a][b] * home)) for b in range(nt)] for a in range(nt)]
    exp_away = [[exp_det(-lam[a][b]) for b in range(nt)] for a in range(nt)]
    rnd = mulberry32(seed)
    title = [0] * nt
    g4 = [0] * nt
    z4 = [0] * nt
    pts_sum = [0] * nt
    name_only = 0
    for _ in range(n):
        pts = [0] * nt
        wins = [0] * nt
        gf = [0] * nt
        ga = [0] * nt
        for i, j in pairs:
            for a, b in ((i, j), (j, i)):
                gols_a = poisson(exp_home[a][b], rnd)
                gols_b = poisson(exp_away[b][a], rnd)
                gf[a] += gols_a
                ga[a] += gols_b
                gf[b] += gols_b
                ga[b] += gols_a
                if gols_a > gols_b:
                    pts[a] += 3
                    wins[a] += 1
                elif gols_b > gols_a:
                    pts[b] += 3
                    wins[b] += 1
                else:
                    pts[a] += 1
                    pts[b] += 1
        order = sorted(
            range(nt),
            key=lambda i: (-pts[i], -wins[i], -(gf[i] - ga[i]), -gf[i], names[i]),
        )
        top, second = order[0], order[1]
        if (pts[top], wins[top], gf[top] - ga[top], gf[top]) == (
            pts[second], wins[second], gf[second] - ga[second], gf[second]
        ):
            name_only += 1
        title[top] += 1
        for idx in order[:4]:
            g4[idx] += 1
        for idx in order[nt - 4:]:
            z4[idx] += 1
        for i in range(nt):
            pts_sum[i] += pts[i]
    rows = []
    for i, name in enumerate(names):
        rows.append(
            {
                "time": name,
                "liga_2026": teams[i]["liga_2026"],
                "ataque": math.floor(attack[i] * 100 + 0.5) / 100,
                "defesa": math.floor(defense[i] * 100 + 0.5) / 100,
                "titulo": title[i],
                "g4": g4[i],
                "z4": z4[i],
                "titulo_pct": round1(100 * title[i] / n),
                "g4_pct": round1(100 * g4[i] / n),
                "z4_pct": round1(100 * z4[i] / n),
                "pontos_medios": round1(pts_sum[i] / n),
            }
        )
    return {"n": n, "seed": seed, "home": home, "coef": coef, "name_only_title": name_only, "rows": rows}


if __name__ == "__main__":
    args = sys.argv[1:]
    seasons = int(args[0]) if len(args) > 0 else 10000
    seed = int(args[1]) if len(args) > 1 else 20261208
    home = float(args[2]) if len(args) > 2 else 1.0
    coef = float(args[3]) if len(args) > 3 else 0.68
    print(json.dumps(run(seasons, seed, home, coef), ensure_ascii=False))
