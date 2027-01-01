"""Prova 340: comprare dopo l'annuncio di una cedola straordinaria, coperti con l'IWM. Regole: REGOLE.md, letture: AMBIGUITA.md.

    python3 -m stock.ricerca.prova_340.prova --controllo   # solo controlli sui dati (cedole, mosse strane), nessun rendimento
    python3 -m stock.ricerca.prova_340.prova               # le 3 versioni (registrate), 100 giri rimescolati, accanto
Seme 340. Dati fino al 31/12/2024."""
from __future__ import annotations

import contextlib, csv, io, json, math, sys, warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.prova_340 import casi as K
from stock.ricerca.prova_340.scarica import DATI

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
RIC = QUI.parent / "dati"
SEME, CONTO, PESO, POSTI, LEVA = 340, 10000.0, 0.10, 10, 2.0
BASSA, ALTA, SEC = 0.0002, 0.0005, 0.0000206
FINRA, FINRA_MAX, REGISTRO_SCAMBI, ASTA = 0.000166, 8.30, 0.000003, 0.0043
PRESTITO, DEBITO = 0.03, 0.0675
VARIANTI = {"V1": dict(copertura=True, stacco=False), "V2": dict(copertura=False, stacco=False), "V3": dict(copertura=True, stacco=True)}


class D:
    pass


def carica():
    d = D()
    cal = d.cal = K.calendario()
    p = pd.read_parquet(RIC / "barre_tutte.parquet")
    p = p[(p.dollari > 0) & (p.c_r > 0) & ~p.col.str.match(K.PROVA_BORSA) & p.data.isin(cal)]
    p = p[~((p.simbolo == "IBO") & (p.data < "2019-01-01"))]
    vault.controlla_serie(pd.DatetimeIndex(p.data))
    L = pd.read_parquet(RIC / "legame_tutte.parquet")
    d.casi = pd.read_csv(QUI / "casi.csv", parse_dates=["data", "t"])
    p = p[p.col.isin(set(L.col) | set(d.casi.col))]
    d.cols = np.array(sorted(p.col.unique()))
    d.j = {c: k for k, c in enumerate(d.cols)}
    d.simbolo = p.groupby("col").simbolo.first().to_dict()

    def tavola(k):
        return p.pivot(index="data", columns="col", values=k).reindex(index=cal, columns=d.cols)

    R, CA, OA, DOL = tavola("c_r"), tavola("c_a"), tavola("o_a"), tavola("dollari")
    mese = cal.to_period("M")
    top = DOL.groupby(mese).sum().rank(axis=1, ascending=False) <= 100
    d.top = top.shift(1, fill_value=False).reindex(mese).to_numpy()
    d.med = DOL.rolling(20, min_periods=15).median().to_numpy("float32")
    d.ha = R.notna().to_numpy()
    d.fattore = (CA / R).ffill().to_numpy()                 # prima delle rettifiche degli scorpori: serve per leggere le cedole
    d.R = R.ffill().to_numpy()
    sbagliati = set(pd.read_csv(ELENCO, keep_default_na=False).simbolo)
    CA, OA = CA.copy(), OA.copy()
    for c in d.cols:
        s = c.split("~")[0] if c.split("~")[0] in sbagliati else d.simbolo[c]
        if s in sbagliati:
            with contextlib.redirect_stdout(io.StringIO()):
                c1, _ = correggi(CA[[c]].rename(columns={c: s}).astype(float), OA[[c]].rename(columns={c: s}).astype(float))
            CA[c] = c1[s]
    d.A = CA.ffill().to_numpy(float)
    # l'universo dei giri rimescolati: società (legame), non fondi
    nomi = pd.read_csv(RIC / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondo = nomi[nomi.str.contains(r"\b(?:ETF|ETN|Fund)\b", case=False, regex=True)].index
    d.univ = np.zeros((len(cal), len(d.cols)), bool)
    for r in L.itertuples():
        k = d.j.get(r.col)
        if k is not None and d.simbolo[r.col] not in fondo:
            d.univ[(cal >= r.da) & (cal <= r.a), k] = True
    # IWM e SPY: rendimento con le cedole (Yahoo), prezzo senza per contare le quote
    i = vault.taglia(pd.read_csv(RIC / "yahoo_IWM.csv", parse_dates=["Date"]).set_index("Date")).reindex(cal)
    s = vault.taglia(pd.read_csv(RIC / "SPY.csv", parse_dates=["Date"]).set_index("Date")).reindex(cal)
    assert not i.AdjClose.isna().any() and not s["Adj Close"].isna().any()
    d.iwm_p, d.iwm_r = i.Close.to_numpy(float), i.AdjClose.pct_change().fillna(0).to_numpy(float)
    d.spy = s["Adj Close"].pct_change().fillna(0)
    d.contanti = contanti_giornalieri(cal)
    d.giorni = np.r_[1, np.diff(cal.values.astype("datetime64[D]")).astype(int)]
    d.inizio = int(cal.searchsorted(pd.Timestamp("2016-01-01")))
    return d


def prepara(d):
    """Per ogni caso: lo stacco e la serie con le cedole; se i prezzi corretti perdono o contano due volte la cedola, il giorno si rifà."""
    v = pd.read_csv(DATI / "dividendi.csv", parse_dates=["ex_date"]) if (DATI / "dividendi.csv").exists() else None
    assert v is not None, "prima dividendi.py"
    per = {s: g for s, g in v.groupby("symbol")}
    T, ev = len(d.cal), []
    for r in d.casi.itertuples():
        j, it = d.j[r.col], int(d.cal.searchsorted(r.t))
        ent = it + 1
        if ent < d.inizio or ent >= T:
            continue
        A, R, f = d.A[:, j].copy(), d.R[:, j], d.fattore[:, j]
        nomi = [r.col.split("~")[0], d.simbolo[r.col]]
        m = pd.Series([r.nome]).str.extract(r"\(([A-Z][A-Z0-9.\-]*)[,)]")[0][0]
        if isinstance(m, str):
            nomi.append(m.replace("-", "."))
        x, fonte, totale, stato = None, "", None, ""
        for s in nomi:
            g = per.get(s)
            if g is None:
                continue
            g = g[(g.ex_date >= r.data - pd.Timedelta(days=3)) & (g.ex_date <= r.data + pd.Timedelta(days=100))]
            h = g[(abs(g.rate / r.importo - 1) <= 0.02) | (g.special.astype(bool) & (abs(g.rate / r.importo - 1) <= 0.10))]
            if not len(h):                                       # straordinaria e ordinaria sommate in una riga, o due righe
                tot = g.groupby("ex_date").rate.sum()
                h = g[g.ex_date.isin(tot[(tot >= r.importo * 0.98) & (tot <= r.importo * 1.25)].index)]
            if len(h):
                ex = h.ex_date.min()
                x, fonte, totale = int(d.cal.searchsorted(ex)), "alpaca", float(g[g.ex_date == ex].rate.sum())
                break
        if x is None:                                           # dal salto del fattore fra prezzo corretto e grezzo
            for y in range(max(it, 1), min(it + 60, T)):
                dimp = R[y - 1] * (1 - f[y - 1] / f[y])
                if r.importo * 0.9 <= dimp <= r.importo * 1.25:
                    x, fonte, totale = y, "prezzi", float(dimp)
                    break
        if x is not None and x < T and x >= 1:
            imp = R[x - 1] * (1 - f[x - 1] / f[x])
            avuto, atteso = A[x] / A[x - 1] - 1, (R[x] + totale) / R[x - 1] - 1
            soglia = max(0.3 * r.importo / R[x - 1], 0.01)
            if abs(R[x] / R[x - 1] - 1) > 0.45 and abs(avuto) < 0.2:
                stato = "frazionamento_lo_stesso_giorno"
            elif abs(avuto - atteso) <= soglia:
                stato = "c'e_una_volta"
            else:
                stato = "persa" if abs(imp) < 0.3 * totale else ("due_volte" if imp > 1.7 * totale else "altro")
                A[x:] *= (1 + atteso) / (1 + avuto)
        usc = min(it + 20, T - 1)
        ev.append(dict(adsh=r.adsh, col=r.col, j=j, it=it, ent=ent, usc=usc, stacco=x, fonte=fonte, stato=stato, A=A, resa=r.resa, nome=r.nome, importo=r.importo, med=r.mediana))
    return ev


def versione(ev, stacco):
    """V3: esce alla chiusura dell'ultima seduta prima dello stacco, al massimo t+20; se lo stacco è entro l'entrata non si compra."""
    if not stacco:
        return ev
    out = []
    for e in ev:
        u = e["usc"] if e["stacco"] is None else min(e["usc"], e["stacco"] - 1)
        if u > e["ent"]:
            out.append({**e, "usc": u})
    return out


def simula(d, ev, copertura=True, prestito=PRESTITO, compensato=False):
    """Conto giornaliero in dollari. Rende (rendimenti dal primo giorno del 2016, informazioni)."""
    T, t0 = len(d.cal), d.inizio
    per_giorno = {}
    for e in ev:
        per_giorno.setdefault(e["ent"], []).append(e)
    fine_mese = np.r_[d.cal.month[1:] != d.cal.month[:-1], True]
    tasso = d.contanti.to_numpy()
    Eq, n_iwm, aperte = CONTO, 0, []
    x = np.zeros(T - t0)
    inf = dict(operazioni=0, saltati_posti=0, saltati_leva=0, senza_barra=0, riduzioni_leva=0, chiusure_forzate=0, lorda_max=0.0,
               spese=0.0, prestito=0.0, debito=0.0, quota_venduta=[], investito=[], aperte=[], esiti=[])
    anni = (T - t0) / 252.0

    def paga(c, p=None):
        nonlocal Eq
        Eq -= c
        inf["spese"] += c / max(Eq, 1.0) / anni
        if p is not None:
            p["costo"] += c

    def costo_titolo(p, t, dollari, vende):
        j = p["e"]["j"]
        quote = abs(dollari) / d.R[t, j]
        c = abs(dollari) * (BASSA if d.top[t, j] else ALTA) + quote * (ASTA + REGISTRO_SCAMBI)
        if vende:
            c += abs(dollari) * SEC + min(quote * FINRA, FINRA_MAX)
        paga(c, p)

    def copri(t):
        """La vendita di IWM è la somma delle posizioni, arrotondata alle quote intere per difetto."""
        nonlocal n_iwm
        nuovo = int(math.floor(sum(p["h"] for p in aperte) + 1e-9)) if copertura else 0
        delta = nuovo - n_iwm
        if delta:
            val = abs(delta) * d.iwm_p[t]
            c = val * BASSA + abs(delta) * (ASTA + REGISTRO_SCAMBI)
            if delta > 0:                                       # vendere allo scoperto è una vendita
                c += val * SEC + min(delta * FINRA, FINRA_MAX)
            paga(c)
            n_iwm = nuovo

    def chiudi(p, t):
        A = p["e"]["A"]
        costo_titolo(p, t, p["v"], True)
        esito = p["pnl"] - p["costo"]
        inf["esiti"].append(dict(adsh=p["e"]["adsh"], nome=p["e"]["nome"], entrata=d.cal[p["ingresso"]], uscita=d.cal[t],
                                 titolo=A[t] / A[p["ingresso"]] - 1, iwm=float(np.prod(1 + d.iwm_r[p["ingresso"] + 1:t + 1]) - 1),
                                 netto_sul_conto=esito / p["conto"], med=p["e"]["med"], resa=p["e"]["resa"]))

    for t in range(t0, T):
        prima = Eq
        lunghi = sum(p["v"] for p in aperte)
        corto = n_iwm * d.iwm_p[t - 1]
        cassa = prima - lunghi
        interessi = cassa * tasso[t] if cassa > 0 else cassa * DEBITO / 360 * d.giorni[t]
        if compensato and cassa < 0:
            interessi = min(cassa + corto, 0) * DEBITO / 360 * d.giorni[t]
        fee = corto * prestito / 365 * d.giorni[t]
        inf["debito"] += max(-interessi, 0) / prima / anni
        inf["prestito"] += fee / prima / anni
        Eq += interessi - fee - corto * d.iwm_r[t]
        for p in aperte:
            A = p["e"]["A"]
            g = p["v"] * (A[t] / A[t - 1] - 1)
            p["v"] += g
            p["pnl"] += g - p["h"] * d.iwm_p[t - 1] * d.iwm_r[t] * copertura
            Eq += g
        # uscite alla chiusura
        for p in [p for p in aperte if p["e"]["usc"] <= t]:
            chiudi(p, t)
            aperte.remove(p)
        # entrate alla chiusura: prima la cedola più alta sul prezzo
        tetto = (LEVA / 2 if copertura else LEVA) * Eq
        for e in sorted(per_giorno.get(t, []), key=lambda e: (-e["resa"], e["adsh"])):
            if not d.ha[t, e["j"]]:
                inf["senza_barra"] += 1
                continue
            if len(aperte) >= POSTI:
                inf["saltati_posti"] += 1
                continue
            v = min(PESO * Eq, tetto - sum(p["v"] for p in aperte))
            if v < 0.2 * PESO * Eq:
                inf["saltati_leva"] += 1
                continue
            p = dict(e=e, v=v, h=v / d.iwm_p[t], ingresso=t, costo=v * BASSA if copertura else 0.0, pnl=0.0, conto=Eq)
            p["costo"] = 0.0
            if copertura:
                p["costo"] = v * (BASSA + SEC)                  # la parte di spese della copertura, per l'esito della singola operazione
            costo_titolo(p, t, v, False)
            aperte.append(p)
            inf["operazioni"] += 1
        # ogni fine mese tutte e due le gambe al peso
        if fine_mese[t]:
            for p in aperte:
                nuovo = PESO * Eq
                if p["ingresso"] < t:
                    costo_titolo(p, t, nuovo - p["v"], nuovo < p["v"])
                    p["v"], p["h"] = nuovo, nuovo / d.iwm_p[t]
        copri(t)
        # comprato più venduto mai oltre il 200%
        lunghi = sum(p["v"] for p in aperte)
        lorda = (lunghi + n_iwm * d.iwm_p[t]) / Eq
        if lorda > LEVA + 1e-9:
            k = LEVA / lorda
            for p in aperte:
                costo_titolo(p, t, p["v"] * (1 - k), True)
                p["v"] *= k
                p["h"] *= k
            copri(t)
            inf["riduzioni_leva"] += 1
        lunghi = sum(p["v"] for p in aperte)
        corto = n_iwm * d.iwm_p[t]
        inf["lorda_max"] = max(inf["lorda_max"], (lunghi + corto) / Eq)
        if Eq < 0.25 * lunghi + 0.30 * corto:
            for p in aperte:
                chiudi(p, t)
            aperte = []
            copri(t)
            inf["chiusure_forzate"] += 1
        inf["investito"].append(lunghi / Eq)
        inf["aperte"].append(len(aperte))
        if lunghi > 0:
            inf["quota_venduta"].append(corto / lunghi)
        x[t - t0] = Eq / prima - 1
    for k in ("quota_venduta", "investito", "aperte"):
        inf[k] = float(np.mean(inf[k])) if inf[k] else 0.0
    inf["finale"] = Eq
    return pd.Series(x, index=d.cal[t0:]), inf


def riassunto(x, d):
    m = E.misure(x)
    return dict(annuo=m["annuo_composto"], discesa=m["discesa_max"], sharpe=m["sharpe"], vol=m["volatilita"])


def criterio1(x, d):
    a, b = riassunto(x, d), riassunto(d.spy.reindex(x.index), d)
    return bool(a["annuo"] > b["annuo"] and a["discesa"] >= b["discesa"])


def per_anno(x, d):
    c, s = d.contanti.reindex(x.index), d.spy.reindex(x.index)
    T = {}
    for a, g in x.groupby(x.index.year):
        T[int(a)] = dict(conto=float((1 + g).prod() - 1), spy=float((1 + s[g.index]).prod() - 1), contanti=float((1 + c[g.index]).prod() - 1),
                         oltre_somma=float((g - c[g.index]).mean() * 252))
    return pd.DataFrame(T).T


def registra(nome, cosa, stato="ok"):
    nuovo = not REGISTRO.exists()
    with open(REGISTRO, "a", newline="") as f:
        w = csv.writer(f)
        if nuovo:
            w.writerow(["quando_utc", "versione", "stato", "risultato"])
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), nome, stato, json.dumps(cosa, default=float, ensure_ascii=False)])


def rimescola(d, ev, rng):
    """Stesse date e durate, società a caso fra le 50 con scambi più vicini a quelli del caso."""
    out = []
    for e in ev:
        t = e["it"] - 1
        ok = d.univ[t] & d.ha[t] & d.ha[e["ent"]] & (d.R[t] >= 5) & (d.med[t] >= 2e6)
        ok[e["j"]] = False
        c = np.flatnonzero(ok)
        vicini = c[np.argsort(np.abs(np.log(d.med[t, c]) - np.log(e["med"])))[:50]]
        j = int(rng.choice(vicini))
        out.append({**e, "j": j, "A": d.A[:, j], "col": d.cols[j], "nome": d.cols[j]})
    return out


def controllo(d, ev):
    s = pd.DataFrame([{k: e[k] for k in ("adsh", "col", "importo", "resa", "fonte", "stato")} | {"t": d.cal[e["it"]],
                      "stacco": d.cal[e["stacco"]] if e["stacco"] is not None and e["stacco"] < len(d.cal) else pd.NaT} for e in ev])
    strane, perse = [], []
    for e in ev:
        A, R, f = e["A"], d.R[:, e["j"]], d.fattore[:, e["j"]]
        for y in range(e["ent"] + 1, e["usc"] + 1):
            r = A[y] / A[y - 1] - 1
            if r > 0.6 or r < -0.45:
                strane.append((e["col"], str(d.cal[y].date()), round(float(r), 3)))
            if e["stacco"] is None and e["resa"] >= 0.04 and R[y] / R[y - 1] - 1 < -0.7 * e["resa"] and abs(f[y] / f[y - 1] - 1) < 0.005:
                perse.append((e["col"], str(d.cal[y].date()), round(float(R[y] / R[y - 1] - 1), 3), round(e["resa"], 3)))
    RIS.mkdir(exist_ok=True)
    s.to_csv(RIS / "stacchi.csv", index=False)
    (RIS / "mosse_strane.json").write_text(json.dumps(dict(oltre_soglia=strane, caduta_senza_stacco=perse), indent=1))
    print("casi simulabili", len(ev), "| stacco:", s.fonte.replace("", "non trovato").value_counts().to_dict())
    print("cedola nei prezzi (stacchi trovati):", s.stato.replace("", "-").value_counts().to_dict())
    print("sedute fra t e stacco, quartili:", np.percentile([e["stacco"] - e["it"] for e in ev if e["stacco"] is not None], [25, 50, 75]).tolist())
    print("mosse oltre +60%/-45% in tenuta:", len(strane), "| cadute senza stacco trovato:", len(perse))


def main():
    d = carica()
    ev = prepara(d)
    controllo(d, ev)
    if "--controllo" in sys.argv:
        return
    warnings.filterwarnings("ignore", message="esame senza lo sconto")
    serie, info = {}, {}
    for n, v in VARIANTI.items():
        try:
            serie[n], info[n] = simula(d, versione(ev, v["stacco"]), v["copertura"])
        except Exception as ex:
            registra(n, str(ex), "errore")
            raise
    spy = d.spy.reindex(serie["V1"].index)
    c = d.contanti.reindex(spy.index)
    sv = [E.sharpe(serie[n] - c) for n in VARIANTI]
    sd = [E.sharpe(serie[n] - spy) for n in VARIANTI]
    out = {"spy": riassunto(spy, d), "sharpe_oltre_contanti": dict(zip(VARIANTI, sv))}
    out["spy"]["sharpe_oltre_contanti"] = E.sharpe(spy - c)
    RIS.mkdir(exist_ok=True)
    for n, x in serie.items():
        r = E.esame(x, confronto=spy, contanti=d.contanti, sharpe_versioni=sv, n_versioni=3)
        g = giudizio(r)
        diff = E.esame(x - spy, sharpe_versioni=sd, n_versioni=3)
        iv = r["in_vigore"]
        neff = min(iv["giorni_efficaci"], len(x))
        m, ms = r["misure"], r["confronto_spy"]["misure"]
        p_capata = E.prob_non_fortuna(m["sharpe"], neff, m["asimmetria"], m["curtosi"], ms["sharpe"])
        pa = per_anno(x, d)
        pa.to_csv(RIS / f"per_anno_{n}.csv")
        x.to_csv(RIS / f"serie_{n}.csv")
        es = pd.DataFrame(info[n].pop("esiti"))
        es.to_csv(RIS / f"operazioni_{n}.csv", index=False)
        out[n] = dict(riassunto(x, d), criterio1=criterio1(x, d), t=iv["t_robusto"], giorni=len(x), giorni_efficaci=iv["giorni_efficaci"],
                      t_capato=m["sharpe"] * math.sqrt(neff / 252), p_batte_spy=r["confronto_spy"]["probabilita_di_battere_lo_spy"], p_batte_spy_capata=p_capata,
                      p_differenza_scontata=diff["esame"]["sconto"]["probabilita"], sharpe_differenza=sd[list(VARIANTI).index(n)],
                      p_esame_scontata=r["esame"]["sconto"]["probabilita"], giudizio=g["scritta"], anni_in_perdita=g["anni_in_perdita"],
                      anni_composti_in_perdita=[int(a) for a, z in pa.iterrows() if z.conto - z.contanti <= 0], **info[n])
        out[n]["esito_medio_titolo"] = float(es.titolo.mean())
        out[n]["esito_medio_titolo_meno_iwm"] = float((es.titolo - es.iwm).mean())
        out[n]["esito_mediano_titolo_meno_iwm"] = float((es.titolo - es.iwm).median())
        registra(n, out[n])
    # accanto, solo per informazione (V1)
    for nome, kw in (("prestito_zero", dict(prestito=0.0)), ("prestito_cinque_volte", dict(prestito=0.15)), ("debito_compensato", dict(compensato=True))):
        x, inf = simula(d, ev, True, **kw)
        pa = per_anno(x, d)
        out["accanto_" + nome] = dict(riassunto(x, d), criterio1=criterio1(x, d), anni_in_perdita=[int(a) for a, z in pa.iterrows() if not z.oltre_somma > 0])
        registra("V1_accanto_" + nome, out["accanto_" + nome], "informazione")
    # segnale rimescolato
    rng = np.random.default_rng(SEME)
    giri = []
    for g in range(100):
        x, _ = simula(d, rimescola(d, ev, rng), True)
        giri.append(dict(riassunto(x, d), passa=criterio1(x, d)))
    G = pd.DataFrame(giri)
    G.to_csv(RIS / "rimescolato.csv", index=False)
    out["rimescolato"] = dict(passano=int(G.passa.sum()), annuo_medio=float(G.annuo.mean()), annuo_p5=float(G.annuo.quantile(.05)), annuo_p95=float(G.annuo.quantile(.95)),
                              sharpe_medio=float(G.sharpe.mean()), quota_sotto_V1=float((G.annuo < out["V1"]["annuo"]).mean()))
    registra("rimescolato_V1", out["rimescolato"], "controllo")
    (RIS / "esito.json").write_text(json.dumps(out, indent=1, default=float))
    for n in VARIANTI:
        o = out[n]
        print(n, f"op {o['operazioni']} annuo {o['annuo']:.2%} disc {o['discesa']:.1%} sh {o['sharpe']:.2f} spese {o['spese']:.2%} t {o['t']:.2f} pSPY {o['p_batte_spy']:.2f} pDiff {o['p_differenza_scontata']:.2f} anni {o['anni_in_perdita']}")
    print("SPY", {k: round(v, 3) for k, v in out["spy"].items()})
    print("rimescolato", out["rimescolato"])


if __name__ == "__main__":
    main()
