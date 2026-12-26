# API de futebol grátis

Esta API de futebol grátis devolve a classificação, a artilharia e a forma recente da Série A de 2026 em JSON, sem chave e sem cadastro. O exemplo roda na sua máquina com a biblioteca padrão do Python e lê um snapshot tirado da tabela pública da CBF em 6 de dezembro de 2026.

![API de futebol grátis](assets/banner.webp)

Naquela data os 20 clubes já tinham 38 jogos e o campo `proximo_jogo` veio como `nenhum` para todos. Não há placar ao vivo aqui. Há números conferidos, um comando que imprime a tabela e três caminhos HTTP para quem quer o mesmo JSON num programa.

## O que esta API de futebol entrega

O arquivo `dados/serie-a-2026.json` traz:

- 20 linhas de classificação, com pontos, jogos, vitórias, empates, derrotas, gols, saldo, cartões e aproveitamento;
- os 10 primeiros nomes da artilharia, com gols e clube;
- a forma dos últimos jogos de cada clube (`V`, `E` ou `D`) e o próximo jogo, quando a CBF informa um.

Os nomes saem como a CBF escreveu na página. Por isso aparecem `Santos FC`, `Vasco da Gama Saf`, `Coritiba SAF` e `Red Bull Bragantino`, e não um apelido escolhido por nós. Na artilharia o clube vem com a sigla do estado, como `Flamengo-RJ` e `Athletico Paranaense-PR`.

Na coleta, o líder era o Flamengo, com 82 pontos, 24 vitórias, 10 empates, 4 derrotas, 76 gols pró e 33 contra. O saldo é 43 e o aproveitamento publicado é 71. Palmeiras tinha 75 pontos e Cruzeiro 72. Na outra ponta, as posições 17 a 20 eram Botafogo (43), Internacional (41), Remo (32) e Chapecoense (25). Cada linha fecha a conta `3 × vitórias + empates`. O script recusa o arquivo se essa conta quebrar.

## Como usar a API de futebol grátis

Não precisa de token, de `pip` nem de servidor externo. Na pasta do repositório:

```bash
python3 consultar.py
```

O comando imprime a tabela, a artilharia e avisa que nenhum clube tem próximo jogo neste snapshot. Se a soma de pontos não bater com vitórias e empates, ele para com erro. Isso evita publicar um JSON que pareça certo e esteja torto.

Para servir o mesmo arquivo em HTTP, ainda só com a biblioteca padrão:

```bash
python3 servidor.py
```

O processo escuta em `127.0.0.1:8765`. Não abre porta na rede. Outro terminal pede o JSON:

```bash
curl -s http://127.0.0.1:8765/tabela
curl -s http://127.0.0.1:8765/artilharia
curl -s http://127.0.0.1:8765/jogos
```

A raiz `GET /` lista os três caminhos e repete a competição, a temporada e a data da coleta. Resposta sempre em UTF-8, com `Content-Type: application/json`.

## Endpoints: jogos, tabela e artilharia

| Caminho | O que devolve | O que não devolve |
|---|---|---|
| `GET /tabela` | Classificação da Série A 2026, rodada 38 | Série B, estaduais, Libertadores |
| `GET /artilharia` | Dez artilheiros publicados na página da CBF | Lista completa do campeonato |
| `GET /jogos` | Forma recente e `proximo_jogo` de cada clube | Placar, estádio, escalação, minuto |

Um trecho real de `/tabela`, copiado do snapshot:

```json
{
  "posicao": 1,
  "time": "Flamengo",
  "pontos": 82,
  "jogos": 38,
  "vitorias": 24,
  "empates": 10,
  "derrotas": 4,
  "gols_pro": 76,
  "gols_contra": 33,
  "saldo": 43
}
```

Em `/jogos`, cada clube tem `ultimos_jogos`. Na página da CBF, `V` é vitória, `E` é empate e `D` é derrota. O Flamengo, por exemplo, fechou a amostra com três empates: `["E", "E", "E"]`. Isso não reconstrói o adversário nem o placar. A página pública carregava os cartões da rodada 38 no navegador, depois do HTML inicial, e o caminho interno que o site usa para esses jogos respondeu 404 nesta coleta. Sem o placar na fonte, o campo ficou de fora. Inventar Santos 1 a 0 Botafogo seria pior do que omitir.

`/artilharia` segue a ordem da página. Kevin Viveros e Pedro aparecem com 21 gols, Kaio Jorge com 17, Gabriel Barbosa com 16 e Samuel Lino com 14. O empate na artilharia não foi desempatado por nós: a posição é a ordem em que a CBF listou os nomes.

## Exemplo em Python

Dá para ignorar o servidor e ler o arquivo direto. O exemplo abaixo imprime só quem ficou nos quatro primeiros e não depende de rede:

```python
import json
from pathlib import Path

dados = json.loads(Path("dados/serie-a-2026.json").read_text(encoding="utf-8"))
for linha in dados["tabela"][:4]:
    print(linha["posicao"], linha["time"], linha["pontos"])
```

A saída com este snapshot é Flamengo 82, Palmeiras 75, Cruzeiro 72 e Fluminense 63. Se gravar isso num banco, guarde também `coletado_em` e `fonte_url`.

Para várias ligas com calendário novo, use um provedor com chave no backend. O [football-data.org](https://www.football-data.org/coverage) lista o Campeonato Brasileiro Série A. Em 6 de dezembro de 2026, a lista pública de competições (o recurso que a documentação libera sem token) incluiu o código `BSA`, id `2013`. Isso não libera tabela nem jogos. A [política de taxa](https://docs.football-data.org/general/v4/policies.html) diz que cliente sem autenticação tem 100 pedidos em 24 horas e só alcança áreas e a lista de competições. Com registro, o plano gratuito fica em 10 pedidos por minuto; o plano Standard, em 30; os planos acima, em 60. A chave vai no cabeçalho `X-Auth-Token` e fica no servidor, nunca no JavaScript da página.

## API de futebol brasileira e o que fica de fora

Entra o que estava no HTML da tabela da Série A 2026: classificação, dez artilheiros e a forma curta. Ficam de fora escalação, odds, súmula, minuto a minuto, Série B e qualquer outra competição. O fuso não altera este arquivo, porque não há horário de jogo. Num provedor ao vivo, guarde o instante em UTC e mostre `America/Sao_Paulo` na tela. Temporada anterior também não está aqui: 2026 é a rodada 38, não um arquivo histórico.

## De onde vêm os números

A fonte é a Confederação Brasileira de Futebol, página da Série A 2026, lida em 6 de dezembro de 2026: [tabela da Série A na CBF](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2026).

O código deste repositório está sob a licença MIT, no arquivo `LICENSE`. Os números não estão. O rodapé da CBF reserva os direitos do site. Isto é uma transcrição para o exemplo funcionar offline, com nome da fonte, URL e data. Não é um banco de dados nosso, não herda a MIT e não deve ser republicado como se a classificação fosse obra de terceiro. Se for além de um exemplo local, fale com a CBF ou use um provedor que entregue licença por escrito.

Para quem quer a tabela narrada, e não o JSON, a [cobertura do Brasileirão no JogoBrasl](https://jogobrasl.com/categoria/brasileirao/?utm_source=github&utm_medium=readme&utm_campaign=nucleusexecutorwinch) acompanha a competição em texto. O calendário do dia, de vários esportes, está em [jogos de hoje](https://jogobrasl.com/jogos-de-hoje/?utm_source=github&utm_medium=readme&utm_campaign=nucleusexecutorwinch).

## Limites e atualização

Não há cota, porque não há serviço público. O arquivo é o limite: uma temporada, uma rodada, vinte clubes, dez artilheiros. Atualizar significa repetir a leitura na CBF, revisar a conta dos pontos e commitar outro JSON com outra data. Não há robô agendado. Um cron que raspa o site da CBF e republica o conteúdo inteiro não foi ligado de propósito.

A página da CBF marca a rodada 38 de 38. Com 38 jogos em todo clube e `proximo_jogo` igual a `nenhum`, o snapshot descreve a temporada já jogada. Se a CBF corrigir um número depois dessa leitura, o arquivo só muda num commit novo. Para ao vivo, estatística de cada partida ou várias ligas, use um plano com licença. Isto serve para testar uma tela de tabela sem inventar o líder.

Atualizado em 6 de dezembro de 2026.

## Perguntas frequentes

### Existe API de futebol gratuita?

Sim, neste repositório, no sentido estreito: JSON da Série A 2026 sem chave, rodando na sua máquina. Não é um endpoint hospedado com cota mensal. Provedores com muitas ligas cobram ou exigem registro quando a consulta passa da lista de competições.

### A API de futebol tem jogos ao vivo?

Não. Em 6 de dezembro de 2026 a tabela da CBF já mostrava 38 jogos para os 20 clubes e nenhum próximo jogo. O caminho `/jogos` devolve a forma recente, não o minuto da partida.

### Como pegar a tabela do Brasileirão em JSON?

Rode `python3 servidor.py` e chame `GET http://127.0.0.1:8765/tabela`. Ou abra `dados/serie-a-2026.json`. Os dois têm a mesma classificação.

### Preciso de chave para esta API?

Não. `consultar.py` e `servidor.py` não leem variável de ambiente. Se você chamar o football-data.org para outras competições, aí sim a chave fica no servidor, no cabeçalho `X-Auth-Token`.

### Qual a diferença para uma API de futebol paga?

A paga entrega cobertura contínua: mais competições, rodadas com placar, muitas vezes ao vivo, e um contrato de uso. Esta entrega uma fotografia conferida da Série A, com fonte, data e um exemplo que roda sem cadastro. Quando a fotografia não basta, o plano pago é o caminho honesto.

## Estatísticas futebol

- [API futebol: jogos e tabela do Brasileirão em JSON](docs/api-futebol/index.html): os 380 jogos da Série A 2026 com placar num endereço sem chave e tabela calculada em Python.
- [Estatísticas futebol: médias de gols, escanteios e cartões](docs/estatisticas-futebol/index.html): Série A 2026 com 2,66 gols por jogo na CBF, e médias de escanteios e cartões em nove ligas de 2025/26.
- [O que é xG no futebol: gols esperados explicados](docs/o-que-e-xg-no-futebol/index.html): a chance de cada chute virar gol, com modelo didático em Python, mapa de xG e a diferença para chutes no alvo.

## Escanteios

- [Escanteios: regra e estatísticas](docs/escanteios/index.html): Lei 17 da IFAB e a média de 9,76 escanteios por jogo em nove ligas da temporada 2025/26.
- [Escanteios asiáticos: como funciona a linha](docs/escanteios-asiaticos/index.html): linhas inteiras, de meio ponto e de quarto, com calculadora.
- [Multi escanteios: como funciona o cálculo da linha](docs/multi-escanteios/index.html): 1º tempo vezes 2º tempo, frequência das linhas e calculadora.
- [Escanteios em inglês: corner, short corner e mais termos](docs/escanteios-em-ingles/index.html): termos da regra da IFAB e as colunas HC e AC das planilhas.
- [Mais de 8.5 escanteios: o que significa](docs/mais-de-8-5-escanteios/index.html): 9 ou mais escanteios, frequência em nove ligas de 2025/26 e calculadora de margem.
- [Mais de 5.5 escanteios: o que significa](docs/mais-de-5-5-escanteios/index.html): 6 ou mais escanteios, frequência em nove ligas de 2025/26 e calculadora de risco da odd baixa.
- [Mais de 2.5 escanteios: o que significa e frequência](docs/mais-de-2-5-escanteios/index.html): 3 ou mais escanteios no jogo, num time ou num tempo.
- [Mais de 3.5 escanteios: o que significa](docs/mais-de-3-5-escanteios/index.html): a linha 3,5 no jogo, no time e no tempo, com frequência em nove ligas de 2025/26 e ferramenta de frequência.
- [Mais de 4.5 escanteios: o que significa e quando bate](docs/mais-de-4-5-escanteios/index.html): frequência da linha 4,5 no jogo e por time em nove ligas de 2025/26, com ferramenta por clube.
- [Menos de 9.5 escanteios: o que significa](docs/menos-de-9-5-escanteios/index.html): 9 ou menos contra 10 ou mais, frequência da linha 9,5 em nove ligas de 2025/26 e calculadora com gráfico.
- [6.5 escanteios: o que significa mais e menos](docs/6-5-escanteios/index.html): 6 contra 7 e a Poisson comparada com a frequência real.
- [7.5 escanteios: o que significa](docs/7-5-escanteios/index.html): 7 contra 8 e frequência em nove ligas de 2025/26.
- [Menos de 11.5 escanteios: o que significa](docs/menos-de-11-5-escanteios/index.html): até 11 escanteios, 71,0% dos jogos de nove ligas.
- [Menos de 12.5 escanteios: o que significa](docs/menos-de-12-5-escanteios/index.html): até 12 escanteios, 79,3% dos jogos de nove ligas, e a linha 13.5.
- [Mais de 10.5 escanteios: o que significa](docs/mais-de-10-5-escanteios/index.html): 11 ou mais escanteios, frequência da linha 10,5 em nove ligas de 2025/26 e calculadora das linhas 10 a 11.
- [Média de escanteios por jogo: 9 ligas em 2025/26](docs/media-de-escanteios-por-jogo/index.html): média, mediana e distribuição dos totais por liga, com JSON e CSV por time.
- [Estatísticas de escanteios: tabela por liga e time 2026/27](docs/estatisticas-de-escanteios/index.html): escanteios a favor e contra de 174 times em nove ligas.

## Simulador do Brasileirão

- [Simulador Brasileirão 2027](docs/simulador-brasileirao/index.html): prognóstico da Série A 2027 antes do início do campeonato, com 10.000 temporadas de Poisson, chance de título, G4 e Z4 de cada clube, sem placar manual.

Entram os 16 clubes que ficaram na Série A 2026 e os 4 que subiram da Série B 2026 (Novorizontino, Juventude, Fortaleza e Vila Nova). A classificação da 1ª fase da Série B e o playoff de acesso estão em `dados/serie-b-2026.json`, no mesmo formato de `dados/serie-a-2026.json`, transcritos da [tabela da Série B 2026 na CBF](https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-b/2026/2009) em 8 de dezembro de 2026. As forças de gol dos 20 clubes ficam em `docs/simulador-brasileirao/forcas-2027.json`.

Os clubes que vêm da Série B entram com o ataque multiplicado e a defesa dividida por um coeficiente de acesso, 0,68 por padrão, estimado pelos quatro clubes que caíram da Série A 2025 e jogaram a Série B 2026. A rodada publicada usa semente 20261208, mando 1,00 e coeficiente 0,68. `sim.js` e `simular.py` dão o mesmo resultado com os mesmos parâmetros:

```bash
cd docs/simulador-brasileirao
node sim.js 10000 20261208 1 0.68
python3 simular.py 10000 20261208 1 0.68
```

## Handicap asiático

- [Handicap asiático 0.75](docs/handicap-asiatico-0-75/index.html): a linha 0,5 + 1, quanto paga a vitória por um gol, frequência no Brasileirão e calculadora em reais.
- [Handicap asiático 1: o que significa +1 e -1](docs/handicap-asiatico-1/index.html): a linha com devolução quando a diferença é de um gol, tabela de resultados e calculadora.
- [Handicap asiático 1.25: o que significa](docs/handicap-asiatico-1-25/index.html): a linha dividida entre 1 e 1,5, pagamento por placar e calculadora.
- [Handicap asiático 0.25: o que significa e exemplos](docs/handicap-asiatico-0-25/index.html): a linha 0 + 0,5, meia devolução no empate e calculadora em reais.
- [Handicap asiático 0.0: o que significa (empate anula)](docs/handicap-asiatico-0-0/index.html): a linha zero e a devolução no empate.
- [Handicap asiático 0.5: o que significa +0.5 e -0.5](docs/handicap-asiatico-0-5/index.html): a linha de meio gol e a dupla chance, empates do Brasileirão e calculadora.
- [Tabela handicap asiático: todas as linhas e resultados](docs/tabela-handicap-asiatico/index.html): grade de 29 linhas de −3,5 a +3,5 por diferença de gols, com filtro e versão para imprimir.
- [Handicap asiático 1.5](docs/handicap-asiatico-1-5/index.html): +1,5 e −1,5, vitórias por dois gols no Brasileirão e na Europa, calculadora em reais.
- [Handicap asiático 2.0](docs/handicap-asiatico-2/index.html): +2 e −2, devolução na vitória por dois e frequências da Série A 2026.
- [Handicap asiático 1.75](docs/handicap-asiatico-1-75/index.html): as metades em 1,5 e 2 e frequências da Série A 2026.
- [Handicap 2.5](docs/handicap-asiatico-2-5/index.html): −2,5 e +2,5, vitórias por três gols no Brasileirão e na Europa, odd justa e calculadora em reais.
- [Handicap asiático 3: o que significa](docs/handicap-asiatico-3/index.html): −3 e +3, devolução na vitória por três, goleadas do Brasileirão 2012 a 2026 e calculadora em reais.
- [Over under: o que é e como ler a linha de gols](docs/over-under/index.html): linhas de gols, Série A 2022-2026 e calculadora.
- [Over 1.5: o que significa](docs/over-1-5/index.html): 2 gols ou mais, frequência por liga e no Brasileirão desde 2012.
- [Gestão de banca: o que é e por que não vira lucro](docs/gestao-de-banca/index.html): stake fixa, percentual e martingale simulados em reais, sequências de derrotas e simulador.
- [Planilha de gestão de banca grátis](docs/planilha-gestao-de-banca/index.html): planilha online, modelo em CSV e fórmulas para Excel.
- [O que é odds em apostas](docs/o-que-e-odds/index.html): probabilidade implícita, margem e a Série A 2022 a 2026.
- [Como calcular odds](docs/como-calcular-odds/index.html): da probabilidade à odd, com margem e calculadora.
- [Gestão de banca 100 reais](docs/gestao-de-banca-100-reais/index.html): stake, risco de zerar e calculadora.
- [Handicap asiático gols: total asiático explicado](docs/handicap-asiatico-gols/index.html): todas as linhas de 1,5 a 4,5, odd mínima pela Série A 2022 a 2026 e calculadora em reais.
- [Handicap asiático cartões](docs/handicap-asiatico-cartoes/index.html): quanto vale cada cartão, linhas e calculadora.
- [Ambos marcam: o que significa e frequência por liga](docs/ambos-marcam/index.html): placar por placar e a porcentagem de jogos com os dois times marcando na Série A 2022-2026 e em nove ligas europeias.
- [Resultado e ambos marcam](docs/resultado-e-ambos-marcam/index.html): as seis opções, frequências da Série A 2026 e modelo de Poisson.
- [Handicap asiático: o que é e como funciona](docs/handicap-asiatico/index.html): linhas inteiras, de meio gol e de quarto, tabela de −2 a +2 e calculadora de pagamento em reais.

## Em espanhol

- [Goleadores del Mundial](docs/es/goleadores-del-mundial/index.html): tabela histórica de artilheiros da Copa do Mundo em CSV, de 1930 ao jogo de 19.07.2026.
- [Hándicap asiático](docs/es/handicap-asiatico/index.html): o que é o handicap asiático, tabela de linhas de −2 a +2 e calculadora de pagamento, em espanhol.
- [Estadísticas futbol mexicano](docs/es/estadisticas-futbol-mexicano/index.html): a Liga MX clube por clube no Clausura 2026 e no Apertura 2026, com JSON, em espanhol.
- [Qué es over y under](docs/es/over-under/index.html): linhas de gols, frequências em dez ligas e calculadoras, em espanhol.
- [Hándicap asiático 0.5](docs/es/handicap-asiatico-0-5/index.html): a linha de meio gol em espanhol, empates da Liga MX e calculadora em momios.
- [Hándicap asiático 1.5](docs/es/handicap-asiatico-1-5/index.html): o que significam +1.5 e −1.5, frequências de vitória por dois gols em nove ligas e calculadora, em espanhol.
- [Hándicap asiático 2.5](docs/es/handicap-asiatico-2-5/index.html): o que significam +2.5 e −2.5, vitórias por três gols na Liga MX e na Europa e calculadora em momios, em espanhol.
- [Hándicap 3.5](docs/es/handicap-asiatico-3-5/index.html) e [Spread en español](docs/es/spread-apuestas/index.html), em espanhol.
- [Tabla hándicap asiático](docs/es/tabla-handicap-asiatico/index.html), [Hándicap europeo](docs/es/handicap-europeo/index.html) e [Pago anticipado](docs/es/pago-anticipado/index.html), em espanhol.
- [Momios](docs/es/momios/index.html): o que são os momios, o sinal de mais e de menos, a probabilidade de uma aposta justa e a margem de uma linha, em espanhol.
- [Calculadora de momios](docs/es/calculadora-de-momios/index.html): pagamento, ganho e probabilidade justa de um momio americano, e a margem de uma linha, em espanhol.
- [Calculadora de momios parlay](docs/es/calculadora-parlay/index.html): pagamento e probabilidade de um parlay de 2 a 12 seleções.
- [Parlay 2/3](docs/es/parlay-2-3/index.html): custo e pagamento do sistema de três duplas, em espanhol.
- [Valor esperado](docs/es/valor-esperado/index.html): fórmula e calculadora com momios de futebol.
- [Impuestos por apuestas en México](docs/es/impuestos-apuestas-mexico/index.html): ISR, impostos de dez estados e calculadora, em espanhol.
- [Estadísticas del futbol mexicano](docs/es/estadisticas-futbol-mexicano/index.html): Liga MX 2010-2025 com filtro por clube.
- [Ambos equipos anotan](docs/es/ambos-equipos-anotan/index.html), [Under 4.5 y over 4.5](docs/es/over-under-4-5/index.html), [Apuestas seguras](docs/es/apuestas-seguras/index.html) e [Aceptar momios más altos](docs/es/aceptar-momios-mas-altos/index.html).
- [Convertidor de momios](docs/es/convertidor-de-momios/index.html): americano, decimal, fracionário e probabilidade implícita, com tabela, em espanhol.
- [1X2 en apuestas](docs/es/1x2-apuestas/index.html): o 1, o X e o 2, margem e probabilidade justa com momios reais da Liga MX, em espanhol.
- [Corners futbol](docs/es/corners-futbol/index.html): regra do escanteio e médias de nove ligas de 2025/26, em espanhol.
