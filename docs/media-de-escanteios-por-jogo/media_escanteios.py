#!/usr/bin/env python3
"""Média de escanteios por jogo, temporada 2025/26, nove ligas.

Baixe os arquivos da temporada no football-data.co.uk para uma pasta e rode:
    python3 media_escanteios.py pasta/
O script soma HC (escanteios do mandante) e AC (do visitante) de cada jogo,
calcula média, mediana e desvio padrão por liga e confere o resultado com
escanteios-ligas-2025-26.json. Se a conta não fechar, ele para sem imprimir OK.
"""
import csv
import json
import statistics
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIGAS = ["E0", "E1", "SP1", "I1", "D1", "F1", "N1", "P1", "T1"]


def q2(x):
    return float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def totais(arquivo):
    with open(arquivo, encoding="utf-8-sig", newline="") as h:
        linhas = [r for r in csv.DictReader(h) if r.get("HomeTeam") and r["HC"] and r["AC"]]
    return [(int(r["HC"]), int(r["AC"])) for r in linhas]


def main(pasta):
    ref = json.loads((HERE / "escanteios-ligas-2025-26.json").read_text(encoding="utf-8"))
    por_codigo = {l["codigo"]: l for l in ref["ligas"]}
    todos = []
    for codigo in LIGAS:
        jogos = totais(Path(pasta) / f"{codigo}.csv")
        t = [hc + ac for hc, ac in jogos]
        todos += t
        media = q2(sum(t) / len(t))
        mediana = statistics.median(t)
        desvio = q2(statistics.pstdev(t))
        l = por_codigo[codigo]
        if (len(t), sum(t), media, mediana, desvio) != (l["jogos"], l["escanteios"], l["media"], l["mediana"], l["desvio_padrao"]):
            sys.exit(f"{l['nome']} não fecha com o JSON")
        print(f"{l['nome']}: {len(t)} jogos, {sum(t)} escanteios, média {media:.2f}, mediana {mediana:g}".replace(".", ","))
    media = q2(sum(todos) / len(todos))
    if (len(todos), sum(todos), media) != (ref["total"]["jogos"], ref["total"]["escanteios"], ref["total"]["media"]):
        sys.exit("total das nove ligas não fecha com o JSON")
    print(f"nove ligas: {len(todos)} jogos, {sum(todos)} escanteios, média {media:.2f}".replace(".", ","))
    print("OK")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
