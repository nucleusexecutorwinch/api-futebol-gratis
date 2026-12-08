/* Simulador Brasileirão 2027: 20 clubes, 38 rodadas em turno e returno, gols sorteados pela distribuição de Poisson.
   Forças de gol iguais às de forcas-2027.json: Série A 2026 (1011 gols) e Série B 2026, 1ª Fase (892 gols), tabelas da CBF.
   Licença MIT. */
(function (root, factory) {
  var api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  else root.SimBrasileirao = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  var GOLS_A = 1011; // soma dos gols pró da Série A 2026 (20 clubes, 38 jogos)
  var GOLS_B = 892; // soma dos gols pró da Série B 2026, 1ª Fase (20 clubes, 38 jogos)
  var CLUBES = 20;
  var JOGOS = 38;
  var COEF_PADRAO = 0.68;
  var SEMENTE_PADRAO = 20261208;

  // liga 2026: "A" = ficou na Série A, "B" = subiu da Série B
  var TEAMS = [
    { time: "Flamengo", liga: "A", gols_pro: 76, gols_contra: 33 },
    { time: "Palmeiras", liga: "A", gols_pro: 65, gols_contra: 30 },
    { time: "Cruzeiro", liga: "A", gols_pro: 63, gols_contra: 52 },
    { time: "Fluminense", liga: "A", gols_pro: 58, gols_contra: 45 },
    { time: "Bahia", liga: "A", gols_pro: 54, gols_contra: 48 },
    { time: "Athletico Paranaense", liga: "A", gols_pro: 57, gols_contra: 51 },
    { time: "Santos", liga: "A", gols_pro: 58, gols_contra: 53 },
    { time: "Red Bull Bragantino", liga: "A", gols_pro: 48, gols_contra: 43 },
    { time: "Vasco da Gama", liga: "A", gols_pro: 52, gols_contra: 52 },
    { time: "Atlético Mineiro", liga: "A", gols_pro: 46, gols_contra: 45 },
    { time: "São Paulo", liga: "A", gols_pro: 44, gols_contra: 43 },
    { time: "Corinthians", liga: "A", gols_pro: 47, gols_contra: 44 },
    { time: "Coritiba", liga: "A", gols_pro: 44, gols_contra: 55 },
    { time: "Vitória", liga: "A", gols_pro: 44, gols_contra: 60 },
    { time: "Mirassol", liga: "A", gols_pro: 42, gols_contra: 50 },
    { time: "Grêmio", liga: "A", gols_pro: 42, gols_contra: 50 },
    { time: "Novorizontino", liga: "B", gols_pro: 67, gols_contra: 32 },
    { time: "Juventude", liga: "B", gols_pro: 51, gols_contra: 26 },
    { time: "Fortaleza", liga: "B", gols_pro: 45, gols_contra: 33 },
    { time: "Vila Nova", liga: "B", gols_pro: 53, gols_contra: 39 }
  ];

  // gerador mulberry32; o estado fica em 32 bits, senão perde precisão depois de milhões de sorteios
  function mulberry32(a) {
    a = a | 0;
    return function () {
      a = (a + 0x6d2b79f5) | 0;
      var t = a;
      t = Math.imul(t ^ (t >>> 15), t | 1);
      t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // e^x só com soma, multiplicação e divisão: dá o mesmo número em qualquer navegador, no Node e no Python
  function expDet(x) {
    var y = x / 1024;
    var term = 1;
    var sum = 1;
    for (var i = 1; i <= 20; i++) {
      term = (term * y) / i;
      sum += term;
    }
    for (var j = 0; j < 10; j++) sum = sum * sum;
    return sum;
  }

  // Knuth: multiplica uniformes até ficar abaixo de L = e^(-lambda)
  function poisson(L, rnd) {
    var k = 0;
    var p = 1;
    while (true) {
      k += 1;
      p *= rnd();
      if (p <= L) return k - 1;
    }
  }

  function round1(x) {
    return Math.floor(x * 10 + 0.5) / 10;
  }

  // ataque e defesa relativos à média da própria liga; quem subiu é corrigido pelo coeficiente
  function model(coef) {
    var avgA = GOLS_A / CLUBES;
    var avgB = GOLS_B / CLUBES;
    var gpg = GOLS_A / (CLUBES * JOGOS);
    var attack = [];
    var defense = [];
    for (var t = 0; t < TEAMS.length; t++) {
      var avg = TEAMS[t].liga === "B" ? avgB : avgA;
      var at = TEAMS[t].gols_pro / avg;
      var df = TEAMS[t].gols_contra / avg;
      if (TEAMS[t].liga === "B") {
        at = at * coef;
        df = df / coef;
      }
      attack.push(at);
      defense.push(df);
    }
    var lam = [];
    for (var a = 0; a < TEAMS.length; a++) {
      lam[a] = [];
      for (var b = 0; b < TEAMS.length; b++) lam[a][b] = attack[a] * defense[b] * gpg;
    }
    return { gpg: gpg, attack: attack, defense: defense, lam: lam };
  }

  function run(nSeasons, seed, home, coef) {
    if (!(nSeasons >= 1)) nSeasons = 2000;
    if (nSeasons > 20000) nSeasons = 20000;
    if (seed === undefined || seed === null || !isFinite(seed)) seed = SEMENTE_PADRAO;
    if (!(home > 0)) home = 1;
    if (!(coef > 0)) coef = COEF_PADRAO;
    var m = model(coef);
    var lam = m.lam;
    var names = TEAMS.map(function (t) { return t.time; });
    var nt = names.length;
    var pairs = [];
    for (var i = 0; i < nt; i++) {
      for (var j = i + 1; j < nt; j++) pairs.push([i, j]);
    }
    var expHome = [];
    var expAway = [];
    for (var ea = 0; ea < nt; ea++) {
      expHome[ea] = [];
      expAway[ea] = [];
      for (var eb = 0; eb < nt; eb++) {
        expHome[ea][eb] = expDet(-(lam[ea][eb] * home));
        expAway[ea][eb] = expDet(-lam[ea][eb]);
      }
    }
    var rnd = mulberry32(seed >>> 0);
    var title = new Array(nt).fill(0);
    var g4 = new Array(nt).fill(0);
    var z4 = new Array(nt).fill(0);
    var ptsSum = new Array(nt).fill(0);
    var nameOnly = 0;
    for (var s = 0; s < nSeasons; s++) {
      var pts = new Array(nt).fill(0);
      var wins = new Array(nt).fill(0);
      var gf = new Array(nt).fill(0);
      var ga = new Array(nt).fill(0);
      for (var p = 0; p < pairs.length; p++) {
        for (var leg = 0; leg < 2; leg++) {
          var a = leg === 0 ? pairs[p][0] : pairs[p][1];
          var b = leg === 0 ? pairs[p][1] : pairs[p][0];
          var golsA = poisson(expHome[a][b], rnd);
          var golsB = poisson(expAway[b][a], rnd);
          gf[a] += golsA;
          ga[a] += golsB;
          gf[b] += golsB;
          ga[b] += golsA;
          if (golsA > golsB) {
            pts[a] += 3;
            wins[a] += 1;
          } else if (golsB > golsA) {
            pts[b] += 3;
            wins[b] += 1;
          } else {
            pts[a] += 1;
            pts[b] += 1;
          }
        }
      }
      var order = [];
      for (var o = 0; o < nt; o++) order.push(o);
      order.sort(function (x, y) {
        if (pts[y] !== pts[x]) return pts[y] - pts[x];
        if (wins[y] !== wins[x]) return wins[y] - wins[x];
        var sx = gf[x] - ga[x];
        var sy = gf[y] - ga[y];
        if (sy !== sx) return sy - sx;
        if (gf[y] !== gf[x]) return gf[y] - gf[x];
        if (names[x] < names[y]) return -1;
        if (names[x] > names[y]) return 1;
        return 0;
      });
      var top = order[0];
      var second = order[1];
      if (
        pts[top] === pts[second] &&
        wins[top] === wins[second] &&
        gf[top] - ga[top] === gf[second] - ga[second] &&
        gf[top] === gf[second]
      ) {
        nameOnly += 1;
      }
      title[top] += 1;
      for (var g = 0; g < 4; g++) g4[order[g]] += 1;
      for (var z = nt - 4; z < nt; z++) z4[order[z]] += 1;
      for (var k = 0; k < nt; k++) ptsSum[k] += pts[k];
    }
    var rows = [];
    for (var r = 0; r < nt; r++) {
      rows.push({
        time: names[r],
        liga_2026: TEAMS[r].liga,
        ataque: Math.round(m.attack[r] * 100) / 100,
        defesa: Math.round(m.defense[r] * 100) / 100,
        titulo: title[r],
        g4: g4[r],
        z4: z4[r],
        titulo_pct: round1((100 * title[r]) / nSeasons),
        g4_pct: round1((100 * g4[r]) / nSeasons),
        z4_pct: round1((100 * z4[r]) / nSeasons),
        pontos_medios: round1(ptsSum[r] / nSeasons)
      });
    }
    return {
      n: nSeasons,
      seed: seed >>> 0,
      home: home,
      coef: coef,
      name_only_title: nameOnly,
      rows: rows
    };
  }

  return { teams: TEAMS, run: run, model: model, expDet: expDet, COEF_PADRAO: COEF_PADRAO, SEMENTE_PADRAO: SEMENTE_PADRAO };
});

if (typeof module !== "undefined" && typeof require !== "undefined" && require.main === module) {
  var n = parseInt(process.argv[2] || "10000", 10);
  var seed = parseInt(process.argv[3] || "20261208", 10);
  var home = parseFloat(process.argv[4] || "1");
  var coef = parseFloat(process.argv[5] || "0.68");
  console.log(JSON.stringify(module.exports.run(n, seed, home, coef)));
}
