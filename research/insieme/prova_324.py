"""Prova 324 (PC): le strategie con la tendenza, una per famiglia, in un conto solo (PROVA_324.md). Solo 2021-2024.

Il motore e' quello di `prova_323.py`, importato senza cambiarlo. Uso (dalla radice):  python3 -m research.insieme.prova_324 parita | versioni | caso
I tre passi si fanno in ordine; ognuno salva in research/insieme/risultati_324/."""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

from research.insieme import prova_323 as m3
from research.programma6 import asticella as ast, cinquantunesima as cu, terza as te
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import duecentosettantottesima as d278
from research.programma7 import duecentottantaduesima as d282
from research.src import prove, vault

RIS = m3.QUI / "risultati_324"
ID = "trecentoventiquattresima"
ND, GIORNI, LUNEDI, CAP = m3.ND, m3.GIORNI, m3.LUNEDI, m3.CAPITALE
VERSIONI = {"A": "F5TL", "B": "F5T"}
NOMI = ("F5TL", "F5T", "G1T")
log, numeri = m3.log, m3.numeri


def prepara():
    cx, sett, gior = m3.carica()
    usate = set(np.flatnonzero((cx["W5"] != 0).any(axis=0)).tolist()) | set(np.flatnonzero((cx["W"]["G1"] != 0).any(axis=0)).tolist())
    usate.add(list(cx["pan"]["simboli"]).index("BTCUSDT"))
    dati = m3.Dati(cx, sorted(usate))
    log("monete", len(usate), "senza candele", sum(dati.h[j] is None for j in usate))
    return cx, sett, gior, dati


def sett_giorni(cx, W):
    """Pesi del lunedi' tenuti per la settimana, a 300%."""
    return 1.5 * W[np.searchsorted(cx["ps"]["lunedi"], GIORNI, side="right") - 1]


def voluto(dati, core):
    """Posizioni volute col tetto del 50% (`prova_323.posizioni_conto`, preso prima del suo taglio sui minimi)."""
    return m3.posizioni_conto(dati, core, np.zeros((ND, dati.S)), np.zeros(ND))[1]


def minimi(dati, W, delta=0, minimo=None):
    """Una variazione che a 1.000 USDT vale meno del minimo non parte: resta la posizione di ieri mossa dal prezzo. Le chiusure complete partono
    sempre; una posizione nuova (o girata di segno) sotto il minimo non si apre."""
    R = dati.mercato(delta)["R"]
    mn = dati.minimo if minimo is None else minimo
    X = np.zeros_like(W)
    deriva = np.zeros(dati.S)
    ord_voluti = ord_partiti = 0
    val_voluto = val_fermo = 0.0
    for d in range(ND):
        t = W[d]
        nuovo = (deriva == 0) | (np.sign(t) != np.sign(deriva))
        piccola_nuova = nuovo & (np.abs(t) * CAP < mn)
        ferma = ~nuovo & (np.abs(t - deriva) * CAP < mn)
        x = np.where(ferma, deriva, t)
        x = np.where(piccola_nuova, 0.0, x)
        x = np.where(t == 0, 0.0, x)
        v = np.abs(t - deriva)
        chiesti = v > 1e-9
        partiti = np.abs(x - deriva) > 1e-9
        ord_voluti += int(chiesti.sum())
        ord_partiti += int(partiti.sum())
        val_voluto += float(v[chiesti].sum())
        val_fermo += float(v[chiesti & ~partiti].sum())
        X[d] = x
        lordo = float(x @ R[d])
        deriva = x * (1 + R[d]) / (1 + lordo) if 1 + lordo > 0 else np.zeros(dati.S)
    return X, {"ordini_voluti_al_giorno": ord_voluti / ND, "ordini_partiti_al_giorno": ord_partiti / ND, "quota_valore_ordini_non_partiti": val_fermo / val_voluto}


def conto(dati, W, delta=0, volte=1.0, spese=None):
    X, st = minimi(dati, W, delta)
    P = dati.periodi(X, delta, volte, spese=spese)
    r = m3.corri(P)
    r.update(X=X, prima=W, P=P, ordini=st)
    return r


def nuclei(cx, sett, gior):
    G = 1.5 * gior["G1T"]
    return {n: 0.5 * sett_giorni(cx, sett[f]) + 0.5 * G for n, f in VERSIONI.items()}


# ------------------------------------------------------------------ passo 1
def passo_parita():
    RIS.mkdir(parents=True, exist_ok=True)
    cm = d275.commit()
    cx, sett, gior, dati = prepara()
    par = {}
    for n in NOMI:
        _, E, P = m3.motore_proprio(cx, n, sett, gior)
        cf = float(np.prod(1 + m3.salvata(n)["rendimento"].to_numpy()))
        par[n] = {"finale_rifatto": float(E[-1]), "finale_salvato": cf, "scarto": float(abs(E[-1] / cf - 1)), "motore": "orario"}
        if par[n]["scarto"] > 0.01 and n != "G1T":
            E2 = d282.simula_m(P, "minuto", d282.Mark())["E"]
            par[n] |= {"motore": "minuto", "scarto_orario": par[n]["scarto"], "finale_rifatto": float(E2[-1]), "scarto": float(abs(E2[-1] / cf - 1))}
        par[n]["regge"] = bool(par[n]["scarto"] <= 0.01)
        log(n, par[n])
    fuori = [n for n in NOMI if not par[n]["regge"]]
    if fuori:
        for n, v in m3.identita_senza_i_file_nuovi(fuori).items():
            par[n] |= {"scarto_con_i_file_di_oggi": par[n]["scarto"], "scarto_senza_i_file_nuovi": v["scarto"], "regge": bool(v["scarto"] <= 0.01)}
            log(n, "senza i file nuovi", v["scarto"])
    zero = np.zeros(dati.S)
    s = 0.0
    for n, core in nuclei(cx, sett, gior).items():
        W = voluto(dati, core)
        s = max(s, float(np.abs(minimi(dati, W, minimo=zero)[0] - W).max()))
    par["minimo_zero"] = {"scarto": s, "regge": bool(s < 1e-6)}
    (RIS / "parita.json").write_text(json.dumps(par, indent=1, default=d275.conv))
    for k, v in par.items():
        prove.registra(ID, f"controllo_parita_{k}", {"controllo": f"parita {k}", "periodo": "2021-01-04..2024-12-29"}, m3.SCALA, ND, v,
                       "regge" if v["regge"] else "NON regge", note="controllo, non variante", seme=m3.SEME, commit=cm)
    log("minimo zero", par["minimo_zero"], "| non reggono:", [k for k, v in par.items() if not v["regge"]])


# ------------------------------------------------------------------ passo 2
def compra(dati, r):
    q = m3.quanto_si_compra(dati, r)
    for k in ("variazioni_al_giorno", "variazioni_sopra_il_minimo_al_giorno", "quota_valore_variazioni_sotto_minimo", "lordo_massimo_voluto"):
        q.pop(k)
    q |= r["ordini"]
    q["somma_pesi_voluta_massima"] = float(np.abs(r["prima"]).sum(axis=1).max())
    q["somma_pesi_tenuta_massima"] = float(np.abs(r["X"]).sum(axis=1).max())
    q["somma_pesi_tenuta_media"] = float(np.abs(r["X"]).sum(axis=1).mean())
    return q


def passo_versioni():
    cm = d275.commit()
    par = json.loads((RIS / "parita.json").read_text())
    assert all(v["regge"] for v in par.values()), "parita' non passata"
    cx, sett, gior, dati = prepara()
    r3 = json.loads((m3.RIS / "riepilogo.json").read_text())["confronti"]
    serie3 = pd.read_csv(m3.RIS / "giorni_strategie.csv.gz", index_col="giorno")
    ru = m3.parti_uguali(serie3)
    U, U2 = numeri(ru), r3["parti_uguali_spese_doppie"]
    assert abs(U["finale"] / r3["parti_uguali"]["finale"] - 1) < 1e-9
    # la migliore da sola: serie salvata e la stessa passata per il conto
    ra = m3.salvata("F5TL")["rendimento"].to_numpy()
    ra2, _, Ptl = m3.motore_proprio(cx, "F5TL", sett, gior, volte=2.0)
    _, _, Ptl = m3.motore_proprio(cx, "F5TL", sett, gior)
    Wtl = voluto(dati, sett_giorni(cx, sett["F5TL"]))
    cb, cb2 = conto(dati, Wtl), conto(dati, Wtl, volte=2.0)
    confr = {"salvata": (numeri(ra), numeri(ra2), ra, Ptl), "conto": (numeri(cb["rg"]), numeri(cb2["rg"]), cb["rg"], cb["P"])}
    res = {"commit": cm, "confronti": {"F5TL_salvata": confr["salvata"][0], "F5TL_nel_conto": confr["conto"][0], "parti_uguali_11": U,
                                       "F5TL_salvata_spese_doppie": confr["salvata"][1], "F5TL_nel_conto_spese_doppie": confr["conto"][1], "parti_uguali_spese_doppie": U2},
           "F5TL_nel_conto_1000": compra(dati, cb), "F5TL_nel_conto_discesa_oraria": cb["dd_ora"], "versioni": {}}
    colonne = {"F5TL_salvata": ra, "F5TL_nel_conto": cb["rg"], "parti_uguali_11": ru}
    base, altri = {}, {}
    for n, core in nuclei(cx, sett, gior).items():
        W = voluto(dati, core)
        base[n] = conto(dati, W)
        tutti = m3.corri(dati.periodi(m3.posizioni_conto(dati, core, np.zeros((ND, dati.S)), np.zeros(ND))[0]))
        altri[n] = {"ritardo": conto(dati, W, delta=1), "doppie": conto(dati, W, volte=2.0),
                    "dopo": conto(dati, np.vstack([np.zeros((1, dati.S)), W[:-1]])), "tutti": tutti}
        log(n, "fatto")
    nuove = {f"{n}_324": pd.Series(m3.settimanale(base[n]["rg"]), index=LUNEDI) for n in base}
    cand = {f"{n}_324": {**te.numeri_settimana(nuove[f"{n}_324"]), "annuo": numeri(base[n]["rg"])["annuo"], "per_anno": numeri(base[n]["rg"])["anni"]} for n in base}
    ex = ast.esame(nuove, cand)
    for n, r in base.items():
        v = numeri(r["rg"])
        v["discesa_oraria"], v["stop"] = r["dd_ora"], [str(pd.Timestamp(g * 86400, unit="s").date()) for g in r["stop"]]
        rit, dop = numeri(altri[n]["ritardo"]["rg"]), numeri(altri[n]["doppie"]["rg"])
        anni = lambda x: all(y > 0 for y in x["anni"].values())
        dett, stessa = {}, {}
        for k, (B, B2, rb, P) in confr.items():
            ok, ep = m3.senza_episodio(r["rg"], rb)
            lev, serie_st = m3.alla_stessa_discesa(P, v["discesa"])
            dett[k] = {"c1": m3.criterio1(v, B), "episodio_regge": ok, "episodio": ep, "c1_ritardo": m3.criterio1(rit, B), "c1_spese": m3.criterio1(dop, B2)}
            stessa[k] = None if lev is None else {"leva_quota": lev, **numeri(serie_st)}
            if lev is not None:
                colonne[f"F5TL_{k}_stessa_discesa_{n}"] = serie_st
        e = ex["candidate"][f"{n}_324"]["in_vigore"]
        c = {"c1": all(d["c1"] for d in dett.values()), "c2": m3.criterio2(v, U),
             "c3": bool(anni(v) and all(d["episodio_regge"] for d in dett.values())),
             "c4_ritardo": bool(all(d["c1_ritardo"] for d in dett.values()) and m3.criterio2(rit, U) and anni(rit)),
             "c4_spese": bool(all(d["c1_spese"] for d in dett.values()) and m3.criterio2(dop, U2) and anni(dop)),
             "c6": bool(e["esito"] == "PROMETTENTE")}
        res["versioni"][n] = {"misure": v, "criteri": c, "contro_ogni_F5TL": dett, "F5TL_alla_stessa_discesa": stessa, "esame": e, "ritardo_un_ora": rit,
                              "spese_doppie": dop, "ritardo_un_giorno": numeri(altri[n]["dopo"]["rg"]), "tutti_gli_ordini_eseguiti": numeri(altri[n]["tutti"]["rg"]),
                              "conto_1000": compra(dati, r)}
        colonne[n] = r["rg"]
        pd.DataFrame({"giorno": GIORNI, "rendimento": r["rg"], "capitale_fine_giorno": r["E"]}).to_csv(RIS / f"giorni_{n}.csv.gz", index=False)
        w = pd.DataFrame({"lunedi": LUNEDI, "netto": m3.settimanale(r["rg"])})
        vault.controlla_serie(pd.Series(w["netto"].to_numpy(), index=LUNEDI), "settimane")
        w.to_csv(RIS / f"settimane_{n}.csv.gz", index=False)
    pd.DataFrame(colonne, index=pd.Index(GIORNI, name="giorno")).to_csv(RIS / "giorni_confronti.csv.gz")
    (RIS / "riepilogo.json").write_text(json.dumps(res, indent=1, default=d275.conv))
    for k in ("F5TL_salvata", "F5TL_nel_conto", "parti_uguali_11"):
        m3.stampa(k, res["confronti"][k])
    for n, v in res["versioni"].items():
        m3.stampa(n, v["misure"])
        log(n, v["criteri"])


# ------------------------------------------------------------------ passo 3: il caso (segnale di tendenza mescolato)
def mescola(T, W, rng):
    """I segni di tendenza rimescolati, data per data e lato per lato, fra le monete del paniere di partenza."""
    out = T.copy()
    for k in range(W.shape[0]):
        for lato in (np.flatnonzero(W[k] > 0), np.flatnonzero(W[k] < 0)):
            out[k, lato] = T[k, rng.permutation(lato)]
    return out


def passo_caso():
    cm = d275.commit()
    res = json.loads((RIS / "riepilogo.json").read_text())
    cx, sett, gior, dati = prepara()
    pan = cx["pan"]
    Ts, Tg = d278.tendenze278(pan, cx["lun"])["T1"], d278.tendenze278(pan, cx["idx"])["T1"]
    W5, W1, sig, sig_s = cx["W5"], cx["W"]["G1"], cx["sig"], cx["sig_s"]

    def core_di(n, ts, tg):
        WT = d275.pesi_sm(W5, sig_s, ts, "s")[0]
        F = d282.tetto(np.where(W5 > 0, WT, W5), 0.50)[0] if n == "A" else WT
        return 0.5 * sett_giorni(cx, F) + 0.5 * 1.5 * d275.pesi_sm(W1, sig, tg, "s")[0]

    sh = lambda r: float(r.mean() / r.std(ddof=1) * np.sqrt(365))
    base_core = nuclei(cx, sett, gior)
    for iv, n in enumerate(VERSIONI):
        assert np.abs(core_di(n, Ts, Tg) - base_core[n]).max() < 1e-12, "la stessa regola senza mescolare non ridà la versione"
        vera = conto(dati, voluto(dati, base_core[n]))
        assert abs(sh(vera["rg"]) - res["versioni"][n]["misure"]["sharpe"]) < 1e-9
        out = RIS / f"caso_{n}.csv"
        fatti = len(pd.read_csv(out)) if out.exists() else 0
        for i in range(fatti, m3.N_CASO):
            rng = np.random.default_rng([m3.SEME, iv, i])
            W = voluto(dati, core_di(n, mescola(Ts, W5, rng), mescola(Tg, W1, rng)))
            r = conto(dati, W, spese=vera["P"]["spese"])
            pd.DataFrame([{"i": i, "sharpe": sh(r["rg"]), "annuo": numeri(r["rg"])["annuo"], "discesa": numeri(r["rg"])["discesa"]}]).to_csv(
                out, mode="a", header=not out.exists(), index=False)
            if i % 25 == 0:
                log("caso", n, i)
        d = pd.read_csv(out)
        assert len(d) == m3.N_CASO
        v = res["versioni"][n]
        q = float((d["sharpe"] < v["misure"]["sharpe"]).mean())
        v["caso"] = {"percentile": q, "sharpe_mediano": float(d["sharpe"].median()), "sharpe_95": float(d["sharpe"].quantile(0.95)),
                     "annuo_mediano": float(d["annuo"].median())}
        v["criteri"]["c5"] = bool(q >= 0.95)
        log(n, v["caso"])
    passano = [n for n in "BA" if all(res["versioni"][n]["criteri"].values())]
    res["passano"], res["proposta"] = passano, passano[0] if passano else None
    (RIS / "riepilogo.json").write_text(json.dumps(res, indent=1, default=d275.conv))
    regole = {"A": "F5 tendenza solo sulle comprate 50% + G1 con la tendenza 50%", "B": "F5 con la tendenza 50% + G1 con la tendenza 50%"}
    for n in "AB":
        v = res["versioni"][n]
        prove.registra(ID, n, {"versione": n, "regola": regole[n], "stop": 0.35, "tetto": 0.5, "capitale": CAP, "periodo": "2021-01-04..2024-12-29"}, m3.SCALA, ND,
                       {"misure": v["misure"], "criteri": v["criteri"], "caso": v["caso"], "esame": v["esame"]},
                       "promettente" if n in passano else "non promettente", seme=m3.SEME, commit=cm)
    log("passano:", passano)


if __name__ == "__main__":
    {"parita": passo_parita, "versioni": passo_versioni, "caso": passo_caso}[sys.argv[1]]()
