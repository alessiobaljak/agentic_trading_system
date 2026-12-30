"""Prova 219. Uso: python3 -m stock.ricerca.prova_219.conto controlli | corri. Letture in AMBIGUITA.md."""
import csv, hashlib, json, sys
from datetime import datetime, timezone
import numpy as np, pandas as pd

from stock.ricerca.prova_219.comune import *
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, sharpe
from stock.ricerca.rettifiche import sospetti

RIS = QUI / "risultati"; SEME = 219; NOMI = ("V1", "V2", "V3")
PAR = {"V1": dict(soglia="mediana", primi=1500), "V2": dict(soglia="terzi", primi=1500), "V3": dict(soglia="mediana", primi=500)}


def tabella_annunci(cal, cl, A, CR, CS):
    """Annunci con la serie di prezzi, la sorpresa e il controllo della base dei frazionamenti."""
    col = {s: j for j, s in enumerate(CR.columns)}
    A = A[A.i >= 62].copy()
    info = [(cl[i].j.get(c, -1), cl[i].med.get(c, np.nan), cl[i].prezzo.get(c, np.nan), cl[i].posto.get(c, 0)) for c, i in zip(A.cik, A.i)]
    A["j"], A["med"], A["prezzo"], A["posto"] = map(np.array, zip(*info))
    A = A[A.j >= 0].copy(); A["j"] = A.j.astype(int)
    P = CR.to_numpy(float); S = CS.to_numpy(float); F = P / S
    i, j = A.i.to_numpy(), A.j.to_numpy()
    p3 = P[i - 3, j]; f3 = F[i - 3, j]
    fi = np.full(len(A), np.nan)
    for k in (0, -1):                                  # fattore del giorno di reazione (o della seduta prima se non ha barra)
        ii = np.minimum(i + k, len(cal) - 1); fi = np.where(np.isfinite(fi), fi, F[ii, j])
    fi = np.where(np.isfinite(fi), fi, f3)
    A["fattore"] = fi; A["P"] = p3 / f3 * fi
    # base di reported: GAAP del trimestre come depositato allora (base di quel giorno)
    c = pd.concat([pd.read_parquet(f, columns=["cik", "tag", "ddate", "qtrs", "value", "accettato"]) for f in sorted((DATI / "conti").glob("*.parquet"))])
    c = c[(c.qtrs == 1) & c.tag.isin(["EarningsPerShareDiluted", "EarningsPerShareBasic"]) & c.cik.isin(set(A.cik))]
    c["d"] = pd.to_datetime(c.ddate.astype(str)); c["m"] = (c.d - pd.Timedelta(days=15)).dt.to_period("M").dt.to_timestamp() + pd.offsets.MonthEnd(0)
    g = c.sort_values(["accettato", "tag"], ascending=[True, False]).drop_duplicates(["cik", "m"]).set_index(["cik", "m"]).value
    A["gaap"] = g.reindex(pd.MultiIndex.from_arrays([A.cik, A.pe])).to_numpy()
    L = np.log(A.fattore.to_numpy()); serve = np.isfinite(L) & (np.abs(L) >= np.log(1.25))
    with np.errstate(all="ignore"):
        x = np.log(np.abs(A.reported.to_numpy()) / np.abs(A.gaap.to_numpy())) / (-L)
    base = np.where(~serve, "senza frazionamento", np.where(np.abs(x) < 0.35, "di allora", np.where(np.abs(x - 1) < 0.35, "di oggi", "scartata")))
    A["base"] = base
    A.loc[base == "di oggi", "P"] = (p3 / f3)[base == "di oggi"]
    sor = (A.reported - A.estimate) / A.P
    A["sorpresa"] = sor.where((A.base != "scartata") & np.isfinite(sor)).clip(-0.10, 0.10)
    return A


def segnale(A, n):
    """Segnale del giorno i: sorprese delle prime 300 con reazione i-1, pesate per i dollari; almeno 3."""
    b = A[(A.posto <= 300) & A.sorpresa.notna()].drop_duplicates(["cik", "i"])
    g = b.assign(w=b.sorpresa * b.med).groupby("i")[["w", "med"]].agg(["sum", "count"])
    s = (g[("w", "sum")] / g[("med", "sum")])[g[("med", "count")] >= 3]
    s.index = s.index + 1
    return s[s.index < n]


def etichette(s, v):
    """+1 compra (segnale basso), -1 vende (alto). Solo dopo 60 giorni con segnale."""
    x = s.to_numpy(); out = {}
    for k in range(60, len(x)):
        w = x[max(0, k - 250):k]
        if PAR[v]["soglia"] == "mediana": basso = alto = np.median(w)
        else: basso, alto = np.quantile(w, [1 / 3, 2 / 3])
        d = 1 if x[k] < basso else (-1 if x[k] > alto else 0)
        if d: out[int(s.index[k])] = d
    return out


def vietati(sim):
    t = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False, dtype=str)
    t = t[t.stato == "active"]
    no = set(t.simbolo[(t.vendibile_scoperto != "True") | (t.facile_prestito != "True")])
    return {j for j, s in enumerate(sim) if s in no}


def spese(v, prezzo, vendita):
    q = v / prezzo; f = 0.0043 * q
    if vendita: f += 20.60e-6 * v + min(8.30, 0.000166 * q)
    return f


class Mondo:
    def __init__(self, cal, spy, spyr, CA, CR, A, inizio):
        self.cal = cal; self.n = len(cal); self.inizio = inizio
        self.spy = spy.pct_change().to_numpy(); self.spyr = spyr.ffill().to_numpy()
        Cf = CA.ffill().to_numpy(float); R = np.zeros_like(Cf); R[1:] = Cf[1:] / Cf[:-1] - 1
        self.R = np.nan_to_num(R); self.C = CA.to_numpy(float); self.P = CR.ffill().to_numpy(float)
        self.giorni = np.r_[0, np.diff(cal.values).astype("timedelta64[D]").astype(int)]
        self.cash = contanti_giornalieri(cal).to_numpy()
        no = vietati(CA.columns)
        u = A[(A.prezzo >= 5) & (A.posto >= 1)].drop_duplicates(["cik", "i"])
        u = u[np.isfinite(self.C[u.i.to_numpy() - 1, u.j.to_numpy()])]
        self.pub = {}
        for primi in (500, 1500):
            x = u[u.posto <= primi]
            for d in (1, -1):
                y = x if d == 1 else x[~x.j.isin(no)]
                self.pub[primi, d] = {i: g.j.to_numpy() for i, g in y.groupby("i")}

    def simula(self, lab, primi, copertura=True, dettaglio=False):
        E = 100000.0; J = np.empty(0, int); pos = np.empty(0); hs = 0.0
        x = np.zeros(self.n - self.inizio); righe, trades = [], []
        corr = None; margine_min = np.inf; sotto = 0; senza = 0
        for i in range(self.inizio - 1, self.n):
            E0 = E
            if i >= self.inizio:
                r = self.R[i, J]; rs = self.spy[i]
                lunghi = pos[pos > 0].sum() + max(hs, 0); corti = -pos[pos < 0].sum() - min(hs, 0)
                prestito = corti * 0.03 / 360 * self.giorni[i]; debito = max(0, lunghi - E) * 0.0675 / 360 * self.giorni[i]
                interessi = max(0, E - lunghi) * self.cash[i]
                p_tit = float(pos @ r); p_spy = hs * rs
                E += p_tit + p_spy + interessi - prestito - debito
                v = pos * (1 + r); hs *= 1 + rs
                # margine alla chiusura
                if len(J) or hs:
                    pr = self.P[i, J]; q = np.abs(v) / pr
                    req = np.where(v > 0, 0.25 * v, np.where(pr >= 5, np.maximum(5 * q, 0.30 * np.abs(v)), np.maximum(2.5 * q, np.abs(v)))).sum()
                    req += 0.25 * hs if hs > 0 else 0.30 * abs(hs)
                    margine_min = min(margine_min, E / req); sotto += E < req
                # uscita dei titoli
                usc = sum(spese(abs(a), self.P[i, j], a > 0) for a, j in zip(v, J)); E -= usc
                senza += int((~np.isfinite(self.C[i, J])).sum())
                if corr is not None:
                    corr.update(titoli=p_tit / E0, spy=p_spy / E0, spese=corr["spese"] + (usc + prestito + debito) / E0)
                    if dettaglio: trades += [(corr["i"], int(j), float(corr["d"]), float(abs(a) / corr["E"]), float(rr)) for a, j, rr in zip(pos, J, r)]
                    righe.append(corr); corr = None
            J = np.empty(0, int); pos = np.empty(0); nuovo = 0.0
            k = i + 1
            if k < self.n and k >= self.inizio and k in lab:
                d = lab[k]; L = self.pub[primi, d].get(k)
                if L is not None and len(L):
                    w = min(0.10, 1.0 / len(L)); J = L; pos = np.full(len(L), d * w * E)
                    corr = {"i": k, "d": d, "n": len(L), "lato": w * len(L), "E": E, "spese": 0.0}
                    nuovo = -d * w * len(L) * E if copertura else 0.0
            ent = sum(spese(abs(a), self.P[i, j], a < 0) for a, j in zip(pos, J))
            t = nuovo - hs
            cs = spese(abs(t), self.spyr[i], t < 0) if abs(t) > 1e-9 else 0.0
            E -= ent + cs; hs = nuovo
            if corr is not None: corr["spese"] += (ent + cs) / corr["E"]
            elif cs and righe: righe[-1]["spese"] += cs / E0
            if i >= self.inizio - 1:
                if i == self.inizio - 1: E_base = E0
                else: x[i - self.inizio] = E / (E_base if i == self.inizio else E0) - 1
        x = pd.Series(x, index=self.cal[self.inizio:])
        g = pd.DataFrame(righe, columns=["i", "d", "n", "lato", "titoli", "spy", "spese"])
        return x, g, dict(margine_min=float(margine_min), sotto_margine=int(sotto), uscite_senza_prezzo=senza, trades=trades)


def tot_dd(x):
    c = np.r_[1.0, np.cumprod(1 + np.asarray(x, float))]
    return float(c[-1] - 1), float((c / np.maximum.accumulate(c) - 1).min())


def registra(nome, esito, misure, giorni, note=""):
    f = QUI / "varianti.csv"; nuovo = not f.exists(); par = json.dumps(PAR.get(nome, {}), sort_keys=True)
    with open(f, "a", newline="") as h:
        w = csv.writer(h)
        if nuovo: w.writerow("ora_utc prova variante parametri impronta scala commit seme giorni_operativi misure esito note".split())
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 219, nome, par, hashlib.sha256(par.encode()).hexdigest()[:12], "giorno", "non letto (vietato)", SEME, giorni, json.dumps(misure), esito, note])


def prepara():
    cal, spy, spyr, CA, CR, DV, CS = pannelli()
    soc = societa(DV); cl = classifiche(cal, CR, DV, soc)
    e = con_cik(righe_eps()); An = annunci(cal, e)
    A = tabella_annunci(cal, cl, An, CR, CS)
    s = segnale(A, len(cal))
    return cal, spy, spyr, CA, CR, DV, CS, soc, cl, e, An, A, s


def controlli():
    cal, spy, spyr, CA, CR, DV, CS, soc, cl, e, An, A, s = prepara()
    print("sedute", len(cal), "| serie", CR.shape[1], "| annunci con serie nelle prime 1500:", int((A.posto > 0).sum()), "su", int((An.i >= 62).sum()))
    nel = {sim: sum(1 for i, c in cl.items() if i % 63 == 0 and (CR.columns[c.j[c.posto <= 300]] == sim).any()) for sim in ("AAPL", "JPM", "META", "GOOGL", "SIVB", "FRC", "TWTR", "ATVI")}
    print("presenze nelle prime 300 (campione ogni 63 sedute, su", sum(i % 63 == 0 for i in cl), "):", nel)
    print("universo per seduta min", min(len(c) for c in cl.values()))
    b = A[A.base != "senza frazionamento"]; print("frazionamenti: annunci con fattore oltre 1,25:", len(b), "|", b.base.value_counts().to_dict(), "| nelle prime 300:", b[b.posto <= 300].base.value_counts().to_dict())
    # salto della sorpresa intorno ai frazionamenti: |reported|/prezzo usato contro lo stesso titolo senza frazionamento
    y = A[(A.base != "scartata") & (A.P > 0)].assign(y=lambda d: (d.reported.abs() / d.P))
    y = y[y.y > 0]; med = y[y.base == "senza frazionamento"].groupby("cik").y.median()
    for k in ("di allora", "di oggi"):
        z = y[y.base == k]; q = np.log(z.y / med.reindex(z.cik).to_numpy()).dropna(); r = np.log(z.fattore.reindex(q.index))
        print(f"  base {k}: n {len(q)}, mediana log(resa/resa senza frazionamento) {q.median():.2f}, mediana |log fattore| {r.abs().median():.2f}")
    print("sorprese: con valore", int(A.sorpresa.notna().sum()), "| tagliate a 0,10:", int((A.sorpresa.abs() >= 0.0999999).sum()), "| mediana |sorpresa| prime 300:", round(float(A[A.posto <= 300].sorpresa.abs().median()), 4))
    q = A[A.sorpresa.notna() & (A.posto > 0)].groupby(cal[A[A.sorpresa.notna() & (A.posto > 0)].i].to_period("Q")).size(); q = q[q.index >= pd.Period("2017Q1")]
    print("controllo 3 sui soli annunci nelle prime 1500: minimo per trimestre", int(q.min()))
    print("giorni con segnale", len(s), "| primo con 60 precedenti", str(cal[s.index[60]].date()), "| per anno", pd.Series(1, index=cal[s.index]).groupby(cal[s.index].year).size().to_dict())


def corri():
    cal, spy, spyr, CA, CR, DV, CS, soc, cl, e, An, A, s = prepara()
    RIS.mkdir(exist_ok=True)
    inizio = int(s.index[60]); M = Mondo(cal, spy, spyr, CA, CR, A, inizio)
    idx = cal[inizio:]; bench = spy.pct_change().reindex(idx); cash = contanti_giornalieri(idx); bt, bd = tot_dd(bench)
    X, G, I = {}, {}, {}
    for v in NOMI:
        lab = etichette(s, v); X[v], G[v], I[v] = M.simula(lab, PAR[v]["primi"], dettaglio=True)
    pd.DataFrame({**X, "SPY": bench, "contanti": cash}).to_csv(RIS / "serie.csv")
    sh = [sharpe(X[v] - cash) for v in NOMI]; shd = [sharpe(X[v] - bench) for v in NOMI]
    tab, ris = [], {}
    for v in NOMI:
        x = X[v]; t, dd = tot_dd(x)
        r = esame(x, bench, contanti=cash, sharpe_versioni=sh, n_versioni=3); rd = esame(x - bench, sharpe_versioni=shd, n_versioni=3); g = giudizio(r)
        c1 = bool(t > bt and abs(dd) <= abs(bd)); p1 = r["confronto_spy"]["probabilita_di_battere_lo_spy"]; p2 = rd["esame"]["sconto"]["probabilita"]
        o = G[v]; lordo = o.titoli + o.spy; netto = lordo - o.spese
        ris[v] = dict(totale=t, annuo=(1 + t) ** (252 / len(x)) - 1, discesa=dd, sharpe=sharpe(x), sharpe_oltre_contanti=sharpe(x - cash), c1=c1, prob_sharpe=p1, prob_differenza=p2,
                      c2=bool(p1 >= 0.8 and p2 >= 0.8), giorni=len(o), compra=int((o.d == 1).sum()), vende=int((o.d == -1).sum()), titoli_medi=float(o.n.mean()), lato_medio=float(o.lato.mean()),
                      pb_lordo=1e4 * float(lordo.mean()), pb_netto=1e4 * float(netto.mean()), spese_annue=float(o.spese.sum() / len(x) * 252), esame=g["scritta"],
                      t=r["in_vigore"]["t_robusto"], prob_esame=r["esame"]["sconto"]["probabilita"], per_anno={int(a): float(k) for a, k in r["per_anno"].items()},
                      annuo_oltre=r["misure"]["annuo_somma"])
        ris[v].update({k: I[v][k] for k in ("margine_min", "sotto_margine", "uscite_senza_prezzo")})
        for nome, d in (("compra", 1), ("vende", -1)):
            z = o.d == d
            ris[v][nome + "_lati"] = dict(giorni=int(z.sum()), pb_lordo=1e4 * float(lordo[z].mean()), pb_netto=1e4 * float(netto[z].mean()), somma_netta=float(netto[z].sum()),
                                          pb_titoli=1e4 * float(o.titoli[z].mean()), pb_spy=1e4 * float(o.spy[z].mean()))
        xn, gn, _ = M.simula(etichette(s, v), PAR[v]["primi"], copertura=False)
        tn, dn = tot_dd(xn); ris[v]["senza_copertura"] = dict(totale=tn, discesa=dn, **{f"pb_netto_{k}": 1e4 * float((gn.titoli - gn.spese)[gn.d == d].mean()) for k, d in (("compra", 1), ("vende", -1))})
    # segnale rimescolato (V1; anche V2 e V3 come informazione)
    rng = np.random.default_rng(SEME); P = [rng.permutation(s.to_numpy()) for _ in range(100)]
    for v in NOMI:
        R = []
        for p in P:
            x, _, _ = M.simula(etichette(pd.Series(p, index=s.index), v), PAR[v]["primi"]); t, dd = tot_dd(x); R.append((t, dd, t > bt and abs(dd) <= abs(bd)))
        R = pd.DataFrame(R, columns=["totale", "discesa", "passa"]); R.to_csv(RIS / f"rimescolato_{v}.csv", index=False)
        ris[v]["rimescolato_passa"] = int(R.passa.sum()); ris[v]["rimescolato_quantili"] = [float(q) for q in R.totale.quantile([0.05, 0.5, 0.95])]
        ris[v]["rimescolato_sopra_vero"] = int((R.totale >= ris[v]["totale"]).sum())
    for v in NOMI:
        d = ris[v]; d["c3"] = d["rimescolato_passa"] <= 5; d["c4"] = d["esame"] == "esame intero: passa"
        d["passa"] = bool(d["c1"] and d["c2"] and d["c3"] and d["c4"])
        registra(v, "passa" if d["passa"] else "non passa", {k: d[k] for k in ("totale", "discesa", "sharpe", "c1", "prob_sharpe", "prob_differenza", "rimescolato_passa", "t", "prob_esame", "pb_lordo", "pb_netto")}, d["giorni"], d["esame"])
        t = pd.DataFrame(I[v]["trades"], columns=["i", "j", "verso", "peso", "r"]); t["giorno"] = cal[t.i]; t["sim"] = CA.columns[t.j]; t.drop(columns=["i", "j"]).to_csv(RIS / f"titoli_{v}.csv.gz", index=False)
    # qualita': mosse estreme, giorni corretti nel verso sbagliato, calendario
    t = pd.DataFrame(I["V1"]["trades"], columns=["i", "j", "verso", "peso", "r"]); t["sim"] = CA.columns[t.j]
    male = set()
    for sim in t.sim.unique():
        z = pd.concat([CA[sim], CR[sim]], axis=1, keys="cr").dropna().astype(float)
        male |= {(sim, g) for g, *_ in sospetti(z.c, z.r)}
    male = sum((r.sim, str(cal[r.i].date())) in male for r in t.itertuples())
    k = A.drop_duplicates(["j", "i"]).set_index(["j", "i"])
    u = t.join(k[["act_symbol", "t"]], on=["j", "i"]); u["g"] = u.t.dt.normalize(); u = u[u.g.dt.year >= 2020]
    c = pd.read_parquet(D / "calendario.parquet"); c = set(zip(c.act_symbol, pd.to_datetime(c.date.astype(str).str[:10])))
    stesso = np.mean([(a, g) in c for a, g in zip(u.act_symbol, u.g)]); vicino = np.mean([any((a, g + pd.Timedelta(days=k_)) in c for k_ in (-1, 0, 1)) for a, g in zip(u.act_symbol, u.g)])
    ris["comune"] = dict(inizio=str(idx[0].date()), fine=str(idx[-1].date()), sedute=len(idx), spy_totale=bt, spy_annuo=(1 + bt) ** (252 / len(idx)) - 1, spy_discesa=bd, spy_sharpe=sharpe(bench),
                         contanti_annuo=float(cash.mean() * 252), trades_V1=len(t), mosse_oltre_30=int((t.r.abs() > 0.30).sum()), r_max=float(t.r.max()), r_min=float(t.r.min()), giorni_correzione_sospetta=int(male),
                         calendario_stessa_data=float(stesso), calendario_entro_1=float(vicino), annunci_2020_2024=len(u))
    (RIS / "risultati.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False, default=float))
    print("periodo", idx[0].date(), idx[-1].date(), "| SPY tot %.1f%% disc %.1f%%" % (100 * bt, 100 * bd))
    for v in NOMI:
        d = ris[v]; print(f"{v} tot {100*d['totale']:.1f}% disc {100*d['discesa']:.1f}% sh {d['sharpe']:.2f} c1 {d['c1']} p {d['prob_sharpe']:.2f}/{d['prob_differenza']:.2f} rimesc {d['rimescolato_passa']} t {d['t']:.2f} | {d['esame']}")


if __name__ == "__main__":
    {"controlli": controlli, "corri": corri}[sys.argv[1]]()
