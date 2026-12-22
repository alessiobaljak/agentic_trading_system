"""Prova 140: la 13 rifatta con l'elenco completo (REGOLE.md, AMBIGUITA.md). V1 decide; D1 e D2 sono diagnosi.
Codice della 13 e della 6 invariato: cambia solo cio' che p6.carica restituisce (barre e universo).
Uso: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_140.prova sviluppo|chiuso"""
import datetime
import hashlib
import json
import math
import sys
import traceback

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg, contanti as ct, dati_comuni as dc
from stock.ricerca.prova_001.esame import esame, misure, sharpe
from stock.ricerca.prova_006 import prova as p6
from stock.ricerca.prova_013 import prova as p13
from stock.ricerca.vault import controlla_serie, taglia
from stock.ricerca.prova_140 import comune as co

RIS = co.QUI / "risultati"
VARIANTI = ("riferimento", "V1", "D1", "D2")
CARICA_13 = p6.carica


def quotate(periodo, b):
    """colonna aggiunta -> True se la stessa societa' ha scambi fra il 27/11 e l'11/12/2026."""
    z = pd.read_pickle(co.QUI / "dati_chiuso" / "pulito.pkl")
    c = z["barre"][["seg", "p", "c_r", "dollari"]].assign(data=z["cal"][z["barre"]["p"].to_numpy()])
    fine = c.groupby("seg")["data"].max()
    x = b[["col", "data", "c_r"]].merge(c[["seg", "data", "c_r"]], on=["data", "c_r"])
    n = x.groupby(["col", "seg"]).size().reset_index(name="n")
    lung = b.groupby("col").size()
    n = n[n["n"] >= np.minimum(20, 0.8 * n["col"].map(lung))]
    viva = n.assign(viva=n["seg"].map(fine) >= pd.Timestamp("2026-11-27")).groupby("col")["viva"].max()
    senza = sorted(set(b["col"]) - set(viva.index))
    return {**viva.astype(bool).to_dict(), **{k: False for k in senza}}, senza


def pannello(periodo, b, u):
    """Come p6.carica, con le barre dei titoli aggiunti accanto a quelle della 13."""
    d = dc.giornalieri_universo(500)
    n = b[b["col"].isin(set(u["simbolo"]))]
    n = pd.DataFrame({"simbolo": n["col"], "ora": n["data"], "Open": n["o_a"], "Close": n["c_a"], "Volume": n["v_a"]})
    d = pd.concat([d[["simbolo", "ora", "Open", "Close", "Volume"]], n], ignore_index=True)
    controlla_serie(d.set_index("ora"), prova=13)
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    spy.index = spy.index.tz_localize(None).normalize()
    spy = taglia(spy)
    P = {c: d.pivot(index="ora", columns="simbolo", values=c).reindex(spy.index).sort_index(axis=1) for c in ("Open", "Close", "Volume")}
    return P, spy, u


def scomposta(notte, elig, scambi, tassi):
    """Stessa scelta di p13.serie_notte, divisa fra colonne aggiunte e vecchie; elenco delle posizioni sugli aggiunti."""
    cal = notte.index
    sg = notte.rolling(p13.W, min_periods=math.ceil(0.9 * p13.W)).mean().to_numpy()
    nt, el, sc = notte.to_numpy(), elig.to_numpy(), scambi.to_numpy()
    nuova = np.array(["~" in c for c in notte.columns])
    tot, agg, quanti, pos = {}, {}, {}, []
    for i in range(len(cal) - 1):
        ok = el[i] & ~np.isnan(sg[i])
        if ok.sum() < 100:
            continue
        idx = np.flatnonzero(ok); s = sg[i][idx]
        j = np.concatenate([idx[np.argsort(-s, kind="stable")[:p13.N_LATO]], idx[np.argsort(s, kind="stable")[:p13.N_LATO]]])
        lato = np.repeat([1, -1], p13.N_LATO)
        el_idx = np.flatnonzero(el[i]); v = sc[i][el_idx]
        top = set(el_idx[np.argsort(-np.nan_to_num(v, nan=-1), kind="stable")[:100]])
        g = (cal[i + 1] - cal[i]).days
        contrib = p13.PESO * lato * np.nan_to_num(nt[i + 1][j])
        contrib -= p13.PESO * np.array([sum(tassi["top100" if k in top else "altre"]) for k in j])
        contrib -= np.where(lato > 0, p13.SEC / p13.N_LATO, p13.PRESTITO * g * 0.5 / p13.N_LATO)
        tot[cal[i + 1]] = contrib.sum(); agg[cal[i + 1]] = contrib[nuova[j]].sum(); quanti[cal[i + 1]] = int(nuova[j].sum())
        for k in np.flatnonzero(nuova[j]):
            pos.append((cal[i + 1], notte.columns[j[k]], int(lato[k]), float(nt[i + 1][j[k]]), float(contrib[k])))
    return (pd.Series(tot), pd.Series(agg), pd.Series(quanti),
            pd.DataFrame(pos, columns=["giorno", "col", "lato", "notte", "contributo"]))


def registra(periodo, variante, par, esito, m=None, note=""):
    f = co.QUI / "varianti.csv"
    p = json.dumps(par, sort_keys=True, ensure_ascii=False)
    r = {"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 140, "variante": variante,
         "periodo": periodo, "parametri": p, "impronta": hashlib.sha256(p.encode()).hexdigest()[:12], "scala": "giornaliera (notte)",
         "commit": "non letto (storia di git chiusa su stock/)", "seme": 13, "giorni": "", "annuo_conto": "", "discesa_max": "",
         "sharpe_oltre_contanti": "", "t_robusto": "", "esito": esito, "note": note, **(m or {})}
    pd.DataFrame([r]).to_csv(f, mode="a", header=not f.exists(), index=False)


def misura(x, spy_cc, c):
    """x = serie della 13 (gia' oltre i contanti) sui giorni giudicati."""
    conto = x + c.reindex(x.index)
    spy = spy_cc.reindex(x.index)
    es = esame(x)
    eq = (1 + conto).cumprod(); eqs = (1 + spy).cumprod()
    anni = lambda s: {int(a): float((1 + g).prod() - 1) for a, g in s.groupby(s.index.year)}
    se = spy - c.reindex(x.index)
    return {"giorni": len(x), "primo": str(x.index[0].date()), "ultimo": str(x.index[-1].date()),
            "annuo_conto": float(eq.iloc[-1] ** (252 / len(x)) - 1), "discesa_max": float((eq / eq.cummax() - 1).min()),
            "sharpe_oltre_contanti": sharpe(x), "t_robusto": float(es["in_vigore"]["t_robusto"]),
            "annuo_oltre_contanti": misure(x)["annuo_composto"], "discesa_oltre_contanti": misure(x)["discesa_max"],
            "anni_conto": anni(conto), "anni_oltre_contanti": anni(x),
            "spy": {"sharpe_oltre_contanti": sharpe(se), "annuo": float(eqs.iloc[-1] ** (252 / len(x)) - 1),
                    "discesa_max": float((eqs / eqs.cummax() - 1).min()), "t_robusto": float(esame(se)["in_vigore"]["t_robusto"]),
                    "anni": anni(spy)}}


def main(periodo):
    if periodo == "chiuso":
        cg.attiva()                       # il periodo e' gia' aperto per la 13: non si segna nulla
    b, s = co.aggiunti(periodo)
    viva, senza = quotate(periodo, b)
    tassi = p13.tassi_da_costi()["1 C_posizioni"]
    contanti = (cg.contanti if periodo == "chiuso" else ct.contanti_giornalieri)
    serie, ris, mesi = {}, {}, None
    base = co.universo(periodo, co.righe_mensili(s.iloc[:0]))
    for nome in VARIANTI:
        try:
            if nome == "riferimento":
                sel = s.iloc[:0]
            elif nome == "V1":
                sel = s
            else:
                sel = s[s["col"].map(viva).astype(bool) == (nome == "D2")]
            u = co.universo(periodo, co.righe_mensili(sel))
            p6.carica = lambda u=u: pannello(periodo, b, u)
            P, spy, notte, elig, scambi, cal, sg, el, sc = p13.segnale_e_gruppi()
            p6.carica = CARICA_13
            z, saltati = p13.serie_notte(tassi, notte, elig, scambi)
            x = z["netto"]
            controlla_serie(x, prova=13)
            spy_cc = spy["Close"].pct_change()
            tot, agg, quanti, pos = scomposta(notte, elig, scambi, tassi)
            assert np.allclose(tot.reindex(x.index), x, atol=1e-12)
            if periodo == "chiuso":
                x = x[(x.index >= cg.INIZIO) & (x.index <= cg.FINE)]
            else:
                serie["spy"] = spy_cc.reindex(x.index); serie["contanti"] = contanti(x.index)
            m = misura(x, spy_cc, contanti(x.index))
            if periodo == "chiuso":
                serie["spy"] = spy_cc.reindex(x.index); serie["contanti"] = contanti(x.index)
            a = agg.reindex(x.index).fillna(0.0)
            m["aggiunti"] = {"somma_annua_dai_titoli_aggiunti": float(a.mean() * 252), "somma_annua_totale": float(x.mean() * 252),
                             "posizioni_medie_su_100": float(quanti.reindex(x.index).mean()),
                             "per_anno": {int(k): float(v) for k, v in a.groupby(a.index.year).sum().items()}}
            m["saltati"] = saltati
            serie[nome] = x
            ris[nome] = m
            if nome != "riferimento":
                pos = pos[pos["giorno"].isin(x.index)]
                pos.to_csv(RIS / f"posizioni_aggiunti_{nome}_{periodo}.csv.gz", index=False)
            # quanti titoli cambiano
            righe = []
            for mese, g in u.groupby("mese"):
                prima = set(base.loc[base["mese"] == mese, "simbolo"]); ora = set(g["simbolo"])
                if periodo == "chiuso" and mese < cg.INIZIO.replace(day=1):
                    continue
                nuovi = ora - prima
                righe.append({"mese": str(mese.date())[:7], "titoli": len(ora), "aggiunti": len(nuovi), "tolti": len(prima - ora),
                              "aggiunti_uscite": sum(not viva[c] for c in nuovi), "aggiunti_quotate": sum(viva[c] for c in nuovi)})
            r = pd.DataFrame(righe)
            r.to_csv(RIS / f"cambi_{nome}_{periodo}.csv", index=False)
            if nome == "V1":
                u.to_csv(RIS / f"universo_V1_{periodo}.csv.gz", index=False)
            m["cambi"] = {"media_al_mese": float(r["aggiunti"].mean()), "minimo": int(r["aggiunti"].min()), "massimo": int(r["aggiunti"].max()),
                          "per_anno": {k: float(v) for k, v in r.groupby(r["mese"].str[:4])["aggiunti"].mean().items()},
                          "di_cui_uscite": float(r["aggiunti_uscite"].mean()), "di_cui_quotate": float(r["aggiunti_quotate"].mean())}
            batte = m["sharpe_oltre_contanti"] > m["spy"]["sharpe_oltre_contanti"] and m["annuo_conto"] > 0 and m["annuo_oltre_contanti"] > 0
            registra(periodo, nome, {"W": p13.W, "universo": 500, "tassi": tassi}, "batte lo SPY" if batte else "non batte lo SPY",
                     {k: round(m[k], 4) if isinstance(m[k], float) else m[k]
                      for k in ("giorni", "annuo_conto", "discesa_max", "sharpe_oltre_contanti", "t_robusto")},
                     note=f"SPY {m['spy']['sharpe_oltre_contanti']:.3f}; aggiunti al mese {m['cambi']['media_al_mese']:.1f}")
            print(f"{periodo} {nome}: annuo {m['annuo_conto']*100:.1f}% disc {m['discesa_max']*100:.1f}% Sh {m['sharpe_oltre_contanti']:.2f} "
                  f"t {m['t_robusto']:.2f} SPY {m['spy']['sharpe_oltre_contanti']:.2f} cambi {m['cambi']['media_al_mese']:.1f}")
        except Exception as ex:
            p6.carica = CARICA_13
            traceback.print_exc()
            registra(periodo, nome, {"W": p13.W}, "FALLITA: " + repr(ex))
    ris["_senza_abbinamento_quotate"] = len(senza)
    json.dump(ris, open(RIS / f"risultati_{periodo}.json", "w"), indent=1, default=str)
    pd.DataFrame(serie).to_csv(RIS / f"rendimenti_{periodo}.csv", index_label="giorno")
    if periodo == "chiuso":
        a = pd.read_csv(RIS / "rendimenti_sviluppo.csv", index_col=0, parse_dates=True)
        pd.concat([a, pd.DataFrame(serie)]).to_csv(RIS / "rendimenti_giornalieri.csv", index_label="giorno")


if __name__ == "__main__":
    main(sys.argv[1])
