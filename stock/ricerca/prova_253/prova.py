"""Prova 253: il conto delle tre versioni, il segnale rimescolato e l'esame. Uso: python3 -m stock.ricerca.prova_253.prova"""
import datetime as dt
import hashlib
import json
import math
import warnings

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_253.finestre import giorni, sedute_spy
from stock.ricerca.prova_253.scarica import DATI, QUI, date
from stock.ricerca.rettifiche import correggi

CAPITALE, QUOTA, SEME, GIRI = 10000.0, 0.30, 253, 100
ASTA, SEC, FINRA, FINRA_MAX = 0.0043, 20.60e-6, 0.000166, 8.30
SCARTO_ENTRANTI, SCARTO_FONDI = 0.0005, 0.0002
TASSO, PRESTITO = 0.0675, 0.03
VERSIONI = {"V1": dict(corto=True, spy=1.0, entrata="classifica+2"), "V2": dict(corto=False, spy=0.7, entrata="classifica+2"),
            "V3": dict(corto=True, spy=1.0, entrata="ricostituzione-10")}


def costo(valore, grezzo, vendita, asta, scarto, scarto_in_asta=False):
    """Costo in dollari di un ordine: in asta 0,0043 $ per azione; senza prezzo d'asta lo scarto; sulle vendite tasse SEC e FINRA."""
    valore, grezzo = np.abs(valore), np.asarray(grezzo, float)
    n = valore / grezzo
    c = np.where(asta, ASTA * n + (scarto * valore if scarto_in_asta else 0.0), scarto * valore)
    if vendita:
        c = c + SEC * valore + np.minimum(FINRA * n, FINRA_MAX) * (valore > 0)
    return float(np.sum(c))


def fondo_yahoo(nome, adj):
    d = pd.read_csv(DATI.parent / nome, parse_dates=["Date"]).set_index("Date")
    return d[d.index <= "2024-12-31"].rename(columns={adj: "adj", "Close": "grezzo", "Open": "apre"})[["adj", "grezzo", "apre"]]


def carica_anno(anno, G, T):
    f = pd.read_parquet(DATI / f"fascia_{anno}.parquet").reset_index(drop=True)
    b = pd.read_parquet(DATI / f"corrette_{anno}.parquet")
    g = pd.read_parquet(DATI / f"grezze_{anno}.parquet")
    a = pd.read_parquet(DATI / f"aste_{anno}.parquet").drop_duplicates(["sim", "g"])
    d = G.classifica[anno]
    e1, e3, r = giorni(anno, G, T)
    giorni_f = T[(T >= d - pd.Timedelta(days=5)) & (T <= r)]
    C = b.pivot(index="g", columns="sim", values="c").reindex(index=giorni_f, columns=f.sim)
    O = b.pivot(index="g", columns="sim", values="o").reindex(index=giorni_f, columns=f.sim)
    C, O = correggi(C, O)
    Rw = g[g.sim.isin(set(f.sim))].drop_duplicates(["sim", "g"]).pivot(index="g", columns="sim", values="c").reindex(index=giorni_f, columns=f.sim)
    ap = a.pivot(index="g", columns="sim", values="ap").reindex(index=[e1, e3, r], columns=list(f.sim) + ["SPY", "IWM"])
    ch = a.pivot(index="g", columns="sim", values="ch").reindex(index=[e1, e3, r], columns=list(f.sim) + ["SPY", "IWM"])
    k = (C / Rw).astype(float)
    return dict(f=f, C=C.astype(float), O=O.astype(float), Rw=Rw.astype(float), k=k, ap=ap.astype(float), ch=ch.astype(float), e1=e1, e3=e3, r=r,
                pos={s: i for i, s in enumerate(f.sim)})


def prezzi(D, entrata):
    """Prezzo d'entrata e d'uscita (corretti), grezzi e segno «d'asta» di ogni candidato; e le chiusure giornaliere nella finestra."""
    giorno = D["e1"] if entrata == "classifica+2" else D["e3"]
    r = D["r"]
    k_e, k_r = D["k"].loc[giorno], D["k"].loc[r]
    ap = D["ap"].loc[giorno].reindex(k_e.index)
    asta_e = ap.notna() & k_e.notna()
    p_e = (ap * k_e).where(asta_e, D["O"].loc[giorno])
    g_e = ap.where(asta_e, D["Rw"].loc[giorno] * D["O"].loc[giorno] / D["C"].loc[giorno])
    dal = D["C"].loc[giorno:r]
    marchi = dal.ffill()
    ch = D["ch"].loc[r].reindex(k_r.index)
    asta_r = ch.notna() & k_r.notna()
    p_r = (ch * k_r).where(asta_r, marchi.loc[r])
    g_r = ch.where(asta_r, D["Rw"].loc[giorno:r].ffill().loc[r])
    marchi = marchi.fillna(p_e)
    ok = (p_e > 0) & (g_e > 0)
    p_r = p_r.where(p_r > 0, p_e)
    g_r = g_r.where(g_r > 0, g_e)
    return dict(giorno=giorno, p_e=p_e, g_e=g_e, asta_e=asta_e, p_r=p_r, g_r=g_r, asta_r=asta_r, marchi=marchi, ok=ok)


def simula(anni, scelte, T, spy, iwm, v, prestito=PRESTITO, compensa=False, scarto_in_asta=False, G=None):
    """Conto in dollari, giorno per giorno. scelte[anno] = simboli da comprare. Rende rendimenti giornalieri, dettaglio degli eventi, margine minimo."""
    cfg = VERSIONI[v]
    giorni_t = T[(T >= "2016-01-04") & (T <= "2024-12-31")]
    prima = T[T < "2016-01-04"][-1]
    q_spy = CAPITALE / spy.adj[prima]
    cassa = -costo(CAPITALE, spy.grezzo[prima], False, True, SCARTO_FONDI, scarto_in_asta)
    ev = {}
    for anno, s in scelte.items():
        P = anni[anno]["prezzi"][cfg["entrata"]]
        idx = np.array([anni[anno]["pos"][x] for x in s])
        idx = idx[P["ok"].to_numpy()[idx]]
        ev[P["giorno"]] = (anno, idx, P, anni[anno]["r"])
    aperto = None
    eq_prec, lungo_prec, corto_prec, t_prec = CAPITALE + cassa, CAPITALE, 0.0, prima
    out, eventi, margine = [], [], np.inf
    base_prec = CAPITALE
    for t in giorni_t:
        cal = (t - t_prec).days
        debito = max(0.0, lungo_prec - eq_prec - (corto_prec if compensa else 0.0))
        interessi = debito * TASSO * cal / 360.0
        pres = corto_prec * prestito * cal / 360.0
        cassa -= interessi + pres
        if aperto is not None:
            aperto["interessi"] += interessi
            aperto["prestito"] += pres
        ka = spy.adj[t] / spy.grezzo[t]
        if t in ev:
            anno, idx, P, r = ev[t]
            A = anni[anno]
            ap_spy, ap_iwm = A["ap"].at[t, "SPY"], A["ap"].at[t, "IWM"]
            as_spy, as_iwm = bool(ap_spy > 0), bool(ap_iwm > 0)
            g_spy = ap_spy if as_spy else spy.apre[t]
            g_iwm = ap_iwm if as_iwm else iwm.apre[t]
            p_spy, p_iwm = g_spy * ka, g_iwm * iwm.adj[t] / iwm.grezzo[t]
            eq = cassa + q_spy * p_spy
            d_spy = cfg["spy"] * eq - q_spy * p_spy
            c_spy = costo(d_spy, g_spy, d_spy < 0, as_spy, SCARTO_FONDI, scarto_in_asta)
            q_spy += d_spy / p_spy
            cassa -= d_spy + c_spy
            n = len(idx)
            val = QUOTA * eq / n
            p_e, g_e, as_e = P["p_e"].to_numpy()[idx], P["g_e"].to_numpy()[idx], P["asta_e"].to_numpy()[idx]
            c_l = costo(np.full(n, val), g_e, False, as_e, SCARTO_ENTRANTI, scarto_in_asta)
            cassa -= val * n + c_l
            az_iwm, q_iwm, c_s = 0, 0.0, 0.0
            if cfg["corto"]:
                az_iwm = int(math.floor(QUOTA * eq / g_iwm))
                v_iwm = az_iwm * g_iwm
                q_iwm = v_iwm / p_iwm
                c_s = costo(v_iwm, g_iwm, True, as_iwm, SCARTO_FONDI, scarto_in_asta)
                cassa += v_iwm - c_s
            aperto = dict(anno=anno, idx=idx, P=P, r=r, q=val / p_e, q_iwm=q_iwm, az_iwm=az_iwm, p_iwm=p_iwm, interessi=0.0, prestito=0.0, costi=c_spy + c_l + c_s, n=n, eq=eq,
                          non_intere=int((g_e > val).sum()), valore_nome=val, senza_asta=int((~as_e).sum()))
        lungo = corto = 0.0
        if aperto is not None and t == aperto["r"]:
            P, idx, A = aperto["P"], aperto["idx"], anni[aperto["anno"]]
            v_l = aperto["q"] * P["p_r"].to_numpy()[idx]
            c_l = costo(v_l, P["g_r"].to_numpy()[idx], True, P["asta_r"].to_numpy()[idx], SCARTO_ENTRANTI, scarto_in_asta)
            cassa += v_l.sum() - c_l
            r_iwm = np.nan
            c_s = 0.0
            if cfg["corto"]:
                ch_iwm = A["ch"].at[t, "IWM"]
                as_iwm = bool(ch_iwm > 0)
                g_iwm = ch_iwm if as_iwm else iwm.grezzo[t]
                p_iwm = g_iwm * iwm.adj[t] / iwm.grezzo[t]
                v_s = aperto["q_iwm"] * p_iwm
                c_s = costo(v_s, g_iwm, False, as_iwm, SCARTO_FONDI, scarto_in_asta)
                cassa -= v_s + c_s
                r_iwm = p_iwm / aperto["p_iwm"] - 1
            ch_spy = A["ch"].at[t, "SPY"]
            as_spy = bool(ch_spy > 0)
            g_spy = ch_spy if as_spy else spy.grezzo[t]
            p_spy = g_spy * ka
            eq = cassa + q_spy * p_spy
            d_spy = eq - q_spy * p_spy
            c_spy = costo(d_spy, g_spy, d_spy < 0, as_spy, SCARTO_FONDI, scarto_in_asta)
            q_spy += d_spy / p_spy
            cassa -= d_spy + c_spy
            r_i = P["p_r"].to_numpy()[idx] / P["p_e"].to_numpy()[idx] - 1
            eventi.append(dict(anno=aperto["anno"], entrata=f"{P['giorno']:%Y-%m-%d}", uscita=f"{t:%Y-%m-%d}", nomi=aperto["n"], lungo=float(r_i.mean()), iwm=float(r_iwm),
                               lungo_meno_corto=float(r_i.mean() - r_iwm) if cfg["corto"] else np.nan, sul_conto=float((v_l.sum() - QUOTA * aperto["eq"] - (aperto["q_iwm"] and (aperto["q_iwm"] * p_iwm - aperto["q_iwm"] * aperto["p_iwm"]))) / aperto["eq"]),
                               costi=(aperto["costi"] + c_l + c_s + c_spy) / aperto["eq"], interessi=aperto["interessi"] / aperto["eq"], prestito=aperto["prestito"] / aperto["eq"],
                               non_intere=aperto["non_intere"], valore_per_nome=aperto["valore_nome"], azioni_iwm=aperto["az_iwm"], senza_asta_entrata=aperto["senza_asta"],
                               senza_asta_uscita=int((~P["asta_r"].to_numpy()[idx]).sum()), massimo=float(r_i.max()), minimo=float(r_i.min())))
            aperto = None
        elif aperto is not None:
            m = aperto["P"]["marchi"].loc[t].to_numpy()[aperto["idx"]]
            lungo = float((aperto["q"] * m).sum())
            corto = aperto["q_iwm"] * iwm.adj[t]
        v_spy = q_spy * spy.adj[t]
        eq = cassa + v_spy + lungo - corto
        richiesto = 0.30 * v_spy + 0.25 * lungo
        if corto > 0:
            az = aperto["az_iwm"]
            richiesto += max(5.0 * az, 0.30 * corto) if iwm.grezzo[t] >= 5 else max(2.5 * az, corto)
        margine = min(margine, eq / richiesto)
        out.append(eq / base_prec - 1)
        base_prec = eq
        eq_prec, lungo_prec, corto_prec, t_prec = eq, v_spy + lungo, corto, t
    return pd.Series(out, index=giorni_t), pd.DataFrame(eventi), float(margine), float(base_prec)


def criterio1(x, spy_r):
    a, b = np.cumprod(1 + x.to_numpy()), np.cumprod(1 + spy_r.to_numpy())
    dd = lambda e: float((e / np.maximum.accumulate(np.r_[1.0, e])[1:] - 1).min())
    return dict(rend=float(a[-1] - 1), rend_spy=float(b[-1] - 1), discesa=dd(a), discesa_spy=dd(b), passa=bool(a[-1] > b[-1] and dd(a) >= dd(b)))


def main():
    warnings.simplefilter("ignore", DeprecationWarning)
    G, T = date(), sedute_spy()
    spy, iwm = fondo_yahoo("SPY.csv", "Adj Close"), fondo_yahoo("yahoo_IWM.csv", "AdjClose")
    anni, entranti, gia = {}, {}, {}
    for anno in range(2017, 2025):
        D = carica_anno(anno, G, T)
        D["prezzi"] = {e: prezzi(D, e) for e in ("classifica+2", "ricostituzione-10")}
        anni[anno] = D
        f = D["f"]
        entranti[anno] = list(f.sim[(f.stato == "entrante") & (f.dol20 >= 1e6)])
        gia[anno] = np.array(f.sim[(f.stato == "c'era") & (f.dol20 >= 1e6)])
    spy_r = spy.adj.pct_change().reindex(T[(T >= "2016-01-04")]).dropna()
    c = contanti_giornalieri(spy_r.index)

    serie, eventi, info = {}, {}, {}
    for v in VERSIONI:
        x, ev, m, fine = simula(anni, entranti, T, spy, iwm, v)
        serie[v], eventi[v], info[v] = x, ev, dict(margine=m, finale=fine)
    accanto = {"V1 prestito zero": dict(prestito=0.0), "V1 debito compensato": dict(compensa=True), "V1 scarto anche in asta": dict(scarto_in_asta=True),
               "senza nessuna finestra (solo SPY)": None}
    extra = {}
    for n, kw in accanto.items():
        extra[n] = simula(anni, entranti if kw is not None else {}, T, spy, iwm, "V1", **(kw or {}))[0]
    pd.DataFrame({**serie, **extra, "SPY": spy_r, "contanti": c}).to_csv(QUI / "serie_giornaliere.csv")
    pd.concat([e.assign(versione=v) for v, e in eventi.items()]).to_csv(QUI / "eventi.csv", index=False)

    sv = [E.sharpe(serie[v] - c) for v in VERSIONI]
    sd = [E.sharpe(serie[v] - spy_r) for v in VERSIONI]
    ris = {}
    for v in VERSIONI:
        x = serie[v]
        r = E.esame(x, confronto=spy_r, contanti=c, sharpe_versioni=sv, n_versioni=3)
        rd = E.esame(x - spy_r, sharpe_versioni=sd, n_versioni=3)
        n = len(x)
        n_eff = min(r["in_vigore"]["giorni_efficaci"], n)
        m = r["misure"]
        p1 = E.prob_non_fortuna(m["sharpe"], n_eff, m["asimmetria"], m["curtosi"], soglia_annua=r["confronto_spy"]["misure"]["sharpe"])
        composto = {int(a): float((1 + s).prod() - (1 + c[s.index]).prod()) for a, s in x.groupby(x.index.year)}
        contro_spy = {int(a): float((1 + s).prod() - (1 + spy_r[s.index]).prod()) for a, s in x.groupby(x.index.year)}
        ris[v] = dict(esame=r, giudizio=giudizio(r), differenza=rd["esame"]["sconto"]["probabilita"], differenza_senza_sconto=rd["esame"]["sconto"]["probabilita_senza"],
                      p_sharpe=r["confronto_spy"]["probabilita_di_battere_lo_spy"], p_sharpe_giorni_veri=p1, n_eff=r["in_vigore"]["giorni_efficaci"], giorni=n,
                      t=r["in_vigore"]["t_robusto"], t_giorni_veri=m["sharpe"] * math.sqrt(n_eff / 252), composto=composto, contro_spy=contro_spy,
                      criterio1=criterio1(x, spy_r), diff_annua=float((x - spy_r).mean() * 252), **info[v])

    rng = np.random.default_rng(SEME)
    giri = []
    for i in range(GIRI):
        s = {a: list(rng.choice(gia[a], size=len(entranti[a]), replace=False)) for a in entranti}
        x, ev, _, fine = simula(anni, s, T, spy, iwm, "V1")
        k = criterio1(x, spy_r)
        giri.append(dict(giro=i, rend=k["rend"], discesa=k["discesa"], passa=k["passa"], lungo_meno_corto=float(ev.lungo_meno_corto.mean()), sharpe_differenza=E.sharpe(x - spy_r)))
    giri = pd.DataFrame(giri)
    giri.to_csv(QUI / "rimescolato.csv", index=False)

    vero = float(eventi["V1"].lungo_meno_corto.mean())
    riassunto = dict(versioni=ris, sharpe_versioni=sv, sharpe_differenze=sd, rimescolato=dict(passano=int(giri.passa.sum()), giri=GIRI, lungo_meno_corto_vero=vero,
                     quanti_giri_sopra_il_vero=int((giri.lungo_meno_corto >= vero).sum()), media_giri=float(giri.lungo_meno_corto.mean())),
                     entranti={a: len(v) for a, v in entranti.items()}, pool={a: len(v) for a, v in gia.items()},
                     accanto={n: dict(criterio1=criterio1(x, spy_r), diff_annua=float((x - spy_r).mean() * 252)) for n, x in extra.items()})
    (QUI / "riassunto.json").write_text(json.dumps(riassunto, indent=1, default=str))

    ora = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    righe = []
    for v, cfg in VERSIONI.items():
        par = dict(quota=QUOTA, capitale=CAPITALE, scambio_minimo=1e6, posizioni="1001-3000", eventi="2017-2024", **cfg)
        k = ris[v]["criterio1"]
        righe.append(dict(ora_utc=ora, prova=253, variante=v, ruolo="fissata" if v == "V1" else "versione", parametri=json.dumps(par),
                          impronta=hashlib.sha256(json.dumps(par, sort_keys=True).encode()).hexdigest()[:12], scala="giorno", commit="non letto (vincolo dell'incarico)", seme=SEME,
                          giorni=ris[v]["giorni"], eventi=len(eventi[v]), rendimento=round(k["rend"], 4), rendimento_spy=round(k["rend_spy"], 4), discesa=round(k["discesa"], 4),
                          discesa_spy=round(k["discesa_spy"], 4), sharpe_oltre_contanti=round(ris[v]["esame"]["misure"]["sharpe"], 3), t_robusto=round(ris[v]["t"], 2),
                          p_sharpe_sopra_spy=round(ris[v]["p_sharpe"], 3), p_differenza_scontata=round(ris[v]["differenza"], 3), esito=ris[v]["giudizio"]["scritta"], note=""))
    f = QUI / "varianti.csv"
    pd.DataFrame(righe).to_csv(f, mode="a", header=not f.exists(), index=False)

    for v in VERSIONI:
        r, k = ris[v], ris[v]["criterio1"]
        print(v, f"rend {k['rend']:.3f} spy {k['rend_spy']:.3f} dd {k['discesa']:.3f}/{k['discesa_spy']:.3f} sh {r['esame']['misure']['sharpe']:.3f} spy {r['esame']['confronto_spy']['misure']['sharpe']:.3f}",
              f"t {r['t']:.2f}({r['t_giorni_veri']:.2f}) Psh {r['p_sharpe']:.3f}({r['p_sharpe_giorni_veri']:.3f}) Pdiff {r['differenza']:.3f} neff {r['n_eff']}/{r['giorni']}")
        print("  ", r["giudizio"]["scritta"], "| anni composti sotto i contanti", [a for a, q in r["composto"].items() if q <= 0], "| margine", round(r["margine"], 2), "finale", round(r["finale"]))
    print("rimescolato", riassunto["rimescolato"])
    print(eventi["V1"][["anno", "nomi", "lungo", "iwm", "lungo_meno_corto", "non_intere", "azioni_iwm", "senza_asta_entrata", "massimo", "minimo"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
