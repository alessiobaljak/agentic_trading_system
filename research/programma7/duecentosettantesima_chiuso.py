"""Prova 270 sul periodo chiuso (regole: sezione finale di `DUECENTOSETTANTESIMA.md`, 7416e4c). Importa il codice della 270 cosi' com'e'.

Uso:
  python3 -m research.programma7.duecentosettantesima_chiuso sviluppo   # rifa' G1, G11, G1N su Bybit 2022-2024 e controlla i numeri gia' scritti
  python3 -m research.programma7.duecentosettantesima_chiuso chiuso     # SOLO dopo l'apertura scritta da `vault.segna_apertura(270, ...)`
Il ramo «chiuso» chiama prima `vault._deve_essere_aperto(270)` e solo dopo legge i file di Bybit 2025-2026 e il pannello di Binance.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.src import prove, vault
from research.programma7 import duecentosettantesima as m

QUI = Path(__file__).parent
RIS = QUI / "risultati_duecentosettantesima_chiuso"
PROVA = 270
ID = m.ID
VARIANTI = ("G1", "G11", "G1N")
GIORNO_INIZIO_CHIUSO = vault.GIORNO_FINE - 1          # 30 dicembre 2024 (lunedi'): il giorno dopo l'ultima settimana intera dello sviluppo (domenica 29)
BASI = (QUI / "risultati_duecentocinquantottesima_chiuso" / "giorni_chiuso_G1_senza_regola.csv.gz",
        QUI.parents[1] / "allocazione" / "confronto_gennaio" / "strategia_G1.csv.gz")


def fine_del_download() -> int:
    """Ultimo giorno INTERO con dati di Bybit: dal LEGGIMI («finito il AAAA-MM-GG HH:MM UTC»). Il giorno in cui il download e' finito non e' intero
    (la sua candela chiude a mezzanotte e l'ultimo regolamento del funding del giorno e' alle 00:00 del dopo): vale il giorno prima.
    In piu', nel ramo chiuso si controlla sui dati: il giorno non puo' superare l'ultima candela ne' l'ultimo regolamento del funding."""
    t = (m.BYBIT / "LEGGIMI.md").read_text()
    r = re.search(r"finito il (\d{4}-\d\d-\d\d) (\d\d):(\d\d)", t)
    d = datetime.strptime(f"{r.group(1)} {r.group(2)}:{r.group(3)}", "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    return int(d.timestamp() // 86400) - 1


def ultimo_giorno_dai_dati(anni: tuple) -> int:
    """Ultimo giorno intero dai file letti: min(ultima candela giornaliera con almeno il 90% delle monete dei 7 giorni prima,
    ultimo giorno di tenuta del funding con un regolamento, per quel giorno intero fino al regolamento delle 00:00 del dopo), e il limite del download."""
    c = pd.concat([pd.read_csv(m.BYBIT / f"candele_{a}.csv.gz", usecols=["simbolo", "ts"]) for a in anni])
    n = (c["ts"] // 86_400_000).value_counts().sort_index()
    ult = int(n.index.max())
    while ult > int(n.index.min()) and n.loc[ult] < 0.9 * n.loc[ult - 7: ult - 1].mean():
        ult -= 1
    fu = pd.concat([pd.read_csv(m.BYBIT / f"funding_{a}.csv.gz", usecols=["ts"]) for a in anni])
    fu = fu[fu["ts"] > 1_500_000_000_000]
    ult_f = int((fu["ts"].max() // 60_000 - 1) // 1440) - 1       # l'ultima tenuta con tutti i regolamenti, fino a quello delle 00:00 del dopo
    return min(ult, ult_f, fine_del_download())


def completa_settimana(pan: dict) -> dict:
    """Aggiunge giorni vuoti (prezzi NaN, funding 0) fino alla domenica, perche' `terza.settimane` conta solo settimane intere: l'universo dell'ultima
    settimana parziale esiste dal suo lunedi'. I giorni aggiunti non entrano nei conti (si tolgono dopo)."""
    T = pan["close"].shape[0]
    ultimo = pan["t0"] + T - 1
    extra = (3 - ultimo) % 7           # giorno 0 = giovedi': la domenica ha giorno%7 == 3
    if extra == 0:
        return pan
    p = dict(pan)
    for k in ("open", "high", "low", "close", "quote_volume"):
        p[k] = np.vstack([pan[k], np.full((extra, pan[k].shape[1]), np.nan)])
    p["funding"] = np.vstack([pan["funding"], np.zeros((extra, pan["funding"].shape[1]))])
    p["funding_riempito"] = np.vstack([pan["funding_riempito"], np.zeros((extra, pan["funding"].shape[1]), bool)])
    return p


def sviluppo() -> int:
    """(a): rifa' le tre su Bybit 2022-2024 con il codice della 270 e confronta con quello che e' scritto."""
    cm = m.commit()
    pan = m.pannello_bybit()
    r = m.calcola(pan, m.costi_bybit(pan["simboli"]), m.SCALA300, ore_di=None)
    scritto = json.loads((m.RIS / "risultati.json").read_text())["varianti"]
    esito, righe = {}, []
    for v in VARIANTI:
        g = r["giorni"][v]
        ris = pd.read_csv(m.RIS / f"giorni_{v}.csv.gz")
        ok_giorni = bool(np.array_equal(g["giorno"].to_numpy(), ris["giorno"].to_numpy()))
        dmax = float(np.abs(g["netto"].to_numpy() - ris["rendimento"].to_numpy()).max()) if ok_giorni else None
        dcap = float(np.abs(np.cumprod(1 + g["netto"].to_numpy()) / ris["capitale_fine_giorno"].to_numpy() - 1).max()) if ok_giorni else None
        x = m.serie_giorni(g)
        x = x[x.index >= sc.giorno(2022, 1, 3)]
        mm = m.misure_giorni(x)
        sc_ = scritto[v]["bybit"]
        dm = max(abs(mm[k] - sc_[k]) for k in ("annuo_composto", "sharpe_365", "discesa_fine_giorno", "rendimento_composto"))
        dy = max(abs(mm["per_anno_composto"][a] - sc_["per_anno_composto"][str(a)]) for a in mm["per_anno_composto"])
        esito[v] = {"stessi_giorni": ok_giorni, "diff_max_rendimento_giorno": dmax, "diff_max_capitale_relativa": dcap, "diff_max_misure": dm, "diff_max_per_anno": dy,
                    "annuo": mm["annuo_composto"], "sharpe": mm["sharpe_365"], "discesa": mm["discesa_fine_giorno"]}
        righe.append(f"{v}: giorni uguali {ok_giorni}, diff giorno {dmax:.1e}, capitale {dcap:.1e}, misure {dm:.1e}, anni {dy:.1e}; annuo {mm['annuo_composto']:+.1%} sharpe {mm['sharpe_365']:.2f} dd {mm['discesa_fine_giorno']:.1%}")
    torna = all(e["stessi_giorni"] and e["diff_max_rendimento_giorno"] < 1e-12 and e["diff_max_misure"] < 1e-9 and e["diff_max_per_anno"] < 1e-9 for e in esito.values())
    # prova dell'ultimo giorno intero, solo dal LEGGIMI (nessun file di dati del periodo chiuso aperto)
    lim = fine_del_download()
    ultimo_lun = int(r["ps"]["lunedi"][-1])
    prove.registra(ID, "D0_controllo_sviluppo", {"anni": list(m.ANNI), "scala": m.SCALA300, "esecuzione": "mercato"}, "giornaliero", len(r["giorni_idx"]),
                   {"torna": torna, **esito, "ultimo_giorno_intero_dal_LEGGIMI": lim, "ultimo_lunedi_sviluppo": ultimo_lun},
                   "il programma del periodo chiuso ridà i numeri già scritti" if torna else "NON TORNA", seme=m.SEME, commit=cm)
    print("\n".join(righe))
    print(f"TORNA: {torna}; ultimo giorno intero di Bybit dal LEGGIMI: {sc.data(lim)} (giorno {lim}); ultimo lunedi dello sviluppo {sc.data(ultimo_lun)}")
    return 0 if torna else 1


def chiuso() -> int:
    """(b): SOLO con l'apertura scritta. Prima il controllo dell'apertura, solo dopo la lettura dei file del 2025 e del 2026."""
    vault._deve_essere_aperto(PROVA)
    RIS.mkdir(parents=True, exist_ok=True)
    cm = m.commit()
    anni = m.ANNI + (2025, 2026)
    fine = ultimo_giorno_dai_dati(anni)
    pan = completa_settimana(m.pannello_bybit(anni, fine=fine))
    pb = vault.pannello_aperto(PROVA)
    pb = completa_settimana({**pb, **{k: pb[k][: fine - pb["t0"] + 1] for k in ("open", "high", "low", "close", "quote_volume", "funding")},
                             "funding_riempito": np.zeros((fine - pb["t0"] + 1, len(pb["simboli"])), bool)})
    by = m.calcola(pan, m.costi_bybit(pan["simboli"]), m.SCALA300, ore_di=None)
    bm = m.calcola(pb, sc.costi_moneta(pb["simboli"]), m.SCALA300, ore_di=None)       # Binance tutto a mercato, senza stop
    dal = GIORNO_INIZIO_CHIUSO + 1                                                     # 30 dicembre 2024
    basi = {p.name: pd.read_csv(p) for p in BASI}
    out = {"commit": cm, "ultimo_giorno": int(fine), "ultimo_giorno_data": sc.data(fine), "primo_giorno": int(dal), "primo_giorno_data": sc.data(dal), "varianti": {}}
    ur_b = by["ps"]["U"].sum(axis=1)
    lun = by["ps"]["lunedi"]
    out["monete_universo_bybit"] = {"media": float(ur_b[(lun >= dal) & (lun <= fine)].mean())}
    rb1 = None
    for v in VARIANTI:
        gb, gm = by["giorni"][v], bm["giorni"][v]
        rb = m.serie_giorni(gb)
        rm = m.serie_giorni(gm)
        rb, rm = rb[(rb.index >= dal) & (rb.index <= fine)], rm[(rm.index >= dal) & (rm.index <= fine)]
        ci = rb.index.intersection(rm.index)
        Wb = by["W"][v][(by["giorni_idx"] >= dal) & (by["giorni_idx"] <= fine)]
        mon = float((Wb != 0).sum(axis=1).mean())
        mis = m.misure_giorni(rb)
        info = {"bybit": mis, "binance_mercato": m.misure_giorni(rm.loc[ci]), "monete_in_media": mon,
                "correlazione_giorni": float(np.corrcoef(rb.loc[ci], rm.loc[ci])[0, 1]), "miscela_meta_meta": m.misure_giorni(0.5 * rb.loc[ci] + 0.5 * rm.loc[ci]), "giorni": int(len(ci))}
        pd.DataFrame({"giorno": rb.index, "rendimento": rb.to_numpy(), "capitale_fine_giorno": np.cumprod(1 + rb.to_numpy())}).to_csv(RIS / f"giorni_{v}_bybit.csv.gz", index=False)
        pd.DataFrame({"giorno": rm.index, "rendimento": rm.to_numpy(), "capitale_fine_giorno": np.cumprod(1 + rm.to_numpy())}).to_csv(RIS / f"giorni_{v}_binance_mercato.csv.gz", index=False)
        if v == "G1":
            for nome, b in basi.items():
                b = b.set_index("giorno")["rendimento"]
                b = b[(b.index >= dal) & (b.index <= fine)]
                c2 = b.index.intersection(rb.index)
                info["base_" + nome] = {**m.misure_giorni(b), "corr_con_bybit": float(np.corrcoef(b.loc[c2], rb.loc[c2])[0, 1]), "giorni_in_comune": int(len(c2))}
        out["varianti"][v] = info
        prove.registra(ID, f"CH_{v}", {"esposizione": "300%", "esecuzione": "mercato", "dal": sc.data(dal), "al": sc.data(fine), "dati": "Bybit 2020-2026 (apertura 270)"},
                       "giornaliero", info["giorni"], {"annuo_composto": mis["annuo_composto"], "sharpe_365": mis["sharpe_365"], "dd": mis["discesa_fine_giorno"],
                                                       "per_anno_composto": mis["per_anno_composto"], "corr_binance": info["correlazione_giorni"]},
                       "periodo chiuso, solo da mostrare", seme=m.SEME, commit=cm)
    (RIS / "risultati_chiuso.json").write_text(json.dumps(out, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    print(f"periodo chiuso {out['primo_giorno_data']} - {out['ultimo_giorno_data']}")
    for v, i in out["varianti"].items():
        a, b = i["bybit"], i["binance_mercato"]
        print(f"{v} Bybit annuo {a['annuo_composto']:+.1%} sharpe {a['sharpe_365']:.2f} dd {a['discesa_fine_giorno']:.1%} anni {a['per_anno_composto']} monete {i['monete_in_media']:.1f} | "
              f"Binance mercato annuo {b['annuo_composto']:+.1%} sharpe {b['sharpe_365']:.2f} | corr {i['correlazione_giorni']:.2f} miscela sharpe {i['miscela_meta_meta']['sharpe_365']:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(sviluppo() if sys.argv[1:] == ["sviluppo"] else chiuso() if sys.argv[1:] == ["chiuso"] else print(__doc__) or 2)
