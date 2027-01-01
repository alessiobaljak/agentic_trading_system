"""Prova 320: eventi, conto giorno per giorno, esame e segnale rimescolato. Letture in AMBIGUITA.md.
Uso (dopo scarica.py, buchi.py e la scelta dei comunicati letta a mano):  python3 -m stock.ricerca.prova_320.conto"""
import json, re, time, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.rettifiche import ELENCO
from stock.ricerca.vault import controlla_serie

warnings.filterwarnings("ignore")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati"); P = D / "p320"; QUI = Path(__file__).parent
# indice in dati/p320/sel.parquet dei comunicati che riferiscono una domanda presentata (AMBIGUITA 13-15); PCG usa il comunicato del 29/1/2019
TENUTI = {"DYN~1820": None, "SGY~4996": None, "NRG~3971": None, "FE~2144": None, "PCG~4280": "2019-01-29", "HPR~2726": None, "SQBG~5220": None, "REV~4687": None}
VERSIONI = {"V1": dict(tenuta=63, copri=True), "V2": dict(tenuta=63, copri=False), "V3": dict(tenuta=21, copri=True)}
CAL = pd.DatetimeIndex(pd.to_datetime(pd.read_csv(D / "alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz").ora.str[:10]))
IWM = pd.read_csv(D / "alpaca_IWM_1Day_2016-01-01_2024-12-31_all.csv.gz").Close.to_numpy(float)
GIORNI_CAL = np.r_[1, np.diff(CAL.values).astype("timedelta64[D]").astype(int)]
CASSA = contanti_giornalieri(CAL).to_numpy()
SETTIMANA = CAL.to_period("W"); MESE = CAL.to_period("M")
FINE_SETT = np.r_[SETTIMANA[1:] != SETTIMANA[:-1], True]; FINE_MESE = np.r_[MESE[1:] != MESE[:-1], True]
SEC, FINRA, FINRA_MAX, ASTA, SCARTO = 20.60e-6, 0.000166, 8.30, 0.0043, 0.001
RETT = pd.read_csv(ELENCO, keep_default_na=False)


def correggi_serie(h, simbolo):
    h = h.copy()
    for g in pd.to_datetime(RETT.giorno[RETT.simbolo == simbolo]):
        prima = h.c_a[:g - pd.Timedelta(days=1)]
        if g in h.index and len(prima):
            f = h.o_a[g] / prima.iloc[-1]; h.loc[h.index < g, ["o_a", "c_a"]] *= f
    return h


def attivo201(h, minimi, t):
    """Vero se il minimo di t o della seduta prima del titolo è almeno il 10% sotto la chiusura precedente. Senza minimi (titoli a caso): chiusure."""
    k = h.index.searchsorted(t, side="right")
    for i in (k - 1, k - 2):
        if i < 1: continue
        g = h.index[i]
        if minimi is None: giu = h.c_r.iloc[i] <= 0.9 * h.c_r.iloc[i - 1]
        else: giu = g in minimi.index and h.index[i - 1] in minimi.index and minimi.l[g] <= 0.9 * minimi.c[h.index[i - 1]]
        if giu: return True
    return False


def entrata(h, minimi, giorno):
    """(indice di calendario dell'entrata, quante sedute rimandata) oppure (None, motivo)."""
    i = int(CAL.searchsorted(giorno, side="right")) + 2
    for k in range(6):
        if i + k >= len(CAL): return None, "fuori periodo"
        t = CAL[i + k]
        if t not in h.index or attivo201(h, minimi, t): continue
        p = h.loc[:CAL[i + k - 1]].tail(20)
        if len(p) < 20: return None, "meno di 20 sedute"
        if p.c_r.iloc[-1] < 3: return None, "sotto 3 $"
        if p.dollari.median() < 1e6: return None, "scambi sotto 1 milione"
        return i + k, k
    return None, "senza barra o regola 201 per sei sedute"


def simula(casi, tenuta, copri, prestito=0.03, mezzo=1.0, dal_vivo=False):
    """casi: lista di dict(col, h, minimi, i (entrata), cambio, sospeso). Rende la serie dei rendimenti e le operazioni."""
    entrate = {}
    for c in casi: entrate.setdefault(c["i"], []).append(c)
    E_ = 10000.0; iwm = 0.0; aperte = []; ops = []; R = np.zeros(len(CAL)); spese = dict(prestito=0.0, tasse=0.0, scarto=0.0, debito=0.0); interessi = 0.0
    mass_lordo = mass_margine = 0.0; non_aperte = 0; forzate = 0

    def costi(valore, quote, vendita, extra_scarto=0.0):
        t = quote * ASTA + (valore * SEC + min(quote * FINRA, FINRA_MAX) if vendita else 0.0)
        spese["tasse"] += t; spese["scarto"] += valore * extra_scarto
        return t + valore * extra_scarto

    for i, t in enumerate(CAL):
        prima = E_
        if i:
            cassa = max(0.0, E_ - iwm) * CASSA[i]; debito = max(0.0, iwm - E_) * 0.0675 * GIORNI_CAL[i] / 360
            pr = sum(p["v"] for p in aperte) * prestito * GIORNI_CAL[i] / 360
            E_ += cassa - debito - pr; interessi += cassa; spese["debito"] += debito; spese["prestito"] += pr
            r_iwm = iwm * (IWM[i] / IWM[i - 1] - 1); E_ += r_iwm; iwm += r_iwm
        chiuse = []
        for p in aperte:
            h = p["h"]; motivo = None
            if p["ferma"] and t in h.index:                       # doppio ieri: si ricompra all'apertura
                px = h.o_a[t]; motivo = "doppio"
                v = p["q"] * px; E_ -= v - p["v"]; E_ -= costi(v, p["q"] * px * h.c_r[t] / h.c_a[t] / px, False, SCARTO)
            else:
                if t in h.index:
                    v = p["q"] * h.c_a[t]; E_ -= v - p["v"]; p["v"] = v; p["c_r"] = h.c_r[t]; p["c_a"] = h.c_a[t]
                quote = p["v"] / p["c_r"]
                if i >= p["i"] + tenuta: motivo = "tempo"; v = p["v"]; E_ -= costi(v, quote, False)
                elif t >= p["ultima"]:
                    motivo = p["fine"]; v = p["v"] * (mezzo if motivo == "sospeso" else 1.0); E_ -= v - p["v"]; E_ -= costi(v, quote, False, SCARTO)
                elif i == len(CAL) - 1: motivo = "fine periodo"; v = p["v"]; E_ -= costi(v, quote, False)
                elif t in h.index and h.c_a[t] > 2 * p["vendita"]: p["ferma"] = True
            if motivo:
                chiuse.append(p); tolto = min(iwm, p["v"]) if copri else 0.0
                if tolto: iwm -= tolto; E_ -= costi(tolto, tolto / IWM[i], True)
                ops.append(dict(col=p["col"], entrata=str(CAL[p["i"]].date()), uscita=str(t.date()), motivo=motivo, quote=p["quote"], venduto=round(p["venduto"], 2),
                                rendimento_titolo=float(p["vendita"] and (v / p["q"] / p["vendita"] - 1))))
        aperte = [p for p in aperte if p not in chiuse]
        for c in sorted(entrate.get(i, []), key=lambda c: -c["dol"]):
            h = c["h"]; cr = h.c_r[t]; quote = int(0.03 * prima // cr)
            ultima = c["cambio"] if c["cambio"] is not None else h.index[-1]
            if quote < 1 or len(aperte) >= 20: non_aperte += 1; continue
            v = quote * cr; E_ -= costi(v, quote, True)
            p = dict(col=c["col"], h=h, i=i, q=v / h.c_a[t], v=v, c_r=cr, c_a=h.c_a[t], vendita=h.c_a[t], ferma=False, quote=quote, venduto=v, minimi=c["minimi"],
                     ultima=ultima if ultima < CAL[-1] else pd.Timestamp("2100-01-01"), fine="cambio azioni" if c["cambio"] is not None else c["fine"])
            aperte.append(p)
            if copri: iwm += v; E_ -= costi(v, v / IWM[i], False)
        if FINE_MESE[i]:
            for p in aperte:
                if i == p["i"] or t not in p["h"].index or p["ferma"]: continue
                nuove = int(0.03 * E_ // p["c_r"]); ora = p["v"] / p["c_r"]; delta = nuove - ora
                if delta > 0 and attivo201(p["h"], p["minimi"], t): continue
                E_ -= costi(abs(delta) * p["c_r"], abs(delta), delta > 0); p["v"] = nuove * p["c_r"]; p["q"] = p["v"] / p["c_a"]
        if copri and (FINE_SETT[i] or FINE_MESE[i]):
            nuovo = sum(p["v"] for p in aperte); delta = nuovo - iwm
            if delta: E_ -= costi(abs(delta), abs(delta) / IWM[i], delta < 0); iwm = nuovo
        margine = 0.3 * iwm
        for p in aperte:
            q = p["v"] / p["c_r"]; margine += max(2.5 * q, p["v"]) if p["c_r"] < 5 else max(5 * q, 0.3 * p["v"])
        if margine > E_:
            forzate += 1
            for p in aperte: E_ -= costi(p["v"], p["v"] / p["c_r"], False, SCARTO)
            if iwm: E_ -= costi(iwm, iwm / IWM[i], True)
            aperte = []; iwm = 0.0; margine = 0.0
        lordo = (iwm + sum(p["v"] for p in aperte)) / E_; mass_lordo = max(mass_lordo, lordo); mass_margine = max(mass_margine, margine / E_)
        R[i] = E_ / prima - 1 if i else E_ / 10000 - 1
    return pd.Series(R, index=CAL), ops, dict(spese={k: round(v, 2) for k, v in spese.items()}, interessi=round(interessi, 1), finale=round(E_, 1), lordo_max=round(mass_lordo, 3),
                                              margine_max=round(mass_margine, 3), non_aperte=non_aperte, forzate=forzate)


def casi_veri():
    s = pd.read_parquet(P / "sel.parquet").set_index("col"); B = pd.read_parquet(P / "serie_eventi.parquet"); M = pd.read_parquet(P / "minimi.parquet"); M["data"] = pd.to_datetime(M.data)
    cambi = pd.read_csv(QUI / "cambi.csv").set_index("col").ultima_chiusura
    nomi = pd.read_parquet(P / "societa.parquet").set_index("cik").nome
    casi, righe = [], []
    for col, altro in TENUTI.items():
        e = s.loc[col]; g = pd.Timestamp(altro) if altro else e.giorno
        h = correggi_serie(B[B.col == col].set_index("data").sort_index(), col.split("~")[0]); minimi = M[M.col == col].set_index("data")
        cambio = pd.Timestamp(cambi[col]) if col in cambi.index else None
        if cambio is not None: h = h[:cambio]
        i, k = entrata(h, minimi, g)
        righe.append(dict(col=col, societa=nomi[e.cik], comunicato=str(g.date()), entrata="" if i is None else str(CAL[i].date()), rimandata="" if i is None else k, saltato="" if i is not None else k))
        if i is None: continue
        casi.append(dict(col=col, h=h, minimi=minimi, i=i, cambio=cambio, fine="fusione" if col.startswith("HPR") else "sospeso", dol=float(h.dollari.loc[:CAL[i - 1]].tail(20).median())))
    pd.DataFrame(righe).to_csv(QUI / "eventi.csv", index=False)
    return casi


def spy():
    d = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")["Adj Close"]
    r = d.pct_change().reindex(CAL); assert r.notna().all(); return r


def anni_composti(x, c):
    return [int(a) for a in sorted(set(x.index.year)) if not (1 + x[x.index.year == a]).prod() > (1 + c[c.index.year == a]).prod()]


def misura(x, ops, extra, s):
    m, ms = E.misure(x), E.misure(s)
    return dict(operazioni=len(ops), annuo=round(m["annuo_composto"] * 100, 3), discesa=round(m["discesa_max"] * 100, 2), sharpe=round(m["sharpe"], 3), spy_annuo=round(ms["annuo_composto"] * 100, 2),
                spy_discesa=round(ms["discesa_max"] * 100, 2), spy_sharpe=round(ms["sharpe"], 3), criterio=bool(m["annuo_composto"] > ms["annuo_composto"] and m["discesa_max"] >= ms["discesa_max"]), **extra)


def registra(riga):
    f = QUI / "varianti.csv"
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


def main():
    casi = casi_veri(); s = spy(); cassa = pd.Series(CASSA, index=CAL)
    S = {}; O = {}; X = {}
    for n, k in VERSIONI.items():
        registra(dict(ora=time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), versione=n, stato="avviata", **k))
        S[n], O[n], X[n] = simula(casi, **k); controlla_serie(S[n])
    sh = [E.sharpe(S[n] - cassa) for n in VERSIONI]; shd = [E.sharpe(S[n] - s) for n in VERSIONI]
    out = {}
    for n in VERSIONI:
        x = S[n]; a = E.esame(x, confronto=s, contanti=cassa, sharpe_versioni=sh, n_versioni=3); b = E.esame(x - s, sharpe_versioni=shd, n_versioni=3); g = giudizio(a)
        iv = a["in_vigore"]; ne = min(iv["giorni_efficaci"], len(x)); m = a["misure"]
        pv = E.prob_non_fortuna(m["sharpe"], ne, m["asimmetria"], m["curtosi"])
        from stock.ricerca.prova_018 import conto as C
        dentro = [v for v in sh if abs(v * (len(x) / 252) ** .5) <= 3]
        p_sconto = a["esame"]["sconto"]["probabilita"]
        r = misura(x, O[n], X[n], s)
        r.update(anni_in_perdita=g["anni_in_perdita"], anni_composti=anni_composti(x, cassa), t=round(iv["t_robusto"], 2), t_giorni_veri=round(m["sharpe"] * (ne / 252) ** .5, 2),
                 giorni_efficaci=iv["giorni_efficaci"], prob_sconto=round(p_sconto, 3), prob_senza_sconto_giorni_veri=round(pv, 3), prob_sharpe_sopra_spy=round(a["confronto_spy"]["probabilita_di_battere_lo_spy"], 3),
                 prob_differenza=round(b["esame"]["sconto"]["probabilita"], 3), scritta=g["scritta"],
                 per_anno={int(k): round(((1 + x[x.index.year == k]).prod() - 1) * 100, 3) for k in range(2016, 2025)},
                 oltre_contanti={int(k): round(((1 + x[x.index.year == k]).prod() - (1 + cassa[cassa.index.year == k]).prod()) * 100, 3) for k in range(2016, 2025)},
                 spy_per_anno={int(k): round(((1 + s[s.index.year == k]).prod() - 1) * 100, 2) for k in range(2016, 2025)})
        out[n] = r; registra(dict(ora=time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()), versione=n, stato="finita", **VERSIONI[n], annuo=r["annuo"], discesa=r["discesa"], sharpe=r["sharpe"], operazioni=r["operazioni"], esito=g["scritta"]))
    pd.DataFrame(S).to_csv(QUI / "serie.csv"); pd.concat([pd.DataFrame(v).assign(versione=n) for n, v in O.items()]).to_csv(QUI / "operazioni.csv", index=False)
    # informazioni: prestito diverso, senza i non facili, ricompra a una volta e mezzo (non sono versioni)
    facili = set(pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).query("facile_prestito == True").simbolo)
    info = {}
    for nome, c, kw in [("prestito 0", casi, dict(prestito=0.0)), ("prestito 15%", casi, dict(prestito=0.15)), ("prestito 50%", casi, dict(prestito=0.50)),
                        ("solo facili oggi", [x for x in casi if x["col"].split("~")[0] in facili], {}), ("ricompra 1,5 volte", casi, dict(mezzo=1.5))]:
        x, o, e = simula(c, **VERSIONI["V1"], **kw); info[nome] = misura(x, o, e, s)
    out["informazione"] = info
    (QUI / "risultati.json").write_text(json.dumps(out, indent=1, default=float))
    for n in VERSIONI: print(n, {k: out[n][k] for k in ("operazioni", "annuo", "discesa", "sharpe", "criterio", "t", "prob_sconto", "prob_sharpe_sopra_spy", "prob_differenza", "anni_in_perdita")})
    for n, r in info.items(): print(n, r["operazioni"], r["annuo"], r["discesa"], r["criterio"])
    rimescola(casi, s)


def rimescola(casi, s, giri=200, seme=320):
    B = pd.read_parquet(D / "barre_tutte.parquet", columns=["col", "data", "o_a", "c_a", "c_r", "dollari"]); B = B[B.dollari > 0]
    B["col"] = B.col.astype("category")
    L = pd.read_parquet(D / "legame_tutte.parquet"); nomi = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    fondo = re.compile(r"\b(ETF|ETN|Fund|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard|Trust Units|Warrants?|Units?|Preferred)\b", re.I)
    fascia = lambda p, d: (int(np.searchsorted([5, 10, 20], p, side="right")), int(np.searchsorted([3e6, 10e6, 30e6], d, side="right")))
    pozzi, cache = [], {}
    for c in casi:
        i = c["i"]; t = CAL[i]; vig = CAL[i - 1]; mia = fascia(c["h"].c_r.loc[:vig].iloc[-1], c["h"].dollari.loc[:vig].tail(20).median())
        w = B[(B.data >= t - pd.Timedelta(days=60)) & (B.data <= t)]
        buoni = set(L.col[(L.da <= t) & (L.a >= t)])
        oggi = set(w.col[w.data == t]) & buoni - {c["col"]}; pozzo = []
        for col, h in w[w.col.isin(oggi)].groupby("col", observed=True):
            p = h[h.data <= vig]
            if len(p) < 20: continue
            prezzo, dol = p.c_r.iloc[-1], np.median(p.dollari.to_numpy()[-20:])
            if prezzo < 3 or dol < 1e6 or fascia(prezzo, dol) != mia or fondo.search(nomi.get(col.split("~")[0], "")): continue
            v = h.c_r.to_numpy()[-3:]
            if (v[1:] <= 0.9 * v[:-1]).any(): continue
            pozzo.append((col, float(dol)))
        pozzi.append(pozzo)
    serve = {col for p in pozzi for col, _ in p}
    rng = np.random.default_rng(seme); scelte = [[p[rng.integers(len(p))] if p else None for p in pozzi] for _ in range(giri)]
    usati = {x[0] for g in scelte for x in g if x}
    G = {col: h.set_index("data")[["o_a", "c_a", "c_r", "dollari"]].sort_index() for col, h in B[B.col.isin(usati)].groupby("col", observed=True)}
    G = {col: correggi_serie(h, col.split("~")[0]) for col, h in G.items()}
    righe = []
    for n, g in enumerate(scelte):
        finti = [dict(col=x[0], h=G[x[0]], minimi=None, i=c["i"], cambio=None, fine="sospeso", dol=x[1]) for c, x in zip(casi, g) if x]
        x, o, e = simula(finti, **VERSIONI["V1"]); m = misura(x, o, e, s)
        righe.append(dict(giro=n, operazioni=len(o), annuo=m["annuo"], discesa=m["discesa"], criterio=m["criterio"]))
    r = pd.DataFrame(righe); r.to_csv(QUI / "rimescolato.csv", index=False)
    vero = json.loads((QUI / "risultati.json").read_text())["V1"]["annuo"]
    print("rimescolato: passa", int(r.criterio.sum()), "su", giri, "| annuo mediano", round(r.annuo.median(), 3), "| quanti fanno almeno come la V1", int((r.annuo >= vero).sum()), "| pozzi", [len(p) for p in pozzi])


if __name__ == "__main__":
    main()
