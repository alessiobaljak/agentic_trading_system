"""Prova 225: conti. Solo dati fino al 31/12/2024. Uso: python3 -m stock.ricerca.prova_225.prova   (REGOLE.md e AMBIGUITA.md)"""
import datetime, hashlib, json
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_225.eventi import D, QUI, calendario, candidati, eventi, serie, spy

BASE, QUOTA, MASSIMO, SEME, GIRI = 10_000.0, 0.10, 10, 225, 100
# serie dove sotto lo stesso simbolo, in altri anni, c'è un'altra società o una fusione non corretta (controlli.py, AMBIGUITA 19): si tiene solo il tratto della società dell'evento
TRATTI = {"APRI": ("2016-01-01", "2019-01-23"), "RDUS": ("2016-01-01", "2022-12-31"), "DCTH": ("2020-05-01", "2024-12-31")}
ORE = pd.Timedelta(hours=1)


class Mercato:
    def __init__(self):
        self.cal = calendario(); s = spy(); self.g = s.index[s.index >= "2016-01-01"]; self.N = len(self.g) - 1
        assert (self.cal[:len(self.g)] == self.g).all() and self.g[-1] == pd.Timestamp("2024-12-31")
        x = pd.read_csv(D / "XBI.csv", parse_dates=["Date"]).set_index("Date")
        self.fondo = {}
        for n, t in (("SPY", s), ("XBI", x)):
            t = t.reindex(self.g); assert t["Adj Close"].notna().all() and t.Open.notna().all(), n
            self.fondo[n] = dict(c=t["Adj Close"].to_numpy(float), o=(t.Open * t["Adj Close"] / t.Close).to_numpy(float), ro=t.Open.to_numpy(float), rc=t.Close.to_numpy(float))
        self.spy_r = s["Adj Close"].pct_change().reindex(self.g)
        self.rf = contanti_giornalieri(self.g)
        self.giorni = np.r_[1, np.diff(self.g.values).astype("timedelta64[D]").astype(int)]
        self.cache = {}

    def titolo(self, sim, asof):
        k = (sim, asof)
        if k not in self.cache:
            x = serie(sim, asof)
            if sim in TRATTI: x = x[TRATTI[sim][0]:TRATTI[sim][1]]
            y = x.reindex(self.g)
            universo = ((x.rc >= 2) & (x.rc * x.v).rolling(20).median().ge(2e6)).astype(float)
            u = universo.reindex(self.g, method="ffill", tolerance=pd.Timedelta(10, "D"))
            f = y[["o", "c", "ro", "rc"]].copy(); f["c"] = f.c.ffill(); f["rc"] = f.rc.ffill()
            f["o"] = f.o.fillna(f.c.shift()); f["ro"] = f.ro.fillna(f.rc.shift())
            self.cache[k] = dict(o=f.o.to_numpy(), c=f.c.to_numpy(), ro=f.ro.to_numpy(), rc=f.rc.to_numpy(), barra=y.o.notna().to_numpy(), universo=(u == 1).to_numpy())
        return self.cache[k]


def operazioni(M, ev, n, decisioni):
    """Le operazioni di un evento per una versione con entrata n sedute prima: [(entrata, uscita o None, all'apertura, motivo)]."""
    storia = ev["storia"]; cal = M.cal

    def nota(quando):
        d = None
        for t, data in storia:
            if t < quando: d = data
        return d

    j = int(cal.searchsorted(storia[0][0].normalize())); fuori = []; dentro = None; uscita_data = None
    ultimo = max(int(cal.searchsorted(x)) for _, x in storia)
    while j <= M.N and (dentro is not None or j <= ultimo):
        apre = cal[j] + 9.5 * ORE; d = nota(apre)
        if d is not None:
            k = int(cal.searchsorted(d)) - j
            if dentro is None:
                decisa = any(abs((dd - d).days) <= 5 and t < apre for dd, t in decisioni)
                nuova = uscita_data is None or abs((d - uscita_data).days) > 5
                if 10 <= k <= n and nuova and not decisa:
                    s = M.titolo(ev["sim"], ev["asof"])
                    if not (j > 0 and s["universo"][j - 1] and s["barra"][j]):
                        fuori.append((j, None, False, "fuori universo")); return fuori
                    dentro = j
            elif any(storia[0][0] < t < apre and t > cal[dentro] and abs((dd - d).days) <= 5 for dd, t in decisioni):
                fuori.append((dentro, j, True, "decisione uscita prima")); uscita_data = d; dentro = None; j += 1; continue
        if dentro is not None:
            d = nota(cal[j] + 16 * ORE)
            if int(cal.searchsorted(d)) - j <= 2:
                fuori.append((dentro, j, False, "seconda seduta prima")); uscita_data = d; dentro = None
        j += 1
    if dentro is not None: fuori.append((dentro, None, False, "aperta a fine 2024"))
    return fuori


def lista(M, EV, n, decisioni):
    T = []
    for k, ev in enumerate(EV):
        for a, b, mattina, motivo in operazioni(M, ev, n, decisioni.get(ev["cik"], [])):
            if motivo != "fuori universo": T.append(dict(k=k, a=a, b=b, mattina=mattina, motivo=motivo, ora=ev["storia"][0][0]))
    return T


def costo(valore, azioni, scarto, vendita):
    c = scarto * valore + 0.0043 * azioni
    if vendita: c += 20.60e-6 * valore + min(0.000166 * azioni, 8.30)
    return c


def portafoglio(M, EV, T, modo):
    """modo: «xbi» (coperta vendendo XBI) o «spy» (al posto di SPY). Rende (rendimenti giornalieri, operazioni fatte, controlli)."""
    X, S = M.fondo["XBI"], M.fondo["SPY"]
    per_giorno = {}
    for t in T: per_giorno.setdefault(t["a"], []).append(t)
    cassa, uspy, aperte, fatte = BASE, 0.0, [], []
    prima, L_prima, S_prima = BASE, 0.0, 0.0
    R = np.zeros(M.N + 1); info = dict(saltate=0, margine=0, debito_giorni=0, esposizione=0.0, posizioni=0.0, massimo=0)

    def pareggia(j, quando):                       # versione al posto di SPY: la cassa sta in SPY
        nonlocal cassa, uspy
        p = S[quando][j]
        if cassa > 1e-9:
            v = cassa / (1 + 0.0002 + 0.0043 / S["r" + quando][j]); uspy += v / p; cassa = 0.0
        elif cassa < -1e-9 and uspy > 0:
            v = min(uspy * p, -cassa / (1 - 0.0002 - 20.60e-6 - (0.0043 + 0.000166) / S["r" + quando][j]))
            sh = v / S["r" + quando][j]; uspy -= v / p; cassa += v - costo(v, sh, 0.0002, True)

    def chiudi(j, quando):
        nonlocal cassa, aperte
        resto = []
        for x in aperte:
            t = x["t"]
            if not (t["b"] == j and t["mattina"] == (quando == "o")): resto.append(x); continue
            s = x["s"]; v = x["q"] * s[quando][j]; sh = v / s[quando][j] * s["r" + quando][j] if False else x["q"] * s[quando][j] / s["r" + quando][j]
            c = costo(v, sh, 0.0005, True); cassa += v - c; utile = v - c - x["speso"]
            if x["h"]:
                w = x["h"] * X[quando][j]; shx = w / X["r" + quando][j]; cx = costo(w, shx, 0.0002, False)
                cassa += x["incasso"] - w - cx; utile += x["incasso"] - w - cx - x["spese_h"]
            fatte.append(dict(evento=t["k"], cik=EV[t["k"]]["cik"], sim=EV[t["k"]]["sim"], entrata=M.g[t["a"]].date(), uscita=M.g[j].date(), motivo=t["motivo"],
                              valore=round(x["valore"], 2), titolo=s[quando][j] / s["o"][t["a"]] - 1, xbi=X[quando][j] / X["o"][t["a"]] - 1, utile=utile))
        aperte = resto

    for j in range(M.N + 1):
        cassa_extra = 0.0
        if modo == "xbi": cassa_extra += max(prima - L_prima, 0) * M.rf.iat[j]
        if L_prima > prima + 1e-9: cassa_extra -= (L_prima - prima) * 0.0675 * M.giorni[j] / 360; info["debito_giorni"] += 1
        cassa_extra -= S_prima * 0.03 * M.giorni[j] / 360
        cassa += cassa_extra
        if modo == "spy" and j == 0: pareggia(0, "o")
        chiudi(j, "o")
        if modo == "spy": pareggia(j, "o")
        for t in sorted(per_giorno.get(j, []), key=lambda t: (t["ora"], t["k"])):
            if len(aperte) >= MASSIMO: info["saltate"] += 1; continue
            ev = EV[t["k"]]; s = M.titolo(ev["sim"], ev["asof"]); v = QUOTA * prima; sh = v / s["ro"][j]; c = costo(v, sh, 0.0005, False)
            x = dict(t=t, s=s, q=v / s["o"][j], valore=v, speso=v + c, h=0.0, incasso=0.0, spese_h=0.0)
            cassa -= v + c
            if modo == "xbi":
                n = int(v // X["ro"][j]); w = n * X["ro"][j]; cx = costo(w, n, 0.0002, True)
                x.update(h=w / X["o"][j], incasso=w, spese_h=cx, n=n); cassa -= cx          # il ricavato dello scoperto resta vincolato
            aperte.append(x)
            if modo == "spy": pareggia(j, "o")
        info["massimo"] = max(info["massimo"], len(aperte))
        chiudi(j, "c")
        if modo == "spy": pareggia(j, "c")
        L = sum(x["q"] * x["s"]["c"][j] for x in aperte); Sv = sum(x["h"] * X["c"][j] for x in aperte)
        eq = cassa + L + sum(x["incasso"] - x["h"] * X["c"][j] for x in aperte) + uspy * S["c"][j]
        lunghi = L + uspy * S["c"][j]
        if eq < 0.25 * lunghi + sum(max(0.30 * x["h"] * X["c"][j], 5 * x.get("n", 0)) for x in aperte) - 1e-6: info["margine"] += 1
        R[j] = eq / prima - 1; info["esposizione"] += L / eq; info["posizioni"] += len(aperte)
        prima, L_prima, S_prima = eq, lunghi, Sv
    info["finale"] = prima; info["aperte_a_fine"] = len(aperte)
    info["esposizione"] /= M.N + 1; info["posizioni"] /= M.N + 1
    return pd.Series(R, index=M.g), pd.DataFrame(fatte), info


def lettura1(x, s):
    a, b = E.misure(x), E.misure(s)
    return a["annuo_composto"] > b["annuo_composto"] and a["discesa_max"] >= b["discesa_max"], a, b


def carica():
    M = Mercato()
    EV = [e for e in candidati(eventi()) if not e["senza"]]
    f = QUI / "decisioni_vere.csv"; dec = {}
    for r in pd.read_csv(f, parse_dates=["ora", "data"]).itertuples(): dec.setdefault(int(r.cik), []).append((r.data, r.ora))
    return M, EV, dec


def main():
    M, EV, dec = carica()
    piani = {"V1": (30, "xbi"), "V2": (10, "xbi"), "V3": (30, "spy")}
    T = {v: lista(M, EV, n, dec) for v, (n, _) in piani.items()}
    buoni = len({t["k"] for t in T["V1"]})
    print("eventi con serie", len(EV), "eventi buoni (V1)", buoni)
    if buoni < 150: raise SystemExit("non misurabile: meno di 150 eventi buoni")
    ris = {v: portafoglio(M, EV, T[v], m) for v, (_, m) in piani.items()}
    X = {v: r[0] for v, r in ris.items()}; s = M.spy_r.fillna(0.0); c = M.rf
    sh = [E.sharpe(X[v] - c) for v in X]; shd = [E.sharpe(X[v] - s) for v in X]
    righe, dettagli = [], {}
    for k, v in enumerate(X):
        x = X[v]
        ex = E.esame(x, confronto=s, contanti=c, sharpe_versioni=sh, n_versioni=3)
        ed = E.esame(x - s, sharpe_versioni=shd, n_versioni=3)
        g = giudizio(ex); uno, a, b = lettura1(x, s)
        comp = {int(an): float((1 + y).prod() - (1 + c[y.index]).prod()) for an, y in x.groupby(x.index.year)}
        anni = {int(an): (float((1 + y).prod() - 1), float((1 + s[y.index]).prod() - 1)) for an, y in x.groupby(x.index.year)}
        _, op, info = ris[v]
        d = dict(versione=v, operazioni=len(op) + info["aperte_a_fine"], annuo=a["annuo_composto"], annuo_spy=b["annuo_composto"], discesa=a["discesa_max"], discesa_spy=b["discesa_max"],
                 sharpe=ex["misure"]["sharpe"], sharpe_spy=ex["confronto_spy"]["misure"]["sharpe"], finale=info["finale"], finale_spy=BASE * float((1 + s).prod()),
                 cond1=bool(uno), prob_sharpe=ex["confronto_spy"]["probabilita_di_battere_lo_spy"], prob_differenza=ed["esame"]["sconto"]["probabilita"],
                 t_robusto=ex["in_vigore"]["t_robusto"], prob_non_fortuna=ex["esame"]["sconto"]["probabilita"], giudizio=g["scritta"],
                 anni_perdita_somma=" ".join(map(str, g["anni_in_perdita"])), anni_perdita_composto=" ".join(str(an) for an, z in comp.items() if not z > 0))
        righe.append(d)
        dettagli[v] = dict(anni_strategia_spy=anni, oltre_interessi_somma=ex["per_anno"], oltre_interessi_composto=comp, info=info,
                           volatilita=ex["misure"]["volatilita"])
    # segnale rimescolato
    rng = np.random.default_rng(SEME); cal = M.cal; veri = {}
    for e in EV: veri.setdefault(e["cik"], []).extend(int(cal.searchsorted(d)) for _, d in e["storia"])
    pool = []
    for e in EV:
        t0, d0 = e["storia"][0]; j0 = int(cal.searchsorted(t0.normalize())); j0 += int(t0 >= cal[j0] + 9.5 * ORE and cal[j0] == t0.normalize())
        lead = max(int(cal.searchsorted(d0)) - j0, 0)
        ok = M.titolo(e["sim"], e["asof"])["barra"].copy()
        for i in veri[e["cik"]]: ok[max(i - 59, 0):min(i + 60, len(ok))] = False
        pool.append((e, lead, np.flatnonzero(ok)))
    giri = []
    for n in range(GIRI):
        F = []
        for e, lead, idx in pool:
            if not len(idx): continue
            i = int(rng.choice(idx)); F.append(dict(e, storia=[(cal[max(i - lead, 0)] + 9 * ORE, cal[i])]))
        x, op, info = portafoglio(M, F, lista(M, F, 30, {}), "xbi"); ok, a, _ = lettura1(x, s)
        giri.append(dict(giro=n, operazioni=len(op) + info["aperte_a_fine"], annuo=a["annuo_composto"], discesa=a["discesa_max"], sharpe=E.sharpe(x - c), criterio=bool(ok)))
    giri = pd.DataFrame(giri); giri.to_csv(QUI / "rimescolato.csv", index=False)
    pd.DataFrame(righe).to_csv(QUI / "tabella.csv", index=False)
    pd.DataFrame({**X, "SPY": s, "contanti": c}).to_csv(QUI / "serie.csv")
    for v, (_, op, _) in ris.items(): op.to_csv(QUI / f"operazioni_{v}.csv", index=False)
    vero = righe[0]
    dettagli["rimescolato"] = dict(passa=int(giri.criterio.sum()), annuo_medio=float(giri.annuo.mean()), annuo_max=float(giri.annuo.max()), sharpe_medio=float(giri.sharpe.mean()),
                                   giri_con_sharpe_sopra_il_vero=int((giri.sharpe >= E.sharpe(X["V1"] - c)).sum()), giri_con_annuo_sopra_il_vero=int((giri.annuo >= vero["annuo"]).sum()), operazioni_medie=float(giri.operazioni.mean()))
    dettagli["eventi_buoni"] = buoni
    (QUI / "dettagli.json").write_text(json.dumps(dettagli, indent=1, default=float))
    # registro delle versioni (sola aggiunta)
    f = QUI / "varianti.csv"; codice = hashlib.sha256(b"".join(p.read_bytes() for p in sorted(QUI.glob("*.py")))).hexdigest()[:12]
    reg = pd.DataFrame(righe).assign(ora_utc=datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"), prova=225, seme=SEME, codice=codice,
                                     parametri=[json.dumps(dict(sedute=n, copertura=m, quota=QUOTA, massimo=MASSIMO)) for n, m in piani.values()])
    reg.to_csv(f, mode="a", header=not f.exists(), index=False)
    for d in righe: print(f"{d['versione']} n={d['operazioni']} annuo {d['annuo']:.2%}/{d['annuo_spy']:.2%} disc {d['discesa']:.1%}/{d['discesa_spy']:.1%} sh {d['sharpe']:.2f}/{d['sharpe_spy']:.2f} p {d['prob_sharpe']:.3f}/{d['prob_differenza']:.3f} t {d['t_robusto']:.2f} pnf {d['prob_non_fortuna']:.3f} neg {d['anni_perdita_somma']} | comp {d['anni_perdita_composto']}")
    print("rimescolato", dettagli["rimescolato"])
    print({v: {k: round(z, 3) for k, z in dettagli[v]["info"].items()} for v in X})


if __name__ == "__main__": main()
