"""Prova 339: il conto (regole «Entrata, uscita, quote», le tre versioni, la lettura e l'esame). Seme fisso. Solo fino al 31/12/2024.
python3 -m stock.ricerca.prova_339.conto      (dopo casi.py e il controllo dei 40 casi)"""
import csv, json, math, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_339.tavole import tavole, DATI
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio

warnings.filterwarnings("ignore")
QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_339")
VERSIONI = {"V1": dict(quota=.08, massimo=15, copertura=.5, durata=126), "V2": dict(quota=.10, massimo=10, copertura=0.0, durata=126),
            "V3": dict(quota=.08, massimo=15, copertura=.5, durata=63)}
BASE = 10000.0


class Mercato:
    def __init__(self):
        G = tavole(); self.K = G["K"]; T = G["T"]; self.cols = T["c"].columns; self.n = len(self.K)
        self.ci = {c: j for j, c in enumerate(self.cols)}
        self.barra = T["c"].notna().to_numpy(); self.C = T["c"].ffill().to_numpy(); self.R = T["r"].ffill().to_numpy(); self.Rg = T["r"].to_numpy()
        self.V = T["v"].to_numpy(); self.ultimo = self.n - 1 - np.argmax(self.barra[::-1], axis=0)
        self.iwm_r = G["iwm_r"].to_numpy(); ia = G["iwm"]; self.iwm_ret = (ia / ia.shift() - 1).fillna(0).to_numpy()
        self.spy = (G["spy"] / G["spy"].shift() - 1).fillna(0); self.nomi = G["nomi"]; self.fondi = G["fondi"]
        self.cont = contanti_giornalieri(self.K).to_numpy()
        self.giorni = np.r_[0, np.diff(self.K.values).astype("timedelta64[D]").astype(int)]
        m = self.K.to_period("M"); self.fine_mese = np.r_[m[1:] != m[:-1], True]
        self._med = {}

    def mediane(self, i):
        if i not in self._med:
            w = self.V[i - 25:i - 5]
            with np.errstate(all="ignore"): med = np.nanmedian(w, axis=0)
            med[np.isfinite(w).sum(axis=0) < 15] = np.nan
            self._med[i] = (med, np.sort(med[np.isfinite(med)])[-100])
        return self._med[i]

    def scarto(self, j, i):
        med, cento = self.mediane(i)
        return .0002 if med[j] >= cento else .0005

    def uscita(self, j, i, firma, durata):
        """Seduta di uscita e motivo: dopo la firma, dopo `durata` sedute, o ultimo prezzo se la serie finisce."""
        ingresso = i + 1
        t, motivo = ingresso + durata, "sedute"
        if firma >= 0 and firma + 1 < t: t, motivo = firma + 1, "contratto"
        while t < self.n and not self.barra[t, j] and t < self.ultimo[j]: t += 1
        if t >= self.ultimo[j] and self.ultimo[j] < self.n - 1: return int(self.ultimo[j]), ("contratto" if motivo == "contratto" and t == self.ultimo[j] else "sparito")
        if t >= self.n - 1: return self.n - 1, ("fine dati" if t > self.n - 1 else motivo)
        return int(t), motivo


def spese_scambio(valore, prezzo, scarto, vendita):
    q = valore / prezzo
    s = valore * scarto + q * (0.000003 + 0.0043)
    if vendita: s += valore * 20.6e-6 + min(8.30, q * 0.000166)
    return s


def simula(M, casi, quota, massimo, copertura, durata, prestito=.03, compensa=False, durate_fisse=False):
    """casi: lista di dict con i, j, firma (e `esce` se durate_fisse). Rende serie giornaliera, operazioni e conti."""
    per = {}
    for c in casi: per.setdefault(c["i"] + 1, []).append(c)
    val, pos, n_iwm = BASE, {}, 0
    x = np.zeros(M.n); oper = []; sp = dict(scambi=0.0, prestito=0.0, debito=0.0); sta = []; saltati_pieni = saltati_barra = forzate = oltre = 0

    def scambia(v, prezzo, scarto, vendita):
        nonlocal val
        s = spese_scambio(abs(v), prezzo, scarto, vendita); val -= s; sp["scambi"] += s

    for t in range(1, M.n):
        prima = val
        lungo = sum(p["v"] for p in pos.values()); corto = n_iwm * M.iwm_r[t - 1]; g = M.giorni[t]
        utile = M.cont[t] * max(0.0, val - lungo)
        debito = .0675 * g / 360 * max(0.0, lungo - val - (corto if compensa else 0.0)); pr = prestito * g / 365 * corto
        sp["debito"] += debito; sp["prestito"] += pr
        for j, p in pos.items():
            r = M.C[t, j] / M.C[t - 1, j] - 1; utile += p["v"] * r; p["v"] *= 1 + r
        utile -= corto * M.iwm_ret[t]
        val += utile - debito - pr
        mosso = False
        for j in [j for j, p in pos.items() if p["esce"] <= t]:
            p = pos.pop(j); scambia(p["v"], M.R[t, j], p["scarto"], True); mosso = True
            ret = M.C[t, j] / M.C[p["t"], j] - 1; viwm = np.prod(1 + M.iwm_ret[p["t"] + 1:t + 1]) - 1
            oper.append(dict(col=M.cols[j], i=p["t"] - 1, j=j, entrata=str(M.K[p["t"]].date()), uscita=str(M.K[t].date()), sedute=t - p["t"], motivo=p["motivo"],
                             rendimento=ret, oltre_iwm=ret - viwm, conto=p["peso"] * ret, firma=p["firma"]))
        for c in sorted(per.get(t, []), key=lambda c: -c["scambi"]):
            j = c["j"]
            if not M.barra[t, j] or j in pos: saltati_barra += 1; continue
            if len(pos) >= massimo: saltati_pieni += 1; continue
            if durate_fisse:
                esce = min(c["esce"], int(M.ultimo[j])) if M.ultimo[j] < M.n - 1 else c["esce"]; motivo = "caso"
            else:
                esce, motivo = M.uscita(j, c["i"], c["firma"], durata)
            if esce <= t: saltati_barra += 1; continue
            sc = M.scarto(j, c["i"]); v = quota * val
            pos[j] = dict(v=v, t=t, esce=esce, motivo=motivo, scarto=sc, peso=quota, firma=c["firma"]); scambia(v, M.R[t, j], sc, False); mosso = True
        lungo = sum(p["v"] for p in pos.values()); corto = n_iwm * M.iwm_r[t]
        pesi = M.fine_mese[t] or lungo + corto > 2.0 * val
        if lungo + corto > 2.0 * val: oltre += 1
        if pesi:
            for j, p in pos.items():
                d = quota * val - p["v"]
                if abs(d) > 1e-9: p["v"] += d; scambia(d, M.R[t, j], p["scarto"], d < 0)
            lungo = sum(p["v"] for p in pos.values())
        if mosso or pesi:
            nuovo = int(copertura * lungo // M.iwm_r[t])
            if nuovo != n_iwm: scambia((nuovo - n_iwm) * M.iwm_r[t], M.iwm_r[t], .0002, nuovo > n_iwm); n_iwm = nuovo
        corto = n_iwm * M.iwm_r[t]
        if val < .25 * lungo + .30 * corto:
            forzate += 1
            for j, p in list(pos.items()): scambia(p["v"], M.R[t, j], p["scarto"], True)
            if n_iwm: scambia(corto, M.iwm_r[t], .0002, False)
            pos, n_iwm, lungo, corto = {}, 0, 0.0, 0.0
        sta.append((len(pos), lungo / val, corto / val, copertura * lungo / val))
        x[t] = val / prima - 1
    for j, p in pos.items():
        ret = M.C[M.n - 1, j] / M.C[p["t"], j] - 1
        oper.append(dict(col=M.cols[j], i=p["t"] - 1, j=j, entrata=str(M.K[p["t"]].date()), uscita="aperta", sedute=M.n - 1 - p["t"], motivo="aperta", rendimento=ret,
                         oltre_iwm=ret - (np.prod(1 + M.iwm_ret[p["t"] + 1:]) - 1), conto=p["peso"] * ret, firma=p["firma"]))
    s = np.array(sta)
    info = dict(operazioni=len(oper), saltati_pieni=saltati_pieni, saltati_barra=saltati_barra, forzate=forzate, giorni_oltre_200=oltre,
                posizioni_medie=float(s[:, 0].mean()), comprato=float(s[:, 1].mean()), venduto=float(s[:, 2].mean()), venduto_scritto=float(s[:, 3].mean()),
                esposizione_max=float((s[:, 1] + s[:, 2]).max()), spese=sum(sp.values()), **{"spese_" + k: v for k, v in sp.items()}, finale=val)
    return pd.Series(x[1:], index=M.K[1:]), pd.DataFrame(oper), info


def misure(x):
    m = E.misure(x); return dict(annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"])


def criterio(m, s):
    return bool(m["annuo"] > s["annuo"] and m["discesa"] >= s["discesa"])


def registra(versione, parametri, m, info, esito):
    f = QUI / "varianti.csv"; nuovo = not f.exists()
    with open(f, "a", newline="") as g:
        w = csv.writer(g)
        if nuovo: w.writerow(["ora_utc", "versione", "parametri", "operazioni", "annuo", "discesa", "sharpe", "spese_dollari", "esito"])
        w.writerow([time.strftime("%Y-%m-%d %H:%M", time.gmtime()), versione, parametri, info.get("operazioni"), f"{m['annuo']:.4f}", f"{m['discesa']:.4f}", f"{m['sharpe']:.3f}",
                    f"{info.get('spese', 0):.0f}", esito])


def main():
    M = Mercato(); B = pd.read_csv(QUI / "casi.csv")
    casi = [dict(i=int(r.i), j=M.ci[r.col], firma=int(r.firma), scambi=float(r.scambi)) for r in B.itertuples()]
    spy = M.spy.iloc[1:]; ms = misure(spy); cont = contanti_giornalieri(spy.index)
    R = {}
    for nome, p in VERSIONI.items():
        x, op, info = simula(M, casi, **p); R[nome] = (x, op, info)
        registra(nome, json.dumps(p), misure(x), info, "eseguita")
    sh = [E.sharpe(R[v][0] - cont) for v in VERSIONI]; shd = [E.sharpe(R[v][0] - spy) for v in VERSIONI]
    out = {"spy": dict(ms, per_anno_composto={int(a): float((1 + s).prod() - 1) for a, s in spy.groupby(spy.index.year)}), "versioni": {}}
    for nome in VERSIONI:
        x, op, info = R[nome]
        e = E.esame(x, confronto=spy, contanti=cont, sharpe_versioni=sh, n_versioni=3); g = giudizio(e)
        d = E.esame(x - spy, sharpe_versioni=shd, n_versioni=3)
        xs = x - cont; iv = e["in_vigore"]; ne = min(iv["giorni_efficaci"], len(xs)); m = e["misure"]
        t_cap = m["sharpe"] * math.sqrt(ne / 252)
        p_spy_cap = E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"], soglia_annua=e["confronto_spy"]["misure"]["sharpe"])
        comp = {int(a): float((1 + x[x.index.year == a]).prod() - (1 + cont[cont.index.year == a]).prod()) for a in sorted(set(x.index.year))}
        d_ne = min(d["in_vigore"]["giorni_efficaci"], len(x)); dm = d["misure"]
        from stock.ricerca.prova_018 import conto as C18
        dentro = [v for v in shd if abs(v * math.sqrt(len(x) / 252)) <= 3]
        p_diff_cap = C18.sharpe_corretto(dm["sharpe"], d_ne, dm["asimmetria"], dm["curtosi"], dentro if len(dentro) >= 2 else shd, 3)
        dentro = [v for v in sh if abs(v * math.sqrt(len(x) / 252)) <= 3]
        p_sc_cap = C18.sharpe_corretto(m["sharpe"], ne, m["asimmetria"], m["curtosi"], dentro if len(dentro) >= 2 else sh, 3)
        v = dict(misure(x), **info, criterio=criterio(misure(x), ms), p_sharpe_sopra_spy=e["confronto_spy"]["probabilita_di_battere_lo_spy"], p_differenza=d["esame"]["sconto"]["probabilita"],
                 sharpe_oltre_contanti=m["sharpe"], sharpe_spy_oltre=e["confronto_spy"]["misure"]["sharpe"], t_robusto=iv["t_robusto"], giorni_efficaci=iv["giorni_efficaci"], giorni=len(x),
                 p_scontata=e["esame"]["sconto"]["probabilita"], giudizio=g["scritta"], anni_oltre={int(a): float(s) for a, s in e["per_anno"].items()}, anni_composti_oltre=comp,
                 anni_conto={int(a): float((1 + s).prod() - 1) for a, s in x.groupby(x.index.year)},
                 t_capped=t_cap, p_spy_capped=p_spy_cap, p_differenza_capped=p_diff_cap, p_scontata_capped=p_sc_cap,
                 motivi_uscita=op.motivo.value_counts().to_dict(), media_caso=float(op.rendimento.mean()), media_oltre_iwm=float(op.oltre_iwm.mean()),
                 mediana_oltre_iwm=float(op.oltre_iwm.median()), quota_positivi=float((op.oltre_iwm > 0).mean()), casi_per_anno=op.entrata.str[:4].value_counts().sort_index().to_dict())
        out["versioni"][nome] = v
        registra(nome, "lettura", misure(x), info, f"criterio {'sì' if v['criterio'] else 'no'}; p {v['p_sharpe_sopra_spy']:.2f}/{v['p_differenza']:.2f}; {g['scritta']}")
        op.drop(columns="j").to_csv(QUI / f"operazioni_{nome}.csv", index=False)
    pd.DataFrame({**{v: R[v][0] for v in VERSIONI}, "SPY": spy, "contanti": cont}).rename_axis("data").to_csv(QUI / "serie_giornaliere.csv")
    # informazioni accanto (fuori dall'esame e dal criterio)
    p = VERSIONI["V1"]; out["informazioni"] = {}
    op = R["V1"][1]; migliori = {(int(r.i), int(r.j)) for r in op.nlargest(5, "conto").itertuples()}
    for nome, lista, kw in (("senza i 5 casi migliori", [c for c in casi if (c["i"], c["j"]) not in migliori], {}), ("prestito zero", casi, dict(prestito=0.0)),
                            ("prestito 15%", casi, dict(prestito=.15)), ("debito compensato dal ricavato", casi, dict(compensa=True))):
        x, _, info = simula(M, lista, **p, **kw); v = misure(x); v["criterio"] = criterio(v, ms); out["informazioni"][nome] = v
        registra("V1 informazione", nome, v, info, "informazione")
    # segnale rimescolato: stesse date e durate, società a caso con scambi simili
    L = pd.read_parquet(DATI / "legame_tutte.parquet"); L = L[L.col.isin(M.ci)]
    lj = L.col.map(M.ci).to_numpy(); da, a = L.da.to_numpy(), L.a.to_numpy()
    buono = np.array([M.nomi[c] not in M.fondi for c in M.cols])
    veri = []
    for r in op.itertuples():
        j, i = int(r.j), int(r.i); t = i + 1
        esce = M.uscita(j, i, int(r.firma), p["durata"])[0]
        g = np.datetime64(M.K[i - 6]); legati = np.zeros(len(M.cols), bool); legati[lj[(da <= g) & (a >= g)]] = True
        med = M.mediane(i)[0]; s = med[j]
        u = np.flatnonzero(buono & legati & M.barra[t] & (M.Rg[i - 6] >= 5) & (med >= 1e6) & (med >= s / 2) & (med <= s * 2))
        veri.append((i, esce, u[u != j]))
    passa = 0; giri = []
    for seme in range(1, 101):
        rng = np.random.default_rng(seme); presi = []; occupati = []
        for i, esce, u in veri:
            while True:
                j = int(rng.choice(u))
                if not any(k == j and e > i + 1 and s <= i + 1 for k, s, e in occupati): break
            occupati.append((j, i + 1, esce)); presi.append(dict(i=i, j=j, firma=-1, esce=esce, scambi=float(M.mediane(i)[0][j])))
        x, _, _ = simula(M, presi, **p, durate_fisse=True); v = misure(x); giri.append(v); passa += criterio(v, ms)
    out["rimescolato"] = dict(giri=100, passa=int(passa), annuo_medio=float(np.mean([g["annuo"] for g in giri])), annuo_95=float(np.quantile([g["annuo"] for g in giri], .95)),
                              sharpe_medio=float(np.mean([g["sharpe"] for g in giri])), quanti_sotto_V1=int(sum(g["annuo"] < out["versioni"]["V1"]["annuo"] for g in giri)))
    registra("V1 rimescolato", "100 giri, semi 1..100", dict(annuo=out["rimescolato"]["annuo_medio"], discesa=float(np.mean([g["discesa"] for g in giri])), sharpe=out["rimescolato"]["sharpe_medio"]), {"operazioni": len(veri)}, f"criterio passa {passa} su 100")
    (QUI / "esito.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for n, v in out["versioni"].items():
        print(n, "op %d annuo %.4f dd %.4f sh %.2f spese %.0f crit %s p %.2f/%.2f t %.2f psc %.2f" % (v["operazioni"], v["annuo"], v["discesa"], v["sharpe"], v["spese"], v["criterio"], v["p_sharpe_sopra_spy"], v["p_differenza"], v["t_robusto"], v["p_scontata"]))
        print("   ", v["giudizio"])
    print("SPY", {k: round(v, 4) for k, v in ms.items()}, "| rimescolato passa", passa, "| info", {k: round(v["annuo"], 4) for k, v in out["informazioni"].items()})


if __name__ == "__main__":
    main()
