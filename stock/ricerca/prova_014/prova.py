"""Prova 14: la stessa mezz'ora del giorno prima (regole: REGOLE.md, letture scelte: VERIFICA.md).
Dati prima:  python3 -m stock.ricerca.prova_014.scarica      Poi:  python3 -m stock.ricerca.prova_014.prova
Risultati completi in risultati/, a schermo al massimo 20 righe. Registro delle varianti: varianti.csv (solo aggiunta)."""
import csv
import datetime
import hashlib
import json
import math
import subprocess
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc
from stock.ricerca.vault import controlla_serie, taglia
from stock.ricerca.prova_001.esame import esame, misure, per_anno
from stock.ricerca.prova_006.prova import regressione

QUI = Path(__file__).parent
RIS = QUI / "risultati"
RIS.mkdir(exist_ok=True)
SEME = 14
FINESTRA, MIN_PRESENTI = 20, 15
MIN_TITOLI = 100
SEC = 0.0000206            # 20,60 $ per milione venduto
PRESTITO = 0.03 / 365
C_ALTO, C_BASSO = 0.0002, 0.0005
VOLUME_MIN, PREZZO_MIN = 1000, 5.0
ORE_SEGNALE_SLOT = {15: 12, 10: 1}   # solo per leggere i nomi: 12 = 15:30, 1 = 10:00, 7 = 13:00
VARIANTI = [  # id, nome, slot del segnale, slot di scambio, N per lato
    ("1", "slot 15:30, 20 giorni, 50/50", 12, 12, 50),
    ("2", "slot 10:00, 20 giorni, 50/50", 1, 1, 50),
    ("3", "slot 15:30, 20 giorni, 25/25", 12, 12, 25),
    ("D", "diagnostica: segnale 15:30 sullo slot 13:00 (non per il verdetto)", 12, 7, 50),
]


# ------------------------------------------------------------------ dati
def carica():
    parti = []
    for f in sorted(dc.DATI.glob("p14_20??-??.csv.gz")):
        parti.append(pd.read_csv(f, parse_dates=["giorno"], dtype={"simbolo": str}, keep_default_na=False))
    d = pd.concat(parti, ignore_index=True)
    controlla_serie(d.set_index("giorno"), prova=14)
    d = d.drop_duplicates(["simbolo", "giorno", "slot"])
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    spy.index = spy.index.tz_localize(None).normalize()
    spy = taglia(spy)
    cal = spy.index
    giorn = dc.giornalieri_universo(500)
    controlla_serie(giorn.set_index("ora"), prova=14)
    sp30 = dc.barre_alpaca("SPY", "30Min", "2016-01-01", "2024-12-31")
    t = sp30.index
    minuti = t.hour * 60 + t.minute - 570
    sp, spv = {}, {}
    for s_ in (7, 8, 12, 1):
        x = sp30[(minuti == s_ * 30)]
        x = x.set_axis(x.index.tz_localize(None).normalize())
        sp[s_] = (x["Close"] / x["Open"] - 1).reindex(cal)
        spv[s_] = x["Volume"].reindex(cal)
    mezze = [g for g in cal if not (spv[8].get(g, 0) >= 0.25 * spv[7].get(g, np.nan))]   # nan: confronto falso -> mezza giornata o dato mancante
    simboli = sorted(d["simbolo"].unique())
    D = {}
    for s in (12, 1, 7):
        x = d[d["slot"] == s]
        o = x.pivot(index="giorno", columns="simbolo", values="Open").reindex(index=cal, columns=simboli)
        c = x.pivot(index="giorno", columns="simbolo", values="Close").reindex(index=cal, columns=simboli)
        v = x.pivot(index="giorno", columns="simbolo", values="Volume").reindex(index=cal, columns=simboli)
        ok = (o > 0) & (c > 0) & (v > 0)
        if s in (7, 12):
            ok.loc[ok.index.isin(mezze)] = False   # mezze giornate: dopo le 13:00 la seduta è chiusa
        D[s] = {"R": (c / o - 1).where(ok), "V": v.where(ok)}
        D[s]["anomalie_oltre_50"] = int((D[s]["R"].abs() > 0.5).sum().sum())
        D[s]["barre"] = int(ok.sum().sum())
    cl = giorn.pivot(index="ora", columns="simbolo", values="Close").reindex(index=cal, columns=simboli)
    pm = giorn.pivot(index="ora", columns="simbolo", values="PrezzoMedio").reindex(index=cal, columns=simboli)
    vol = giorn.pivot(index="ora", columns="simbolo", values="Volume").reindex(index=cal, columns=simboli)
    scambi = (vol * pm.fillna(cl)).rolling(60, min_periods=30).median().shift(1)
    u = dc.universo_mensile(500)
    mese = pd.Series(cal.to_period("M").to_timestamp(), index=cal)
    ins = pd.DataFrame(False, index=cal, columns=simboli)
    gm = {m: set(g["simbolo"]) for m, g in u.groupby("mese")}
    for m, idx in mese.groupby(mese):
        cols = [c for c in gm.get(m, set()) if c in ins.columns]
        ins.loc[idx.index, cols] = True
    # gruppo delle 100 più scambiate fra i membri dell'universo del giorno
    sc = scambi.where(ins)
    rango = sc.rank(axis=1, ascending=False, method="first")
    top100 = rango <= 100
    prev_close = cl.shift(1)
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1)
    return {"D": D, "cal": cal, "ins": ins, "top100": top100, "prev_close": prev_close, "spy_cc": spy_cc, "spy_slot": sp, "mezze_giornate": [str(g.date()) for g in mezze],
            "simboli": simboli}


# ------------------------------------------------------------------ cuore: scelta dei titoli
def scegli(segnale: np.ndarray, valido: np.ndarray, n: int):
    """segnale e valido sono nell'ordine alfabetico dei simboli. Ritorna (indici lunghi, indici corti) o None se i titoli sono meno di MIN_TITOLI.
    Parità: ordine alfabetico (ordinamento stabile)."""
    idx = np.flatnonzero(valido & np.isfinite(segnale))
    if len(idx) < MIN_TITOLI:
        return None
    v = segnale[idx]
    v = v - v.mean()
    lunghi = idx[np.argsort(-v, kind="stable")[:n]]
    corti = idx[np.argsort(v, kind="stable")[:n]]
    return lunghi, corti


def serie_variante(dat, slot_segnale, slot_scambio, n):
    """Ritorna DataFrame giornaliero: lordo, costo_sec, costo_c_alto/basso..., e il conto dei scambi."""
    cal = dat["cal"]
    Rs = dat["D"][slot_segnale]["R"]
    sig = Rs.shift(1).rolling(FINESTRA, min_periods=MIN_PRESENTI).mean()
    R, V = dat["D"][slot_scambio]["R"], dat["D"][slot_scambio]["V"]
    sigv, Rv, Vv = sig.to_numpy(), R.to_numpy(), V.to_numpy()
    ins, top, pc = dat["ins"].to_numpy(), dat["top100"].to_numpy(), dat["prev_close"].to_numpy()
    w = 0.5 / n
    righe = []
    for i, g in enumerate(cal):
        sc = scegli(sigv[i], ins[i], n)
        if sc is None:
            righe.append((g, 0.0, 0.0, 0.0, 0.0, 0.0, 0, 0, 0.0, 0.0))
            continue
        lun, cor = sc
        lordo = costo = costo_sec = 0.0
        lordo_pos = []
        ent = {}
        for nome, idx, segno in (("L", lun, 1.0), ("C", cor, -1.0)):
            ok = np.isfinite(Rv[i, idx]) & (Vv[i, idx] >= VOLUME_MIN) & (pc[i, idx] >= PREZZO_MIN)
            sel = idx[ok]
            ent[nome] = sel
            r = Rv[i, sel]
            lordo += segno * w * r.sum()
            lordo_pos += list(segno * r)
            c = np.where(top[i, sel], C_ALTO, C_BASSO)
            costo += w * (2 * c).sum()           # entrata + uscita
            costo_sec += w * SEC * len(sel)       # una vendita per titolo
        nl, nc = len(ent["L"]), len(ent["C"])
        prest = w * nc * PRESTITO
        righe.append((g, lordo, costo, costo_sec, prest, 0.0, nl, nc, float(np.sum(lordo_pos)), float(len(lordo_pos))))
    d = pd.DataFrame(righe, columns=["giorno", "lordo", "costo_c", "costo_sec", "prestito", "_", "n_lunghi", "n_corti",
                                     "somma_rend_pos", "n_pos"]).set_index("giorno")
    return d.drop(columns="_")


def netto(d, k):
    """k = 0 senza costi, 1 costi, 2 costi doppi."""
    return d["lordo"] - k * (d["costo_c"] + d["costo_sec"] + d["prestito"])


# ------------------------------------------------------------------ registro e rapporti
CAMPI = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "seme", "giorni",
         "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "prob_battere_spy", "beta_giorno", "beta_slot",
         "costo_bp_giorno", "esito", "note"]


def commit():
    try:
        h = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    except Exception:
        h = "?"
    return f"{h} (codice non committato)"


def registra(riga: dict):
    f = QUI / "varianti.csv"
    nuovo = not f.exists()
    with open(f, "a", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


def esegui_variante(dat, vid, nome, ss, sc, n):
    par = {"slot_segnale": ss, "slot_scambio": sc, "n_per_lato": n, "finestra": FINESTRA, "min_presenti": MIN_PRESENTI,
           "costi": [C_ALTO, C_BASSO, SEC, PRESTITO]}
    imp = hashlib.sha1(json.dumps(par, sort_keys=True).encode()).hexdigest()[:10]
    base = {"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 14, "variante": f"{vid} {nome}",
            "parametri": json.dumps(par), "impronta_parametri": imp, "scala_di_tempo": "giorni di borsa (252), un'operazione in mezz'ora",
            "commit": commit(), "seme": SEME}
    try:
        d = serie_variante(dat, ss, sc, n)
        operativi = d.index[(d["n_pos"] > 0)]
        ini = operativi.min()
        d = d.loc[ini:]
        controlla_serie(d, prova=14)
        spy_cc = dat["spy_cc"]
        out = {"id": vid, "nome": nome, "inizio": str(ini.date()), "giorni_serie": len(d), "giorni_con_posizioni": int((d["n_pos"] > 0).sum()),
               "posizioni_medie": float(d.loc[d["n_pos"] > 0, "n_pos"].mean()),
               "parametri": par}
        for k, et in ((0, "senza_costi"), (1, "costi"), (2, "costi_doppi")):
            x = netto(d, k)
            e = esame(x, spy_cc.reindex(x.index))
            e["beta_spy_giorno"] = regressione(x, spy_cc)
            e["beta_spy_slot"] = regressione(x, dat["spy_slot"][sc])
            e["beta_ok"] = bool(all(abs(e[b]["beta"]) <= 0.3 for b in ("beta_spy_giorno", "beta_spy_slot")))
            e["passa_tutto"] = bool(e["esame"]["passa_esame_e_confronto"] and e["beta_ok"])
            x2024 = x[x.index.year >= 2020]
            e["dal_2020"] = {"misure": misure(x2024), "per_anno": per_anno(x2024)[0]}
            anni_c = e["per_anno_composto"]
            e["cinque_anni_peggiori"] = sorted(anni_c.items(), key=lambda kv: kv[1])[:5]
            e["cinque_giorni_peggiori"] = [(str(i.date()), float(v)) for i, v in x.nsmallest(5).items()]
            out[et] = e
            if k == 1:
                x.rename("netto").to_csv(RIS / f"serie_variante_{vid}.csv")
        npos = d["n_pos"].sum()
        gp = float(d["somma_rend_pos"].sum() / npos) if npos else float("nan")
        costo_pos_bp = float((d["costo_c"] + d["costo_sec"] + d["prestito"]).sum() / (0.5 / n) / npos * 1e4) if npos else float("nan")
        out["guadagno_lordo_medio_per_posizione_bp"] = gp * 1e4
        out["costo_medio_per_posizione_bp"] = costo_pos_bp
        out["costo_bp_giorno"] = float((d["costo_c"] + d["costo_sec"] + d["prestito"]).mean() * 1e4)
        out["spy_sharpe_stessi_giorni"] = out["costi"]["confronto_spy"]["misure"]["sharpe"]
        e = out["costi"]
        (RIS / f"variante_{vid}.json").write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False), encoding="utf-8")
        motivi = list(e["esame"]["motivi"])
        if not e["beta_ok"]:
            motivi.append("beta fuori da ±0,3")
        if not e["confronto_spy"]["sharpe_piu_alto"]:
            motivi.append("Sharpe non più alto dello SPY")
        if e["confronto_spy"]["probabilita_di_battere_lo_spy"] < 0.8:
            motivi.append(f"prob. di battere lo SPY {e['confronto_spy']['probabilita_di_battere_lo_spy']:.2f} sotto 0,80")
        esito = "passa" if e["passa_tutto"] and vid != "D" else ("diagnostica" if vid == "D" else "non passa")
        registra({**base, "giorni": len(d), "sharpe": e["misure"]["sharpe"], "annuo_composto": e["misure"]["annuo_composto"],
                  "discesa_max": e["misure"]["discesa_max"], "t_robusto": e["in_vigore"]["t_robusto"],
                  "probabilita": e["in_vigore"]["probabilita"], "prob_battere_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
                  "beta_giorno": e["beta_spy_giorno"]["beta"], "beta_slot": e["beta_spy_slot"]["beta"],
                  "costo_bp_giorno": out["costo_bp_giorno"], "esito": esito, "note": "; ".join(motivi)})
        return out
    except Exception as ex:
        registra({**base, "esito": "errore", "note": f"{type(ex).__name__}: {ex}"})
        (RIS / f"errore_{vid}.txt").write_text(traceback.format_exc(), encoding="utf-8")
        return None


def main():
    dat = carica()
    controlli = {s: {"barre_valide": dat["D"][s]["barre"], "rendimenti_oltre_50pct": dat["D"][s]["anomalie_oltre_50"]} for s in (12, 1, 7)}
    controlli["mezze_giornate"] = dat["mezze_giornate"]
    controlli["giorni"] = len(dat["cal"]);controlli["simboli"] = len(dat["simboli"])
    controlli["giorni_senza_barre_slot_12"] = int((dat["D"][12]["V"].notna().sum(axis=1) < 50).sum())
    (RIS / "controlli_dati.json").write_text(json.dumps(controlli, indent=1), encoding="utf-8")
    righe = []
    for vid, nome, ss, sc, n in VARIANTI:
        o = esegui_variante(dat, vid, nome, ss, sc, n)
        if o is None:
            righe.append(f"{vid}: ERRORE (vedi risultati/errore_{vid}.txt)")
            continue
        e = o["costi"]
        righe.append(f"{vid} | giorni {o['giorni_serie']} | Sharpe {e['misure']['sharpe']:.2f} (senza costi {o['senza_costi']['misure']['sharpe']:.2f}, doppi "
                     f"{o['costi_doppi']['misure']['sharpe']:.2f}) | t {e['in_vigore']['t_robusto']:.2f} | p {e['in_vigore']['probabilita']:.2f} | "
                     f"vs SPY {e['confronto_spy']['probabilita_di_battere_lo_spy']:.2f} | beta {e['beta_spy_giorno']['beta']:.2f}/{e['beta_spy_slot']['beta']:.2f} | "
                     f"anni neg {e['esame']['anni_non_positivi']} | {'PASSA' if e['passa_tutto'] else 'no'}")
    print("\n".join(righe))


if __name__ == "__main__":
    main()
