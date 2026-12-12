"""Programma 7, prova 191 (CENTONOVANTUNESIMA.md): la stagionalita' oraria di Bitcoin ed Ether.
Long 100% ogni giorno dall'apertura della candela delle 21:00 UTC all'apertura di quella delle 23:00; ordini limite in entrata e in uscita
(come la 56: limite all'apertura per un'ora, poi a mercato + movimento contro). Solo periodo di sviluppo (research/VAULT.md).

Uso: python3 -m research.programma7.centonovantunesima cancello | prova
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centonovantunesima"
ID, SEME = "centonovantunesima", 191
VAR = {"A": "BTCUSDT", "B": "ETHUSDT"}
ORA_IN, ORA_OUT = 21, 23
REGOLAMENTI = (0, 8, 16)
GIORNO0 = 18628                  # 2021-01-01
PRIMO_LUNEDI = 18631             # 2021-01-04
MAKER, TAKER = 0.0002, 0.0005


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def conv(o):
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def lunedi(g):
    g = np.asarray(g, dtype=np.int64)
    return ((g + 3) // 7) * 7 - 3


def giorni_pieni(vault) -> np.ndarray:
    """Solo le settimane intere lunedi'-domenica dentro lo sviluppo: dal 4 gennaio 2021 all'ultima domenica <= 31 dicembre 2024."""
    ultimo_lun = int(lunedi(vault.GIORNO_FINE - 6))
    return np.arange(PRIMO_LUNEDI, ultimo_lun + 7, dtype=np.int64)


def costo_limite(o, h, l, p1, compra, a_mercato):
    """Come cinquantaseiesima.costo_limite: limite eseguito se il prezzo lo attraversa nell'ora (costo MAKER); altrimenti mercato
    all'apertura dell'ora dopo: costo a mercato + il movimento contro. Se manca l'ora dopo: solo il costo a mercato."""
    if (l < o) if compra else (h > o):
        return MAKER, "limite"
    if not np.isfinite(p1):
        return a_mercato, "mercato_senza_ora_dopo"
    contro = (p1 / o - 1) if compra else (1 - p1 / o)
    return a_mercato + contro, "mercato"


def conto(ore: pd.DataFrame, giorni: np.ndarray, simbolo: str, ritardo: int = 0) -> tuple:
    from research.programma5.strumenti import motore5 as m5
    a_mercato = TAKER + m5.scarto(simbolo)
    ix = ore.index
    O, H, L = ore["open"], ore["high"], ore["low"]
    righe, saltati = [], []
    n_regol = 0
    for g in giorni:
        hi, ho = int(g) * 24 + ORA_IN + ritardo, int(g) * 24 + ORA_OUT
        if hi not in ix or ho not in ix or not np.isfinite([O[hi], O[ho], H[hi], L[hi], H[ho], L[ho]]).all():
            saltati.append(int(g))
            continue
        n_regol += sum(1 for h in range(hi, ho) if h % 24 in REGOLAMENTI)      # regolamenti con la posizione aperta (ore intere [hi, ho))
        pi = O[hi + 1] if (hi + 1) in ix else np.nan
        po = O[ho + 1] if (ho + 1) in ix else np.nan
        ci, ti = costo_limite(O[hi], H[hi], L[hi], pi, True, a_mercato)
        co, to = costo_limite(O[ho], H[ho], L[ho], po, False, a_mercato)
        lordo = float(O[ho] / O[hi] - 1)
        righe.append((int(g), lordo, ci + co, 0.0, ti, to))
    d = pd.DataFrame(righe, columns=["giorno", "lordo", "spese", "funding", "tipo_in", "tipo_out"]).set_index("giorno")
    d["netto"] = d["lordo"] - d["spese"] - d["funding"]
    return d, saltati, n_regol


def cancello() -> dict:
    from research.src import vault
    giorni = giorni_pieni(vault)
    out = {"giorni_della_finestra": int(len(giorni)), "primo": int(giorni[0]), "ultimo": int(giorni[-1]), "ultimo_dentro_sviluppo": bool(giorni[-1] <= vault.GIORNO_FINE)}
    for k, s in VAR.items():
        ore = vault.ore_sviluppo(s)
        assert ore.index.max() < vault.ORA_FINE
        d, saltati, nreg = conto(ore, giorni, s)
        anno = pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year
        out[k] = {"giorni_con_le_due_candele": int(len(d)), "giorni_saltati": len(saltati), "primi_saltati": saltati[:10], "regolamenti_nell_intervallo": int(nreg),
                  "spesa_media_per_giro_per_anno": {int(a): float(d["spese"][anno == a].mean()) for a in sorted(set(anno))},
                  "quota_limite_in": float((d["tipo_in"] == "limite").mean()), "quota_limite_out": float((d["tipo_out"] == "limite").mean()),
                  "uscite_a_mercato_dopo_le_23": int((d["tipo_out"] != "limite").sum())}
    RIS.mkdir(exist_ok=True)
    (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=conv))
    print(json.dumps(out, indent=1, default=conv))
    return out


def misure(netto_g: pd.Series, spese_g: pd.Series, lordo_g: pd.Series) -> dict:
    x = netto_g.to_numpy()
    sd = x.std(ddof=1)
    eq = np.cumprod(1 + x)
    anni = len(x) / 365.25
    anno = pd.to_datetime(netto_g.index.to_numpy() * 86400, unit="s").year
    return {"giorni": int(len(x)), "lordo_medio_giorno": float(lordo_g.mean()), "netto_medio_giorno": float(x.mean()), "spese_medie_giro": float(spese_g.mean()),
            "composto_totale": float(eq[-1] - 1), "composto_annuo": float(eq[-1] ** (1 / anni) - 1),
            "sharpe_365": float(x.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0,
            "discesa_max_giornaliera": float((eq / np.maximum.accumulate(eq) - 1).min()),
            "per_anno": {int(a): {"lordo_somma": float(lordo_g[anno == a].sum()), "spese_somma": float(spese_g[anno == a].sum()), "netto_somma": float(x[anno == a].sum()),
                                  "netto_composto": float(np.prod(1 + x[anno == a]) - 1), "spesa_media_giro": float(spese_g[anno == a].mean())} for a in sorted(set(anno))}}


def prova() -> int:
    from research.programma6 import asticella as ast, terza as te, seconda as sc
    from research.src import prove, vault
    cm = commit()
    RIS.mkdir(parents=True, exist_ok=True)
    giorni = giorni_pieni(vault)
    scala = "giornaliera (21:00-23:00 UTC), serie sommata per settimana lunedi'-domenica; sviluppo fino al 31 dicembre 2024"
    par = {k: {"simbolo": s, "ora_entrata_utc": ORA_IN, "ora_uscita_utc": ORA_OUT, "esposizione": 1.0, "lato": "long", "ordini": "limite 0,02% con ritorno a mercato 0,05% + scarto",
               "funding": "zero (nessun regolamento nell'intervallo)", "periodo": f"{sc.data(int(giorni[0]))}..{sc.data(int(giorni[-1]))}"} for k, s in VAR.items()}
    rif = {k: pd.read_csv(QUI / f, index_col=0)["netto"] for k, f in (("F5", "risultati_ventiquattresima/settimane_F5.csv.gz"), ("G1", "risultati_prima/settimane_G1.csv.gz"))}
    rif = {k: x[(x.index >= PRIMO_LUNEDI) & (x.index + 6 <= vault.GIORNO_FINE)] for k, x in rif.items()}
    ps_btc = None
    sett, dett, ris, rit = {}, {}, {}, {}
    for nome, s in VAR.items():
        try:
            ore = vault.ore_sviluppo(s)
            d, saltati, nreg = conto(ore, giorni, s)
            dr, _, _ = conto(ore, giorni, s, ritardo=1)
            vault.controlla_serie(d["netto"], "giorni")
            m = misure(d["netto"], d["spese"], d["lordo"])
            m["giorni_saltati"], m["regolamenti_nell_intervallo"] = len(saltati), int(nreg)
            m["uscite_a_mercato_dopo_le_23"] = int((d["tipo_out"] != "limite").sum())
            m["entrate_a_mercato"] = int((d["tipo_in"] != "limite").sum())
            lun = lunedi(d.index.to_numpy())
            w = d["netto"].groupby(lun).sum()
            w.index = w.index.astype(int)
            vault.controlla_serie(w, "settimane")
            sett[nome], dett[nome] = w, d
            anno_d = pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year
            m["senza_2021_2022_composto"] = float(np.prod(1 + d["netto"].to_numpy()[anno_d >= 2023]) - 1)
            m["senza_2021_2022_lordo_somma"] = float(d["lordo"].to_numpy()[anno_d >= 2023].sum())
            x23 = d["netto"].to_numpy()[anno_d >= 2023]
            m["solo_2023_2024"] = {"giorni": int(len(x23)), "composto": float(np.prod(1 + x23) - 1), "netto_medio_giorno": float(x23.mean()),
                                   "sharpe_365": float(x23.mean() / x23.std(ddof=1) * math.sqrt(365)), "t_semplice": float(x23.mean() / x23.std(ddof=1) * math.sqrt(len(x23)))}
            mr = misure(dr["netto"], dr["spese"], dr["lordo"])
            rit[nome] = {k: mr[k] for k in ("giorni", "lordo_medio_giorno", "netto_medio_giorno", "spese_medie_giro", "composto_totale", "composto_annuo", "sharpe_365")}
            rit[nome]["per_anno_netto_composto"] = {a: v["netto_composto"] for a, v in mr["per_anno"].items()}
            m["ritardo_un_ora_entrata"] = rit[nome]
            # beta verso Bitcoin: rendimento giornaliero (apertura 00:00 -> 00:00 dopo) del Bitcoin sugli stessi giorni
            ob = vault.ore_sviluppo("BTCUSDT")["open"]
            gi = d.index.to_numpy()
            ok = np.array([(int(g) * 24 in ob.index) and ((int(g) + 1) * 24 in ob.index) for g in gi])
            rb = np.array([ob[(int(g) + 1) * 24] / ob[int(g) * 24] - 1 for g in gi[ok]])
            bb = np.polyfit(rb, d["netto"].to_numpy()[ok], 1)
            m["beta_btc_giornaliero"] = float(bb[0])
            m["correlazione_btc_giornaliera"] = float(np.corrcoef(rb, d["netto"].to_numpy()[ok])[0, 1])
            for k in ("F5", "G1"):
                j = w.index.intersection(rif[k].index)
                m[f"corr_{k}"] = float(np.corrcoef(w.loc[j], rif[k].loc[j])[0, 1])
                m[f"corr_{k}_settimane"] = int(len(j))
            ris[nome] = m
            print(f"[{nome}] giorni {m['giorni']} lordo/g {1e4 * m['lordo_medio_giorno']:+.1f}pt netto/g {1e4 * m['netto_medio_giorno']:+.1f}pt composto annuo {100 * m['composto_annuo']:+.1f}% sharpe {m['sharpe_365']:.2f} disc {100 * m['discesa_max_giornaliera']:.1f}%", flush=True)
        except Exception as e:  # noqa: BLE001
            prove.registra(ID, nome, par[nome], scala, 0, {"errore": repr(e)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e!r}", flush=True)
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s_[s_.index <= ultimo_lunedi] for n, s_ in serie_m.items()}
    nuove = {f"191 {k}": v for k, v in sett.items()}
    comp = {k: {a: v["netto_composto"] for a, v in ris[k]["per_anno"].items()} for k in sett}
    mis = {f"191 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["composto_annuo"], "per_anno": comp[k]} for k in sett}
    ex = ast.esame(nuove, mis, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
    for nome in sett:
        iv = ex["candidate"][f"191 {nome}"]["in_vigore"]
        m = ris[nome]
        m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"191 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        m["esame"]["gruppo"] = ex["candidate"][f"191 {nome}"]["gruppo"]
        c1 = iv["esito"] == "PROMETTENTE"
        c2 = m["solo_2023_2024"]["composto"] > 0
        c3 = m["ritardo_un_ora_entrata"]["composto_totale"] > 0
        m["promettente"] = bool(c1 and c2 and c3)
        m["condizioni"] = {"esame_in_vigore_promettente": bool(c1), "netto_positivo_2023_2024": bool(c2), "ritardo_un_ora_non_annulla_del_tutto": bool(c3)}
        sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
        dett[nome].to_csv(RIS / f"giorni_{nome}.csv.gz")
        prove.registra(ID, nome, par[nome], scala, m["giorni"],
                       {"lordo_giorno": m["lordo_medio_giorno"], "netto_giorno": m["netto_medio_giorno"], "composto_annuo": m["composto_annuo"], "sharpe_365": m["sharpe_365"],
                        "discesa_max": m["discesa_max_giornaliera"], "t": iv["t"], "p": iv["probabilita"], "per_anno_composto": comp[nome], "spese_giro": m["spese_medie_giro"],
                        "composto_2023_2024": m["solo_2023_2024"]["composto"], "ritardo_composto_totale": m["ritardo_un_ora_entrata"]["composto_totale"]},
                       iv["esito"] + ("; promettente" if m["promettente"] else "; non promettente"), note="regole 0b19e49; costi del motore ufficiale", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "varianti": ris}, indent=1, default=conv))
    for nome in sett:
        m = ris[nome]
        print(f"{nome}: {m['esame']['esito']} t {m['esame']['t']:.2f} p {m['esame']['probabilita']:.2f} | 2023-24 {100 * m['solo_2023_2024']['composto']:+.1f}% | ritardo {100 * m['ritardo_un_ora_entrata']['composto_totale']:+.1f}% | promettente {m['promettente']}")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "cancello":
        cancello()
        raise SystemExit(0)
    if modo == "prova":
        raise SystemExit(prova())
    print(__doc__)
    raise SystemExit(2)
