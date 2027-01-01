"""Prova 324: conto giorno per giorno, esame e segnale rimescolato (impianto della prova 320). Letture in AMBIGUITA.md.
  python3 -m stock.ricerca.prova_324.conto   (dopo scarica, eventi, prezzi)  ->  varianti.csv, risultati.json, serie.csv, operazioni.csv, rimescolato.csv"""
import json, re, time, warnings
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.vault import controlla_serie
from stock.ricerca.prova_324.comune import CAL, DATI, IWMF, P, QUI, barre, serie

warnings.filterwarnings("ignore")
I = pd.read_csv(IWMF); IWM_C, IWM_O = I.Close.to_numpy(float), I.Open.to_numpy(float)
GG = np.r_[1, np.diff(CAL.values).astype("timedelta64[D]").astype(int)]
CASSA = contanti_giornalieri(CAL).to_numpy()
SETT = CAL.to_period("W"); FINE_SETT = np.r_[SETT[1:] != SETT[:-1], True]
SEC, FINRA, FINRA_MAX, ASTA = 20.60e-6, 0.000166, 8.30, 0.0043
SCARTO, SCARTO_IWM, QUOTA, POSTI = 0.0005, 0.0002, 0.045, 20
VERSIONI = {"V1": dict(soglia=0.10, tenuta=20), "V2": dict(soglia=None, tenuta=20), "V3": dict(soglia=0.10, tenuta=63)}


def giu(h, t):
    """Vero se nella seduta di t o in quella prima la chiusura è scesa del 10% (regola 201, per i ribilanciamenti e i titoli a caso)."""
    k = h.index.searchsorted(t, side="right"); v = h.c_r.to_numpy()[max(0, k - 3):k]
    return bool(len(v) > 1 and (v[1:] <= 0.9 * v[:-1]).any())


def simula(casi, tenuta, prestito=0.03):
    """casi: dict(col, h, i, dol, sel (regola 201), aperture {data: prezzo corretto}, chiusure {..}). Rende serie, operazioni, misure di servizio."""
    entrate = {}
    for c in casi: entrate.setdefault(c["i"], []).append(c)
    V = 10000.0; iwm = 0.0; aperte = []; ops = []; R = np.zeros(len(CAL)); corto = np.zeros(len(CAL))
    spese = dict(prestito=0.0, tasse=0.0, scarto=0.0, debito=0.0); interessi = 0.0; non = dict(quote=0, posti=0, regola_201=0); forzate = 0; lordo_max = 0.0

    def costi(valore, quote, vendita, sc=SCARTO):
        t = quote * ASTA + (valore * SEC + min(quote * FINRA, FINRA_MAX) if vendita else 0.0)
        spese["tasse"] += t; spese["scarto"] += valore * sc
        return t + valore * sc

    for i, t in enumerate(CAL):
        prima = V
        if i:
            cassa = max(0.0, V - iwm) * CASSA[i]; debito = max(0.0, iwm - V) * 0.0675 * GG[i] / 360
            pr = sum(p["v"] for p in aperte) * prestito * GG[i] / 360
            V += cassa - debito - pr; interessi += cassa; spese["debito"] += debito; spese["prestito"] += pr
            r = iwm * (IWM_C[i] / IWM_C[i - 1] - 1); V += r; iwm += r
        for p in aperte:                                                      # valore di chiusura delle posizioni già aperte
            h = p["h"]
            if t in h.index:
                px = p["chiusure"].get(t) if i >= p["i"] + tenuta else None
                px = px or h.c_a[t]; v = p["q"] * px; V -= v - p["v"]; p["v"] = v; p["c_r"] = h.c_r[t]
        for c in sorted(entrate.get(i, []), key=lambda c: -c["dol"]):          # aperture
            h = c["h"]
            if t not in h.index: continue
            if c["sel"]: non["regola_201"] += 1; continue
            if len(aperte) >= POSTI: non["posti"] += 1; continue
            pa = c["aperture"].get(t) or h.o_a[t]; pr_raw = pa * h.c_r[t] / h.c_a[t]
            quote = int(QUOTA * prima // pr_raw)
            if quote < 1: non["quote"] += 1; continue
            v0 = quote * pr_raw; V -= costi(v0, quote, True)
            q = v0 / pa; v = q * h.c_a[t]; V -= v - v0
            aperte.append(dict(col=c["col"], h=h, i=i, q=q, v=v, v0=v0, c_r=h.c_r[t], quote=quote, chiusure=c["chiusure"], pa=pa))
            V -= costi(v0, v0 / IWM_O[i], False, SCARTO_IWM)                   # IWM comprato all'apertura
            r = v0 * (IWM_C[i] / IWM_O[i] - 1); V += r; iwm += v0 + r
        chiuse = []
        for p in aperte:                                                      # ricompre in chiusura
            ultima = p["h"].index[-1]
            motivo = "tempo" if i >= p["i"] + tenuta and t in p["h"].index else "sparito" if t >= ultima and ultima < CAL[-1] else "fine periodo" if i == len(CAL) - 1 else None
            if not motivo: continue
            quote = p["v"] / p["c_r"]; V -= costi(p["v"], quote, False); chiuse.append(p)
            tolto = min(iwm, p["v"])
            if tolto: iwm -= tolto; V -= costi(tolto, tolto / IWM_C[i], True, SCARTO_IWM)
            ops.append(dict(col=p["col"], entrata=str(CAL[p["i"]].date()), uscita=str(t.date()), motivo=motivo, quote=p["quote"], venduto=round(p["v0"], 2), rendimento_titolo=p["v"] / p["q"] / p["pa"] - 1))
        aperte = [p for p in aperte if p not in chiuse]
        if FINE_SETT[i]:
            for p in aperte:
                if t not in p["h"].index or i == p["i"]: continue
                ora = p["v"] / p["c_r"]; nuove = int(QUOTA * V // p["c_r"]); delta = nuove - ora
                if delta > 0 and giu(p["h"], t): continue
                V -= costi(abs(delta) * p["c_r"], abs(delta), delta > 0); p["v"] = nuove * p["c_r"]; p["q"] = p["v"] / p["h"].c_a[t]
            nuovo = sum(p["v"] for p in aperte); delta = nuovo - iwm
            if abs(delta) > 1e-9: V -= costi(abs(delta), abs(delta) / IWM_C[i], delta < 0, SCARTO_IWM); iwm = nuovo
        margine = 0.3 * iwm
        for p in aperte:
            q = p["v"] / p["c_r"]; margine += max(2.5 * q, p["v"]) if p["c_r"] < 5 else max(5 * q, 0.3 * p["v"])
        if margine > V:
            forzate += 1
            for p in aperte: V -= costi(p["v"], p["v"] / p["c_r"], False)
            if iwm: V -= costi(iwm, iwm / IWM_C[i], True, SCARTO_IWM)
            aperte = []; iwm = 0.0
        s = sum(p["v"] for p in aperte); corto[i] = s / V; lordo_max = max(lordo_max, (s + iwm) / V)
        R[i] = V / prima - 1 if i else V / 10000 - 1
    usati = corto[corto > 0]
    return pd.Series(R, index=CAL), ops, dict(spese={k: round(v, 2) for k, v in spese.items()}, interessi=round(interessi, 1), finale=round(V, 1), non_aperte=non, forzate=forzate,
                                              corto_medio=round(float(corto.mean()), 3), corto_medio_quando_aperto=round(float(usati.mean()), 3) if len(usati) else 0.0,
                                              corto_max=round(float(corto.max()), 3), lordo_max=round(float(lordo_max), 3))


def casi_veri():
    Ev = pd.read_csv(QUI / "eventi.csv", parse_dates=["entrata"])
    S = serie(barre(set(Ev.col)))
    M = pd.read_csv(P / "minimi.csv", names=["fn", "g", "l", "c"], parse_dates=["g"]); A = pd.read_csv(P / "aste.csv", names=["fn", "g", "o", "c"], parse_dates=["g"])
    M = {k: x.set_index("g") for k, x in M.groupby("fn")}; A = {k: x.set_index("g") for k, x in A.groupby("fn")}
    casi, conta = [], dict(minimi_mancanti=0, entrata_senza_asta=0, asta_lontana=0, senza_barra_il_giorno=0)
    for r in Ev.itertuples():
        h = S[r.col]; i = int(r.i); t = CAL[i]; m = M.get(r.fn); sel = False
        if m is not None and CAL[i - 1] in m.index and CAL[i - 2] in m.index: sel = bool(m.l[CAL[i - 1]] <= 0.9 * m.c[CAL[i - 2]])
        else: conta["minimi_mancanti"] += 1; sel = giu(h, CAL[i - 1])
        ap, ch = {}, {}
        a = A.get(r.fn)
        if a is not None:
            for g, x in a.iterrows():
                if g not in h.index: continue
                k = h.c_a[g] / h.c_r[g]
                for diz, col, rif in ((ap, "o", h.o_a[g]), (ch, "c", h.c_a[g])):
                    if x[col] > 0:
                        if abs(x[col] * k / rif - 1) <= 0.10: diz[g] = float(x[col] * k)
                        else: conta["asta_lontana"] += 1
        if t not in h.index: conta["senza_barra_il_giorno"] += 1
        elif t not in ap: conta["entrata_senza_asta"] += 1
        casi.append(dict(fn=r.fn, col=r.col, h=h, i=i, dol=r.dol, sel=sel, aperture=ap, chiusure=ch, quota=r.quota))
    return casi, conta


def scegli(casi, soglia):
    return casi if soglia is None else [c for c in casi if c["quota"] >= soglia]


def spy():
    d = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    r = d.pct_change().reindex(CAL); assert r.notna().all(); return r


def composto(x, k):
    return float((1 + x[x.index.year == k]).prod() - 1)


def misura(x, ops, extra, s):
    m, ms = E.misure(x), E.misure(s)
    return dict(operazioni=len(ops), annuo=round(m["annuo_composto"] * 100, 3), discesa=round(m["discesa_max"] * 100, 2), sharpe=round(m["sharpe"], 3), spy_annuo=round(ms["annuo_composto"] * 100, 2),
                spy_discesa=round(ms["discesa_max"] * 100, 2), spy_sharpe=round(ms["sharpe"], 3), criterio=bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"]), **extra)


def registra(riga):
    f = QUI / "varianti.csv"
    campi = "ora versione stato soglia tenuta annuo discesa sharpe operazioni esito".split()
    pd.DataFrame([riga]).reindex(columns=campi).to_csv(f, mode="a", header=not f.exists(), index=False)


def ora():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime())


def main():
    casi, conta = casi_veri(); s = spy(); cassa = pd.Series(CASSA, index=CAL); S, O, X = {}, {}, {}
    for n, k in VERSIONI.items():
        registra(dict(ora=ora(), versione=n, stato="avviata", **k))
        S[n], O[n], X[n] = simula(scegli(casi, k["soglia"]), k["tenuta"]); controlla_serie(S[n])
    sh = [E.sharpe(S[n] - cassa) for n in VERSIONI]; shd = [E.sharpe(S[n] - s) for n in VERSIONI]
    out = {"dati": conta}
    for n in VERSIONI:
        x = S[n]; a = E.esame(x, confronto=s, contanti=cassa, sharpe_versioni=sh, n_versioni=3); b = E.esame(x - s, sharpe_versioni=shd, n_versioni=3); g = giudizio(a)
        iv, m = a["in_vigore"], a["misure"]; ne = min(iv["giorni_efficaci"], len(x))
        r = misura(x, O[n], X[n], s)
        anni = range(2016, 2025)
        r.update(anni_in_perdita=g["anni_in_perdita"], anni_in_perdita_composti=[k for k in anni if not composto(x, k) > composto(cassa, k)],
                 t=round(iv["t_robusto"], 2), t_giorni_veri=round(m["sharpe"] * (ne / 252) ** .5, 2), giorni_efficaci=iv["giorni_efficaci"], giorni=len(x),
                 prob_sconto=round(a["esame"]["sconto"]["probabilita"], 3), prob_senza_sconto_giorni_veri=round(E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"]), 3),
                 prob_sharpe_sopra_spy=round(a["confronto_spy"]["probabilita_di_battere_lo_spy"], 3),
                 prob_sharpe_sopra_spy_giorni_veri=round(E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=a["confronto_spy"]["misure"]["sharpe"]), 3),
                 prob_differenza=round(b["esame"]["sconto"]["probabilita"], 3), motivi=g["motivi"], scritta=g["scritta"],
                 per_anno={k: round(composto(x, k) * 100, 2) for k in anni}, oltre_contanti={k: round((composto(x, k) - composto(cassa, k)) * 100, 2) for k in anni},
                 spy_per_anno={k: round(composto(s, k) * 100, 2) for k in anni},
                 operazioni_per_anno={k: sum(o["entrata"][:4] == str(k) for o in O[n]) for k in anni},
                 media_operazione=round(float(np.mean([o["rendimento_titolo"] for o in O[n]])) * 100, 3) if O[n] else None)
        out[n] = r; registra(dict(ora=ora(), versione=n, stato="finita", **VERSIONI[n], annuo=r["annuo"], discesa=r["discesa"], sharpe=r["sharpe"], operazioni=r["operazioni"], esito=g["scritta"]))
    pd.DataFrame(S).to_csv(QUI / "serie.csv"); pd.concat([pd.DataFrame(v).assign(versione=n) for n, v in O.items()]).to_csv(QUI / "operazioni.csv", index=False)
    # solo informazione, non sono versioni: prestito diverso, senza i non facili, barre al posto delle aste
    facili = set(pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).query("facile_prestito == True").simbolo)
    v1 = scegli(casi, 0.10); info = {}
    for nome, c, kw in [("prestito 0", v1, dict(prestito=0.0)), ("prestito 15%", v1, dict(prestito=0.15)), ("solo facili oggi", [x for x in v1 if x["col"].split("~")[0] in facili], {}),
                        ("barre invece delle aste", [dict(x, aperture={}, chiusure={}) for x in v1], {})]:
        x, o, e = simula(c, 20, **kw); info[nome] = misura(x, o, e, s)
    out["informazione"] = info
    for n in ("V2", "V3"):
        for nome, p in (("prestito 0", 0.0), ("prestito 15%", 0.15)):
            x, o, e = simula(scegli(casi, VERSIONI[n]["soglia"]), VERSIONI[n]["tenuta"], prestito=p); info[f"{n} {nome}"] = misura(x, o, e, s)
        x, o, e = simula([c for c in scegli(casi, VERSIONI[n]["soglia"]) if c["col"].split("~")[0] in facili], VERSIONI[n]["tenuta"]); info[f"{n} solo facili oggi"] = misura(x, o, e, s)
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    for n in VERSIONI: print(n, {k: out[n][k] for k in ("operazioni", "annuo", "discesa", "sharpe", "criterio", "t", "prob_sconto", "prob_sharpe_sopra_spy", "prob_differenza", "anni_in_perdita")})
    for n, r in info.items(): print(n, r["operazioni"], r["annuo"], r["discesa"], r["criterio"])
    rimescola(v1, s)


def rimescola(casi, s, giri=100, seme=324):
    """Stessi giorni di entrata, titoli a caso dello stesso terzo per prezzo e per scambi quel giorno."""
    B = barre(); L = pd.read_parquet(DATI / "legame_tutte.parquet")
    nomi = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondo = re.compile(r"\b(ETF|ETN|Fund|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|Trust Units|Warrants?|Units?|Preferred)\b", re.I)
    B = B.sort_values(["col", "data"]); g = B.groupby("col", sort=False)
    B["med"] = g.dollari.transform(lambda x: x.rolling(20).median()); B["prezzo"] = B.c_r
    B["vig_p"], B["vig_m"], B["vig_d"] = g.prezzo.shift(1), g.med.shift(1), g.data.shift(1)
    giorni = sorted({CAL[c["i"]] for c in casi})
    U = B[B.data.isin(giorni) & (B.vig_p >= 3) & (B.vig_m >= 1e6)][["col", "data", "vig_p", "vig_m", "vig_d"]]
    pozzi = {}
    for t, u in U.groupby("data"):
        buoni = set(L.col[(L.da <= t) & (L.a >= t)])
        u = u[u.col.isin(buoni) & (u.vig_d == CAL[CAL.get_loc(t) - 1]) & ~u.col.str.split("~").str[0].map(nomi).fillna("").str.contains(fondo)]
        qp, qm = u.vig_p.quantile([1 / 3, 2 / 3]).to_numpy(), u.vig_m.quantile([1 / 3, 2 / 3]).to_numpy()
        pozzi[t] = (u, qp, qm, np.searchsorted(qp, u.vig_p), np.searchsorted(qm, u.vig_m))
    gruppi = []
    for c in casi:
        t = CAL[c["i"]]; u, qp, qm, fp, fm = pozzi[t]; p = c["h"].loc[:CAL[c["i"] - 1]]
        mio = (np.searchsorted(qp, p.c_r.iloc[-1]), np.searchsorted(qm, p.dollari.iloc[-20:].median()))
        m = (fp == mio[0]) & (fm == mio[1]) & (u.col.to_numpy() != c["col"])
        gruppi.append(list(zip(u.col.to_numpy()[m], u.vig_m.to_numpy()[m])))
    rng = np.random.default_rng(seme); scelte = [[p[rng.integers(len(p))] if p else None for p in gruppi] for _ in range(giri)]
    usati = {x[0] for gi in scelte for x in gi if x}
    H = serie(B[B.col.isin(usati)][["col", "data", "o_a", "c_a", "c_r", "dollari"]])
    righe, selc = [], {}
    for n, gi in enumerate(scelte):
        finti = []
        for c, x in zip(casi, gi):
            if not x: continue
            k = (x[0], c["i"])
            if k not in selc: selc[k] = bool((lambda v: len(v) > 1 and v[-1] <= 0.9 * v[-2])(H[x[0]].c_r.loc[:CAL[c["i"] - 1]].to_numpy()[-2:]))
            finti.append(dict(col=x[0], h=H[x[0]], i=c["i"], dol=float(x[1]), sel=selc[k], aperture={}, chiusure={}))
        x, o, e = simula(finti, 20); m = misura(x, o, e, s)
        righe.append(dict(giro=n, operazioni=len(o), annuo=m["annuo"], discesa=m["discesa"], criterio=m["criterio"]))
    r = pd.DataFrame(righe); r.to_csv(QUI / "rimescolato.csv", index=False)
    vero = json.loads((QUI / "risultati.json").read_text())
    print("rimescolato: criterio", int(r.criterio.sum()), "su", giri, "| annuo mediano", round(r.annuo.median(), 3), "| almeno come V1 (aste)", int((r.annuo >= vero["V1"]["annuo"]).sum()),
          "| almeno come V1 con le barre", int((r.annuo >= vero["informazione"]["barre invece delle aste"]["annuo"]).sum()), "| pozzo mediano", int(np.median([len(p) for p in gruppi])), "| vuoti", sum(not p for p in gruppi))


if __name__ == "__main__":
    main()
