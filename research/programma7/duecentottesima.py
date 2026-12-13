"""Prova 208 (DUECENTOTTESIMA.md, regole 18102d2): la capitolazione dei minatori e la ripresa, Bitcoin solo in acquisto, miscela 75/25 con F5.
Solo sviluppo (fino al 31 dicembre 2024). La potenza della rete si scarta dal 1 gennaio 2025 appena caricata.

Uso (dalla radice del repo):  python3 -m research.programma7.duecentottesima [--cancello]
"""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import asticella as ast, terza as te
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_duecentottesima"
FILE_POTENZA = RADICE / "research" / "data" / "hash_rate" / "hash_rate_2026-12-12.json"
ID = "duecentottesima"
SEME = 208
PESO_F5 = 0.75
COSTO = m5.TAKER + m5.scarto("BTCUSDT")       # a ogni apertura o chiusura (come la 205)
EPOCA_2020_11_01 = (date(2020, 11, 1) - date(1970, 1, 1)).days
MAX_SETT = 26
ATTESA_B = 4          # lunedi' dopo il segnale (B)
MIN_C = 7             # giorni di capitolazione di fila
FINESTRA = 180
MEDIA_PREZZO = 10


def potenza() -> tuple:
    """(serie giornaliera dal 2009 al 31/12/2024, impronta del file, giorni riempiti nello sviluppo dal 1/11/2020). Un punto = il giorno UTC."""
    raw = FILE_POTENZA.read_bytes()
    imp = hashlib.sha256(raw).hexdigest()
    v = json.loads(raw)["values"]
    s = pd.Series({int(p["x"]) // 86400: float(p["y"]) for p in v})
    s = s[s.index <= vault.GIORNO_FINE]                    # dal 1 gennaio 2025 si scarta subito
    s = s[s.index >= (date(2012, 1, 1) - date(1970, 1, 1)).days]
    pieno = pd.RangeIndex(int(s.index.min()), vault.GIORNO_FINE + 1)
    mancanti = [int(d) for d in pieno.difference(s.index) if d >= EPOCA_2020_11_01]
    return s.reindex(pieno).ffill(), imp, mancanti


def segnali(h: pd.Series) -> list:
    """Segnali di ripresa: (giorno k del ritorno di M30 sopra M60, giorni di capitolazione di fila prima, nei 180 giorni). Dati fino al giorno k."""
    m30 = h.rolling(30).mean()
    m60 = h.rolling(60).mean()
    C = (m30 < m60) & m60.notna()
    idx = h.index
    c = C.to_numpy()
    out = []
    for j in range(1, len(c)):
        if c[j - 1] and not c[j] and m60.iloc[j] == m60.iloc[j]:
            n = 0
            while j - 1 - n >= 0 and c[j - 1 - n] and n < FINESTRA:
                n += 1
            if n >= MIN_C:
                out.append((int(idx[j]), n))
    return out, C


def posizioni(lunedi, sig, C, p, con_prezzo: bool) -> tuple:
    """Per ogni lunedi' dell'indice: in posizione (bool), apre (bool), chiude (bool); elenco operazioni (entrata, uscita, motivo)."""
    col = list(p["simboli"]).index("BTCUSDT")
    cl = p["close"][:, col]
    t0 = int(p["t0"])
    lun = [int(d) for d in lunedi]
    n = len(lun)
    pos = np.zeros(n, bool)
    apre = np.zeros(n, bool)
    chiude = np.zeros(n, bool)
    ops = []
    k = 0
    bloccato_fino = -1
    pos_idx = {d: i for i, d in enumerate(lun)}
    Cs = C
    stato_C = lambda d: bool(Cs.get(d - 1, False))      # dati fino alla domenica d-1
    for (gk, nC) in sig:
        cand = [d for d in lun if d > gk][: (ATTESA_B if con_prezzo else 1)]
        if gk >= lun[0] and False:
            pass
        if not cand:
            continue
        ent = None
        for d in cand:
            if stato_C(d):
                break                                    # tornata la capitolazione: il segnale decade
            if con_prezzo:
                i = d - t0
                if not cl[i - 1] > cl[i - MEDIA_PREZZO:i].mean():
                    continue
            ent = d
            break
        if ent is None or ent <= bloccato_fino:
            ops.append((gk, None, "nessun ingresso")) if ent is None else None
            continue
        if ent < lun[0]:
            continue
        i0 = pos_idx[ent]
        j = i0
        motivo = "26 settimane"
        while True:
            pos[j] = True
            if j - i0 + 1 >= MAX_SETT:
                break
            if j + 1 >= n:
                motivo = "fine dei dati"
                break
            if stato_C(lun[j + 1]):
                motivo = "M30 sotto M60"
                break
            j += 1
        apre[i0] = True
        chiude[j] = True
        bloccato_fino = lun[j] + 7
        ops.append((gk, ent, i0, j, motivo))
    return pos, apre, chiude, ops


def quota_btc(p, lunedi, pos, apre, chiude) -> tuple:
    col = list(p["simboli"]).index("BTCUSDT")
    O, F = p["open"][:, col], np.nan_to_num(p["funding"][:, col])
    t0 = int(p["t0"])
    out, mov = [], []
    for k, d in enumerate(lunedi):
        i = int(d) - t0
        lordo = O[i + 7] / O[i] - 1
        fund = float(sum(F[i + j] * O[i + j] / O[i] for j in range(7)))
        mov.append(lordo - fund)
        out.append(lordo - fund - COSTO * (int(apre[k]) + int(chiude[k])) if pos[k] else 0.0)
    return pd.Series(out, index=lunedi), pd.Series(mov, index=lunedi)


def misure(x: pd.Series) -> dict:
    v = x.to_numpy(float)
    eq = np.concatenate([[1.0], np.cumprod(1 + v)])
    comp = float(eq[-1] - 1)
    n = te.numeri_settimana(x)
    return {"settimane": len(v), "rendimento_composto": comp, "annuo_composto": float((1 + comp) ** (52 / len(v)) - 1),
            "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min()), "sharpe_52": n["sharpe"], "asimmetria": n["asimmetria"],
            "curtosi": n["curtosi"], "per_anno_composto": ast.per_anno_composto(x)}


def t_robusto(x: pd.Series) -> dict:
    v = np.asarray(x, float)
    n = len(v)
    vl = ast.varianza_lunga(v, ast.RITARDI)
    r = ast.rapporto_robusto(v, ast.RITARDI)
    return {"media": float(v.mean()), "t_robusto": float(v.mean() / np.sqrt(vl / n)) if vl > 0 else 0.0,
            "t_semplice": float(v.mean() / (v.std(ddof=1) / np.sqrt(n))) if v.std() > 0 else 0.0, "settimane_efficaci": int(round(n * r))}


def main(solo_cancello: bool = False) -> int:
    f5 = pd.read_csv(QUI / "risultati_centottantaseiesima" / "settimane_riferimento.csv.gz", index_col=0)["netto"]
    f5 = f5[f5.index <= vault.GIORNO_FINE - 6]
    vault.controlla_serie(f5, "settimane")
    p = vault.pannello_sviluppo()
    t0 = int(p["t0"])
    col = list(p["simboli"]).index("BTCUSDT")
    c = p["close"][:, col]
    RIS.mkdir(exist_ok=True)
    h, imp, mancanti = potenza()
    sig, C = segnali(h)
    Cd = {int(k): bool(v) for k, v in C.items()}
    lun = f5.index
    sig_sv = [s for s in sig if s[0] >= int(lun[0]) - 7 and s[0] < int(lun[-1])]       # segnali con ingresso possibile nello sviluppo
    pr = {n: posizioni(lun, sig_sv, Cd, p, n == "B") for n in ("A", "B")}
    # cancello 0 (1) e (2)
    col_c = c
    lungaB205 = np.array([bool(col_c[int(d) - 1 - t0] > col_c[int(d) - 100 - t0:int(d) - t0].mean()) for d in lun])
    canc = {"impronta_file_potenza": imp, "giorni_mancanti_dal_2020_11_01": len(mancanti),
            "segnali_distinti": [{"giorno": str(date.fromordinal(date(1970, 1, 1).toordinal() + g)), "giorni_capitolazione": nC} for g, nC in sig_sv],
            "n_segnali": len(sig_sv)}
    for n in ("A", "B"):
        pos, apre, chiude, ops = pr[n]
        canc[n] = {"settimane_in_posizione": int(pos.sum()), "operazioni": int(apre.sum()),
                   "elenco": [{"segnale": str(date.fromordinal(date(1970, 1, 1).toordinal() + o[0])),
                               "ingresso": (str(date.fromordinal(date(1970, 1, 1).toordinal() + o[1])) if o[1] is not None else None),
                               "settimane": (int(o[3] - o[2] + 1) if len(o) > 4 else 0), "uscita": (o[4] if len(o) > 4 else o[2])} for o in ops],
                   "quota_in_posizione_anche_205B": float((pos & lungaB205).sum() / max(1, pos.sum()))}
    cancello_ok = {n: canc["n_segnali"] >= 4 and canc[n]["settimane_in_posizione"] >= 30 for n in ("A", "B")}
    canc["cancello_ok"] = cancello_ok
    (RIS / "cancello0.json").write_text(json.dumps(canc, indent=1, default=str))
    print("cancello 0:", canc["n_segnali"], "segnali;", {n: (canc[n]["settimane_in_posizione"], canc[n]["operazioni"], round(canc[n]["quota_in_posizione_anche_205B"], 2)) for n in "AB"},
          "mancanti", len(mancanti), "ok", cancello_ok)
    if solo_cancello:
        return 0
    cm = prove._commit()
    scala = "settimanale (lunedi' - domenica), sviluppo 2021-01-04 .. 2024-12-23"
    qs, mov_btc = {}, None
    for n in ("A", "B"):
        pos, apre, chiude, ops = pr[n]
        qs[n], mov_btc = quota_btc(p, lun, pos, apre, chiude)
    m = float(mov_btc.mean())
    mov = pd.Series([c[int(d) + 6 - t0] / c[int(d) - 1 - t0] - 1 for d in lun], index=lun)
    gr = {"rialzo_oltre_5": mov > 0.05, "ribasso_oltre_5": mov < -0.05}
    g1 = pd.read_csv(QUI / "risultati_prima" / "settimane_G1.csv.gz", index_col=0)
    g1 = g1["netto"] if "netto" in g1 else g1.iloc[:, 0]
    a184 = pd.read_csv(QUI / "risultati_centottantaquattresima" / "settimane_A.csv.gz", index_col=0)["netto"]
    ser = {"F5": f5}
    for n in qs:
        ser[f"mix_{n}"] = PESO_F5 * f5 + (1 - PESO_F5) * qs[n]
        qs[n].rename("netto").to_frame().to_csv(RIS / f"settimane_{n}.csv.gz")
        vault.controlla_serie(qs[n], "settimane")
    info = {n: misure(s) for n, s in ser.items()} | {f"HR_{n}": misure(q) for n, q in qs.items()}
    tab = {n: {g: float(s[mk].mean()) for g, mk in gr.items()} for n, s in ser.items()}
    sens = {n: {f"{int(round((1 - w) * 100))}": misure(w * f5 + (1 - w) * qs[n]) for w in (0.90, 0.60)} for n in qs}
    ultimo = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ultimo] for k, s in serie_m.items()}
    def cand(s):
        return {**te.numeri_settimana(s), "annuo": misure(s)["annuo_composto"], "per_anno": misure(s)["per_anno_composto"]}
    ex_hr = ast.esame({f"208 HR {n}": qs[n] for n in qs}, {f"208 HR {n}": cand(qs[n]) for n in qs}, base=(serie_m, soli))
    ex_mx = ast.esame({f"208 mix {n}": ser[f"mix_{n}"] for n in qs}, {f"208 mix {n}": cand(ser[f"mix_{n}"]) for n in qs}, base=(serie_m, soli))
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    (RIS / "esame.json").write_text(json.dumps({"HR": {k: v for k, v in ex_hr.items() if k != "gruppi"}, "mix": {k: v for k, v in ex_mx.items() if k != "gruppi"}}, indent=1, default=dj))
    es_hr = {n: ex_hr["candidate"][f"208 HR {n}"]["in_vigore"] for n in qs}
    es_mx = {n: ex_mx["candidate"][f"208 mix {n}"]["in_vigore"] for n in qs}
    cond, extra = {}, {}
    for n in qs:
        pos = pr[n][0]
        meglio = qs[n].idxmax()
        senza = lun != meglio
        sh = lambda s: te.numeri_settimana(s[senza])["sharpe"]
        fermo = t_robusto(qs[n] - pos.astype(float) * m)
        cs = {"1_sharpe_sopra_di_0_10": info[f"mix_{n}"]["sharpe_52"] - info["F5"]["sharpe_52"] >= 0.10,
              "2_discesa_non_piu_profonda": info[f"mix_{n}"]["discesa_max"] >= info["F5"]["discesa_max"],
              "3_rialzo_oltre_5_sale": tab[f"mix_{n}"]["rialzo_oltre_5"] > tab["F5"]["rialzo_oltre_5"],
              "4_annuo_almeno_80_per_cento": info[f"mix_{n}"]["annuo_composto"] >= 0.8 * info["F5"]["annuo_composto"],
              "5_correlazione_HR_F5_sotto_0_3": bool(np.corrcoef(f5, qs[n])[0, 1] < 0.3) if qs[n].std() > 0 else True,
              "6_mercato_fermo_media_positiva_e_t_2": bool(fermo["media"] > 0 and fermo["t_robusto"] >= 2),
              "7_senza_settimana_migliore_sopra_F5": sh(ser[f"mix_{n}"]) > sh(f5)}
        cs["promettente"] = all(cs.values())
        cond[n] = cs
        bt = np.polyfit(mov_btc.to_numpy(), qs[n].to_numpy(), 1)[0]
        extra[n] = {"mercato_fermo": fermo, "m_medio_settimanale_btc": m, "corr_F5": float(np.corrcoef(f5, qs[n])[0, 1]) if qs[n].std() > 0 else None,
                    "corr_G1": float(qs[n].corr(g1.reindex(lun))), "corr_184A": float(qs[n].corr(a184.reindex(lun))),
                    "beta_btc": float(bt), "corr_mix_F5": float(np.corrcoef(f5, ser[f"mix_{n}"])[0, 1]),
                    "senza_settimana_migliore": {"settimana": int(meglio), "sharpe_mix": sh(ser[f"mix_{n}"]), "sharpe_F5": sh(f5)},
                    "costo_medio_per_operazione": 2 * COSTO, "operazioni": int(pr[n][1].sum()),
                    "guadagno_medio_settimane_in_posizione": float(qs[n][pos].mean()) if pos.any() else None}
    for n in ("F5", "mix_A", "mix_B", "HR_A", "HR_B"):
        i = info[n]
        par = {"peso_F5": PESO_F5, "media_potenza": [30, 60], "min_giorni_capitolazione": MIN_C, "max_settimane": MAX_SETT, "conferma_prezzo_giorni": MEDIA_PREZZO if n.endswith("B") else None,
               "attesa_max_lunedi": ATTESA_B if n.endswith("B") else None, "variante": n, "impronta_dati_potenza": imp}
        mm = {k: i[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")}
        if n.startswith("mix"):
            q = n[-1]
            mm |= {"esame": {k: es_mx[q][k] for k in ("esito", "probabilita", "t")}, "mercato_fermo": extra[q]["mercato_fermo"], "guadagno_rialzo": tab[n]["rialzo_oltre_5"]}
        if n.startswith("HR"):
            q = n[-1]
            mm |= {"esame": {k: es_hr[q][k] for k in ("esito", "probabilita", "t")}, "operazioni": extra[q]["operazioni"]}
        esito = "riferimento" if n == "F5" else (("promettente" if cond[n[-1]]["promettente"] else "non promettente") if n.startswith("mix") else "serie da sola")
        prove.registra(ID, n if n != "F5" else "F5_riferimento", par, scala, len(f5), mm, esito, note="miscela di serie senza costo di ribilancio; potenza di blockchain.com fino al 2024-12-31", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "misure": info, "tabella_bitcoin": tab, "condizioni": cond, "extra": extra, "esame_HR": es_hr, "esame_mix": es_mx,
                                                    "sensibilita_10_40": sens, "cancello0": canc}, indent=1, default=dj))
    for n in ser:
        i = info[n]
        print(f"{n}: annuo {i['annuo_composto']:+.3f} sharpe {i['sharpe_52']:.2f} disc {i['discesa_max']:.3f} rialzo {tab[n]['rialzo_oltre_5']:+.4f}")
    for n in qs:
        print(f"HR {n}: annuo {info['HR_' + n]['annuo_composto']:+.3f} sharpe {info['HR_' + n]['sharpe_52']:.2f} esame {es_hr[n]['esito']} t {es_hr[n]['t']:.2f}; mix esame {es_mx[n]['esito']} t {es_mx[n]['t']:.2f}; "
              f"fermo media {extra[n]['mercato_fermo']['media']:+.5f} t {extra[n]['mercato_fermo']['t_robusto']:.2f}; corrF5 {extra[n]['corr_F5']}")
        print("  condizioni", {k: v for k, v in cond[n].items()})
    return 0


if __name__ == "__main__":
    sys.exit(main("--cancello" in sys.argv))
