"""Prova 30: tabelle dello scarto vero dai riassunti salvati da scarica.py.

    python3 -m stock.ricerca.prova_030.prova sviluppo     # scrive risultati/ per il 2016-2024
    python3 -m stock.ricerca.prova_030.prova chiuso       # legge UNA volta il 2025-2026 (dopo la tabella 2016-2024)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.dati_comuni import DATI, universo_mensile
from stock.ricerca.prova_030.griglia import FASCE_PREZZO, FASCE_RANGO, FINESTRE, IMPORTI, giorni

QUI = Path(__file__).parent
RIS = QUI / "risultati"
STIMA_TOP100, STIMA_ALTRE, TASSA_SEC = 0.0002, 0.0005, 0.0000206
ORE = [o for o, _ in FINESTRE]
ANNI_SV = list(range(2016, 2025))


def nome_rango(a, b):
    return f"rango {a}-{b}"


def nome_prezzo(a, b):
    return f"prezzo {a:g}-{b:g}$" if b < 1e8 else f"prezzo sopra {a:g}$"


def carica(prefisso: str, univ: pd.DataFrame, prezzi: pd.DataFrame, giorni_elenco: list[str]) -> pd.DataFrame:
    """Una riga per cella con fascia di rango e di prezzo; i giorni mancanti o senza universo sono contati a parte."""
    univ = univ.copy()
    univ["rango"] = univ.groupby("mese").cumcount() + 1          # l'elenco è già in ordine di scambi in dollari decrescenti
    pezzi = []
    vuoti = []
    for g in giorni_elenco:
        f = DATI / f"{prefisso}_cella_{g}.csv.gz"
        d = pd.read_csv(f, dtype={"simbolo": str, "codici": str}, keep_default_na=False)
        for c in ("mezzo_scarto", "dim_denaro", "dim_lettera", "mid", "ultimo_mid"):
            if c in d:
                d[c] = pd.to_numeric(d[c], errors="coerce")
        if d.empty or "giorno" not in d:
            vuoti.append(g)
            continue
        ch = pd.read_csv(DATI / f"{prefisso}_chiusura_{g}.csv.gz", dtype={"simbolo": str}, keep_default_na=False)
        ch["chiusura"] = pd.to_numeric(ch["chiusura"], errors="coerce")
        d = d.merge(ch, on="simbolo", how="left")
        pezzi.append(d)
    d = pd.concat(pezzi, ignore_index=True)
    d["mese"] = pd.to_datetime(d["giorno"]).dt.to_period("M").dt.to_timestamp()
    d = d.merge(univ[["mese", "simbolo", "rango"]], on=["mese", "simbolo"], how="left")
    d = d.merge(prezzi, on=["mese", "simbolo"], how="left")
    d["anno"] = pd.to_datetime(d["giorno"]).dt.year
    d["valida"] = (d["n_valide"] >= 1) & (d["troncata"] == 0)
    d.attrs["giorni_senza_universo"] = vuoti
    return d


def aggiungi_costi(d: pd.DataFrame) -> pd.DataFrame:
    """Costo di dimensione per ordini da 1.000, 10.000 e 100.000 $ (VERIFICA.md punto 5)."""
    pieno = 2 * d["mezzo_scarto"]
    for imp in IMPORTI:
        acq = np.clip(1 - d["dim_lettera"] * 100 * d["mid"] / imp, 0, 1)
        ven = np.clip(1 - d["dim_denaro"] * 100 * d["mid"] / imp, 0, 1)
        d[f"dim_{imp}"] = (acq + ven) / 2 * pieno
    return d


def fasce(d: pd.DataFrame):
    out = []
    for a, b in FASCE_RANGO:
        out.append((nome_rango(a, b), (d["rango"] >= a) & (d["rango"] <= b)))
    for a, b in FASCE_PREZZO:
        out.append((nome_prezzo(a, b), (d["prezzo_raw_mese_prima"] >= a) & (d["prezzo_raw_mese_prima"] < b)))
    return out


def tabella(d: pd.DataFrame) -> pd.DataFrame:
    """Per fascia × finestra × anno: media, mediana e 90° percentile del mezzo scarto; celle valide, troncate, senza quotazioni."""
    righe = []
    for nome, m in fasce(d):
        x = d[m]
        for (ora, anno), g in x.groupby(["finestra", "anno"]):
            v = g[g["valida"]]
            s = v["mezzo_scarto"]
            r = dict(fascia=nome, finestra=ora, anno=int(anno), celle=len(g), valide=len(v), troncate=int(g["troncata"].sum()),
                     senza_quotazioni=int(((g["n_valide"] == 0) & (g["troncata"] == 0)).sum()),
                     con_meno_di_5=int((v["n_valide"] < 5).sum()),
                     quotazioni=int(g["n_tot"].sum()), scartate_zero=int(g["n_zero"].sum()), scartate_inverse=int(g["n_inv"].sum()),
                     scartate_condizioni=int(g["n_irreg"].sum()), scartate_oltre_5pc=int(g["n_alto"].sum()))
            if len(s):
                r.update(media=s.mean(), mediana=s.median(), p90=s.quantile(0.9),
                         **{f"dim_{i}": v[f"dim_{i}"].mean() for i in IMPORTI})
            righe.append(r)
    return pd.DataFrame(righe)


def asta(d: pd.DataFrame) -> pd.DataFrame:
    """Differenza fra la chiusura giornaliera e il mezzo prezzo dell'ultima quotazione prima delle 16:00 (finestra 15:59:50)."""
    x = d[(d["finestra"] == ORE[-1]) & d["valida"] & d["chiusura"].notna() & d["ultimo_mid"].notna()].copy()
    x["diff"] = x["chiusura"] / x["ultimo_mid"] - 1
    x = x[x["diff"].abs() < 0.2]                       # solo per scartare errori evidenti; sono contati nel rapporto
    righe = []
    for nome, m in fasce(d):
        for anno, g in x[m.reindex(x.index, fill_value=False)].groupby("anno"):
            righe.append(dict(fascia=nome, anno=int(anno), celle=len(g), con_segno_media=g["diff"].mean(),
                              assoluta_media=g["diff"].abs().mean(), assoluta_mediana=g["diff"].abs().median(),
                              assoluta_p90=g["diff"].abs().quantile(0.9)))
    return pd.DataFrame(righe)


def sostituzione(t: pd.DataFrame, d: pd.DataFrame, anni: list[int]) -> pd.DataFrame:
    """Regola di sostituzione (REGOLE.md): ≥200 celle valide in ≥7 anni su 9; se no, la fascia vicina più larga verso i meno scambiati."""
    nomi = [nome_rango(a, b) for a, b in FASCE_RANGO]
    righe = []
    for ora in ORE:
        for i, nome in enumerate(nomi):
            blocco = [i]
            while True:
                lim = FASCE_RANGO[min(blocco)][0], FASCE_RANGO[max(blocco)][1]
                x = d[(d["finestra"] == ora) & d["valida"] & (d["rango"] >= lim[0]) & (d["rango"] <= lim[1])]
                per_anno = x.groupby("anno").size().reindex(anni, fill_value=0)
                if (per_anno >= 200).sum() >= 7:
                    break
                if max(blocco) + 1 < len(FASCE_RANGO):
                    blocco.append(max(blocco) + 1)
                elif min(blocco) > 0:
                    blocco.insert(0, min(blocco) - 1)
                else:
                    blocco = None
                    break
            for anno in anni:
                r = dict(fascia=nome, anno=anno, finestra=ora)
                if blocco is None:
                    r.update(origine="stima (dati insufficienti)", costo_per_lato=STIMA_TOP100 if i < 2 else STIMA_ALTRE)
                else:
                    x = d[(d["finestra"] == ora) & d["valida"] & (d["anno"] == anno) & (d["rango"] >= lim[0]) & (d["rango"] <= lim[1])]
                    if len(x) == 0:
                        r.update(origine="stima (nessuna cella nell'anno)", costo_per_lato=STIMA_TOP100 if i < 2 else STIMA_ALTRE)
                    else:
                        r.update(origine="misura" if len(blocco) == 1 else f"misura, fascia unita {nome_rango(*lim)}",
                                 mezzo_scarto=x["mezzo_scarto"].mean(), **{f"dim_{k}": x[f"dim_{k}"].mean() for k in IMPORTI},
                                 celle_valide=len(x), costo_per_lato=x["mezzo_scarto"].mean() + x["dim_10000"].mean())
                r["tassa_sec_vendita"] = TASSA_SEC
                righe.append(r)
    return pd.DataFrame(righe)


def confronto_prova18(rapporto: float) -> pd.DataFrame:
    """Conto di controllo, lineare: netto_nuovo ≈ annuo_composto + costo_stima × (1 − rapporto). Non rifà le prove."""
    v = pd.read_csv(QUI.parent / "prova_018" / "varianti.csv")
    v = v[v["esito"] == "calcolata"].copy()
    costo_anno = v["costo_bp_giorno"] * 1e-4 * 252
    v["netto_stima"] = v["annuo_composto"]
    v["lordo"] = v["annuo_composto"] + costo_anno
    v["netto_vero"] = v["lordo"] - costo_anno * rapporto
    v["segno_stima"] = np.sign(v["netto_stima"])
    v["segno_vero"] = np.sign(v["netto_vero"])
    v["cambia"] = v["segno_stima"] != v["segno_vero"]
    return v[["variante", "annuo_composto", "costo_bp_giorno", "lordo", "netto_vero", "segno_stima", "segno_vero", "cambia"]]


def main(modo: str) -> None:
    RIS.mkdir(exist_ok=True)
    if modo == "sviluppo":
        gg, _ = giorni()
        univ = universo_mensile(500)
        prezzi = pd.read_csv(DATI / "p30_prezzi_raw.csv", parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False)
        prezzi["prezzo_raw_mese_prima"] = pd.to_numeric(prezzi["prezzo_raw_mese_prima"], errors="coerce")
        d = carica("p30", univ, prezzi, gg)
        suff, anni = "", ANNI_SV
    else:
        from stock.ricerca.prova_030.scarica import calendario_chiuso, universo_chiuso
        gg = calendario_chiuso()
        prezzi = pd.read_csv(DATI / "p30_chiuso_prezzi_raw.csv", parse_dates=["mese"], dtype={"simbolo": str}, keep_default_na=False)
        prezzi["prezzo_raw_mese_prima"] = pd.to_numeric(prezzi["prezzo_raw_mese_prima"], errors="coerce")
        d = carica("p30_chiuso", universo_chiuso(), prezzi, gg)
        suff, anni = "_chiuso", sorted(d["anno"].unique())
    d = aggiungi_costi(d)
    t = tabella(d)
    t.to_csv(RIS / f"tabella_fascia_finestra_anno{suff}.csv", index=False)
    a = asta(d)
    a.to_csv(RIS / f"asta{suff}.csv", index=False)
    if modo == "sviluppo":
        s = sostituzione(t, d, anni)
        s.to_csv(RIS / "costi_per_fascia.csv", index=False)
        # rapporti con la stima: top 100 contro 0,02%, 101-500 contro 0,05% (media delle celle valide, tutti gli anni)
        riga = []
        for ora in ORE:
            for nome, a_, b_, stima in [("rango 1-100", 1, 100, STIMA_TOP100), ("rango 101-500", 101, 500, STIMA_ALTRE)]:
                x = d[(d["finestra"] == ora) & d["valida"] & (d["rango"] >= a_) & (d["rango"] <= b_)]
                riga.append(dict(gruppo=nome, finestra=ora, stima=stima, mezzo_scarto=x["mezzo_scarto"].mean(),
                                 rapporto_solo_scarto=x["mezzo_scarto"].mean() / stima,
                                 costo_con_dim_10000=(x["mezzo_scarto"] + x["dim_10000"]).mean(),
                                 rapporto_con_dim=(x["mezzo_scarto"] + x["dim_10000"]).mean() / stima, celle=len(x)))
        pd.DataFrame(riga).to_csv(RIS / "confronto_con_stima.csv", index=False)
    json.dump(dict(giorni=len(gg), giorni_senza_universo=d.attrs["giorni_senza_universo"], celle=len(d),
                   valide=int(d["valida"].sum()), troncate=int(d["troncata"].sum())), open(RIS / f"conti{suff}.json", "w"), indent=1)
    print(modo, "celle", len(d), "valide", int(d["valida"].sum()), "troncate", int(d["troncata"].sum()))


if __name__ == "__main__":
    main(sys.argv[1])
