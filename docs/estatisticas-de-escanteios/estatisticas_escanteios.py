"""Refaz a tabela de escanteios por time a partir dos CSV do football-data.co.uk.

Uso: python3 estatisticas_escanteios.py PASTA_COM_OS_CSV [escanteios-times-2026-27.csv]
Usa só a biblioteca padrão. Colunas usadas: Div, HomeTeam, AwayTeam, HC, AC.
"""
import csv
import os
import sys

LIGAS = {'E0': 'Premier League', 'E1': 'Championship', 'SP1': 'La Liga', 'I1': 'Serie A', 'D1': 'Bundesliga',
         'F1': 'Ligue 1', 'N1': 'Eredivisie', 'P1': 'Primeira Liga', 'T1': 'Süper Lig'}


def tabela(pasta):
    times = {}
    for cod in LIGAS:
        with open(os.path.join(pasta, cod + '.csv'), encoding='utf-8-sig') as f:
            for j in csv.DictReader(f):
                if not j.get('HC') or not j.get('AC'):
                    continue
                hc, ac = int(j['HC']), int(j['AC'])
                for time, favor, contra, casa in ((j['HomeTeam'], hc, ac, 1), (j['AwayTeam'], ac, hc, 0)):
                    t = times.setdefault((cod, time), dict(jogos=0, favor=0, contra=0, jogos_casa=0, favor_casa=0, dez=0))
                    t['jogos'] += 1
                    t['favor'] += favor
                    t['contra'] += contra
                    t['dez'] += hc + ac >= 10
                    if casa:
                        t['jogos_casa'] += 1
                        t['favor_casa'] += favor
    return times


def main():
    times = tabela(sys.argv[1])
    for cod, nome in LIGAS.items():
        linhas = sorted(((t['favor'] / t['jogos'], k[1], t) for k, t in times.items() if k[0] == cod), reverse=True)
        print(f'\n{nome}')
        for media, time, t in linhas:
            print(f"  {time:<20} {t['jogos']:>2} jogos  a favor {media:5.2f}  contra {t['contra'] / t['jogos']:5.2f}")
    if len(sys.argv) > 2:
        with open(sys.argv[2], encoding='utf-8') as f:
            for r in csv.DictReader(f):
                cod = next(c for c, n in LIGAS.items() if n == r['liga'])
                t = times[(cod, r['time_fonte'])]
                for col, chave in (('jogos', 'jogos'), ('escanteios_a_favor', 'favor'), ('escanteios_contra', 'contra'),
                                   ('jogos_em_casa', 'jogos_casa'), ('jogos_com_10_ou_mais', 'dez')):
                    if int(r[col]) != t[chave]:
                        sys.exit(f"diferença em {r['liga']} {r['time_fonte']} {col}: {r[col]} x {t[chave]}")
        print('\nOK')


if __name__ == '__main__':
    main()
