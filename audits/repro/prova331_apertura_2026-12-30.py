"""Revisione del programma del periodo chiuso della prova 331 (`trecentotrentunesima_vault.py`), prima dell'apertura.
Non apre niente: dal 1° gennaio 2025 legge solo NOMI dei contratti e DATE (c'e' / non c'e' la candela, funding stimato si'/no), mai prezzi o rendimenti.
Uso dalla radice:  python3 -W ignore audits/repro/prova331_apertura_2026-12-30.py <parte> [cartella]
  nomi    contratti del pannello contro ESCLUSI, non_monete e la tabella dei tipi
  date    giorni e monete presenti nel 2025-2026 (solo maschere), funding stimato per mese, candele a 1 ora presenti (solo date)
  parita  C con F5 e con F5 con la tendenza rifatta sul 2021-2024 con le funzioni della prova e con il programma (basi salvate)
  secco   il programma su lunedi' diversi dentro il 2021-2024: 100 settimane, pannello tagliato all'ultima uscita, arresti provati, file scritti altrove
  taglio  nessuno sguardo nel futuro: stesso inizio, fine diversa -> stessa serie; dati prima dell'inizio cambiati -> cambia solo il riscaldamento
  base    da dove viene la differenza fra la base F5 rifatta oggi e quella salvata
"""
import json, sys, tempfile, time, types
from pathlib import Path
RAD = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAD))
import numpy as np, pandas as pd
from research.programma6 import seconda as sc, tipi_contratto as tc
from research.src import vault
DA = sc.giorno(2024, 12, 30)


def maschere():
    """Solo presenza: nessun prezzo esce da qui."""
    p = sc.pannello()
    m = {"t0": int(p["t0"]), "sim": list(p["simboli"]), "c": np.isfinite(p["close"]), "o": np.isfinite(p["open"]), "v": np.isfinite(p["quote_volume"]),
         "stim": np.asarray(p["funding_stimato"], bool), "coda": p["giorni_in_coda_tolti"], "non_monete": p["non_monete"], "rilanci": p["rilanci"]}
    del p
    return m


def nomi():
    m, T = maschere(), tc.leggi()
    nati = [s for j, s in enumerate(m["sim"]) if not m["c"][: DA + 2 - m["t0"], j].any()]
    senza = [s for s in m["sim"] if sc.simbolo_base(s, m["rilanci"])[0] not in T]
    no = [s for s in m["sim"] if s in T and not tc.e_moneta_ricerca(T[s])]
    ult = {s: sc.data(m["t0"] + int(np.flatnonzero(m["c"][:, m["sim"].index(s)])[-1])) for s in no}
    primo = lambda s: sc.data(m["t0"] + int(np.flatnonzero(m["c"][:, m["sim"].index(s)])[0]))
    return {"contratti": len(m["sim"]), "nati_dal_2025": len(nati), "in_ESCLUSI": [s for s in m["sim"] if s in sc.ESCLUSI],
            "non_moneta_oggi_ultima_candela_nel_pannello": {s: [ult[s], "tolti dal " + m["non_monete"].get(s, "?")] for s in no},
            "senza_tipo": {s: [primo(s), s in nati] for s in senza},
            "nati_non_COIN": [s for s in nati if s in T and T[s].get("underlyingType") != "COIN"],
            "nati_RWA_o_senza_etichetta": {s: T[s].get("underlyingSubType") for s in nati if s in T and (not T[s].get("underlyingSubType") or "RWA" in T[s]["underlyingSubType"])},
            "non_monete_tolte": sorted(m["non_monete"])}


def date():
    m = maschere(); t0 = m["t0"]; T = len(m["c"])
    n = m["c"].sum(axis=1); g = np.arange(T) + t0
    fuori = []
    for i in range(DA - t0 - 120, T):
        rif = np.median(n[max(0, i - 7):i + 8])
        if n[i] < 0.97 * rif:
            fuori.append([sc.data(t0 + i), int(n[i]), int(rif)])
    b = m["sim"].index("BTCUSDT")
    buchi = {}
    for j, s in enumerate(m["sim"]):
        ok = np.flatnonzero(m["c"][:, j])
        dentro = [i for i in range(ok[0], ok[-1]) if not m["c"][i, j] and i + t0 >= DA - 120]
        if dentro:
            buchi[s] = [len(dentro), sc.data(t0 + dentro[0]), sc.data(t0 + dentro[-1])]
    mesi = pd.to_datetime(g * 86400, unit="s").to_period("M").astype(str)
    st = {k: [int(m["stim"][mesi == k].sum()), int(m["c"][mesi == k].sum())] for k in sorted(set(mesi)) if k >= "2024-11"}
    return {"ultimo_giorno": sc.data(t0 + T - 1), "coda_tolti": m["coda"], "minimo_monete": int(n[DA - t0 - 120:].min()), "giorni_con_meno_del_97%": fuori,
            "btc_mancante": [sc.data(t0 + i) for i in range(DA - t0 - 120, T) if not m["c"][i, b]], "monete_con_buchi_dentro": buchi, "funding_stimato_per_mese": st,
            "open_senza_close": int((m["o"] != m["c"])[DA - t0:].sum())}


if __name__ == "__main__":
    parte = sys.argv[1]
    if parte in ("nomi", "date"):
        r = globals()[parte]()
    else:
        import importlib.util
        sp = importlib.util.spec_from_file_location("resto", Path(__file__).with_name("prova331_apertura_resto_2026-12-30.py"))
        mod = importlib.util.module_from_spec(sp); sp.loader.exec_module(mod)
        r = getattr(mod, parte)()
    f = Path(__file__).with_name(f"prova331_apertura_2026-12-30_esito_{parte}.json")
    f.write_text(json.dumps(r, indent=1, ensure_ascii=False, default=lambda z: z.item() if hasattr(z, "item") else str(z)))
    print(json.dumps(r, ensure_ascii=False, default=str)[:6000])
