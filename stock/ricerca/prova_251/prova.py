"""Prova 251: le tre versioni, la lettura scritta prima e il registro delle varianti. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_251.prova [conto|rimescolato]"""
import csv, hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, misure, prob_non_fortuna
from stock.ricerca.prova_251.dati import D, RIS, carica, spy, scegli

QUI = Path(__file__).parent; BASE = 10000.0; SEME = 251
VERSIONI = {"V1": dict(spy="resto", lungo=.04, corto=0.0), "V2": dict(spy="pieno", lungo=.02, corto=.02), "V3": dict(spy="no", lungo=.02, corto=.02)}
POSTI = 25; S_SPY = .0002; DEBITO = .0675; PRESTITO = .03


def tasse(valore, azioni): return valore * 20.60e-6 + min(azioni * 0.000166, 8.30)


def prepara():
    T = carica(); s = spy(); cal = s.index; k = pd.read_parquet(D / "casi.parquet")
    C = T["C"].to_numpy(); O = T["O"].to_numpy(); CR = T["CR"].to_numpy()
    M = dict(cal=cal, k=k, C=T["C"].ffill().to_numpy(), O=O, RAP=pd.DataFrame(CR / C).ffill().to_numpy(), SO=s.O.to_numpy(), SC=s.C.to_numpy(), SOR=s.OR.to_numpy(),
             inizio=int(cal.searchsorted(pd.Timestamp("2017-01-01"))), rf=contanti_giornalieri(cal).to_numpy())
    M["gg"] = np.r_[0, np.diff(cal.to_numpy()).astype("timedelta64[D]").astype(int)]
    return M


def conto(M, v, P, lungo, corto, prestito=PRESTITO, compensa=False):
    cal, k, C, O, RAP, SO, SC = (M[x] for x in ("cal", "k", "C", "O", "RAP", "SO", "SC")); V = VERSIONI[v]; inizio = M["inizio"]; n = len(cal)
    j_, d_, posto, cik = k.j.to_numpy(), k.d.to_numpy(), k.posto.to_numpy(), k.cik.to_numpy()
    entrate = {}
    for lato, sel, segno in ((1, lungo, 1), (-1, corto, -1)):
        if (V["lungo"] if lato == 1 else V["corto"]) == 0: continue
        for c in np.flatnonzero(sel):
            e = d_[c] - 2
            if e >= inizio and d_[c] + 1 < n: entrate.setdefault((e, lato), []).append((segno * P[c], cik[c], c))
    cassa, q_spy = BASE, 0.0
    if V["spy"] != "no": q_spy, cassa = BASE / SC[inizio - 1], 0.0
    pos = []; E = np.empty(n - inizio); prima = BASE
    ris = dict(lunghi=0, corti=0, pieni=0, impossibili=0, senza_apertura=0, scarto=0.0, tasse=0.0, debito=0.0, prestito=0.0, interessi=0.0, margine_violato=0, gia_in_mano=0)
    lv = q_spy * SC[inizio - 1]; cv = 0.0
    for t in range(inizio, n):
        gg = M["gg"][t]
        debito = max(0.0, -cassa) if compensa else max(0.0, lv - prima)
        x = debito * DEBITO * gg / 360; y = cv * prestito * gg / 360; cassa -= x + y; ris["debito"] += x; ris["prestito"] += y
        if V["spy"] == "no": z = max(0.0, prima - lv) * M["rf"][t]; cassa += z; ris["interessi"] += z
        for lato, peso in ((1, V["lungo"]), (-1, V["corto"])):
            aperte = sum(1 for p in pos if p["lato"] == lato)
            for _, c_cik, c in sorted(entrate.get((t, lato), [])):
                if any(p["cik"] == c_cik for p in pos): ris["gia_in_mano"] += 1; continue
                if aperte >= POSTI: ris["pieni"] += 1; continue
                j = j_[c]; o = O[t, j]
                if not o > 0: ris["senza_apertura"] += 1; continue
                s = .0002 if posto[c] < 100 else .0005; A = peso * prima; grezzo = o * RAP[t, j]
                if lato == 1:
                    if V["spy"] == "resto":
                        A = min(A, q_spy * SO[t])
                        if A <= 1: ris["pieni"] += 1; continue
                        fee = tasse(A * (1 - S_SPY), A / M["SOR"][t]); q_spy -= A / SO[t]; cassa += A * (1 - S_SPY) - fee; ris["tasse"] += fee; ris["scarto"] += A * S_SPY
                        A = A * (1 - S_SPY) - fee
                    q = A / (o * (1 + s)); cassa -= A; ris["scarto"] += q * o * s; ris["lunghi"] += 1
                    pos.append(dict(lato=1, cik=c_cik, j=j, q=q, s=s, esce=d_[c] + 1))
                else:
                    az = math.floor(A / grezzo)
                    if az < 1: ris["impossibili"] += 1; continue
                    q = az * grezzo / o; val = q * o * (1 - s); fee = tasse(val, az); cassa += val - fee; ris["tasse"] += fee; ris["scarto"] += q * o * s; ris["corti"] += 1
                    pos.append(dict(lato=-1, cik=c_cik, j=j, q=q, s=s, az=az, esce=d_[c] + 1))
                aperte += 1
        resta = []
        for p in pos:
            if p["esce"] != t: resta.append(p); continue
            px = C[t, p["j"]]; val = p["q"] * px; ris["scarto"] += val * p["s"]
            if p["lato"] == 1:
                inc = val * (1 - p["s"]); fee = tasse(inc, inc / (px * RAP[t, p["j"]])); cassa += inc - fee; ris["tasse"] += fee
            else: cassa -= val * (1 + p["s"])
        pos = resta
        L = sum(p["q"] * C[t, p["j"]] for p in pos if p["lato"] == 1); cv = sum(p["q"] * C[t, p["j"]] for p in pos if p["lato"] == -1)
        if V["spy"] == "resto":
            if cassa > 1e-9: q_spy += cassa / (SC[t] * (1 + S_SPY)); ris["scarto"] += cassa * S_SPY / (1 + S_SPY); cassa = 0.0
        elif V["spy"] == "pieno":
            eq = cassa + q_spy * SC[t] + L - cv; diff = eq - q_spy * SC[t]
            if diff > 0: cassa -= diff * (1 + S_SPY); q_spy += diff / SC[t]; ris["scarto"] += diff * S_SPY
            elif diff < 0:
                val = -diff * (1 - S_SPY); fee = tasse(val, val / SC[t]); cassa += val - fee; q_spy += diff / SC[t]; ris["scarto"] += -diff * S_SPY; ris["tasse"] += fee
        eq = cassa + q_spy * SC[t] + L - cv; lv = q_spy * SC[t] + L
        richiesto = .30 * q_spy * SC[t] + .25 * L
        for p in pos:
            if p["lato"] == -1:
                val = p["q"] * C[t, p["j"]]; prezzo = C[t, p["j"]] * RAP[t, p["j"]]
                richiesto += max(5 * p["az"], .30 * val) if prezzo >= 5 else max(2.5 * p["az"], val)
        ris["margine_violato"] += int(eq < richiesto - 1e-6)
        E[t - inizio] = eq; prima = eq
    eq = pd.Series(E, index=cal[inizio:]); r = eq / eq.shift(1).fillna(BASE) - 1
    return r, ris


def cagr(r): return float(np.prod(1 + r.to_numpy()) ** (252 / len(r)) - 1)


def discesa(r):
    e = np.r_[1.0, np.cumprod(1 + r.to_numpy())]; return float((e / np.maximum.accumulate(e) - 1).min())


def criterio1(r, m): return cagr(r) > cagr(m) and discesa(r) >= discesa(m) - 1e-12


def rimescolato(M, giri=200):
    k = M["k"]; cal = M["cal"]; rng = np.random.default_rng(SEME); P0 = k.P.to_numpy(); mese = (cal.to_numpy()[k.d.to_numpy()]).astype("datetime64[M]")
    gruppi = list(pd.Series(mese).groupby(mese).indices.values()); m = pd.Series(M["SC"], index=cal).pct_change()[M["inizio"]:]; R = []
    for g in range(giri):
        P = P0.copy()
        for idx in gruppi: P[idx] = P0[rng.permutation(idx)]
        l, c = scegli(k, P, cal); r, _ = conto(M, "V1", P, l, c); R.append((g, cagr(r), discesa(r), criterio1(r, m)))
    return pd.DataFrame(R, columns=["giro", "composto", "discesa", "passa"])


def tronca(e, n):
    """t e probabilita' con i giorni efficaci mai sopra i giorni veri."""
    m = e["misure"]; ne = min(e["in_vigore"]["giorni_efficaci"], n)
    return ne, m["sharpe"] * math.sqrt(ne / 252), prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"]), ne


def main():
    M = prepara(); k = M["k"]; cal = M["cal"]; P = k.P.to_numpy(); lungo, corto = scegli(k, P, cal); RIS.mkdir(exist_ok=True)
    R, I, info = {}, {}, {}
    for v in VERSIONI: R[v], I[v] = conto(M, v, P, lungo, corto)
    for v in ("V2", "V3"):
        info[v + " prestito 0%"] = conto(M, v, P, lungo, corto, prestito=0.0)[0]
        info[v + " debito compensato"] = conto(M, v, P, lungo, corto, compensa=True)[0]
    idx = R["V1"].index; m = pd.Series(M["SC"], index=cal).pct_change().reindex(idx); c = contanti_giornalieri(idx)
    pd.DataFrame({**R, "SPY": m, "contanti": c, **info}).to_csv(RIS / "serie_giornaliere.csv")
    sr = [misure(R[v] - c)["sharpe"] for v in VERSIONI]; diffe = [misure(R[v] - m)["sharpe"] for v in VERSIONI]
    E = {v: esame(R[v], confronto=m, contanti=c, sharpe_versioni=sr, n_versioni=3) for v in VERSIONI}
    ED = esame(R["V1"] - m, sharpe_versioni=diffe, n_versioni=3)
    sm = lambda r: dict(composto=cagr(r), discesa=discesa(r), sharpe=misure(r)["sharpe"], sharpe_oltre=misure(r - c)["sharpe"], finale=float(BASE * np.prod(1 + r)))
    T = pd.DataFrame({**{v: sm(R[v]) for v in VERSIONI}, **{n: sm(x) for n, x in info.items()}, "SPY": sm(m)}).T; T.to_csv(RIS / "versioni.csv")
    anni = pd.DataFrame({n: (1 + x).groupby(idx.year).prod() - 1 for n, x in [*R.items(), ("SPY", m), ("contanti", c)]}); anni.to_csv(RIS / "per_anno.csv")
    oltre = {v: anni[v] - anni.contanti for v in VERSIONI}
    X = {}
    for v in VERSIONI:
        ne, t, p, _ = tronca(E[v], len(idx)); g = giudizio(E[v])
        X[v] = dict(t_robusto=E[v]["in_vigore"]["t_robusto"], giorni_efficaci=E[v]["in_vigore"]["giorni_efficaci"], giorni=len(idx), probabilita=E[v]["in_vigore"]["probabilita"],
                    probabilita_sconto=E[v]["esame"]["sconto"]["probabilita"], giorni_tronchi=ne, t_tronco=t, probabilita_tronca=p, scritta=g["scritta"],
                    anni_persi_esame=g["anni_in_perdita"], anni_persi_composto=[int(a) for a, z in oltre[v].items() if z <= 0],
                    battere_spy=E[v]["confronto_spy"]["probabilita_di_battere_lo_spy"],
                    battere_spy_tronca=prob_non_fortuna(E[v]["misure"]["sharpe"], ne, E[v]["misure"]["asimmetria"], E[v]["misure"]["curtosi"], soglia_annua=E[v]["confronto_spy"]["misure"]["sharpe"]),
                    criterio1=criterio1(R[v], m), **I[v])
    neD = min(ED["in_vigore"]["giorni_efficaci"], len(idx))
    dentro = (k.d.to_numpy() - 2 >= M["inizio"]) & (k.d.to_numpy() + 1 < len(cal)); casi = {}
    for nome, sel, lato in (("lunghi", lungo, 1), ("corti", corto, -1)):
        z = k[sel & dentro]; o = M["O"][z.d - 2, z.j]; u = M["C"][z.d + 1, z.j]; ok = o > 0; z, o, u = z[ok], o[ok], u[ok]
        s = np.where(z.posto < 100, .0002, .0005); lordo = lato * (u / o - 1)
        netto = u * (1 - s) / (o * (1 + s)) - 1 - 20.6e-6 if lato == 1 else (o * (1 - s) - u * (1 + s)) / o - 20.6e-6 - PRESTITO * (cal[z.d + 1] - cal[z.d - 2]).days.to_numpy() / 360
        spyr = lato * (M["SC"][z.d + 1] / M["SO"][z.d - 2] - 1); rv = z.reazione_vera.to_numpy()
        casi[nome] = dict(casi=len(z), lordo=float(lordo.mean()), netto=float(netto.mean()), lordo_meno_spy=float((lordo - spyr).mean()),
                          conti_nella_finestra=float(((rv >= z.d - 2) & (rv <= z.d + 1)).mean()))
    out = dict(versioni=X, differenza=dict(sharpe=ED["misure"]["sharpe"], probabilita_sconto=ED["esame"]["sconto"]["probabilita"], probabilita=ED["in_vigore"]["probabilita"],
               giorni_efficaci=ED["in_vigore"]["giorni_efficaci"], giorni_tronchi=neD, t=ED["in_vigore"]["t_robusto"]), casi=casi, spy=sm(m))
    (RIS / "lettura.json").write_text(json.dumps(out, indent=1, default=float))
    registro(sm, R, info, X, idx)
    print(T.round(3).to_string()); print(anni.round(3).T.to_string())


def registro(sm, R, info, X, idx):
    f = QUI / "varianti.csv"; nuovo = not f.exists(); ora = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow("ora_utc,prova,versione,parametri,impronta,scala,seme,giorni,operazioni,composto,discesa,sharpe,sharpe_oltre_contanti,esito,note".split(","))
        for n, r in [*R.items(), *info.items()]:
            par = json.dumps(VERSIONI[n[:2]], sort_keys=True) + (n[2:] or ""); s = sm(r); x = X.get(n)
            w.writerow([ora, 251, n, par, hashlib.sha256(par.encode()).hexdigest()[:12], "giornaliera", SEME, len(idx), x["lunghi"] + x["corti"] if x else "", round(s["composto"], 5), round(s["discesa"], 5),
                        round(s["sharpe"], 3), round(s["sharpe_oltre"], 3), x["scritta"] if x else "solo informazione", "versione scritta" if x else "informazione, fuori dall'esame"])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "rimescolato":
        T = rimescolato(prepara()); T.to_csv(RIS / "rimescolato.csv", index=False); print("giri", len(T), "passano il criterio 1:", int(T.passa.sum()), "| composto mediano", round(float(T.composto.median()), 4), "discesa mediana", round(float(T.discesa.median()), 4))
    else: main()
