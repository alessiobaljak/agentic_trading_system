"""Revisione della prova 109 (19 dicembre 2026): riproduzione indipendente del conto della V3 e controlli del revisore.

Non modifica nulla della prova: importa i lettori di dati e le funzioni di `stock/ricerca/prova_109/prova.py` solo per leggere,
rifà il conto con un motore scritto qui (contanti e quote, non somma dei guadagni) e misura:
  * riproduzione: serie della prova contro `risultati/giornaliero_V3.csv` e contro il motore di qui;
  * margine: esposizione dei corti e della copertura sul conto, requisito di mantenimento (regola FINRA 4210 usata da Alpaca:
    corti sotto 5 $ il maggiore fra 2,50 $ a quota e il 100% del valore, da 5 $ il maggiore fra 5 $ a quota e il 30%; lungo SPY 25%),
    giorni sotto il requisito, e il conto con la chiusura forzata (alla chiusura del giorno, prima i corti con il requisito più alto);
  * concentrazione, anni, clima di mercato, sensibilità dei parametri (±10% e ±20%), prestito, entrata un giorno dopo;
  * dati: salto del prezzo grezzo al giorno D contro il rapporto, buchi dentro la tenuta, cambi dell'aggiustamento senza evento.
Lancio:  python3 -m stock.revisioni.repro_prova109 sviluppo     (2016-2024)
         python3 -m stock.revisioni.repro_prova109 chiuso       (2025-2026, periodo già aperto il 19/12 per la V3; nessun ritocco)
Esito: stock/revisioni/repro_prova109_<periodo>_esito.json; a schermo al massimo 20 righe.
"""
from __future__ import annotations

import json, math, sys
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_109 import prova as P

QUI = Path(__file__).resolve().parent
INI_CHIUSO = pd.Timestamp("2025-01-02")


def requisito(n_raw_corto, mv_corto, prezzo_raw):
    """Mantenimento di un corto (FINRA 4210, come Alpaca): sotto 5 $ max(2,50 $ a quota, 100%); da 5 $ max(5 $ a quota, 30%)."""
    if prezzo_raw < 5.0:
        return max(2.5 * n_raw_corto, mv_corto)
    return max(5.0 * n_raw_corto, 0.30 * mv_corto)


def conto(d, scelti, cont, hedge="SPY", prestito=0.20, extra=0.0, forzata=False, peso=0.05, misura_da=0):
    """Motore del revisore: contanti + quote. Ritorna serie del conto, eventi, e serie di esposizione e requisito."""
    h = d.col[hedge]; T0, T = d.T0, d.T
    gc = np.diff(d.cal.values.astype("datetime64[D]")).astype(int)
    ent = {}
    for e in scelti: ent.setdefault(e["i1"], []).append(e)
    cassa, aperte, out = 1.0, [], []
    x = np.zeros(T - T0); corti = np.zeros(T - T0); lunghi = np.zeros(T - T0); req = np.zeros(T - T0); eqs = np.zeros(T - T0)
    forzate = []
    eq_prec = 1.0
    for t in range(T0, T):
        # interessi sul conto (come la prova: tasso del giorno sul conto del giorno prima) e prestito sul valore del corto di ieri
        cassa += cont[t - T0] * eq_prec
        for p in aperte:
            f = prestito * gc[t - 1] / 365.0 * p["n"] * d.Pf[t - 1, p["s"]]
            cassa -= f; p["costo_prest"] += f
        def valore():
            return cassa + sum(p["nh"] * d.Pf[t, h] - p["n"] * d.Pf[t, p["s"]] for p in aperte)
        def chiudi(p, motivo):
            nonlocal cassa
            vs, vh = p["n"] * d.Pf[t, p["s"]], p["nh"] * d.Pf[t, h]
            c = P.COMM * (vs + vh) + P.spread_stock(p["dv"], extra) * vs + P.SPREAD_SPY * vh + P.SEC * vh
            cassa += vh - vs - c
            p["uscita"] = t; p["motivo"] = motivo; p["valore_uscita"] = vh - vs - c
            out.append(p); aperte.remove(p)
        for p in [q for q in aperte if q["ex"] == t]:
            chiudi(p, "regola")
        if forzata:
            while aperte:
                eq = valore()
                rq = 0.25 * sum(p["nh"] * d.Pf[t, h] for p in aperte)
                rq_p = []
                for p in aperte:
                    s = p["s"]; mv = p["n"] * d.Pf[t, s]
                    praw = d.Craw[t, s] if not np.isnan(d.Craw[t, s]) else d.Pf[t, s]
                    nraw = mv / praw if praw > 0 else p["n"]
                    r = requisito(nraw, mv, praw); rq += r; rq_p.append((r, p))
                if eq >= rq:
                    break
                rq_p.sort(key=lambda z: -z[0])
                forzate.append((str(d.cal[t].date()), rq_p[0][1]["symbol"], round(eq / rq, 3)))
                chiudi(rq_p[0][1], "forzata")
        eq = valore()
        for e in ent.get(t, []):
            if eq <= 0:
                break
            N0 = peso * eq; s = e["s"]
            p = dict(e, n=N0 / d.Pf[t, s], nh=N0 / d.Pf[t, h], N0=N0, costo_prest=0.0)
            c = P.COMM * 2 * N0 + P.spread_stock(e["dv"], extra) * N0 + P.SPREAD_SPY * N0 + P.SEC * N0
            cassa -= c; p["costo_in"] = c
            aperte.append(p)
        eq = valore()
        x[t - T0] = eq / eq_prec - 1.0 if eq_prec > 0 else 0.0
        cv = sum(p["n"] * d.Pf[t, p["s"]] for p in aperte); lv = sum(p["nh"] * d.Pf[t, h] for p in aperte)
        rq = 0.25 * lv
        for p in aperte:
            s = p["s"]; mv = p["n"] * d.Pf[t, s]
            praw = d.Craw[t, s] if not np.isnan(d.Craw[t, s]) else d.Pf[t, s]
            rq += requisito(mv / praw if praw > 0 else p["n"], mv, praw)
        corti[t - T0], lunghi[t - T0], req[t - T0], eqs[t - T0] = cv, lv, rq, eq
        eq_prec = eq
        if eq <= 0:
            x[t - T0 + 1:] = 0.0
            break
    idx = d.cal[T0:]
    return (pd.Series(x, index=idx), out, pd.DataFrame({"corti": corti, "lunghi": lunghi, "requisito": req, "conto": eqs}, index=idx), forzate)


def mis(x, cont_s, da=None, a=None):
    x = x.copy(); c = cont_s.copy()
    if da is not None:
        x, c = x[x.index >= da], c[c.index >= da]
    if a is not None:
        x, c = x[x.index <= a], c[c.index <= a]
    m = E.misure(x - c)
    eq = (1 + x).cumprod()
    anni = {int(y): round(float((1 + x[x.index.year == y]).prod() - 1), 4) for y in sorted(set(x.index.year))}
    neg = (x - c)[(x - c) < 0]
    sortino = float((x - c).mean() / math.sqrt((neg ** 2).sum() / len(x)) * math.sqrt(252)) if len(neg) else float("nan")
    dd = eq / eq.cummax() - 1
    # durata della discesa più lunga (giorni di borsa sotto il massimo)
    sotto = (dd < 0).astype(int).to_numpy(); lung, cur = 0, 0
    for v in sotto:
        cur = cur + 1 if v else 0; lung = max(lung, cur)
    return dict(sharpe_oltre_contanti=round(m["sharpe"], 4), annuo_conto=round(float(eq.iloc[-1] ** (252 / len(x)) - 1), 4),
                discesa=round(float(dd.min()), 4), durata_discesa_giorni=int(lung), sortino=round(sortino, 3), anni=anni,
                fine_conto=round(float(eq.iloc[-1]), 4), giorno_peggiore=round(float(x.min()), 4), giorno_migliore=round(float(x.max()), 4))


def carica(periodo):
    if periodo == "chiuso":
        assert vault.aperta(109)
        g.sposta_fine(); P.DATI = P.QUI / "dati_chiuso"
    d = P.carica(); ev = P.eventi_validi(d)
    idx = d.cal[d.T0:]
    cont_s = g.contanti(idx) if periodo == "chiuso" else P.contanti_giornalieri(idx)
    return d, ev, cont_s


def spy_tenuto(periodo, idx):
    if periodo == "chiuso":
        s = pd.read_csv(P.QUI / "dati_chiuso" / "spy_all.csv", parse_dates=["data"]).set_index("data")["Close"]
    else:
        from stock.ricerca.dati_comuni import barre_alpaca
        s = barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31", "all")["Close"]
        s.index = s.index.tz_localize(None).normalize()
    r = s.reindex(idx).pct_change(); r.iloc[0] = np.nan
    return r


def controlli_dati(d, evo):
    """Per ogni evento tenuto: salto del grezzo al giorno D contro il rapporto; buchi nella tenuta; cambi dell'aggiustamento nella tenuta."""
    righe = []
    for e in evo:
        s, i1, ex = e["s"], e["i1"], e.get("uscita", e["ex"])
        p = i1 - 1
        prima = d.Craw[:p, s]; k = np.where(~np.isnan(prima))[0]
        raw_prima = prima[k[-1]] if len(k) else np.nan
        raw_dopo = d.Craw[p, s] if not np.isnan(d.Craw[p, s]) else d.Craw[i1, s]
        salto = raw_dopo / raw_prima if raw_prima > 0 else np.nan
        val = d.valido[i1:ex + 1, s]
        buchi = int((~val).sum())
        # buco più lungo e salto di prezzo attraverso il buco
        lung, cur, salto_buco = 0, 0, 1.0
        for j in range(i1, ex + 1):
            if not d.valido[j, s]:
                cur += 1
            else:
                if cur > lung:
                    lung = cur
                    salto_buco = d.Csplit[j, s] / d.Pf[j - cur - 1, s] if cur else 1.0
                cur = 0
        fatt = d.Craw[i1:ex + 1, s] / d.Csplit[i1:ex + 1, s]
        fatt = fatt[~np.isnan(fatt)]
        cambi = int((np.abs(np.diff(np.log(fatt))) > 0.05).sum()) if len(fatt) > 1 else 0
        r = d.Pf[i1 + 1:ex + 1, s] / d.Pf[i1:ex, s] - 1
        righe.append(dict(symbol=e["symbol"], D=str(pd.Timestamp(e["D"]).date()), rapporto=float(e.get("rapporto", np.nan)) if "rapporto" in e else np.nan,
                          salto_grezzo_a_D=round(float(salto), 4) if salto == salto else None, buchi=buchi, buco_max=lung, salto_buco=round(float(salto_buco), 3),
                          cambi_aggiustamento=cambi, giorno_max=round(float(np.nanmax(r)), 3) if len(r) else None,
                          picco_su_entrata=round(float(np.nanmax(d.Pf[i1:ex + 1, s]) / d.Pf[i1, s]), 3),
                          entrata=str(d.cal[i1].date()), px_entrata=float(d.Pf[i1, s]), px_uscita=float(d.Pf[ex, s]),
                          giorno_picco=str(d.cal[i1 + int(np.nanargmax(d.Pf[i1:ex + 1, s]))].date()), raw_entrata=float(d.Craw[i1, s])))
    return pd.DataFrame(righe)


def main():
    periodo = sys.argv[1] if len(sys.argv) > 1 else "sviluppo"
    d, ev, cont_s = carica(periodo)
    cont = cont_s.to_numpy(); idx = d.cal[d.T0:]
    spy = spy_tenuto(periodo, idx)
    da = INI_CHIUSO if periodo == "chiuso" else None
    p = P.VARIANTI["V3"]
    cand = P.cand_da(ev, d)
    sc, st = P.seleziona(d, cand, p["H"], tetto=20)
    out = {"periodo": periodo}
    # 1. riproduzione
    x_p, evo_p = P.simula(d, sc, "SPY", prestito=0.20, cont=cont)
    x_m, evo_m, espo, _ = conto(d, sc, cont)
    out["riproduzione"] = dict(scarto_max_prova_contro_revisore=float((x_p - x_m).abs().max()), eventi=len(sc), conteggi=st)
    if periodo == "sviluppo":
        vecchia = pd.read_csv(P.RIS / "giornaliero_V3.csv", index_col=0, parse_dates=True).iloc[:, 0]
        out["riproduzione"]["scarto_max_contro_file"] = float(((x_p - cont_s) - vecchia).abs().max())
    else:
        vecchia = pd.read_csv(P.RIS / "chiuso_2025_2026_giornaliero.csv", index_col=0, parse_dates=True)["conto"]
        out["riproduzione"]["scarto_max_contro_file"] = float((x_p.reindex(vecchia.index) - vecchia).abs().max())
    out["misure_prova"] = mis(x_p, cont_s, da)
    sp = spy.dropna(); out["spy_tenuto"] = mis(sp, cont_s.reindex(sp.index), da)
    # 2. esposizione e margine (sui giorni misurati)
    es = espo[espo.index >= da] if da is not None else espo
    pos = es["conto"] > 0
    out["margine"] = dict(corti_su_conto_max=round(float((es["corti"] / es["conto"].where(pos)).max()), 3),
                          corti_su_conto_mediana=round(float((es["corti"] / es["conto"].where(pos)).median()), 3),
                          lordo_su_conto_max=round(float(((es["corti"] + es["lunghi"]) / es["conto"].where(pos)).max()), 3),
                          giorni_sotto_requisito=int((es["conto"] < es["requisito"]).sum()), giorni=int(len(es)),
                          primo_giorno_sotto=str(es.index[(es["conto"] < es["requisito"]).to_numpy()][0].date()) if (es["conto"] < es["requisito"]).any() else None,
                          requisito_su_conto_max=round(float((es["requisito"] / es["conto"].where(pos)).max()), 3))
    x_f, evo_f, espo_f, forz = conto(d, sc, cont, forzata=True)
    out["con_chiusura_forzata"] = dict(misure=mis(x_f, cont_s, da), chiusure=len(forz) if da is None else sum(1 for f in forz if pd.Timestamp(f[0]) >= da),
                                       esempi=[f for f in forz if da is None or pd.Timestamp(f[0]) >= da][:12])
    # 3. eventi: concentrazione, migliori e peggiori, quota dei fondi
    evd = pd.DataFrame([dict(symbol=e["symbol"], D=pd.Timestamp(e["D"]), entrata=d.cal[e["i1"]], uscita=d.cal[e["uscita"]], N0=e["N0"],
                             netto=(e["valore_uscita"] - e["costo_in"] - e["costo_prest"]) / e["N0"]) for e in evo_m])
    # contributo in moneta di oggi: guadagno netto dell'evento sul conto al momento dell'entrata (in punti di conto)
    eq_ser = (1 + x_m).cumprod()
    evd["contributo_conto"] = [(e["valore_uscita"] - e["costo_in"] - e["costo_prest"]) / float(eq_ser.loc[d.cal[e["i1"]]]) for e in evo_m]
    evm = evd[evd["uscita"] >= da] if da is not None else evd
    tot = evm["contributo_conto"].sum()
    out["eventi"] = dict(n=len(evm), netto_medio=round(float(evm["netto"].mean()), 4), netto_mediana=round(float(evm["netto"].median()), 4),
                         quota_vincenti=round(float((evm["netto"] > 0).mean()), 3), peggiori=evm.nsmallest(8, "netto")[["symbol", "D", "netto"]].astype(str).values.tolist(),
                         migliori=evm.nlargest(5, "netto")[["symbol", "D", "netto"]].astype(str).values.tolist(),
                         quota_5_migliori=round(float(evm.nlargest(5, "contributo_conto")["contributo_conto"].sum() / tot), 3) if tot else None,
                         somma_contributi=round(float(tot), 3))
    xe = (x_p - cont_s); xe = xe[xe.index >= da] if da is not None else xe
    mesi = (1 + xe).groupby(xe.index.to_period("M")).prod() - 1
    lm = np.log1p(mesi)
    out["mesi"] = dict(tre_migliori=[(str(k), round(float(v), 3)) for k, v in mesi.nlargest(3).items()],
                       quota_log_3_migliori=round(float(lm.nlargest(3).sum() / lm.sum()), 3) if lm.sum() > 0 else None,
                       senza_3_migliori_annuo=round(float(np.exp((lm.sum() - lm.nlargest(3).sum()) * 12 / len(lm)) - 1), 4))
    # clima: mese dello SPY (oltre i contanti) sopra +2% rialzo, sotto -2% ribasso, in mezzo laterale
    spm = (1 + (spy - cont_s).dropna()).groupby((spy - cont_s).dropna().index.to_period("M")).prod() - 1
    spm = spm.reindex(mesi.index)
    clima = pd.cut(spm, [-9, -0.02, 0.02, 9], labels=["ribasso", "laterale", "rialzo"])
    out["clima"] = {str(k): dict(mesi=int((clima == k).sum()), media_mese=round(float(mesi[clima == k].mean()), 4)) for k in ["rialzo", "laterale", "ribasso"]}
    # 4. dati
    cd = controlli_dati(d, evo_m)
    rap = {(r.symbol, r.ex_date): r.rapporto for r in d.ev.itertuples()}
    cd["rapporto"] = [rap.get((e["symbol"], pd.Timestamp(e["D"])), np.nan) for e in evo_m]
    cd["netto"] = evd["netto"].values
    cd["uscita"] = evd["uscita"].values
    cdm = cd[cd["uscita"] >= da] if da is not None else cd
    coer = (cdm["salto_grezzo_a_D"] / cdm["rapporto"]).between(0.5, 2.0)
    out["dati"] = dict(eventi=len(cdm), salto_grezzo_coerente_col_rapporto=int(coer.sum()),
                       incoerenti=cdm[~coer][["symbol", "D", "rapporto", "salto_grezzo_a_D", "netto"]].astype(str).values.tolist()[:15],
                       con_buchi=int((cdm["buchi"] > 0).sum()), buco_oltre_5_giorni=cdm[cdm["buco_max"] > 5][["symbol", "D", "buco_max", "salto_buco", "netto"]].astype(str).values.tolist()[:10],
                       cambi_aggiustamento_nella_tenuta=int((cdm["cambi_aggiustamento"] > 0).sum()),
                       picco_oltre_3_volte=cdm[cdm["picco_su_entrata"] > 3][["symbol", "D", "picco_su_entrata", "netto"]].astype(str).values.tolist()[:15])
    out["_tabella_eventi"] = str(QUI / f"repro_prova109_{periodo}_eventi.csv")
    cd.to_csv(QUI / f"repro_prova109_{periodo}_eventi.csv", index=False)
    # 5. prestito più caro, entrata un giorno dopo (solo misure, non varianti)
    out["prestito"] = {}
    for pr in (0.08, 0.40, 0.60, 1.00, 2.00):
        xx, _ = P.simula(d, sc, "SPY", prestito=pr, cont=cont)
        out["prestito"][str(pr)] = mis(xx, cont_s, da)["sharpe_oltre_contanti"]
    cand2 = [dict(c, i1=c["i1"] + 1) for c in cand if c["i1"] + 1 < d.T and d.valido[c["i1"] + 1, c["s"]]]
    sc2, _ = P.seleziona(d, cand2, p["H"], tetto=20)
    xx, _ = P.simula(d, sc2, "SPY", cont=cont)
    out["entrata_un_giorno_dopo"] = mis(xx, cont_s, da)
    (QUI / f"repro_prova109_{periodo}_esito.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
    r = out
    print(periodo, "riproduzione", r["riproduzione"]["scarto_max_prova_contro_revisore"], r["riproduzione"]["scarto_max_contro_file"])
    print("prova", {k: r["misure_prova"][k] for k in ("sharpe_oltre_contanti", "annuo_conto", "discesa", "giorno_peggiore", "giorno_migliore")}, "spy", r["spy_tenuto"]["sharpe_oltre_contanti"])
    print("margine", r["margine"])
    print("forzata", {k: r["con_chiusura_forzata"]["misure"][k] for k in ("sharpe_oltre_contanti", "annuo_conto", "discesa", "anni")}, r["con_chiusura_forzata"]["chiusure"])
    print("eventi", {k: r["eventi"][k] for k in ("n", "netto_medio", "netto_mediana", "quota_vincenti", "quota_5_migliori")}, "mesi", r["mesi"]["quota_log_3_migliori"])
    print("dati", {k: v for k, v in r["dati"].items() if k in ("eventi", "salto_grezzo_coerente_col_rapporto", "con_buchi", "cambi_aggiustamento_nella_tenuta")})
    print("prestito", r["prestito"], "entrata+1", r["entrata_un_giorno_dopo"]["sharpe_oltre_contanti"])


if __name__ == "__main__" and (len(sys.argv) < 2 or sys.argv[1] != "sensibilita"):
    main()


def sensibilita():
    """Solo 2016-2024: parametri della V3 variati del ±10% e ±20% (motore della prova e motore del revisore con chiusura forzata),
    margine più largo (30% su tutti i corti), senza gli eventi che non sono raggruppamenti (salto del grezzo a D lontano dal rapporto),
    soglia di prestito che porta lo Sharpe al livello dello SPY. Non sono varianti: misure del revisore, non registrate."""
    d, ev, cont_s = carica("sviluppo"); cont = cont_s.to_numpy()
    spy = spy_tenuto("sviluppo", d.cal[d.T0:]); sh_spy = mis(spy.dropna(), cont_s.reindex(spy.dropna().index))["sharpe_oltre_contanti"]
    out = {"sharpe_spy": sh_spy}
    def giro(H=126, tetto=20, peso=0.05, pmin=2.0, vmin=500_000.0, prestito=0.20, togli=None):
        P.PREZZO_MIN, P.VOLUME_MIN, P.PESO = pmin, vmin, peso
        e2 = P.eventi_validi(d)
        c = P.cand_da(e2, d)
        if togli: c = [z for z in c if (z["symbol"], str(pd.Timestamp(z["D"]).date())) not in togli]
        sc, st = P.seleziona(d, c, H, tetto=tetto)
        x, _ = P.simula(d, sc, "SPY", prestito=prestito, cont=cont)
        xf, _, _, fz = conto(d, sc, cont, prestito=prestito, forzata=True, peso=peso)
        P.PREZZO_MIN, P.VOLUME_MIN, P.PESO = 2.0, 500_000.0, 0.05
        a, b = mis(x, cont_s), mis(xf, cont_s)
        return dict(eventi=len(sc), sharpe=a["sharpe_oltre_contanti"], anni_neg=[k for k, v in a["anni"].items() if v <= 0],
                    sharpe_forzata=b["sharpe_oltre_contanti"], anni_neg_forzata=[k for k, v in b["anni"].items() if v <= 0])
    out["base"] = giro()
    for nome, base, k in (("H", 126, "H"), ("tetto", 20, "tetto"), ("peso", 0.05, "peso"), ("prezzo_min", 2.0, "pmin"), ("volume_min", 500_000.0, "vmin")):
        for f in (0.8, 0.9, 1.1, 1.2):
            v = base * f
            if k in ("H", "tetto"): v = int(round(v))
            out[f"{nome}_{f}"] = giro(**{k: v})
    # eventi che non sono raggruppamenti (scorpori registrati come raggruppamenti): salto del grezzo a D fuori da 0,5-2 volte il rapporto
    t = pd.read_csv(QUI / "repro_prova109_sviluppo_eventi.csv")
    fuori = t[~(t["salto_grezzo_a_D"] / t["rapporto"]).between(0.5, 2.0)]
    togli = {(r.symbol, r.D) for r in fuori.itertuples()}
    out["senza_non_raggruppamenti"] = dict(tolti=len(togli), **giro(togli=togli))
    # margine largo: 30% su tutti i corti
    global requisito
    vecchio = requisito
    requisito = lambda n_raw, mv, praw: 0.30 * mv
    sc, _ = P.seleziona(d, P.cand_da(ev, d), 126, tetto=20)
    xf, _, _, fz = conto(d, sc, cont, forzata=True)
    requisito = vecchio
    out["forzata_margine_30_per_cento"] = dict(mis(xf, cont_s), chiusure=len(fz))
    # prestito che porta lo Sharpe allo SPY (ricerca per bisezione, motore della prova)
    lo, hi = 0.20, 0.60
    for _ in range(14):
        m_ = (lo + hi) / 2
        x, _ = P.simula(d, sc, "SPY", prestito=m_, cont=cont)
        if mis(x, cont_s)["sharpe_oltre_contanti"] > sh_spy: lo = m_
        else: hi = m_
    out["prestito_alla_pari_con_spy"] = round((lo + hi) / 2, 4)
    (QUI / "repro_prova109_sensibilita_esito.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
    for k, v in out.items():
        if isinstance(v, dict) and "sharpe" in v:
            print(k, v["eventi"], v["sharpe"], v["sharpe_forzata"], v["anni_neg"])
    print("margine 30%", out["forzata_margine_30_per_cento"]["sharpe_oltre_contanti"], "prestito alla pari", out["prestito_alla_pari_con_spy"])


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "sensibilita":
    sensibilita()
