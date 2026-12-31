"""Prova 306: banche che prestano in fretta contro banche prudenti. Solo 2016-2024. Le scelte stanno in AMBIGUITA.md.
Uso: python3 -m stock.ricerca.prova_306.prova   (scrive risultati.json, serie.csv, posizioni.csv, varianti.csv)"""
import csv, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import barre
from stock.ricerca.rettifiche import correggi
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_306")
D = QUI.parent / "dati"
CAP, SEME, N = 10000.0, 306, 30
VERSIONI = {"V1": {"segnale": "g3", "corti": "banche"}, "V2": {"segnale": "g1", "corti": "banche"}, "V3": {"segnale": "g3", "corti": "KRE"}}


def carica():
    S = pd.read_csv(QUI / "segnale.csv", parse_dates=["formazione"])
    s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    K = s.index[(s.index >= "2016-01-01") & (s.index <= "2024-12-31")]
    cols = sorted(set(S.col))
    p = barre(["col", "data", "o_a", "c_a", "c_r"]); p = p[p.col.isin(cols)]
    C, O, R = (p.pivot(index="data", columns="col", values=k).reindex(K).astype(float) for k in ("c_a", "o_a", "c_r"))
    C, O = correggi(C, O)
    for nome, tipo in (("A", "all"), ("R", "raw")):
        k = pd.read_csv(D / f"alpaca_KRE_1Day_2015-01-01_2024-12-31_{tipo}.csv.gz")
        k.index = pd.to_datetime(k.ora.str[:10])
        (C if nome == "A" else R)["KRE"] = k.Close.reindex(K)
    K = K[K >= S.formazione.min()]
    C, R = C.reindex(K), R.reindex(K)
    # prezzo d'asta nei giorni di formazione
    a = pd.read_parquet(D / "p306" / "aste.parquet").dropna().drop_duplicates(["sim", "g"]).set_index(["g", "sim"]).asta
    nomi = dict(zip(S.col, S.simbolo)); nomi["KRE"] = "KRE"
    conta = {"asta": 0, "barra": 0}
    for g in sorted(S.formazione.unique()):
        g = pd.Timestamp(g)
        for c in list(S[S.formazione == g].col) + ["KRE"]:
            v = a.get((g.strftime("%Y-%m-%d"), nomi[c]))
            raw = R.at[g, c]
            if v is not None and raw > 0 and abs(v / raw - 1) <= 0.05:
                C.at[g, c] *= v / raw; R.at[g, c] = v; conta["asta"] += 1
            else:
                conta["barra"] += 1
    spy = s["Adj Close"].reindex(K).pct_change().fillna(0.0)
    return S, K, C, R, spy, conta


def uscite(C):
    """Vero nel giorno dell'ultima barra prima di un buco di oltre 20 sedute o della fine della serie."""
    V = C.notna().to_numpy(); T = len(V); X = np.zeros_like(V)
    for j in range(V.shape[1]):
        i = np.flatnonzero(V[:, j])
        if not len(i):
            continue
        X[i[:-1][np.diff(i) > 21], j] = True
        if i[-1] < T - 1:
            X[i[-1], j] = True
    return X


class Mercato:
    def __init__(s, K, C, R):
        s.K, s.cols = K, list(C.columns)
        s.P = C.ffill().to_numpy(); s.R = R.ffill().to_numpy(); s.ok = C.notna().to_numpy(); s.X = uscite(C)
        s.j = {c: n for n, c in enumerate(s.cols)}
        s.kre = s.j["KRE"]
        s.giorni = np.r_[0, np.diff(K.values).astype("timedelta64[D]").astype(int)]


def scelte(S, ver, valori=None):
    """Per ogni formazione: (colonne comprate, colonne vendute allo scoperto)."""
    out = {}
    for g, x in S.groupby("formazione"):
        x = x.assign(v=x[ver["segnale"]] if valori is None else valori.loc[x.index]).dropna(subset=["v"]).sort_values(["v", "cik"])
        assert len(x) >= 2 * N, (g, len(x))
        out[g] = (list(x.col.iloc[:N]), ["KRE"] if ver["corti"] == "KRE" else list(x.col.iloc[-N:]))
    return out


def conto(m, sc, prestito=0.03, compensato=False, frazioni=False, dettaglio=False):
    n = len(m.cols); q = np.zeros(n); cassa = CAP; eq = []; prima = (0.0, 0.0, CAP)
    st = dict(operazioni=0, spese=0.0, prestito=0.0, debito=0.0, non_aperte=0, posti_corti=0, uscite=0, margine=0, lordo_max=0.0, non_quotate=0)
    righe, gambe = [], []

    def ordine(dq, i):
        nonlocal cassa
        j = np.flatnonzero(np.abs(dq) > 1e-12)
        for k in j:
            val = dq[k] * m.P[i, k]; azioni = abs(val) / m.R[i, k]
            f = azioni * (0.000003 + 0.0043)
            if dq[k] < 0:
                f += -val * 20.6e-6 + min(8.30, 0.000166 * azioni)
            cassa -= val + f; st["spese"] += f
            q[k] += dq[k]
        st["operazioni"] += len(j)

    for i, t in enumerate(m.K):
        P = np.nan_to_num(m.P[i]); R = m.R[i]
        if i:
            lunghi, corti, ev = prima
            a = prestito * corti * m.giorni[i] / 360
            b = 0.0675 * max(0.0, lunghi - ev - (corti if compensato else 0.0)) * m.giorni[i] / 360
            cassa -= a + b; st["prestito"] += a; st["debito"] += b
            v = np.nan_to_num(q * (P - np.nan_to_num(m.P[i - 1])))
            gambe.append((t, v[q > 0].sum(), v[q < 0].sum(), -a - b))
        if t in sc and cassa + q @ P > 0:
            L, C = sc[t]; base = (cassa + q @ P) * 0.999; nuovo = np.zeros(n)
            for lato, nomi in ((1, L), (-1, C)):
                quota = base / len(nomi)
                for c in nomi:
                    k = m.j[c]
                    if not (m.ok[i, k] and P[k] > 0):
                        st["non_quotate"] += 1; continue
                    azioni = quota / R[k]
                    if lato < 0:
                        st["posti_corti"] += 1
                        if not frazioni:
                            azioni = np.floor(azioni)
                        if azioni <= 0:
                            st["non_aperte"] += 1; continue
                    nuovo[k] += lato * azioni * R[k] / P[k]
                    if dettaglio:
                        righe.append((t, lato, c, azioni, R[k], azioni * R[k]))
            ordine(nuovo - q, i)
            st["lordo_max"] = max(st["lordo_max"], float(np.abs(q) @ P / (cassa + q @ P)))
        fuori = m.X[i] & (q != 0)
        if fuori.any():
            st["uscite"] += int(fuori.sum()); ordine(np.where(fuori, -q, 0.0), i)
        ev = cassa + q @ P
        k = np.flatnonzero(q)
        if len(k):
            val = q[k] * P[k]; az = np.abs(val) / R[k]
            req = np.where(val > 0, np.where(k == m.kre, 0.30, 0.25) * val,
                           np.where(R[k] < 5, np.maximum(2.5 * az, -val), np.maximum(5 * az, -0.30 * val))).sum()
            if ev < req:
                st["margine"] += 1
                ordine(q * (max(ev, 0.0) / req - 1), i)
                ev = cassa + q @ P
        ev = max(ev, 0.0)
        eq.append(ev)
        prima = (float((q * P)[q > 0].sum()), float(-(q * P)[q < 0].sum()), ev)
    e = pd.Series(eq, index=m.K)
    x = e / e.shift(1).fillna(CAP) - 1
    st["valore_finale"] = float(e.iloc[-1])
    if dettaglio:
        return x, st, pd.DataFrame(righe, columns=["g", "lato", "col", "azioni", "prezzo", "valore"]), pd.DataFrame(gambe, columns=["g", "comprati", "venduti", "costi"]).set_index("g")
    return x, st


def semplici(x):
    e = np.cumprod(1 + x.to_numpy())
    return {"totale": float(e[-1] - 1), "annuo": float(e[-1] ** (252 / len(x)) - 1), "discesa": float((e / np.maximum.accumulate(np.maximum(e, 1)) - 1).min())}


def criterio(a, b):
    return bool(a["annuo"] > b["annuo"] and a["discesa"] >= b["discesa"])


def registra(variante, parametri, giorni, operazioni, misure, esito, note):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    p = json.dumps(parametri, sort_keys=True)
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        if nuovo:
            w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta", "seme", "giorni", "operazioni", "misure", "esito", "note"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), 306, variante, p, hashlib.sha256(p.encode()).hexdigest()[:12],
                    SEME, giorni, operazioni, json.dumps(misure), esito, note])


def main():
    S, K, C, R, spy, conta = carica()
    m = Mercato(K, C, R)
    c = contanti_giornalieri(K)
    controlla_serie(spy)
    sem_spy = semplici(spy)
    serie, info, det = {}, {}, {}
    for k, v in VERSIONI.items():
        serie[k], info[k], righe, gambe = conto(m, scelte(S, v), dettaglio=True)
        controlla_serie(serie[k])
        det[k] = (righe, gambe)
    sh = [E.sharpe(serie[k] - c) for k in VERSIONI]
    diff = {k: serie[k] - spy for k in VERSIONI}
    sh_diff = [E.sharpe(diff[k]) for k in VERSIONI]
    out = {"aste": conta, "spy": {**sem_spy, "sharpe": E.sharpe(spy - c), "per_anno": {int(a): float((1 + g).prod() - 1) for a, g in spy.groupby(spy.index.year)}}, "versioni": {}}
    pd.DataFrame({**serie, "SPY": spy, "contanti": c}).to_csv(QUI / "serie.csv")
    pd.concat([det[k][0].assign(versione=k) for k in VERSIONI]).to_csv(QUI / "posizioni.csv", index=False)
    for k in VERSIONI:
        x = serie[k]; st = info[k]
        ris = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
        g = giudizio(ris)
        rd = E.esame(diff[k], sharpe_versioni=sh_diff, n_versioni=3)
        mm, iv = ris["misure"], ris["in_vigore"]
        neff = min(iv["giorni_efficaci"], len(x))
        sr_spy = ris["confronto_spy"]["misure"]["sharpe"]
        comp = {int(a): float((1 + gr).prod() - (1 + c.reindex(gr.index)).prod()) for a, gr in x.groupby(x.index.year)}
        sem = semplici(x)
        v = {**sem, "sharpe": mm["sharpe"], "criterio_1": criterio(sem, sem_spy), "conto": st,
             "probabilita_battere_spy": ris["confronto_spy"]["probabilita_di_battere_lo_spy"],
             "probabilita_differenza_scontata": rd["esame"]["sconto"]["probabilita"],
             "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"], "probabilita_scontata": ris["esame"]["sconto"]["probabilita"],
             "giorni": len(x), "giorni_efficaci": iv["giorni_efficaci"],
             "con_giorni_veri": {"t": mm["sharpe"] * np.sqrt(neff / 252), "probabilita": E.prob_non_fortuna(mm["sharpe"], neff, mm["asimmetria"], mm["curtosi"]),
                                 "battere_spy": E.prob_non_fortuna(mm["sharpe"], neff, mm["asimmetria"], mm["curtosi"], soglia_annua=sr_spy),
                                 "differenza": rd["esame"]["sconto"]["probabilita"]},
             "controllo_65": ris["controllo_65_ritardi"], "esame": g["scritta"], "anni_in_perdita": g["anni_in_perdita"],
             "anni_somma_oltre_interessi": ris["per_anno"], "anni_composti_oltre_interessi": comp,
             "anni_in_perdita_composti": [a for a, w in comp.items() if not w > 0],
             "anni_conto": {int(a): float((1 + gr).prod() - 1) for a, gr in x.groupby(x.index.year)},
             "gambe_dollari_per_anno": {int(a): {kk: round(float(w)) for kk, w in gr.sum().items()} for a, gr in det[k][1].groupby(det[k][1].index.year)}}
        out["versioni"][k] = v
        registra(k, {**VERSIONI[k], "titoli": N, "prestito": 0.03, "da": "2016-04-01", "a": "2024-12-31"}, len(x), st["operazioni"],
                 {a: v[a] for a in ("totale", "annuo", "discesa", "sharpe", "t_robusto", "probabilita_scontata", "probabilita_battere_spy", "probabilita_differenza_scontata")},
                 g["scritta"], "fissata" if k == "V1" else "riportata")
    # accanto, solo informazione
    out["informazione"] = {}
    for k, v in VERSIONI.items():
        for nome, kw in (("prestito_zero", {"prestito": 0.0}), ("corti_a_frazioni", {"frazioni": True}), ("debito_compensato", {"compensato": True})):
            x, st = conto(m, scelte(S, v), **kw)
            s = {**semplici(x), "sharpe": E.sharpe(x - c), "operazioni": st["operazioni"]}
            out["informazione"][f"{k}_{nome}"] = s
            registra(f"{k}_{nome}", {**VERSIONI[k], **kw, "titoli": N}, len(x), st["operazioni"], s, "solo informazione", "fuori da esame e criterio")
    # segnale rimescolato (V1)
    rng = np.random.default_rng(SEME)
    passano, annui = 0, []
    for _ in range(100):
        val = S.g3.copy()
        for g, ix in S[S.g3.notna()].groupby("formazione").groups.items():
            val.loc[ix] = rng.permutation(val.loc[ix].to_numpy())
        x, _st = conto(m, scelte(S, VERSIONI["V1"], val))
        s = semplici(x); annui.append(s["annuo"]); passano += criterio(s, sem_spy)
    out["rimescolato"] = {"giri": 100, "passano_il_criterio": int(passano), "annuo_quantili": np.quantile(annui, [0, .05, .5, .95, 1]).tolist(),
                          "quota_sotto_V1": float(np.mean(np.array(annui) < out["versioni"]["V1"]["annuo"]))}
    registra("V1_rimescolato_100", {"giri": 100}, len(K), 0, out["rimescolato"], f"{passano} giri su 100 passano", "controllo")
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    for k, v in out["versioni"].items():
        print(k, f"annuo {v['annuo']:.4f} disc {v['discesa']:.3f} sh {v['sharpe']:.3f} t {v['t_robusto']:.2f} pS {v['probabilita_battere_spy']:.3f} pD {v['probabilita_differenza_scontata']:.3f} pSc {v['probabilita_scontata']:.3f} neff {v['giorni_efficaci']}/{v['giorni']}")
        print("  anni", {a: round(w, 3) for a, w in v["anni_somma_oltre_interessi"].items()})
        print("  ", v["esame"])
    print("spy", {a: round(w, 4) for a, w in sem_spy.items()}, "| rimescolato", passano, "| aste", conta)


if __name__ == "__main__":
    main()
