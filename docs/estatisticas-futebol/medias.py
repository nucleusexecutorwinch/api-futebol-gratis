#!/usr/bin/env python3
"""Conferência das médias de gols, escanteios e cartões.

Rode de qualquer pasta: python3 docs/estatisticas-futebol/medias.py
A Série A sai de dados/serie-a-2026.json. As nove ligas saem das somas
em ligas-2025-26.json. O script não baixa arquivo e não lê odd.
"""
import csv
import json
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SERIE = REPO / "dados" / "serie-a-2026.json"
LIGAS = HERE / "ligas-2025-26.json"
GOLS = HERE / "gols-brasileirao.csv"
CLUBES = HERE / "serie-a-2026-clubes.csv"

# Totais publicados na nota da CBF "Brasileirão supera mil gols pela primeira vez em 15 anos".
# Jogos: 380 no formato de 20 clubes e 38 rodadas, que a nota marca desde 2006.
# 2005: 22 clubes, 462 jogos. 2003 e 2004: 24 clubes, 552 jogos.
GOLS_CBF = {
    2026: 1011, 2025: 959, 2024: 929, 2023: 946, 2022: 905, 2021: 842,
    2020: 944, 2019: 876, 2018: 827, 2017: 923, 2016: 912, 2015: 897,
    2014: 860, 2013: 936, 2012: 940, 2011: 1017, 2010: 978, 2009: 1094,
    2008: 1035, 2007: 1047, 2006: 1030, 2005: 1448, 2004: 1536, 2003: 1593,
}


def q2(valor):
    return Decimal(valor).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def virgula(valor):
    return f"{q2(valor):.2f}".replace(".", ",")


def main():
    dados = json.loads(SERIE.read_text(encoding="utf-8"))
    clubes = dados["tabela"]
    if len(clubes) != 20:
        sys.exit(f"esperava 20 clubes, veio {len(clubes)}")
    for clube in clubes:
        if clube["jogos"] != 38:
            sys.exit(f"{clube['time']} não tem 38 jogos")
        if clube["pontos"] != 3 * clube["vitorias"] + clube["empates"]:
            sys.exit(f"pontos de {clube['time']} não fecham")
        if clube["gols_pro"] - clube["gols_contra"] != clube["saldo"]:
            sys.exit(f"saldo de {clube['time']} não fecha")

    jogos = sum(c["jogos"] for c in clubes) // 2
    gols = sum(c["gols_pro"] for c in clubes)
    contra = sum(c["gols_contra"] for c in clubes)
    amarelos = sum(c["cartoes_amarelos"] for c in clubes)
    vermelhos = sum(c["cartoes_vermelhos"] for c in clubes)
    vitorias = sum(c["vitorias"] for c in clubes)
    empates = sum(c["empates"] for c in clubes)
    if gols != contra or gols != 1011 or jogos != 380:
        sys.exit(f"Série A inesperada: {jogos} jogos, {gols} gols, {contra} contra")
    if amarelos != 1806 or vermelhos != 137:
        sys.exit(f"cartões inesperados: {amarelos} amarelos, {vermelhos} vermelhos")
    if vitorias != 280 or empates != 200:
        sys.exit(f"resultados inesperados: {vitorias} vitórias, {empates} linhas de empate")
    if vitorias + empates // 2 != jogos:
        sys.exit("vitórias e empates não fecham os 380 jogos")

    with CLUBES.open(encoding="utf-8", newline="") as handle:
        linhas = list(csv.DictReader(handle))
    if len(linhas) != 20:
        sys.exit("CSV de clubes sem 20 linhas")
    for clube, linha in zip(clubes, linhas):
        if linha["time"] != clube["time"] or int(linha["gols"]) != clube["gols_pro"]:
            sys.exit(f"CSV divergiu em {clube['time']}")
        esperado = q2(Decimal(clube["gols_pro"]) / Decimal(38))
        if Decimal(linha["gols_por_jogo"]) != esperado:
            sys.exit(f"média de gols do CSV divergiu em {clube['time']}")

    with GOLS.open(encoding="utf-8", newline="") as handle:
        historico = list(csv.DictReader(handle))
    if len(historico) != 24:
        sys.exit("CSV histórico sem 24 temporadas")
    for linha in historico:
        ano = int(linha["ano"])
        if GOLS_CBF[ano] != int(linha["gols"]):
            sys.exit(f"gols de {ano} divergiram da nota da CBF")
        partidas = 380 if ano >= 2006 else 462 if ano == 2005 else 552
        if int(linha["jogos"]) != partidas:
            sys.exit(f"jogos de {ano} divergiram")
        if Decimal(linha["media"]) != q2(Decimal(int(linha["gols"])) / Decimal(partidas)):
            sys.exit(f"média de {ano} divergiu")
    if q2(Decimal(1094) / Decimal(380)) != Decimal("2.88"):
        sys.exit("2009 não fecha em 2,88")
    if q2(Decimal(1448) / Decimal(462)) != Decimal("3.13"):
        sys.exit("2005 não fecha em 3,13")

    ligas = json.loads(LIGAS.read_text(encoding="utf-8"))
    soma_jogos = soma_gols = soma_esc = soma_casa = 0
    soma_am = soma_vm = soma_3 = 0
    soma_gc = soma_gf = soma_fin = soma_alvo = soma_faltas = 0
    soma_am_c = soma_am_f = soma_vm_c = soma_vm_f = 0
    for liga in ligas["ligas"]:
        n = liga["jogos"]
        if liga["escanteios"] != liga["escanteios_casa"] + liga["escanteios_fora"]:
            sys.exit(f"escanteios de {liga['nome']} não fecham")
        if liga["escanteios_casa"] <= liga["escanteios_fora"]:
            sys.exit(f"mandante não lidera escanteios em {liga['nome']}")
        if liga["gols"] != liga["gols_casa"] + liga["gols_fora"]:
            sys.exit(f"gols de {liga['nome']} não fecham casa e fora")
        if liga["gols_casa"] <= liga["gols_fora"]:
            sys.exit(f"mandante não lidera gols em {liga['nome']}")
        if liga["amarelos"] != liga["amarelos_casa"] + liga["amarelos_fora"]:
            sys.exit(f"amarelos de {liga['nome']} não fecham")
        if liga["vermelhos"] != liga["vermelhos_casa"] + liga["vermelhos_fora"]:
            sys.exit(f"vermelhos de {liga['nome']} não fecham")
        if q2(Decimal(liga["gols"]) / Decimal(n)) != q2(Decimal(liga["gols"]) / Decimal(n)):
            sys.exit("média inválida")
        soma_jogos += n
        soma_gols += liga["gols"]
        soma_esc += liga["escanteios"]
        soma_casa += liga["escanteios_casa"]
        soma_am += liga["amarelos"]
        soma_vm += liga["vermelhos"]
        soma_3 += liga["jogos_3_gols_ou_mais"]
        soma_gc += liga["gols_casa"]
        soma_gf += liga["gols_fora"]
        soma_fin += liga["finalizacoes"]
        soma_alvo += liga["finalizacoes_no_alvo"]
        soma_faltas += liga["faltas"]
        soma_am_c += liga["amarelos_casa"]
        soma_am_f += liga["amarelos_fora"]
        soma_vm_c += liga["vermelhos_casa"]
        soma_vm_f += liga["vermelhos_fora"]
    totais = ligas["totais"]
    if [soma_jogos, soma_gols, soma_esc, soma_casa, soma_am, soma_vm, soma_3] != [
        totais["jogos"], totais["gols"], totais["escanteios"], totais["escanteios_casa"],
        totais["amarelos"], totais["vermelhos"], totais["jogos_3_gols_ou_mais"],
    ]:
        sys.exit("totais das nove ligas não fecham a soma")
    if [soma_gc, soma_gf, soma_fin, soma_alvo, soma_faltas, soma_am_c, soma_am_f, soma_vm_c, soma_vm_f] != [
        totais["gols_casa"], totais["gols_fora"], totais["finalizacoes"], totais["finalizacoes_no_alvo"],
        totais["faltas"], totais["amarelos_casa"], totais["amarelos_fora"],
        totais["vermelhos_casa"], totais["vermelhos_fora"],
    ]:
        sys.exit("somas de mando, finalização e falta não fecham")
    if totais["jogos"] != 3222 or totais["gols"] != 8887 or totais["escanteios"] != 31434:
        sys.exit("totais conhecidos mudaram")
    if totais["amarelos"] + totais["vermelhos"] != 13379:
        sys.exit("cartões totais mudaram")
    if totais["gols_casa"] != 4915 or totais["gols_fora"] != 3972:
        sys.exit("gols de casa e fora mudaram")
    if totais["finalizacoes"] != 81899 or totais["finalizacoes_no_alvo"] != 27909 or totais["faltas"] != 76405:
        sys.exit("finalizações ou faltas mudaram")
    if totais["amarelos_casa"] != 5916 or totais["amarelos_fora"] != 6875:
        sys.exit("amarelos de casa e fora mudaram")
    if totais["vermelhos_casa"] != 280 or totais["vermelhos_fora"] != 308:
        sys.exit("vermelhos de casa e fora mudaram")
    corr = Decimal(str(totais["correlacao_pearson_gols_escanteios"]))
    if corr.quantize(Decimal("0.001"), rounding=ROUND_HALF_UP) != Decimal("-0.016"):
        sys.exit("correlação não arredonda para -0,016")
    if q2(Decimal(3799) / Decimal(380)) != Decimal("10.00"):
        sys.exit("Premier League não arredonda para 10,00")
    if ligas["periodo"] != {"primeiro_jogo": "2025-08-08", "ultimo_jogo": "2026-05-24"}:
        sys.exit("período das nove ligas mudou")

    cartoes = amarelos + vermelhos
    print(f"Série A 2026: {jogos} jogos, {gols} gols, média {virgula(Decimal(gols) / Decimal(jogos))}")
    print(
        f"cartões: {amarelos} amarelos ({virgula(Decimal(amarelos) / Decimal(jogos))}), "
        f"{vermelhos} vermelhos ({virgula(Decimal(vermelhos) / Decimal(jogos))}), "
        f"total {cartoes} ({virgula(Decimal(cartoes) / Decimal(jogos))})"
    )
    print(
        f"nove ligas 2025/26: {totais['jogos']} jogos, "
        f"{virgula(Decimal(totais['gols']) / Decimal(totais['jogos']))} gols, "
        f"{virgula(Decimal(totais['escanteios']) / Decimal(totais['jogos']))} escanteios, "
        f"{virgula(Decimal(13379) / Decimal(totais['jogos']))} cartões"
    )
    print("OK")


if __name__ == "__main__":
    main()
