"""«Mese per mese» di ogni strategia per la dashboard (il proprietario, 23 dicembre 2026: «per ogni strategie in paper o demo a mettermi in dashboard una
visualizzazione come l'immagine che mi hai creato»). Scrive `dashboard/app/data/storico_mesi.json`: per ogni strategia il guadagno di ogni mese dal 2021 e, dal
1° ottobre 2026, di ogni giorno (così la pagina attacca i giorni veri del bot dal primo che trova, `mesiDellaStrategia` in dashboard/app/lib/dettagli.ts).

Solo da mostrare, nessuna scelta e nessuna prova nuova: sono serie già calcolate e già aperte dal proprietario, tutte al 300% con spese e funding.
* G1, G1 con la tendenza, G1 con la tendenza a metà: prova 275 (sviluppo e periodo chiuso, ordini limite al tocco, stop a -35%); G11: la base della 278;
* F5, F5 con la tendenza, con il tetto al 30% e al 50%: prova 282 (stop al minuto);
* G1 neutra: i giorni della prova 229 (al 200% senza stop) per 1,5, con lo stop a -35% guardato a fine giornata;
* eventi: gli eventi delle prove 32 (N3 su Binance) e 26 (E4), 5% del capitale l'uno, al massimo 20 insieme, spalmati sui loro giorni (come `conto_unico.py`).
Le serie finiscono il 13 dicembre 2026; il 14-20 dicembre, per le strategie che nel bot sono partite dopo, si rifà qui con le funzioni del bot.
Uso: python3 -m research.miglioramenti.misure_f5.mesi_dashboard   (con ``--nuove`` aggiunge solo le strategie nuove, 2021-2024)"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
P7, P6 = QUI.parents[1] / "programma7", QUI.parents[1] / "programma6"
USCITA = QUI.parents[2] / "dashboard" / "app" / "data" / "storico_mesi.json"
GIORNI_DAL = "2026-10-01"
ULTIMO = 20807                                             # 20 dicembre 2026
SERIE = {
    "paper_g1": ("risultati_duecentosettantacinquesima/base_G1_275", "risultati_duecentosettantacinquesima_chiuso/giorni_G1_tocco"),
    "paper_g1t": ("risultati_duecentosettantacinquesima/giorni_T1_s", "risultati_duecentosettantacinquesima_chiuso/giorni_T1_s_tocco"),
    "paper_g1tm": ("risultati_duecentosettantacinquesima/giorni_T1_m", "risultati_duecentosettantacinquesima_chiuso/giorni_T1_m_tocco"),
    "paper_g11": ("risultati_duecentosettantottesima/base_G11_278", "risultati_duecentosettantottesima_chiuso/giorni_G11_base_tocco"),
    "paper_f5": ("risultati_duecentottantaduesima/giorni_F5_R_minuto", "risultati_duecentottantaduesima_chiuso/giorni_F5_R_chiuso"),
    "paper_f5t": ("risultati_duecentottantaduesima/giorni_F5T_A", "risultati_duecentottantaduesima_chiuso/giorni_F5T_A_chiuso"),
    "paper_f5tc": ("risultati_duecentottantaduesima/giorni_F5T_C", "risultati_duecentottantaduesima_chiuso/giorni_F5T_C_chiuso"),
    "paper_f5tb": ("risultati_duecentottantaduesima/giorni_F5T_B", "risultati_duecentottantaduesima_chiuso/giorni_F5T_B_chiuso"),
}


def leggi(nome: str) -> pd.Series:
    return pd.read_csv(P7 / f"{nome}.csv.gz", index_col=0)["rendimento"].astype(float)


def con_stop(r: pd.Series, soglia: float = 0.35) -> pd.Series:
    """Lo stop del conto guardato a fine giornata: sotto -35% dal massimo si sta fuori il giorno dopo e il massimo riparte."""
    e = picco = 1.0
    fuori, out = False, []
    for x in r:
        if fuori:
            out.append(0.0)
            fuori, picco = False, e
            continue
        e *= 1 + x
        out.append(x)
        picco = max(picco, e)
        fuori = e / picco - 1 <= -soglia
    return pd.Series(out, index=r.index)


def g1_neutra() -> pd.Series:
    base = P7 / "risultati_duecentoventinovesima"
    r = pd.concat([pd.read_csv(base / f"{f}.csv.gz", index_col=0)["G1N"] for f in ("giorni_strategie", "vault_giorni_strategie")])
    return con_stop(1.5 * r.fillna(0.0))


def eventi() -> pd.Series:
    n3 = pd.read_csv(P6 / "risultati_trentaduesima" / "eventi_N3B.csv")
    e4 = pd.read_csv(P6 / "risultati_ventiseiesima" / "eventi_E4.csv")
    g = lambda s: (pd.to_datetime(s) - pd.Timestamp("1970-01-01")).dt.days
    op = pd.concat([pd.DataFrame({"da": g(n3["data"]), "n": np.ceil(n3["giorni"]).clip(1).astype(int), "r": n3["r"]}),
                    pd.DataFrame({"da": g(e4["data"]) + 1, "n": 7, "r": e4["r7"]})]).dropna().sort_values("da")
    r = pd.Series(0.0, index=range(18631, ULTIMO + 1))
    aperti = pd.Series(0, index=range(18631, ULTIMO + 60))
    for da, n, x in op.itertuples(index=False):
        if da < 18631 or aperti.get(da, 0) >= 20:
            continue
        aperti.loc[da:da + n - 1] += 1
        r.loc[da:min(da + n - 1, ULTIMO)] += 0.05 * x / n
    return r


def dal_14_dicembre() -> dict:
    """Il 14-20 dicembre 2026 di G1 e F5 con la tendenza, con le funzioni del bot (`filtro_tendenza`, `tetto_per_moneta`), prezzi e funding di Binance."""
    from bot.portafoglio import f5
    from research.programma6 import seconda as sc
    from research.programma6.paper import aggiorna as ag
    from research.programma7.revisione_g1n import nucleo as n
    pan = sc.pannello()
    ag.applica_stima(pan)
    t0, sim, C = pan["t0"], pan["simboli"], np.asarray(pan["close"], float)
    m0 = int(sc.giorno(2026, 12, 14))
    R, F = np.nan_to_num(n.ritorni_tenuta(pan["open"], pan["close"])), np.nan_to_num(pan["funding"])
    costo = np.array([n.costo_di(s) for s in sim])

    def filtro(pesi: dict, m: int, modo: str) -> dict:
        ch = {s: {t0 + k: float(C[k, sim.index(s)]) for k in range(m - t0 - 60, m - t0) if np.isfinite(C[k, sim.index(s)])} for s in pesi}
        return f5.filtro_tendenza(pesi, {s: f5.sigma_30(ch[s], m) for s in pesi}, {s: f5.tendenza_20(ch[s], m) for s in pesi}, modo)[0]

    def vettore(pesi: dict) -> np.ndarray:
        x = np.zeros(len(sim))
        for s, v in pesi.items():
            x[sim.index(s)] = 1.5 * v
        return x
    out = {}
    # G1: decisione di ogni giorno; il primo giorno le spese contano tutto il giro dalla posizione del 13
    ini = m0 - 25
    giorni = np.arange(ini, ULTIMO + 1)
    W = n.pesi(pan, giorni - t0, n.universo_giorni(pan, giorni - t0))[0]
    for ramo, modo in (("paper_g1t", "s"), ("paper_g1tm", "m")):
        prima, r = None, {}
        for k, g in enumerate(giorni):
            if g < m0 - 1:
                continue
            x = vettore(filtro({sim[j]: float(W[k, j]) for j in np.flatnonzero(W[k])}, int(g), modo))
            if prima is not None:
                r[int(g)] = float(x @ R[g - t0] - x @ F[g - t0] - (np.abs(x - prima) * costo).sum() * 0.4)   # a limite: circa 0,4 volte il costo a mercato
            prima = x * (1 + R[g - t0]) / (1 + float(x @ R[g - t0]))
        out[ramo] = pd.Series(r)
    # F5: la decisione del lunedì 14, tenuta fino a domenica 20
    pj = json.loads(subprocess.run(["git", "show", "f2c2511:research/programma6/paper/paper.json"], capture_output=True, text=True).stdout)["adesso"]["F5"]
    assert pj["lunedi"] == "2026-12-14"
    pesi = {s: float(v) for lato in ("long", "short") for s, v in pj[lato].items()}
    base = filtro(pesi, m0, "s")
    for ramo, tetto in (("paper_f5t", None), ("paper_f5tc", 0.30), ("paper_f5tb", 0.50)):
        x = vettore(base if tetto is None else f5.tetto_per_moneta(base, tetto, 1.5)[0])
        r = {}
        for g in range(m0, ULTIMO + 1):
            v = float(x @ R[g - t0] - x @ F[g - t0]) - (0.00145 if g == m0 else 0.0)
            r[g] = v
            x = x * (1 + R[g - t0]) / (1 + v)
        out[ramo] = pd.Series(r)
    return out


NUOVE = {   # le strategie nuove dal 27 dicembre 2026: lo sviluppo e, quando c'è, il periodo chiuso aperto il 29 dicembre (research/vault/aperture.json)
    "paper_f5tl": ("risultati_trecentoduesima", "SQ-C", "rendimento"),
    "paper_come_demo/oab": ("risultati_trecentocinquesima", "OA-B", "netto"),
    "paper_come_demo/oac": ("risultati_trecentocinquesima", "OA-C", "netto"),
}
FINE_CHIUSO = 20814                                        # 27 dicembre 2026, il giorno prima della partenza nel bot


def aggiungi_nuove(out: dict) -> None:
    """I mesi delle strategie nuove (il proprietario, 29 dicembre 2026: «non hanno grafico mese per mese», poi «manca tutto 2025 e 2026»)."""
    for k, (cartella, nome, colonna) in NUOVE.items():
        r = pd.read_csv(P7 / cartella / f"giorni_{nome}.csv.gz", index_col=0)[colonna].astype(float)
        chiuso = P7 / cartella / f"vault_giorni_{nome}.csv.gz"
        if chiuso.exists():
            r = pd.concat([r, pd.read_csv(chiuso, index_col=0)[colonna].astype(float)])
        fine = FINE_CHIUSO if chiuso.exists() else 20086
        assert r.index.is_unique and (np.diff(r.index) == 1).all() and r.notna().all() and r.index[0] == 18631 and r.index[-1] == fine, k
        d = pd.to_datetime(r.index.to_numpy() * 86400, unit="s")
        gg = pd.Series(r.to_numpy(), index=d.strftime("%Y-%m-%d"))
        out["strategie"][k] = {"dal": d[0].strftime("%Y-%m-%d"), "al": d[-1].strftime("%Y-%m-%d"),
                               "mesi": {m: round(float(v), 6) for m, v in ((1 + r).groupby(d.strftime("%Y-%m")).prod() - 1).items() if m < GIORNI_DAL[:7]},
                               "giorni": {g: round(float(v), 6) for g, v in gg[gg.index >= GIORNI_DAL].items()}}
        print(f"{k:20s} al {out['strategie'][k]['al']} " + " ".join(f"{a}:{100 * v:+.0f}%" for a, v in ((1 + r).groupby(d.year).prod() - 1).items()))


def aggiungi_crolli(out: dict) -> None:
    """La prova 348 (1° gennaio 2027), nel paper dal giorno dopo l'apertura: dal 4 gennaio 2021 al 31 dicembre 2026, com'è stata calcolata."""
    r = pd.concat([pd.read_csv(P7 / f, index_col=0)["netto"].astype(float) for f in ("risultati_trecentoquarantottesima/giorni_C.csv.gz", "vault_trecentoquarantottesima/vault_giorni_C.csv.gz")])
    r = r[r.index >= 18631]
    assert r.index.is_unique and (np.diff(r.index) == 1).all() and r.notna().all() and r.index[0] == 18631 and r.index[-1] == 20818
    d = pd.to_datetime(r.index.to_numpy() * 86400, unit="s")
    gg = pd.Series(r.to_numpy(), index=d.strftime("%Y-%m-%d"))
    out["strategie"]["paper_mercato/crolli"] = {"dal": "2021-01-04", "al": "2026-12-31", "mesi": {m: round(float(v), 6) for m, v in ((1 + r).groupby(d.strftime("%Y-%m")).prod() - 1).items() if m < GIORNI_DAL[:7]},
                                                "giorni": {g: round(float(v), 6) for g, v in gg[gg.index >= GIORNI_DAL].items()}}
    print("paper_mercato/crolli " + " ".join(f"{a}:{100 * v:+.0f}%" for a, v in ((1 + r).groupby(d.year).prod() - 1).items()))


def solo_nuove() -> int:
    out = json.loads(USCITA.read_text(encoding="utf-8"))
    aggiungi_nuove(out)
    aggiungi_crolli(out)
    USCITA.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    return 0


def main() -> int:
    extra = dal_14_dicembre()
    serie = {k: pd.concat([leggi(a), leggi(b)] + ([extra[k]] if k in extra else [])) for k, (a, b) in SERIE.items()}
    serie["paper_g1n"], serie["paper_eventi"] = g1_neutra(), eventi()
    out = {"scritto_il": "2026-12-23", "giorni_dal": GIORNI_DAL, "strategie": {}}
    for k, r in serie.items():
        assert r.index.is_unique and (np.diff(r.index) == 1).all() and r.notna().all() and r.index[0] == 18631, k
        d = pd.to_datetime(r.index.to_numpy() * 86400, unit="s")
        mesi = (1 + r).groupby(d.strftime("%Y-%m")).prod() - 1
        gg = pd.Series(r.to_numpy(), index=d.strftime("%Y-%m-%d"))
        out["strategie"][k] = {"dal": d[0].strftime("%Y-%m-%d"), "al": d[-1].strftime("%Y-%m-%d"),
                               "mesi": {m: round(float(v), 6) for m, v in mesi.items() if m < GIORNI_DAL[:7]},
                               "giorni": {g: round(float(v), 6) for g, v in gg[gg.index >= GIORNI_DAL].items()}}
        anni = (1 + r).groupby(d.year).prod() - 1
        print(f"{k:13s} al {out['strategie'][k]['al']} " + " ".join(f"{a}:{100 * v:+.0f}%" for a, v in anni.items()) + (f"  14-20 dic {100 * ((1 + extra[k]).prod() - 1):+.1f}%" if k in extra else ""))
    aggiungi_nuove(out)
    aggiungi_crolli(out)
    USCITA.parent.mkdir(parents=True, exist_ok=True)
    USCITA.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")) + "\n")
    print(USCITA.name, round(USCITA.stat().st_size / 1024), "KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(solo_nuove() if "--nuove" in sys.argv else main())
