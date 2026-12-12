"""Programma 7, prova 201 (DUECENTUNESIMA.md): incassare il funding solo nelle 2 ore intorno al regolamento.
A: corto se il funding precedente (equivalente a 8 ore) e' >= +0,10%; B: lungo se e' <= -0,10%. Regolamenti delle 00, 08, 16 UTC; entrata
all'apertura dell'ora prima, uscita all'apertura dell'ora dopo; 150 monete per volume; 5% del conto a evento, al massimo 30 eventi
(150%) nello stesso istante; ordini limite come la 56/191. Solo periodo di sviluppo (research/VAULT.md).

Uso: python3 -m research.programma7.duecentunesima cancello | prova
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
RIS = QUI / "risultati_duecentunesima"
ID, SEME = "duecentunesima", 201
SOGLIA = 0.001                      # 0,10% (equivalente a 8 ore)
PESO, MAX_EVENTI, N_MONETE, GIORNI_VOL = 0.05, 30, 150, 30
SOGLIE_EVENTI = {"A": 1500, "B": 500}
SOGLIA_FUNDING = 0.0008             # 0,08 punti percentuali
REGOLAMENTI = (0, 8, 16)
PRIMO_LUNEDI = 18631                # 2021-01-04
MAKER, TAKER = 0.0002, 0.0005
LATO = {"A": -1, "B": +1}           # A corto, B lungo


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:  # noqa: BLE001
        return ""


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def lunedi(g):
    g = np.asarray(g, dtype=np.int64)
    return ((g + 3) // 7) * 7 - 3


def giorni_pieni(vault) -> np.ndarray:
    ultimo_lun = int(lunedi(vault.GIORNO_FINE - 6))
    return np.arange(PRIMO_LUNEDI, ultimo_lun + 7, dtype=np.int64)


def costo_limite(o, h, l, p1, compra, a_mercato):
    """Come cinquantaseiesima.costo_limite / centonovantunesima.costo_limite."""
    if (l < o) if compra else (h > o):
        return MAKER, "limite"
    if not np.isfinite(p1):
        return a_mercato, "mercato_senza_ora_dopo"
    contro = (p1 / o - 1) if compra else (1 - p1 / o)
    return a_mercato + contro, "mercato"


# ---------------------------------------------------------------------------------------------------------------------------
# eventi dal solo funding e dall'universo (nessun prezzo)
# ---------------------------------------------------------------------------------------------------------------------------

def regolamenti(pan: dict, s: str):
    """Ore intere (dall'epoca) e tassi dei regolamenti fino alla fine dello sviluppo (archivio, `api=False`)."""
    from research.programma6 import seconda as sc
    from research.src import vault
    base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
    arch, _, _, _ = sc._regolamenti(base, api=False)
    d = arch.drop_duplicates("ts").sort_values("ts")
    d = d[d["ts"] < vault.ORA_FINE * 3_600_000]
    ts = d["ts"].to_numpy(np.int64)
    giorno = ts // 86_400_000
    m = np.ones(len(d), bool)
    if dal is not None:
        m &= giorno >= dal
    if al is not None:
        m &= giorno < al
    ts, r = ts[m], d["tasso"].to_numpy(float)[m]
    h = ts // 3_600_000                         # ora intera: i millisecondi di ritardo del regolamento non contano
    if len(h) == 0:
        return h, r, ts
    keep = np.r_[True, np.diff(h) > 0]
    return h[keep], r[keep], ts[keep]


def universo(pan: dict):
    """Per ogni giorno (riga) le 150 monete con piu' volume in dollari medio dei 30 giorni fino al giorno prima (30 giorni completi)."""
    V = pd.DataFrame(pan["quote_volume"])
    M = V.rolling(GIORNI_VOL, min_periods=GIORNI_VOL).mean().shift(1).to_numpy()
    U = np.zeros(M.shape, bool)
    for k in range(M.shape[0]):
        m = M[k]
        ok = np.flatnonzero(np.isfinite(m) & (m > 0))
        if len(ok):
            U[k, ok[np.argsort(-m[ok], kind="stable")][:N_MONETE]] = True
    return U, M


def eventi_candidati(pan: dict, giorni: np.ndarray, variante_intervallo: str = "precedente") -> pd.DataFrame:
    """Tutti i regolamenti delle 00/08/16 con funding precedente oltre soglia (A o B) per monete dell'universo del giorno dell'ordine.
    Colonne: sim, T (ora intera del regolamento), x (funding equivalente a 8 ore del regolamento precedente), vol (volume medio 30 giorni),
    fund_T (tasso del regolamento T), fund_e (tasso di un regolamento all'ora d'entrata, se c'e': solo monete a 1 ora), int_prec, int_T."""
    U, M = universo(pan)
    t0 = int(pan["t0"])
    righe = []
    g0, g1 = int(giorni[0]), int(giorni[-1])
    for j, s in enumerate(pan["simboli"]):
        h, r, _ = regolamenti(pan, s)
        if len(h) < 3:
            continue
        for i in range(2, len(h)):
            T = int(h[i])
            if T % 24 not in REGOLAMENTI:
                continue
            gx = T // 24
            if gx < g0 or gx > g1:
                continue
            ip = int(h[i - 1] - h[i - 2]) if variante_intervallo == "precedente" else int(h[i] - h[i - 1])
            if ip not in (1, 2, 4, 8):
                continue
            x = r[i - 1] * 8.0 / ip
            if abs(x) < SOGLIA - 1e-15:
                continue
            E = T - 1
            row = E // 24 - t0
            if row < 0 or row >= U.shape[0] or not U[row, j]:
                continue
            righe.append((s, T, x, float(M[row, j]), float(r[i]), float(r[i - 1]) if h[i - 1] == E else 0.0, int(h[i - 1] - h[i - 2]), int(h[i] - h[i - 1])))
    return pd.DataFrame(righe, columns=["sim", "T", "x", "vol", "fund_T", "fund_e", "int_prec", "int_T"])


def selezione(ev: pd.DataFrame, v: str) -> pd.DataFrame:
    """Lato della variante, poi al massimo 30 eventi per istante (|x| piu' alto, a parita' il volume piu' alto)."""
    e = ev[(ev["x"] >= SOGLIA - 1e-15) if v == "A" else (ev["x"] <= -SOGLIA + 1e-15)].copy()
    e["ax"] = e["x"].abs()
    e = e.sort_values(["T", "ax", "vol", "sim"], ascending=[True, False, False, True], kind="stable")
    e["rango"] = e.groupby("T").cumcount()
    return e[e["rango"] < MAX_EVENTI].drop(columns=["rango"]).reset_index(drop=True)


def incasso(e: pd.DataFrame, v: str, regola: str = "ora_intera") -> np.ndarray:
    """Tasso incassato per evento (A corto: +tasso, B lungo: -tasso). 'ora_intera': solo il regolamento delle 00/08/16 (gli orari di entrata
    e di uscita non sono 'strettamente dentro'); 'millisecondi': conta anche un regolamento a 1 ora all'ora d'entrata (ritardo di pochi ms)."""
    f = e["fund_T"].to_numpy() + (e["fund_e"].to_numpy() if regola == "millisecondi" else 0.0)
    return -LATO[v] * f


# ---------------------------------------------------------------------------------------------------------------------------
# cancello 0
# ---------------------------------------------------------------------------------------------------------------------------

def _anni(T):
    return pd.to_datetime(np.asarray(T, dtype=np.int64) * 3600, unit="s").year


def cancello(salva: bool = True) -> dict:
    from research.src import vault
    pan = vault.pannello_sviluppo()
    giorni = giorni_pieni(vault)
    ev = eventi_candidati(pan, giorni)
    out = {"periodo_giorni": [int(giorni[0]), int(giorni[-1])], "candidati_prima_del_taglio_a_30": int(len(ev))}
    for v in ("A", "B"):
        e = selezione(ev, v)
        f = incasso(e, v)
        an = _anni(e["T"])
        out[v] = {"eventi": int(len(e)), "soglia_eventi": SOGLIE_EVENTI[v], "ferma_eventi": bool(len(e) < SOGLIE_EVENTI[v]),
                  "monete_diverse": int(e["sim"].nunique()), "eventi_senza_taglio": int(((ev["x"] >= SOGLIA - 1e-15) if v == "A" else (ev["x"] <= -SOGLIA + 1e-15)).sum()),
                  "per_anno": {int(a): {"eventi": int((an == a).sum()), "monete": int(e["sim"][an == a].nunique()), "funding_incassato_medio": float(f[an == a].mean()) if (an == a).any() else None}
                               for a in sorted(set(an))},
                  "funding_incassato_medio_totale": float(f.mean()) if len(f) else None,
                  "ferma_funding_totale": bool(len(f) == 0 or f.mean() < SOGLIA_FUNDING),
                  "anni_sotto_soglia_funding": [int(a) for a in sorted(set(an)) if f[an == a].mean() < SOGLIA_FUNDING],
                  "eventi_monete_a_1_ora": int((e["int_T"] == 1).sum()), "eventi_monete_a_4_ore": int((e["int_T"] == 4).sum()),
                  "eventi_con_regolamento_all_ora_d_entrata": int((e["fund_e"] != 0).sum())}
    # letture alternative (solo conteggi sul funding, nessun prezzo)
    alt = eventi_candidati(pan, giorni, variante_intervallo="seguente")
    out["lettura_alternativa_intervallo_T_meno_precedente"] = {v: {"eventi": int(len(selezione(alt, v))),
                                                                   "funding_medio": float(incasso(selezione(alt, v), v).mean())} for v in ("A", "B")}
    out["lettura_alternativa_ms"] = {v: float(incasso(selezione(ev, v), v, "millisecondi").mean()) for v in ("A", "B")}
    if salva:
        RIS.mkdir(parents=True, exist_ok=True)
        (RIS / "cancello0.json").write_text(json.dumps(out, indent=1, default=conv))
    return out


# ---------------------------------------------------------------------------------------------------------------------------
# conto (prezzi)
# ---------------------------------------------------------------------------------------------------------------------------

def conto(e: pd.DataFrame, v: str, ore_di: dict, ritardo: int = 0, regola: str = "ora_intera") -> pd.DataFrame:
    from research.programma5.strumenti import motore5 as m5
    lato = LATO[v]
    f = incasso(e, v, regola) if ritardo == 0 else np.zeros(len(e))
    righe = []
    for k, (s, T) in enumerate(zip(e["sim"], e["T"])):
        ore = ore_di.get(s)
        if ore is None or not len(ore):
            continue
        E, X = int(T) - 1 + ritardo, int(T) + 1
        ix = ore.index
        if E not in ix or X not in ix:
            continue
        O, H, L = ore["open"], ore["high"], ore["low"]
        if not np.isfinite([O[E], O[X], H[E], L[E], H[X], L[X]]).all():
            continue
        a_mercato = TAKER + m5.scarto(s)
        pi = O[E + 1] if (E + 1) in ix else np.nan
        po = O[X + 1] if (X + 1) in ix else np.nan
        ci, ti = costo_limite(O[E], H[E], L[E], pi, lato > 0, a_mercato)
        co, to = costo_limite(O[X], H[X], L[X], po, lato < 0, a_mercato)
        lordo = lato * float(O[X] / O[E] - 1)
        righe.append((s, int(T), int(T) // 24, lordo, float(f[k]), ci + co, ti, to, float(e["x"].iloc[k])))
    d = pd.DataFrame(righe, columns=["sim", "T", "giorno_uscita", "prezzo_lordo", "funding", "spese", "tipo_in", "tipo_out", "x"])
    d["netto"] = d["prezzo_lordo"] + d["funding"] - d["spese"]
    return d


def serie_giorni(d: pd.DataFrame, giorni: np.ndarray) -> pd.Series:
    s = (PESO * d["netto"]).groupby(d["giorno_uscita"]).sum()
    return s.reindex(giorni, fill_value=0.0).astype(float)


def misure_serie(x_g: pd.Series) -> dict:
    x = x_g.to_numpy()
    sd = x.std(ddof=1)
    eq = np.cumprod(1 + x)
    anni = len(x) / 365.25
    anno = pd.to_datetime(x_g.index.to_numpy() * 86400, unit="s").year
    return {"giorni": int(len(x)), "netto_medio_giorno": float(x.mean()), "composto_totale": float(eq[-1] - 1), "composto_annuo": float(eq[-1] ** (1 / anni) - 1),
            "somma_su_1000_usdt_l_anno": float(1000 * x.sum() / anni),
            "sharpe_365": float(x.mean() / sd * math.sqrt(365)) if sd > 0 else 0.0, "discesa_max_giornaliera": float((eq / np.maximum.accumulate(eq) - 1).min()),
            "composto_per_anno": {int(a): float(np.prod(1 + x[anno == a]) - 1) for a in sorted(set(anno))},
            "somma_per_anno": {int(a): float(x[anno == a].sum()) for a in sorted(set(anno))}}


def prova() -> int:
    from research.programma6 import asticella as ast, terza as te
    from research.programma6 import esecuzione as exm
    from research.src import prove, vault
    cm = commit()
    RIS.mkdir(parents=True, exist_ok=True)
    giorni = giorni_pieni(vault)
    scala = "orario (23:00-01:00, 07:00-09:00, 15:00-17:00 UTC), serie per giorno di uscita sommata per settimana lunedi'-domenica; sviluppo fino al 31 dicembre 2024"
    par = {k: {"lato": "corto" if k == "A" else "lungo", "soglia_funding_8h": SOGLIA if k == "A" else -SOGLIA, "peso_evento": PESO, "max_eventi_istante": MAX_EVENTI,
               "universo": f"{N_MONETE} monete per volume medio {GIORNI_VOL} giorni fino al giorno prima", "orari_regolamento": list(REGOLAMENTI), "finestra": "entrata 1 ora prima, uscita 1 ora dopo",
               "ordini": "limite 0,02% con ritorno a mercato 0,05% + scarto", "periodo": f"{int(giorni[0])}..{int(giorni[-1])} (giorni dall'epoca)"} for k in ("A", "B")}
    pan = vault.pannello_sviluppo()
    ev = eventi_candidati(pan, giorni)
    sel = {v: selezione(ev, v) for v in ("A", "B")}
    cg = cancello(salva=True)
    print("cancello 0: eventi A %d (soglia %d), B %d (soglia %d); funding medio incassato A %.4f%% B %.4f%% (soglia 0,08%%)" % (
        cg["A"]["eventi"], SOGLIE_EVENTI["A"], cg["B"]["eventi"], SOGLIE_EVENTI["B"], 100 * cg["A"]["funding_incassato_medio_totale"], 100 * cg["B"]["funding_incassato_medio_totale"]), flush=True)
    simboli = sorted(set(sel["A"]["sim"]) | set(sel["B"]["sim"]) | {"BTCUSDT"})
    ore_di = {s: vault.ore_sviluppo(s) for s in simboli}
    for s, o in ore_di.items():
        if len(o):
            assert o.index.max() < vault.ORA_FINE
    rif = {k: pd.read_csv(QUI / f, index_col=0)["netto"] for k, f in (("F5", "risultati_ventiquattresima/settimane_F5.csv.gz"), ("G1", "risultati_prima/settimane_G1.csv.gz"))}
    rif = {k: x[(x.index >= PRIMO_LUNEDI) & (x.index + 6 <= vault.GIORNO_FINE)] for k, x in rif.items()}
    ob = ore_di["BTCUSDT"]["open"]
    sett, ris, dett = {}, {}, {}
    for nome in ("A", "B"):
        try:
            if cg[nome]["ferma_eventi"] or cg[nome]["ferma_funding_totale"]:
                prove.registra(ID, nome, par[nome], scala, cg[nome]["eventi"], {"eventi": cg[nome]["eventi"], "funding_medio": cg[nome]["funding_incassato_medio_totale"]},
                               "FERMATA AL CANCELLO 0 (eventi o funding)", note="vedi cancello0.json", seme=SEME, commit=cm)
                print(f"[{nome}] fermata al cancello 0", flush=True)
                ris[nome] = {"fermata_al_cancello_0": True}
                continue
            d = conto(sel[nome], nome, ore_di)
            dr = conto(sel[nome], nome, ore_di, ritardo=1)
            dms = conto(sel[nome], nome, ore_di, regola="millisecondi")
            xg = serie_giorni(d, giorni)
            vault.controlla_serie(xg, "giorni")
            m = misure_serie(xg)
            m["eventi_eseguiti"], m["eventi_senza_candele"] = int(len(d)), int(len(sel[nome]) - len(d))
            an = _anni(d["T"])
            m["per_anno_evento"] = {int(a): {"eventi": int((an == a).sum()), "monete": int(d["sim"][an == a].nunique()), "funding_incassato_medio": float(d["funding"][an == a].mean()),
                                              "prezzo_lordo_medio": float(d["prezzo_lordo"][an == a].mean()), "spese_medie": float(d["spese"][an == a].mean()),
                                              "netto_medio": float(d["netto"][an == a].mean()), "netto_su_1000_usdt": float(1000 * (PESO * d["netto"][an == a]).sum())} for a in sorted(set(an))}
            m["medie_evento"] = {k: float(d[k].mean()) for k in ("prezzo_lordo", "funding", "spese", "netto")}
            m["lordo_con_funding_medio_evento"] = float((d["prezzo_lordo"] + d["funding"]).mean())
            m["quota_limite_in"], m["quota_limite_out"] = float((d["tipo_in"] == "limite").mean()), float((d["tipo_out"] == "limite").mean())
            # senza i 20 eventi migliori e senza il 2021
            top = d["netto"].nlargest(20).index
            d20 = d.drop(top)
            m["senza_20_eventi_migliori"] = {"somma_netto_su_1000_usdt_totale": float(1000 * (PESO * d20["netto"]).sum()), "composto_totale": misure_serie(serie_giorni(d20, giorni))["composto_totale"],
                                             "regge_somma_positiva": bool((d20["netto"].sum()) > 0)}
            d21 = d[_anni(d["T"]) >= 2022]
            m["senza_2021"] = {"composto_totale": misure_serie(serie_giorni(d21, giorni[giorni >= 18993]))["composto_totale"], "eventi": int(len(d21))}
            x23 = serie_giorni(d[_anni(d["T"]) >= 2023], giorni[giorni >= 19358])
            m["solo_2023_2024"] = {"giorni": int(len(x23)), "composto": float(np.prod(1 + x23.to_numpy()) - 1), "eventi": int((an >= 2023).sum()),
                                   "netto_medio_evento": float(d["netto"][an >= 2023].mean()) if (an >= 2023).any() else None,
                                   "sharpe_365": float(x23.mean() / x23.std(ddof=1) * math.sqrt(365)) if x23.std(ddof=1) > 0 else 0.0}
            # ritardo di un'ora (letto alla lettera: niente regolamento strettamente dentro) e lettura con i millisecondi
            xr = serie_giorni(dr, giorni)
            m["ritardo_un_ora_entrata"] = {"eventi": int(len(dr)), "netto_medio_evento": float(dr["netto"].mean()), "composto_totale": float(np.prod(1 + xr.to_numpy()) - 1),
                                           "sharpe_365": misure_serie(xr)["sharpe_365"]}
            xm = serie_giorni(dms, giorni)
            m["lettura_alternativa_ms"] = {"netto_medio_evento": float(dms["netto"].mean()), "composto_totale": float(np.prod(1 + xm.to_numpy()) - 1)}
            # beta verso Bitcoin (apertura 00:00 -> 00:00 dopo) sui giorni
            gi = giorni
            ok = np.array([(int(g) * 24 in ob.index) and ((int(g) + 1) * 24 in ob.index) for g in gi])
            rb = np.array([ob[(int(g) + 1) * 24] / ob[int(g) * 24] - 1 for g in gi[ok]])
            bb = np.polyfit(rb, xg.to_numpy()[ok], 1)
            m["beta_btc_giornaliero"], m["correlazione_btc_giornaliera"] = float(bb[0]), float(np.corrcoef(rb, xg.to_numpy()[ok])[0, 1])
            lun = lunedi(xg.index.to_numpy())
            w = xg.groupby(lun).sum()
            w.index = w.index.astype(int)
            vault.controlla_serie(w, "settimane")
            for k in ("F5", "G1"):
                j = w.index.intersection(rif[k].index)
                m[f"corr_{k}_settimanale"] = float(np.corrcoef(w.loc[j], rif[k].loc[j])[0, 1])
                m[f"corr_{k}_settimane"] = int(len(j))
            m["ferma_correlazione_F5_G1_sopra_0_5"] = bool(max(m["corr_F5_settimanale"], m["corr_G1_settimanale"]) > 0.5)
            sett[nome], dett[nome], ris[nome] = w, d, m
            print(f"[{nome}] eventi {len(d)} lordo/ev {1e4 * m['medie_evento']['prezzo_lordo']:+.1f}pt funding/ev {1e4 * m['medie_evento']['funding']:+.1f}pt netto/ev {1e4 * m['medie_evento']['netto']:+.1f}pt "
                  f"annuo {100 * m['composto_annuo']:+.1f}% (su 1000: {m['somma_su_1000_usdt_l_anno']:+.0f}) sharpe {m['sharpe_365']:.2f} disc {100 * m['discesa_max_giornaliera']:.1f}%", flush=True)
        except Exception as e_:  # noqa: BLE001
            prove.registra(ID, nome, par[nome], scala, 0, {"errore": repr(e_)}, "ERRORE", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            print(f"[{nome}] ERRORE {e_!r}", flush=True)
            ris[nome] = {"errore": repr(e_)}
    if sett:
        ultimo_lunedi = vault.GIORNO_FINE - 6
        serie_m, soli = ast.mazzo(None)
        serie_m = {n: s_[s_.index <= ultimo_lunedi] for n, s_ in serie_m.items()}
        nuove = {f"201 {k}": v for k, v in sett.items()}
        mis = {f"201 {k}": {**te.numeri_settimana(sett[k]), "annuo": ris[k]["composto_annuo"], "per_anno": ris[k]["composto_per_anno"]} for k in sett}
        ex = ast.esame(nuove, mis, base=(serie_m, soli))
        (RIS / "esame.json").write_text(json.dumps({"esame": {k: v for k, v in ex.items() if k != "gruppi"}, "misure": ris}, indent=1, default=conv))
        for nome in sett:
            iv = ex["candidate"][f"201 {nome}"]["in_vigore"]
            m = ris[nome]
            m["esame"] = {k: iv[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
            m["esame"]["regola_prima_27_novembre"] = ex["candidate"][f"201 {nome}"]["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
            m["esame"]["gruppo"] = ex["candidate"][f"201 {nome}"]["gruppo"]
            c = {"esame_in_vigore_promettente": iv["esito"] == "PROMETTENTE", "netto_positivo_2023_2024": m["solo_2023_2024"]["composto"] > 0,
                 "correlazione_F5_sotto_0_3": m["corr_F5_settimanale"] < 0.3, "regge_senza_i_20_eventi_migliori": m["senza_20_eventi_migliori"]["regge_somma_positiva"]}
            m["condizioni"] = {k: bool(x) for k, x in c.items()}
            m["promettente"] = bool(all(c.values()))
            sett[nome].rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
            dett[nome].to_csv(RIS / f"eventi_{nome}.csv.gz", index=False)
            prove.registra(ID, nome, par[nome], scala, m["eventi_eseguiti"],
                           {"prezzo_lordo_evento": m["medie_evento"]["prezzo_lordo"], "funding_evento": m["medie_evento"]["funding"], "spese_evento": m["medie_evento"]["spese"],
                            "netto_evento": m["medie_evento"]["netto"], "composto_annuo": m["composto_annuo"], "sharpe_365": m["sharpe_365"], "discesa_max": m["discesa_max_giornaliera"],
                            "t": iv["t"], "p": iv["probabilita"], "per_anno_composto": m["composto_per_anno"], "composto_2023_2024": m["solo_2023_2024"]["composto"],
                            "corr_F5": m["corr_F5_settimanale"], "senza_20_migliori_somma_1000": m["senza_20_eventi_migliori"]["somma_netto_su_1000_usdt_totale"]},
                           iv["esito"] + ("; promettente" if m["promettente"] else "; non promettente"), note="regole b75b8d9; costi del motore ufficiale", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "varianti": ris}, indent=1, default=conv))
    for nome in sett:
        m = ris[nome]
        print(f"{nome}: {m['esame']['esito']} t {m['esame']['t']:.2f} p {m['esame']['probabilita']:.2f} | 2023-24 {100 * m['solo_2023_2024']['composto']:+.1f}% | corrF5 {m['corr_F5_settimanale']:+.2f} | "
              f"senza 20 migliori {m['senza_20_eventi_migliori']['somma_netto_su_1000_usdt_totale']:+.0f} | promettente {m['promettente']}")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "cancello":
        c = cancello()
        print(json.dumps({k: (v if k not in ("A", "B") else {kk: vv for kk, vv in v.items() if kk != "per_anno"}) for k, v in c.items()}, indent=1, default=conv)[:3500])
        raise SystemExit(0)
    if modo == "prova":
        raise SystemExit(prova())
    print(__doc__)
    raise SystemExit(2)
