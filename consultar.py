#!/usr/bin/env python3
"""Lê o snapshot local e imprime tabela, artilharia e forma recente."""

import json
from pathlib import Path

ARQUIVO = Path(__file__).resolve().parent / "dados" / "serie-a-2026.json"


def carregar():
    with ARQUIVO.open(encoding="utf-8") as arquivo:
        return json.load(arquivo)


def conferir(dados):
    tabela = dados["tabela"]
    if len(tabela) != 20:
        raise SystemExit(f"esperados 20 clubes, veio {len(tabela)}")
    posicoes = [linha["posicao"] for linha in tabela]
    if posicoes != list(range(1, 21)):
        raise SystemExit("posições fora de ordem")
    for linha in tabela:
        pontos = 3 * linha["vitorias"] + linha["empates"]
        jogos = linha["vitorias"] + linha["empates"] + linha["derrotas"]
        saldo = linha["gols_pro"] - linha["gols_contra"]
        if pontos != linha["pontos"] or jogos != linha["jogos"] or saldo != linha["saldo"]:
            raise SystemExit(f"conta não fecha para {linha['time']}")
        if linha["jogos"] != 38:
            raise SystemExit(f"{linha['time']} não tem 38 jogos")


def main():
    dados = carregar()
    conferir(dados)
    print(f"{dados['competicao']} {dados['temporada']} — rodada {dados['rodada']}")
    print(f"Fonte: {dados['fonte']}")
    print(f"Coletado em: {dados['coletado_em']}")
    print()
    print(f"{'Pos':>3}  {'Time':<24} {'PTS':>4} {'J':>3} {'V':>3} {'E':>3} {'D':>3} {'SG':>4}")
    for linha in dados["tabela"]:
        print(
            f"{linha['posicao']:>3}  {linha['time']:<24} {linha['pontos']:>4} "
            f"{linha['jogos']:>3} {linha['vitorias']:>3} {linha['empates']:>3} "
            f"{linha['derrotas']:>3} {linha['saldo']:>4}"
        )
    print()
    print("Artilharia (como publicada na página da CBF):")
    for atleta in dados["artilharia"]:
        print(f"{atleta['posicao']:>2}. {atleta['apelido']} — {atleta['gols']} gols — {atleta['clube']}")
    print()
    sem_proximo = all(
        clube["proximo_jogo"] == ["nenhum"] for clube in dados["jogos"]["clubes"]
    )
    if sem_proximo:
        print("Nenhum clube tem próximo jogo neste snapshot.")
    else:
        for clube in dados["jogos"]["clubes"]:
            if clube["proximo_jogo"] != ["nenhum"]:
                print(clube["time"], clube["proximo_jogo"])


if __name__ == "__main__":
    main()
