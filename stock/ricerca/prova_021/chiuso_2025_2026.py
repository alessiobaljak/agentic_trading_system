"""Prova 21 -> 39, periodo chiuso 2025-2026: versione fissata «ASIMM | K=252 | tenuta 21 | quota 0,05 | copertura pari» con i costi misurati della prova 39.
Riusa senza modificarli motore.py, griglia.py, universo.py e prova_039/costi.py; cambia solo la fine dei dati (11 dicembre 2026): le barre giornaliere delle azioni
dalla 501a alla 2000a sono riscaricate dal 2016 con lo stesso metodo di scarica.py (gruppi da 50, `dati_comuni._barre_molti`, aggiustamento «all») in file chiuso_*,
cosi' i prezzi hanno tutti la stessa base di aggiustamento. Il conto gira intero dal 2016 e si tiene dal 2 gennaio 2025.
Lancio: python3 -m stock.ricerca.prova_021.chiuso_2025_2026 scarica   (poi, senza argomenti, il calcolo)"""
import sys
import time

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import chiuso_misure_a as cm

cm.apri(21)   # PRIMA di ogni lettura di dati del 2025 (chiave 21: la 021->039 e' la 21 con i costi misurati)
cg.attiva()
from stock.ricerca import dati_comuni as dc  # noqa: E402
from stock.ricerca.prova_021 import griglia as gr, motore as mo, universo as un  # noqa: E402
from stock.ricerca.prova_039 import costi as cs  # noqa: E402

D = dc.DATI
NOME = "ASIMM|K=252|tenuta=21|quota=0.05|copertura=pari"
FILE500 = D / "chiuso_giornalieri_universo_500.csv.gz"
NUOVE = D / "chiuso_p21_giornalieri_nuove.csv.gz"


def gruppi_da_scaricare():
    u = un.universo_piccole()
    g500 = pd.read_csv(FILE500, usecols=["simbolo"], dtype={"simbolo": str}, keep_default_na=False)["simbolo"].unique()
    nuove = sorted(set(u["simbolo"]) - set(g500))
    return nuove, (len(nuove) + 49) // 50


def scarica(ordine: str = "avanti") -> None:
    """Scarica i gruppi mancanti (file scritti in modo atomico, quindi piu' processi possono lavorare insieme: «avanti», «indietro» o «meta»)."""
    nuove, n_gruppi = gruppi_da_scaricare()
    t0 = time.time()
    ks = list(range(n_gruppi))
    ks = ks[::-1] if ordine == "indietro" else (ks[n_gruppi // 2:] + ks[:n_gruppi // 2] if ordine == "meta" else ks)
    print("simboli da scaricare", len(nuove), "gruppi", n_gruppi, "ordine", ordine, flush=True)
    for k in ks:
        f = D / f"chiuso_p21_gruppo_{k:03d}.csv.gz"
        if f.exists():
            continue
        i = k * 50
        righe = dc._barre_molti(nuove[i:i + 50], "1Day", "2016-01-01", "2026-12-12")
        d = pd.DataFrame(righe, columns=["simbolo", "ora", "Open", "High", "Low", "Close", "Volume", "PrezzoMedio"])
        if len(d):
            d["ora"] = pd.to_datetime(d["ora"], utc=True).dt.tz_convert(dc.NEW_YORK).dt.tz_localize(None).dt.normalize()
            d = d[d["ora"] <= cm.FINE]
        tmp = f.with_name(f.name + f".{ordine}.tmp")
        d.to_csv(tmp, index=False)
        tmp.rename(f)
        print(k, len(d), round(time.time() - t0), "s", flush=True)


def unisci() -> None:
    nuove, n_gruppi = gruppi_da_scaricare()
    mancano = [k for k in range(n_gruppi) if not (D / f"chiuso_p21_gruppo_{k:03d}.csv.gz").exists()]
    assert not mancano, f"gruppi mancanti: {mancano}"
    def leggi(f):   # i gruppi scritti dai processi in parallelo sono testo semplice (nome .tmp senza .gz), il primo e' compresso
        comp = "gzip" if f.read_bytes()[:2] == b"\x1f\x8b" else None
        return pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False, na_values={"PrezzoMedio": [""]}, compression=comp)

    tutti = pd.concat([leggi(D / f"chiuso_p21_gruppo_{k:03d}.csv.gz") for k in range(n_gruppi)])
    tmp = NUOVE.with_name(NUOVE.name + ".tmp")
    tutti.to_csv(tmp, index=False, compression="gzip")
    tmp.rename(NUOVE)
    print("righe", len(tutti), "simboli", tutti["simbolo"].nunique(), "su", len(nuove))


def costruisci_esteso():
    """mo.costruisci() con i due file di dati estesi al posto di quelli del 2016-2024 (unica differenza: i nomi dei file)."""
    mo.FILE_NUOVE = NUOVE
    letto = pd.read_csv

    def rileggi(percorso, *a, **k):
        if str(percorso) == str(D / "giornalieri_universo_500.csv.gz"):
            percorso = FILE500
        return letto(percorso, *a, **k)

    pd.read_csv = rileggi
    try:
        return mo.costruisci()
    finally:
        pd.read_csv = letto


def main():
    c = cs.tabella()[("rango 251-500", "chiusura")] * 1.5
    mo.LATI = np.array([c, c, c])
    v = [x for x in gr.griglia() if x["nome"] == NOME]
    assert len(v) == 1
    v = v[0]
    p21 = costruisci_esteso()
    sig = mo.segnale(p21, v)
    cl = mo.classifica(sig, p21)
    P, Ps, prima, k = mo.posizioni(cl, p21, v["quota"], v["copertura"])
    r = mo.simula(P, Ps, v["tenuta"], p21, prima)
    netta = r["netta"]
    vecchia = pd.read_csv(cs.QUI / "risultati/p21_misurato/serie_nette.csv.gz", index_col=0, parse_dates=True)[NOME].dropna()
    com = vecchia.index.intersection(netta.index)
    dif = (netta.reindex(com) - vecchia.reindex(com)).abs()
    ctl = (f"controllo sul 2016-2024: {len(com)} giorni in comune, scarto massimo {dif.max():.2e}, giorni sopra 1e-6: {int((dif > 1e-6).sum())}, "
           f"correlazione {np.corrcoef(netta.reindex(com), vecchia.reindex(com))[0, 1]:.4f}, Sharpe salvata {cm.sharpe(vecchia):.3f} / rifatta {cm.sharpe(netta.reindex(com)):.3f}")
    print(ctl)
    QUI = cs.QUI.parent / "prova_021"
    netta.to_csv(QUI / "risultati/chiuso_serie_ASIMM_K252_H21_completa.csv", header=["netto"])
    serie = netta[netta.index >= cm.INIZIO]
    m = cm.misura(serie, cm.spy_tenuto(), 21, "021->039 · serie_nette · ASIMM|K=252|tenuta=21|quota=0.05|pari (costi misurati)", tipo="E")
    m["costo_bp_giorno"] = float(r["costi"][r["costi"].index >= cm.INIZIO].mean() * 1e4)
    ns = r["netta_senza_salti"][r["netta_senza_salti"].index >= cm.INIZIO]
    m["sharpe_senza_salti_sopra_100pct"] = cm.sharpe(ns - cm.contanti(ns.index))
    top = serie.nlargest(5)
    m["somma_5_giorni_migliori"] = float(top.sum())
    m["somma_totale_serie"] = float(serie.sum())
    cm.salva(m, QUI)
    come = (f"Segnale asimmetria a 252 giorni, tenuta 21 giorni, 5% piu' alto comprato e 5% piu' basso venduto, universo dalla 501a alla 2000a azione piu' scambiata del mese prima "
            f"(dati Alpaca «all» fino all'11 dicembre 2026), costi misurati della prova 39 (fascia 251-500 x 1,5 per tutte, come in `lancia.py`). Il conto gira intero 2016-2026 e si taglia dal 2 gennaio 2025. "
            f"{ctl}. Costo medio nel periodo chiuso {m['costo_bp_giorno']:.2f} punti base al giorno. Controlli sugli estremi: Sharpe oltre i contanti azzerando i rendimenti di un titolo sopra +100% in un giorno {m['sharpe_senza_salti_sopra_100pct']:.3f}; i 5 giorni migliori valgono {m['somma_5_giorni_migliori']*100:.1f} punti su {m['somma_totale_serie']*100:.1f} di somma dei rendimenti giornalieri. Tipo E (lunghi e corti in pari): conto = serie + contanti.")
    cm.scrivi_md(m, QUI, come)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "scarica":
        scarica(sys.argv[2] if len(sys.argv) > 2 else "avanti")
    elif len(sys.argv) > 1 and sys.argv[1] == "unisci":
        unisci()
    else:
        main()
