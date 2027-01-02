"""Prova 376: controlli sul riconto. Nessuna versione nuova: servono a dire se i numeri reggono.

    python3 -m stock.ricerca.prova_376.controlli motore126     # la mia copia del motore della 126 ferma le stesse operazioni del codice d'origine
    python3 -m stock.ricerca.prova_376.controlli p089          # la 89: scelta 2016-2020, due pezzi, anno per anno, giorni saltati, somiglianze
    python3 -m stock.ricerca.prova_376.controlli conta         # quante versioni in tutto, quante passano la 2 e a quali livelli
"""
from stock.ricerca.prova_376 import comune as K
import json
import sys

import numpy as np
import pandas as pd


def motore126():
    from stock.ricerca.prova_376 import p126 as N
    P = N.P; cal, A = P.carica(); G = P.giornalieri(cal); valido = P.valido_giorni(cal)
    for v, cfg in P.CONFIG.items():
        F = cfg["fondo"]; O, H, L, C = (A[F][k] for k in ("Open", "High", "Low", "Close")); d, dist = N.segnali(cfg, A, G, valido); l = K.lato(F, "vere"); s = np.full(len(d), l)
        ok, e, x, er, xr, ferm = P.simula(O, H, L, C, d, cfg["barra"], dist, s, s, "media", cfg["stop"])
        r = P.opera(cfg, A, G, cal, valido, {(F, a, n): l for a in range(2016, 2025) for n in ("entrata_9:35", "uscita_15:55")})
        assert np.array_equal(np.where(r["d"] == 0, 0, r["d"]), d), "segnali diversi"
        # lordo per azione del mio motore con le spese a zero ma lo stesso prezzo d'entrata che decide lo stop
        mio = N.opera(cfg, A, G, valido, "vere"); print(v, "operazioni", mio[1], int(r["ok"].sum()), "fermate dal codice d'origine", int(ferm.sum()),
              f"uscita per stop: prezzo d'origine contro minuto dopo, media in punti base {1e4 * confronto(O, C, d, xr, ferm, cfg, H, L, dist, e, P):.2f}")


def confronto(O, C, d, xr, ferm, cfg, H, L, dist, e, P):
    """Sulle operazioni fermate: quanto rende in più (o in meno) uscire all'apertura del minuto dopo invece che al prezzo dello stop, prima delle spese."""
    out = []; stop_s = d * e - dist
    for i in np.flatnonzero(ferm):
        k = np.arange(cfg["barra"], P.LAST_STOP + 1); peggio = L[i, k] if d[i] > 0 else -H[i, k]
        with np.errstate(invalid="ignore"): toc = peggio <= stop_s[i]
        toc[0] = C[i, cfg["barra"]] * d[i] <= stop_s[i]; assert toc.any()
        g = np.flatnonzero(~np.isnan(O[i])); q = g[g > k[toc.argmax()]]; out.append(d[i] * (O[i, q[0]] / xr[i] - 1))
    return float(np.mean(out)) if out else float("nan")


def _riga(nome, r):
    print(f"{nome:34s} conto {r['annuo']*100:5.2f}% dd {r['discesa']*100:5.1f}% sh {r['sharpe']:.2f} t {r['t_tetto']:.2f} p {r['p_sconto']:.2f} spy {r['p_spy']:.2f} neg {r['anni_perdita']}{r['anni_prima']} "
          f"comp {r['anni_composti_neg']} mesi {r['mesi']:.0f} | SPY {r['spy_annuo']*100:.1f}% {r['spy_discesa']*100:.0f}% mesi {r['mesi_spy']:.0f}")


def p089():
    from stock.ricerca.prova_376 import p089 as N
    P = N.P; spy = K.spy_totale(); O = N.operazioni(); S = {v: N.conto(*O[v], N.CONF[v][1], N.CONF[v][2], "vere") for v in N.CONF}; cc = {v: K.contanti(S[v]["conto"].index) for v in S}
    fino = lambda x, a, b: x[(x.index.year >= a) & (x.index.year <= b)]
    print("Sharpe 2016-2020:", {v: round(K.E.sharpe(fino(S[v]["conto"] - cc[v], 2016, 2020)), 2) for v in S}, "2021-2024:", {v: round(K.E.sharpe(fino(S[v]["conto"] - cc[v], 2021, 2024)), 2) for v in S})
    x = S["V2"]["conto"]; sh = [K.E.sharpe(S[v]["conto"] - cc[v]) for v in S]; sd = [K.E.sharpe(S[v]["conto"] - spy.reindex(S[v]["conto"].index)) for v in S]
    for a, b in ((2016, 2024), (2016, 2020), (2021, 2024)): _riga(f"V2 QQQ {a}-{b}", K.valuta(fino(x, a, b), cc["V2"], spy, sh, sd, 6))
    for v in ("V1", "V2"):
        y = S[v]["conto"]; print(v, "anni del conto %:", {int(a): round(100 * float((1 + g).prod() - 1), 1) for a, g in y.groupby(y.index.year)})
    g, o = O["V2"]; ore = (o["ora_out"] - o["ora_in"]) / 60; print("V2: operazioni", len(o), "ore medie dentro per operazione", round(float(ore.mean()), 1), "ore per giorno di borsa", round(float(ore.sum() / len(g)), 2), "lunghe", int((o.verso > 0).sum()), "corte", int((o.verso < 0).sum()),
          "fermate", int((o.motivo == "stop").sum()))
    vix = pd.read_csv(K.MIEI / "regola_vix.csv", index_col=0, parse_dates=True)["regola_vix"]; com = x.index.intersection(vix.index)
    print("V2 somiglianza con SPY", round(float(x.corr(spy.reindex(x.index))), 2), "con la regola sul VIX", round(float(x[com].corr(vix[com])), 2))
    # i giorni saltati dal codice d'origine: quanti e perché; e che cosa succede se si operano lo stesso (si saprebbe solo a fine giornata che sono «non validi»)
    D = P.carica_minuti("QQQ"); t = P.validita(D); buchi = (~t.valido) & ~t.no_apertura & ~t.no_chiusura & ~t.no_ordine & ~t.no_prezzo; print("QQQ giorni", len(t), "non validi", int((~t.valido).sum()), "solo per oltre 10 minuti mancanti", int(buchi.sum()),
          "con apertura e chiusura ma un minuto di controllo mancante", int(((t.no_ordine | t.no_prezzo) & ~t.no_apertura & ~t.no_chiusura).sum()), [str(a.date()) for a in t.index[((~t.valido) & ~t.no_apertura & ~t.no_chiusura)]][:14])
    sig = P.matrice_sigma(D, t["valido"].to_numpy())
    # sigma dei giorni non validi: quella dell'ultimo giorno valido prima (nessuno sguardo avanti); i prezzi mancanti si riempiono con l'ultimo prezzo
    s2 = pd.DataFrame(sig).ffill().to_numpy(); t2 = t.copy(); t2["valido"] = t.valido | (~t.no_apertura & ~t.no_chiusura); fill = lambda M: pd.DataFrame(M).ffill(axis=1).to_numpy(); D2 = P.Dati(D.date, fill(D.o), fill(D.h), fill(D.l), fill(D.c), np.nan_to_num(D.v))
    g2, o2 = P.esegui(D2, t2, s2, P.Param()); y = N.conto(g2, o2, "QQQ", 1.0, "vere")["conto"]; r = K.valuta(y, K.contanti(y.index), spy, sh, sd, 6); _riga(f"V2 con {len(g2) - len(g)} giorni in più", r); nuovi = y[~y.index.isin(g)] - K.contanti(y.index)[~y.index.isin(g)]
    print("i giorni in più: somma %", round(100 * float(nuovi.sum()), 2), "peggiore %", round(100 * float(nuovi.min()), 2))


def conta():
    d = pd.read_csv(K.VARIANTI); v = d[d.versione != "nessuna"]; v = v[~v.lettura.fillna("").str.contains("prezzo esatto")]
    stretta = v[v.lettura != "larga"]; print("righe di versioni", len(v), "versioni diverse (le 3 strette stanno anche nella larga)", len(v) - int((v.lettura == "stretta").sum()), "prove rifatte", v.prova.nunique())
    for c in ("cond1", "cond2", "cond3", "zero_cond2", "001_cond2", "002_cond2", "origine_cond2"): print(c, int((v[c] == "si").sum()), [f"{a} {b}" for a, b in v.loc[v[c] == "si", ["prova", "versione"]].itertuples(index=False)][:12])
    f = v[v.fissata == "si"]; print(f[["prova", "lettura", "versione", "annuo_conto", "discesa", "zero_annuo", "origine_annuo", "cond1", "cond2", "cond3"]].round(3).to_string(index=False))


if __name__ == "__main__":
    {"motore126": motore126, "p089": p089, "conta": conta}[sys.argv[1]]()
