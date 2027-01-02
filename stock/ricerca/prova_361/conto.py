"""Prova 361: la regola sul VIX con la variabilità misurata dentro la giornata (REGOLE.md, AMBIGUITA.md).
Uso: python3 -m stock.ricerca.prova_361.conto parita | prova | scorri"""
import hashlib
import json
import socket
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd


def _no(*a, **k):
    raise RuntimeError("prova 361: nessuna richiesta di rete ammessa")


socket.socket.connect = _no
socket.socket.connect_ex = _no

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_034 import prova as P34

QUI = Path(__file__).parent
DATI = QUI.parent / "dati"
FINE = pd.Timestamp("2024-12-31")
PRIMO = pd.Timestamp("2016-02-05")          # primo giorno di rendimento: segnale del 3 febbraio
K, AZIONE, SEC, FINRA, FINRA_MAX = 1e4, .0043, .0000206, .000166, 8.30
V = ("V0", "V1", "V2")
ORIG = {"famiglia": "B premio", "R": 10, "regola": "positivo", "lato": "lungo_o_fuori"}


def spy_giorni():
    y = pd.read_csv(DATI / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    y = y[y.index <= FINE]
    assert y.index.is_monotonic_increasing and y.index.is_unique
    return y


def vix_di(ix):
    v = pd.read_csv(DATI / "p34_yahoo_VIX.csv", parse_dates=["Date"]).set_index("Date").Close
    return v[v.index <= FINE].reindex(ix)


def nomi_barre():
    inizi = pd.date_range("2016-01-01", "2024-10-01", freq="QS")
    return [DATI / f"alpaca_SPY_1Min_{a.date()}_{(a + pd.offsets.QuarterBegin(startingMonth=1)).date()}_all.csv.gz" for a in inizi]


def mezze_sedute(giorni):
    """Giorno dopo il Ringraziamento, 24 dicembre, 3 luglio (se di borsa)."""
    out = []
    for g in giorni:
        if (g.month, g.day) in ((12, 24), (7, 3)):
            out.append(g)
        elif g.month == 11 and g.weekday() == 4 and 23 <= g.day <= 29:
            out.append(g)
    return set(out)


def barre(sedute):
    """Per seduta: varianza (blocchi di 5 minuti + notte), ultimo prezzo al minuto."""
    files = nomi_barre()
    assert len(files) == 36 and all(f.exists() for f in files)
    d = pd.concat([pd.read_csv(f, usecols=["ora", "Open", "Close"]) for f in files])
    d = d.drop_duplicates("ora")
    testo = d.ora.str.slice(0, 19)
    t = pd.to_datetime(testo, format="%Y-%m-%d %H:%M:%S")        # ora di New York (il testo porta lo scarto da UTC)
    d = d.assign(t=t, g=t.dt.normalize(), m=t.dt.hour * 60 + t.dt.minute)
    assert d.g.max() <= FINE
    mezze = mezze_sedute(sedute)
    chiude = np.where(d.g.isin(mezze), 13 * 60, 16 * 60)
    d = d[(d.m >= 570) & (d.m < chiude) & d.g.isin(sedute)].sort_values("t")
    righe, prima = {}, None
    for g, x in d.groupby("g", sort=True):
        fine = 13 * 60 if g in mezze else 16 * 60
        blocchi = x.groupby((x.m - 570) // 5).Close.last().reindex(range((fine - 570) // 5)).ffill()
        prezzi = np.concatenate([[x.Open.iloc[0]], blocchi.dropna().to_numpy()])
        dentro = float((np.diff(np.log(prezzi)) ** 2).sum())
        notte = np.log(x.Open.iloc[0] / prima) ** 2 if prima is not None else np.nan
        prima = float(x.Close.iloc[-1])
        righe[g] = (dentro + notte, notte, prima, len(x))
    return pd.DataFrame.from_dict(righe, orient="index", columns=["var", "notte2", "ultimo", "barre"]), mezze


def realizzate(y, sedute_2016):
    """Variabilità vista (in punti di VIX al quadrato) delle quattro regole."""
    b, mezze = barre(sedute_2016)
    var = b["var"].dropna()
    out = {f"V{i}": (var.rolling(R).mean() * 252 * 1e4).reindex(y.index).where(y.index.isin(var.index)) for i, R in ((0, 10), (1, 21))}
    for k in out:                                   # seduta senza barre: vale l'ultima misura
        out[k] = out[k].ffill()
    r = y["Adj Close"].pct_change()
    out["originale"] = (r.rolling(10).std(ddof=1) * np.sqrt(252) * 100) ** 2
    apertura = y.Open * y["Adj Close"] / y.Close
    notte = np.log(apertura / y["Adj Close"].shift(1))
    gk = notte ** 2 + .5 * np.log(y.High / y.Low) ** 2 - (2 * np.log(2) - 1) * np.log(y.Close / y.Open) ** 2
    out["V2"] = gk.rolling(10).mean() * 252 * 1e4
    return out, b, mezze


def segnali(y, real):
    vix = vix_di(y.index)
    S, mancanti = {}, {}
    for k, rv in real.items():
        pv = vix ** 2 - rv
        s = (pv > 0).astype(float).where(pv.notna())
        mancanti[k] = int(pv[(y.index >= "2016-02-03") & rv.notna()].isna().sum())
        S[k] = s.ffill().where(rv.notna())
    return S, mancanti


def posizioni(S, ix, ritardo=2):
    return {k: s.shift(ritardo).reindex(ix).fillna(0.0) for k, s in S.items()}


def conto(pos, y, c, extra=0.0, cassa_rende=False, intere=True, spese=True, prima=None):
    """pos = posizione (0/1) per giorno di rendimento. Rende serie del conto, spese in dollari e denaro investito."""
    ix = pos.index
    ret = y["Adj Close"].pct_change().reindex(ix).to_numpy()
    px = y.Close.reindex(ix).to_numpy()
    px0 = float(y.Close.shift(1).reindex(ix).iloc[0]) if prima is None else prima
    p = pos.to_numpy()
    ci = c.reindex(ix).to_numpy() if cassa_rende else np.zeros(len(ix))
    E_, valore, q, cassa = K, 0.0, 0.0, K
    xs, sp, inv = np.empty(len(ix)), np.zeros(len(ix)), np.zeros(len(ix))

    def compra(prezzo):
        conto_ = cassa
        n = np.floor(conto_ / prezzo) if intere else conto_ / prezzo
        v = n * prezzo
        costo = (AZIONE * n + extra * v) if spese else 0.0
        return n, v, conto_ - v - costo, costo

    def vendi():
        costo = (AZIONE * q + SEC * valore + min(FINRA * q, FINRA_MAX) + extra * valore) if spese else 0.0
        return cassa + valore - costo, costo

    inizio = E_
    for i in range(len(ix)):
        if i == 0 and p[0] > 0:
            q, valore, cassa, costo = compra(px0)
            sp[0] += costo
        inv[i] = valore / (valore + cassa)
        cassa += cassa * ci[i]
        valore *= 1 + ret[i]
        if i + 1 < len(ix) and p[i + 1] != p[i]:
            if p[i + 1] > 0:
                q, valore, cassa, costo = compra(px[i])
            else:
                cassa, costo = vendi()
                q, valore = 0.0, 0.0
            sp[i] += costo
        fine = valore + cassa
        xs[i] = fine / inizio - 1
        inizio = fine
    return pd.Series(xs, index=ix), pd.Series(sp, index=ix), pd.Series(inv, index=ix)


def prepara():
    y = spy_giorni()
    sedute = y.index[y.index >= "2016-01-01"]
    real, b, mezze = realizzate(y, sedute)
    S, mancanti = segnali(y, real)
    ix = y.index[y.index >= PRIMO]
    c = pd.Series(np.asarray(contanti_giornalieri(ix)), index=ix).fillna(0.0)
    return y, ix, c, S, b, mezze, mancanti, sedute


def annuo(x):
    return float((1 + x).prod() ** (252 / len(x)) - 1)


def discesa(x):
    v = (1 + x).cumprod()
    return float((v / v.cummax().clip(lower=1) - 1).min())


def composti(x):
    return {int(a): float((1 + v).prod() - 1) for a, v in x.groupby(x.index.year)}


def mesi(x):
    m = [float((1 + v).prod() - 1) for _, v in x.groupby(x.index.to_period("M")) if len(v) >= 10]
    return 100 * float(np.mean([v > 0 for v in m])), len(m)


def parita():
    y, ix, c, S, b, mezze, mancanti, sedute = prepara()
    d = P34.carica()
    spy = d["spy"]
    ret = spy.pct_change()
    cal = pd.Series(spy.index.to_series().diff().dt.days.fillna(1).values, index=spy.index)
    s = S["originale"].reindex(spy.index)
    mia = P34.simula(s.shift(2), ret, cal)
    salvata = pd.read_csv(QUI.parent / "prova_034" / "risultati" / "serie_nette.csv.gz", index_col=0, parse_dates=True)["B premio|R=10|positivo|lungo_o_fuori"].dropna()
    com = salvata.index.intersection(mia.dropna().index)
    scarto = float(np.abs(mia.reindex(com) - salvata.reindex(com)).max())
    p = posizioni(S, ix)["originale"]
    x, _, _ = conto(p, y, c, intere=False, spese=False)
    scarto_b = float(np.abs(x - p * y["Adj Close"].pct_change().reindex(ix)).max())
    out = {"1": {"giorni_comuni": len(com), "giorni_salvati": len(salvata), "differenza_massima": scarto, "passa": bool(scarto <= 1e-6 and len(com) >= len(salvata) - 1)},
           "1b": {"differenza_massima": scarto_b, "passa": bool(scarto_b <= 1e-10)}}
    mancano = [str(g.date()) for g in sedute if g not in b.index]
    ultimo = b.ultimo.pct_change()
    vero = y["Adj Close"].pct_change().reindex(b.index)
    diff = (ultimo - vero).dropna()
    grezza = y.Close.reindex(b.index)
    out["2"] = {"sedute": len(sedute), "con_barre": len(b), "mancanti": mancano, "mezze_sedute": sorted(str(g.date()) for g in mezze),
                "barre_mediane": float(b.barre.median()), "sedute_con_meno_di_200_barre": {str(g.date()): int(n) for g, n in b.barre[b.barre < 200].items()},
                "giorni_oltre_0,3%": int((diff.abs() > .003).sum()), "i_giorni": {str(g.date()): round(float(v), 5) for g, v in diff[diff.abs() > .003].items()},
                "mediana_ultimo_su_chiusura_grezza": float((b.ultimo / grezza).median()), "passa": bool(len(mancano) <= 3)}
    massimi = {"SPY": str(y.index.max().date()), "barre": str(b.index.max().date()), "VIX": str(vix_di(y.index).last_valid_index().date()), "contanti": str(c.index.max().date())}
    out["3"] = {"ultimo_giorno_letto": massimi, "passa": bool(all(v <= "2024-12-31" for v in massimi.values()))}
    out["vix_mancanti"] = mancanti
    (QUI / "parita.json").write_text(json.dumps(out, indent=1))
    for k in ("1", "1b"):
        print("parita'", k, out[k])
    o = out["2"]
    print("parita' 2", o["passa"], "sedute", o["sedute"], "con barre", o["con_barre"], "mancanti", o["mancanti"], "mezze", len(o["mezze_sedute"]),
          "oltre 0,3%:", o["giorni_oltre_0,3%"], "sotto 200 barre:", len(o["sedute_con_meno_di_200_barre"]))
    print("parita' 3", out["3"], "vix mancanti", mancanti)


def prob(x, sharpe_base, sharpe_diff, diff):
    """(a) Sharpe di x (gia' oltre i contanti) sopra sharpe_base; (b) serie differenza con lo sconto per 3 versioni."""
    r = E.esame(x, sharpe_versioni=sharpe_diff, n_versioni=3)
    m = r["misure"]
    n = min(r["in_vigore"]["giorni_efficaci"], m["giorni"])
    rd = E.esame(diff, sharpe_versioni=sharpe_diff, n_versioni=3)
    return {"sharpe": m["sharpe"], "sharpe_confronto": sharpe_base, "prob_sharpe_sopra": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=sharpe_base),
            "sharpe_differenza": rd["misure"]["sharpe"], "prob_differenza_con_sconto": rd["esame"]["sconto"]["probabilita"]}


def prova():
    assert all(json.loads((QUI / "parita.json").read_text())[k]["passa"] for k in ("1", "1b", "2", "3")), "parita' non passate"
    y, ix, c, S, b, mezze, mancanti, sedute = prepara()
    P = posizioni(S, ix)
    P2 = posizioni(S, ix, 3)
    spy = y["Adj Close"].pct_change().reindex(ix)
    nomi = (*V, "originale")
    righe, dett = {}, {}
    for k in nomi:
        for tag, kw, pos in (("zero", {}, P[k]), ("rende", {"cassa_rende": True}, P[k]), ("zero+0,02%", {"extra": 2e-4}, P[k]),
                             ("rende+0,02%", {"extra": 2e-4, "cassa_rende": True}, P[k]), ("zero t+2", {}, P2[k])):
            x, sp, inv = conto(pos, y, c, **kw)
            righe[f"{k}|{tag}"] = x
            dett[f"{k}|{tag}"] = (sp, inv, pos)
    righe["SPY"] = spy
    pd.DataFrame({**righe, "contanti": c, **{f"pos_{k}": P[k] for k in nomi}}).to_csv(QUI / "serie.csv.gz")
    T = {}
    for nome, x in righe.items():
        anni, oltre, cc = composti(x), composti(x - c), composti(c)
        t = {"annuo": 100 * annuo(x), "discesa": 100 * discesa(x), "sharpe_oltre_contanti": E.sharpe(x - c), "mesi_su_100": mesi(x)[0], "mesi": mesi(x)[1],
             "giorno_peggiore": 100 * float(x.min()), "finale_dollari": float(K * (1 + x).prod()),
             "anni_conto_in_perdita": " ".join(str(a) for a in anni if anni[a] <= 0),
             "anni_in_perdita_oltre_interessi": " ".join(str(a) for a in anni if oltre[a] <= 0 or anni[a] - cc[a] <= 0 or (x - c)[x.index.year == a].sum() <= 0)}
        if nome in dett:
            sp, inv, pos = dett[nome]
            anni_n = len(x) / 252
            t.update(giorni_dentro_su_100=100 * float(pos.mean()), cambi_anno=float((pos.diff().abs() > 0).sum() / anni_n), spese_dollari_anno=float(sp.sum() / anni_n),
                     investito_quando_dentro=float(inv[pos > 0].mean()))
        t.update({str(a): 100 * v for a, v in anni.items()})
        T[nome] = t
    pd.DataFrame(T).T.to_csv(QUI / "tabella.csv")

    sh = [E.sharpe(righe[f"{v}|rende"] - c) for v in V]
    esami = {}
    for k in (*V, "originale"):
        x = righe[f"{k}|rende"]
        r = E.esame(x, confronto=spy, contanti=c, sharpe_versioni=sh, n_versioni=3)
        j = giudizio(r)
        m = r["misure"]
        n = min(r["in_vigore"]["giorni_efficaci"], m["giorni"])
        a, bb, bc = composti(x - c), composti(x), composti(c)
        esami[k] = {"misure": m, "giorni": m["giorni"], "giorni_efficaci": r["in_vigore"]["giorni_efficaci"], "t_dell_esame": r["in_vigore"]["t_robusto"],
                    "t_giorni_veri": m["sharpe"] * (n / 252) ** .5, "probabilita_senza_sconto_giorni_veri": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"]),
                    "sconto": r["esame"]["sconto"], "prob_battere_spy": E.prob_non_fortuna(m["sharpe"], n, m["asimmetria"], m["curtosi"], soglia_annua=r["confronto_spy"]["misure"]["sharpe"]),
                    "giudizio": j, "anni_composto_in_perdita": sorted(k_ for k_ in a if a[k_] <= 0 or bb[k_] - bc[k_] <= 0)}
    (QUI / "esami.json").write_text(json.dumps(esami, indent=1, default=float))

    contro = {}
    for tag in ("rende", "zero"):
        X = {k: righe[f"{k}|{tag}"] for k in nomi}
        do = {v: X[v] - X["originale"] for v in V}
        ds = {v: X[v] - spy for v in V}
        for v in V:
            contro[f"{v}|{tag}|originale"] = prob(X[v] - c, E.sharpe(X["originale"] - c), [E.sharpe(a) for a in do.values()], do[v])
            contro[f"{v}|{tag}|SPY"] = prob(X[v] - c, E.sharpe(spy - c), [E.sharpe(a) for a in ds.values()], ds[v])
    (QUI / "contro.json").write_text(json.dumps(contro, indent=1, default=float))

    v0, o = righe["V0|zero"], righe["originale|zero"]
    vant = {a: composti(v0)[a] - composti(o)[a] for a in composti(v0)}
    top = max(vant, key=vant.get)
    senza = ix.year != top
    e0 = esami["V0"]
    ok = lambda tag: all(contro[f"V0|{tag}|{q}"][n] >= .8 for q in ("originale", "SPY") for n in ("prob_sharpe_sopra", "prob_differenza_con_sconto"))
    cond = {
        "1": {"passa": bool(annuo(v0) > annuo(spy) and discesa(v0) >= discesa(spy)), "V0": annuo(v0), "SPY": annuo(spy), "discesa_V0": discesa(v0), "discesa_SPY": discesa(spy)},
        "2": {"passa": bool(annuo(v0) > annuo(o) and E.sharpe(v0 - c) > E.sharpe(o - c) and discesa(v0) >= discesa(o) - .01), "V0": annuo(v0), "originale": annuo(o),
              "sharpe_V0": E.sharpe(v0 - c), "sharpe_originale": E.sharpe(o - c), "discesa_V0": discesa(v0), "discesa_originale": discesa(o)},
        "3": {"passa": bool(ok("rende")), "passa_con_soldi_fermi_a_zero": bool(ok("zero")), "originale": contro["V0|rende|originale"], "SPY": contro["V0|rende|SPY"]},
        "4": {"passa": bool(e0["giudizio"]["passa"] and not e0["anni_composto_in_perdita"] and e0["t_giorni_veri"] >= 3), "scritta": e0["giudizio"]["scritta"],
              "anni_composto": e0["anni_composto_in_perdita"], "t": e0["t_giorni_veri"], "probabilita_con_sconto": e0["sconto"]["probabilita"]},
        "6": {"passa": bool(annuo(v0[senza]) > annuo(o[senza])), "anno_tolto": top, "vantaggio_di_quell_anno": vant[top], "V0": annuo(v0[senza]), "originale": annuo(o[senza]), "vantaggi": vant},
    }
    (QUI / "condizioni.json").write_text(json.dumps(cond, indent=1, default=float))

    diversi = {}
    for v in V:
        for nome, quando in (("dentro_solo_la_versione", (P[v] == 1) & (P["originale"] == 0)), ("dentro_solo_l_originale", (P[v] == 0) & (P["originale"] == 1))):
            r = spy[quando]
            diversi[f"{v}|{nome}"] = {"giorni": int(quando.sum()), "media_spy_per_giorno_%": 100 * float(r.mean()), "somma_spy_%": 100 * float(r.sum()),
                                      "composto_spy_%": 100 * float((1 + r).prod() - 1), "per_anno_somma_%": {int(a): round(100 * float(s.sum()), 2) for a, s in r.groupby(r.index.year)}}
    (QUI / "diversi.json").write_text(json.dumps(diversi, indent=1))

    ora = datetime.now(timezone.utc).isoformat(timespec="seconds")
    R = []
    for nome, x in righe.items():
        if nome == "SPY":
            continue
        k, tag = nome.split("|")
        par = {"versione": k, "lettura": tag, "conto": K, "asta_per_azione": AZIONE, "sec": SEC, "finra": FINRA, "primo_giorno": str(PRIMO.date()), "fine": str(FINE.date())}
        esito = "originale rifatto" if k == "originale" else ("fissata, decide" if k == "V0" and tag in ("zero", "rende") else "accanto")
        R.append(dict(ora_utc=ora, prova=361, variante=k, lettura=tag, parametri=json.dumps(par), impronta=hashlib.sha256(json.dumps(par, sort_keys=True).encode()).hexdigest()[:12],
                      scala="giorni di borsa, segnale a chiusura t, asta di chiusura t+1", commit="non letto", seme="nessuno", giorni=len(x),
                      annuo_composto=round(annuo(x), 4), discesa=round(discesa(x), 4), sharpe_oltre_contanti=round(E.sharpe(x - c), 3), esito=esito))
    pd.DataFrame(R).to_csv(QUI / "varianti.csv", index=False)

    # V2 sul periodo lungo, solo informazione
    ixl = y.index[(y.index >= "2008-01-02")]
    cl = pd.Series(np.asarray(contanti_giornalieri(ixl)), index=ixl).fillna(0.0)
    spyl = y["Adj Close"].pct_change().reindex(ixl)
    lungo = {"SPY": {"annuo": 100 * annuo(spyl), "discesa": 100 * discesa(spyl), "sharpe": E.sharpe(spyl - cl)}}
    for k in ("originale", "V2"):
        pos = S[k].shift(2).reindex(ixl).fillna(0.0)
        for tag, kw in (("zero", {}), ("rende", {"cassa_rende": True})):
            x, _, _ = conto(pos, y, cl, **kw)
            lungo[f"{k}|{tag}"] = {"annuo": 100 * annuo(x), "discesa": 100 * discesa(x), "sharpe": E.sharpe(x - cl),
                                   "anni_conto_in_perdita": [a for a, v in composti(x).items() if v <= 0]}
    (QUI / "lungo.json").write_text(json.dumps(lungo, indent=1))
    print("giorni", len(ix), ix[0].date(), ix[-1].date())
    for k, v in cond.items():
        print("condizione", k, v["passa"])


def scorri():
    y, ix, c, S, *_ = prepara()
    p = posizioni(S, ix)["V0"]
    soglia = annuo(conto(p, y, c)[0])
    px0 = float(y.Close.shift(1).reindex(ix).iloc[0])
    rng = np.random.default_rng(361)
    R = []
    for i in range(1000):
        k = int(rng.integers(60, len(p) - 60 + 1))
        x = conto(pd.Series(np.roll(p.to_numpy(), k), index=ix), y, c, prima=px0)[0]
        R.append(dict(giro=i, passo=k, annuo=annuo(x), discesa=discesa(x)))
    R = pd.DataFrame(R)
    R.to_csv(QUI / "scorrimenti.csv", index=False)
    n = int((R.annuo >= soglia).sum())
    (QUI / "condizione5.json").write_text(json.dumps({"passa": n <= 50, "pari_o_sopra": n, "mediana": float(R.annuo.median()), "massimo": float(R.annuo.max()), "V0": soglia}, indent=1))
    print("condizione 5: pari o sopra", n, "su 1000; mediana", round(100 * R.annuo.median(), 2), "massimo", round(100 * R.annuo.max(), 2), "V0", round(100 * soglia, 2))


if __name__ == "__main__":
    {"parita": parita, "prova": prova, "scorri": scorri}[sys.argv[1]]()
