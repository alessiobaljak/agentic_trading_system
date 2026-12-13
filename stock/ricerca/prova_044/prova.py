"""Prova 44: scorpori (10-12B). Regole: REGOLE.md, letture: VERIFICA.md.
Fase unica eseguita: elenco degli scorpori, filtro del valore, controlli «non misurabile». I rendimenti si calcolano SOLO se i controlli passano
(le regole dicono «non misurabile» invece di un numero). Lancio dalla radice: python3 -I -m stock.ricerca.prova_044.prova"""
from __future__ import annotations
import datetime, gzip, json, subprocess, sys
from pathlib import Path
import numpy as np
import pandas as pd

RADICE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RADICE))
from stock.ricerca import dati_comuni as dc, vault  # noqa: E402
from stock.ricerca.prova_044.scarica import elenco, OUT  # noqa: E402

QUI = Path(__file__).parent
MIN_VALORE = 150e6
MAX_USCITE_SENZA_DATO = 0.30
MIN_SCORPORI = 120
SEME = 0
VARIANTI = [(k, h, c) for k in (1, 21) for h in (126, 252) for c in ("SPY", "IWM")]


def commit():
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=RADICE, capture_output=True, text=True).stdout.strip()


def registra(variante, giorni, esito, note=""):
    f = QUI / "varianti.csv"
    k, h, c = variante
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 44,
                       "variante": f"k{k}_H{h}_{c}", "scala": "giornaliera", "commit": commit(), "seme": SEME, "giorni": giorni,
                       "sharpe": "", "annuo": "", "esito": esito, "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


def leggi(f):
    if not f.exists():
        return None
    with gzip.open(f, "rt") as h:
        return json.load(h)


def trova_10_12b(moduli, primo: pd.Timestamp):
    """Primo 10-12B/10-12B/A depositato prima del primo giorno e non oltre 540 giorni prima (il più recente dei validi)."""
    ok = [m for m in moduli or [] if primo - pd.Timedelta(days=540) <= pd.Timestamp(m[1]) < primo]
    return min(ok, key=lambda m: m[1]) if ok else None


def filtro_valore(simbolo, giorno_k: pd.Timestamp, azioni_fatti, cal) -> tuple[float, float, str]:
    """Valore = chiusura NON aggiustata del giorno k_filtro × ultimo numero di azioni depositato entro quel giorno. (valore, prezzo, motivo se manca)"""
    prezzi = dc.barre_alpaca(simbolo, "1Day", (giorno_k - pd.Timedelta(days=3)).strftime("%Y-%m-%d"), (giorno_k + pd.Timedelta(days=3)).strftime("%Y-%m-%d"), aggiustamento="raw")
    if prezzi is None or prezzi.empty:
        return np.nan, np.nan, "nessun prezzo"
    p = prezzi.copy(); p.index = pd.DatetimeIndex(p.index.tz_localize(None)).normalize()
    if giorno_k not in p.index:
        return np.nan, np.nan, "nessuna barra al giorno del filtro"
    px = float(p.loc[giorno_k, "Close"])
    if not azioni_fatti:
        return np.nan, px, "nessun numero di azioni"
    prima = [x for x in azioni_fatti if pd.Timestamp(x[1]) <= giorno_k]
    if not prima:
        return np.nan, px, "azioni solo dopo il giorno"
    val = max(prima, key=lambda x: (x[1], x[2]))[0]
    return px * float(val), px, ""


def main():
    q = elenco()
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2025-01-01")
    vault.controlla_serie(spy, prova=44)
    cal = pd.DatetimeIndex(spy.index.tz_localize(None)).normalize()
    stato = pd.read_csv(dc.DATI / "titoli_alpaca.csv", keep_default_na=False).set_index("simbolo")["stato"]
    righe = []
    for _, r in q.iterrows():
        primo = pd.Timestamp(r["ora"]).normalize()
        d = {"simbolo": r["simbolo"], "CIK": r["cik"], "primo_giorno": primo.date(), "stato_alpaca": stato.get(r["simbolo"], "")}
        if pd.isna(r["cik"]):
            d["esito"] = "senza CIK"; righe.append(d); continue
        s = leggi(OUT / f"sub_{int(r['cik']):010d}.json.gz")
        m = trova_10_12b(s["moduli"], primo) if s else None
        if m is None:
            d["esito"] = "nessun 10-12B"; righe.append(d); continue
        d["data_10_12B"] = m[1]
        if primo not in cal:
            d["esito"] = "primo giorno fuori dal calendario"; righe.append(d); continue
        i1 = cal.get_loc(primo)
        facts = leggi(OUT / f"facts_{int(r['cik']):010d}.json.gz")
        for nome, ik in (("21", i1 + 20), ("1", i1)):
            if ik >= len(cal):
                continue
            val, px, mot = filtro_valore(r["simbolo"], cal[ik], facts, cal)
            d[f"valore_g{nome}"] = val; d[f"motivo_g{nome}"] = mot
        d["esito"] = "scorporo" if True else ""
        righe.append(d)
    e = pd.DataFrame(righe)
    e["senza_dato_valore"] = e["esito"].eq("scorporo") & e.get("valore_g21").isna()
    e.to_csv(QUI / "elenco_scorpori.csv", index=False)
    scorp = e[e["esito"] == "scorporo"]
    ok21 = scorp[scorp["valore_g21"] >= MIN_VALORE]
    ok1 = scorp[scorp["valore_g1"] >= MIN_VALORE]
    senza_cik = e[e["esito"] == "senza CIK"]
    senza_valore = scorp[scorp["valore_g21"].isna()]
    senza_dato = pd.concat([senza_cik, senza_valore])
    usc = float((senza_dato["stato_alpaca"] == "inactive").mean()) if len(senza_dato) else 0.0
    out = {"quotazioni_2016_2023": int(len(e)), "senza_CIK": int(len(senza_cik)), "con_CIK": int(len(e) - len(senza_cik)),
           "con_10_12B": int(len(scorp)), "con_10_12B_per_anno": {int(a): int(n) for a, n in pd.to_datetime(scorp["primo_giorno"]).dt.year.value_counts().sort_index().items()},
           "scorpori_valore_g21_almeno_150M": int(len(ok21)), "scorpori_valore_g1_almeno_150M": int(len(ok1)),
           "senza_valore_g21_con_10_12B": int(len(senza_valore)), "senza_dato_totale": int(len(senza_dato)),
           "senza_dato_usciti": int((senza_dato["stato_alpaca"] == "inactive").sum()), "quota_usciti_fra_senza_dato": usc,
           "quota_senza_CIK_usciti_sul_totale": float(len(senza_cik) / len(e)),
           "quota_scorpori_sul_totale": float(len(scorp) / len(e)),
           "quota_scorpori_ok21_sul_totale": float(len(ok21) / len(e)),
           "limite_30": usc > MAX_USCITE_SENZA_DATO, "limite_120": len(ok21) < MIN_SCORPORI}
    out["non_misurabile"] = bool(out["limite_30"] or out["limite_120"])
    (QUI / "controlli.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if out["non_misurabile"]:
        mot = "NON MISURABILE: " + "; ".join(([f"{usc:.0%} dei senza dato sono usciti dalla borsa (limite 30%)"] if out["limite_30"] else [])
                                             + ([f"{len(ok21)} scorpori sotto il minimo di {MIN_SCORPORI}"] if out["limite_120"] else []))
        for v in VARIANTI:
            registra(v, 0, mot, f"rendimenti non calcolati per regola; scorpori ok {len(ok21)}, senza dato {len(senza_dato)}")
        return
    raise SystemExit("controlli superati: i rendimenti non sono implementati in questa fase (vedi RISULTATI)")


if __name__ == "__main__":
    main()
