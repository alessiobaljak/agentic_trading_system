"""Prova 37: la skill da trader così com'è, 4 varianti (regole: REGOLE.md, letture: VERIFICA.md).
Lancio dalla radice:  python3 -m stock.ricerca.prova_037.prova [--prova]
--prova: prova tecnica (operazioni giugno-agosto 2016, storia da aprile), niente registro, niente file. Senza: i giorni del 2016-2024, registro in sola aggiunta in varianti.csv.
A schermo al massimo 20 righe; risultati completi in risultati/."""
from __future__ import annotations

import bisect
import csv
import json
import math
import subprocess
import sys
import time
import traceback
import warnings
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto
from stock.ricerca.prova_037 import motore as mt
from stock.ricerca.prova_037.scarica import f_h5, f_min, f_p19, insiemi

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
warnings.filterwarnings("ignore")
VARIANTI = [
    {"nome": "1_di_serie", "R": 2, "volume": None, "macchina": False, "descrizione": "skill di serie: obiettivo 2R, nessun filtro"},
    {"nome": "2_con_volume", "R": 2, "volume": 1.5, "macchina": False, "descrizione": "come 1 + volume della barra d'entrata almeno 1,5 volte la media dell'intervallo"},
    {"nome": "3_obiettivo_1R", "R": 1, "volume": None, "macchina": False, "descrizione": "come 1 ma obiettivo 1R"},
    {"nome": "4_macchina_del_tempo", "R": 2, "volume": None, "macchina": True, "descrizione": "come 1 ma solo se la storia a 60 giorni dello stesso titolo da' obiettivo prima in almeno 38,3% delle sedute che toccano un lato"},
]
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "operazioni", "sharpe", "annuo_somma",
         "annuo_composto", "discesa_max", "t_robusto", "probabilita", "p_sconto_4", "p_sconto_52", "anni_non_positivi", "quota_vinti", "r_medio", "giorni_in_guadagno",
         "costo_medio_usd", "esito", "note"]
CAPITALE = mt.BUDGET


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


# ---------------------------------------------------------------- dati
def carica_giorno(g, T: list, H: list):
    """Ritorna (barre (len(T),390,6) nell'ordine di T, dict simbolo -> barre da 5 minuti (78,5) di TUTTI i simboli disponibili quel giorno)."""
    blocchi = {}
    for f in (f_p19(g), f_min(g)):
        if f.exists():
            z = np.load(f)
            for s, b in zip(z["simboli"].tolist(), z["barre"]):
                blocchi.setdefault(s, b)
    b5 = {}
    if blocchi:
        nomi = list(blocchi)
        a5 = mt.agg5(np.stack([blocchi[s] for s in nomi]))
        b5 = {s: a5[i] for i, s in enumerate(nomi)}
    if f_h5(g).exists():
        z = np.load(f_h5(g))
        for s, b in zip(z["simboli"].tolist(), z["barre"]):
            b5.setdefault(s, b.astype(np.float64))
    barre = np.stack([blocchi.get(s, np.full((390, 6), np.nan, np.float32)) for s in T]) if T else np.zeros((0, 390, 6), np.float32)
    mancanti = [s for s in T if s not in blocchi]
    return barre, b5, mancanti


def mezza_giornata(barre: np.ndarray) -> bool:
    """Chiusura alle 13:00 (la skill ha il calendario solo per il 2026-27). Riconosciuta dai dati: verificata sui 18 giorni noti del 2016-2024 (18 su 18, nessun falso)."""
    ok = np.isfinite(barre[:, :, 3])
    return bool(ok[:, 210:].sum() < ok[:, 150:210].sum())          # minuti con scambi dopo le 13:00 meno di quelli fra 12:00 e 12:59 (giorni normali: circa il triplo)


class Storia:
    """Per ogni titolo, l'esito della regola su ogni seduta COMPLETA (78 barre) vista finora (parte «history» di trader-timemachine)."""

    def __init__(self):
        self.date, self.esiti, self.esiti_presto = {}, {}, {}

    def aggiungi(self, g, b5: dict, early: bool):
        if early:
            return
        for s, b in b5.items():
            if not np.isfinite(b[:, 3]).all():
                continue
            self.date.setdefault(s, []).append(g)
            self.esiti.setdefault(s, []).append(mt.storia_seduta(b[:, :4]))
            self.esiti_presto.setdefault(s, []).append(mt.storia_seduta(b[:, :4], ultimo=40))   # per i giorni a chiusura anticipata (--until 12:55)

    def finestra(self, s, g, early: bool = False):
        d = self.date.get(s)
        if not d:
            return []
        i = bisect.bisect_left(d, g - pd.Timedelta(days=mt.GIORNI_STORIA))
        return (self.esiti_presto if early else self.esiti)[s][i:]


# ---------------------------------------------------------------- un giorno, una variante
def giorno_variante(v, g, T, barre, b5g, storia: Storia, early: bool, seg):
    slot, oh, ol, cl = seg
    ultimo_slot = 35 if early else mt.SLOT_ULTIMO
    flat, chius = (205, 210) if early else (mt.MIN_MINUTO_FLAT, 390)
    st = {"segnali": int((slot >= 0).sum()), "rifiuto_piano": 0, "rifiuto_misura": 0, "blocco_rischio": 0, "senza_ingresso": 0,
          "macchina_senza_verdetto": 0, "macchina_contraria": 0, "perdita_realizzata_150": 0, "dettaglio": {}}
    prese = []
    ordine = sorted(np.flatnonzero(slot >= 0), key=lambda i: (slot[i], i))
    for i in ordine:
        if len(prese) >= mt.TRADE_GIORNO:
            break
        sym = T[i]
        info = {}
        if v["macchina"]:
            esiti = storia.finestra(sym, g, early)
            prende, quota, pari, nt, ns = mt.verdetto(esiti, v["R"])
            if prende is None:
                st["macchina_senza_verdetto"] += 1
                continue
            if not prende:
                st["macchina_contraria"] += 1
                continue
            info = {"quota_storia": quota, "sedute_storia": len(esiti), "storia_T": nt, "storia_S": ns}
        pi, motivo = mt.piano(cl[i], oh[i], ol[i], v["R"])
        if pi is None:
            st["rifiuto_piano"] += 1
            continue
        e, stop, target = pi
        f = int(slot[i] + 1) * 5
        # contanti alla decisione: 5.000 + guadagno già incassato dalle uscite prima di f - costo delle posizioni ancora aperte
        cash = CAPITALE + sum(p["pnl_lordo"] for p in prese if p["minuto_out"] < f) - sum(p["q"] * p["prezzo_in"] for p in prese if p["minuto_out"] >= f)
        if sum(p["pnl_lordo"] for p in prese if p["minuto_out"] < f) <= -mt.PERDITA_GIORNO:
            st["perdita_realizzata_150"] += 1          # solo conteggio (lettura delle regole, VERIFICA.md riga 8): non blocca
        q, motivo = mt.dimensiona(e, stop, target, cash)
        if q == 0:
            st["rifiuto_misura"] += 1
            st["dettaglio"][motivo] = st["dettaglio"].get(motivo, 0) + 1
            continue
        rischio_ps = (e - stop) / 100.0
        usato = sum(p["perdita_massima"] for p in prese)
        perdita_massima = round(q * rischio_ps, 2)
        valore = q * e / 100.0
        aperte = [p for p in prese if p["minuto_out"] >= f]
        totale = cash + sum(p["q"] * p["prezzo_in"] for p in aperte)
        if usato + perdita_massima > mt.PERDITA_GIORNO + 0.005 or cash - valore < totale * mt.BUFFER_PCT / 100.0 - 0.005 or perdita_massima > mt.RISCHIO_TRADE + 0.005:
            st["blocco_rischio"] += 1
            continue
        b = barre[i]
        op = mt.operazione(b[:, 0].astype(np.float64), b[:, 1].astype(np.float64), b[:, 2].astype(np.float64), b[:, 3].astype(np.float64), f, stop, target,
                           chiusura=chius, flat=flat)
        if op is None:
            st["senza_ingresso"] += 1
            continue
        lordo = q * (op["prezzo_out"] - op["prezzo_in"])
        spese, tassa = mt.costi(q, op["prezzo_in"], op["prezzo_out"])
        netto = lordo - spese - tassa
        prese.append({"data": str(g.date()), "simbolo": sym, "slot": int(slot[i]), "q": q, "entrata_piano": e / 100.0, "stop": stop / 100.0, "target": target / 100.0,
                      "rischio_ps": rischio_ps, "prezzo_in": op["prezzo_in"], "minuto_in": op["minuto_in"], "prezzo_out": op["prezzo_out"],
                      "minuto_out": op["minuto_out"], "esito": op["esito"], "pnl_lordo": lordo, "spese": spese, "tassa": tassa, "netto": netto,
                      "R_lordo": lordo / (q * rischio_ps), "R_netto": netto / (q * rischio_ps), "perdita_massima": perdita_massima, **info})
    return prese, st


# ---------------------------------------------------------------- esame
def spy_giornaliero() -> pd.Series:
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    c = spy["Close"].copy()
    c.index = c.index.tz_localize(None).normalize()
    return c.pct_change()


def sharpe_famiglia_19() -> list:
    """Gli Sharpe netti delle 48 varianti della famiglia «rottura dell'apertura» della prova 19 (servono solo alla dispersione V dello sconto N = 52)."""
    j = json.loads((QUI.parent / "prova_019" / "risultati" / "risultati.json").read_text(encoding="utf-8"))
    return [m["sharpe"] for m in j["variabili"].values() if m["famiglia"] == "rottura dell'apertura"]


def main(prova: bool = False, secco: bool = False):
    RIS.mkdir(exist_ok=True)
    scrivi = not (prova or secco)       # --secco: tutti i giorni ma niente registro e niente file (controllo tecnico)
    t0 = time.time()
    lv = [x for x in insiemi()]
    giorni_prova = [x for x in lv if x[1]]
    if prova:        # prova tecnica: storia da aprile 2016, operazioni giugno-agosto 2016
        lv = [x for x in lv if "2016-04-01" <= str(x[0].date()) <= "2016-08-31"]
        giorni_prova = [x for x in lv if x[1] and str(x[0].date()) >= "2016-06-01"]
    var_nomi = [v["nome"] for v in VARIANTI]
    cm, ora = commit(), (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    righe = {n: {"ora_utc": ora(), "prova": 37, "variante": n, "parametri": json.dumps({k: val for k, val in v.items() if k != "nome"}, ensure_ascii=False),
                 "scala_di_tempo": "minuti (barre da 5 minuti per il segnale, barre al minuto per entrata e uscita), in giornata, uscita entro le 15:55",
                 "commit": cm, "seme": "nessuno (la prova non usa numeri a caso)"} for n, v in zip(var_nomi, VARIANTI)}
    try:
        storia = Storia()
        trades = {n: [] for n in var_nomi}
        stat = {n: {"segnali": 0, "rifiuto_piano": 0, "rifiuto_misura": 0, "blocco_rischio": 0, "senza_ingresso": 0, "macchina_senza_verdetto": 0,
                    "macchina_contraria": 0, "perdita_realizzata_150": 0, "dettaglio": {}} for n in var_nomi}
        giorni_set = {g for g, T, _ in giorni_prova}
        mancanti_tot, early_giorni = 0, []
        for k, (g, T, H) in enumerate(lv):
            barre, b5g, mancanti = carica_giorno(g, T, H)
            mancanti_tot += len(mancanti)
            early = bool(len(T)) and mezza_giornata(barre)
            if early:
                early_giorni.append(str(g.date()))
            if g in giorni_set and len(T):
                nomi_b5 = np.stack([b5g.get(s, np.full((78, 5), np.nan)) for s in T])
                for v in VARIANTI:
                    seg_v = mt.segnali(nomi_b5, v["volume"], 35 if early else mt.SLOT_ULTIMO)
                    prese, st = giorno_variante(v, g, T, barre, b5g, storia, early, seg_v)
                    trades[v["nome"]] += prese
                    for kk in ("segnali", "rifiuto_piano", "rifiuto_misura", "blocco_rischio", "senza_ingresso", "macchina_senza_verdetto", "macchina_contraria", "perdita_realizzata_150"):
                        stat[v["nome"]][kk] += st[kk]
                    for kk, val in st["dettaglio"].items():
                        stat[v["nome"]]["dettaglio"][kk] = stat[v["nome"]]["dettaglio"].get(kk, 0) + val
            storia.aggiungi(g, b5g, early)
            if (k + 1) % 250 == 0:
                print(f"{k+1}/{len(lv)} {g.date()} {time.time()-t0:.0f}s", flush=True)
        # ---- serie giornaliere
        giorni_idx = pd.DatetimeIndex(sorted(giorni_set))
        spy_ret = spy_giornaliero().reindex(giorni_idx)
        serie, miss = {}, {}
        for n in var_nomi:
            df = pd.DataFrame(trades[n])
            if len(df):
                df["data"] = pd.to_datetime(df["data"])
                s = df.groupby("data")["netto"].sum() / CAPITALE
            else:
                s = pd.Series(dtype=float)
            x = s.reindex(giorni_idx).fillna(0.0)
            serie[n] = x
            e = es.esame(x, spy_ret)
            miss[n] = {"df": df, "esame": e}
        vault.controlla_serie(pd.DataFrame(serie))
        sh4 = [miss[n]["esame"]["misure"]["sharpe"] for n in var_nomi]
        sh52 = sh4 + sharpe_famiglia_19()
        assert len(sh52) == 52
        out = {}
        for n in var_nomi:
            e, df = miss[n]["esame"], miss[n]["df"]
            m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
            p4 = conto.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh4, 4)
            p52 = conto.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh52, 52)
            nt = len(df)
            r = {"operazioni": nt, "giorni": m["giorni"], "inizio": str(giorni_idx[0].date()), "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"],
                 "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"],
                 "giorni_efficaci": iv["giorni_efficaci"], "t_robusto_65": e["controllo_65_ritardi"]["t_robusto"], "p_sconto_4": p4, "p_sconto_52": p52,
                 "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"], "per_anno": e["per_anno"],
                 "p_batte_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_spy": cs["misure"]["sharpe"], "sharpe_piu_alto_spy": cs["sharpe_piu_alto"],
                 "passa_esame_e_confronto": e["esame"]["passa_esame_e_confronto"], "giorni_in_guadagno": m["giorni_in_guadagno"],
                 "asimmetria": m["asimmetria"], "curtosi": m["curtosi"], "volatilita": m["volatilita"], "stat": stat[n]}
            x = serie[n]
            eqd = np.cumsum(x.values * CAPITALE)
            r["discesa_max_usd"] = float((eqd - np.maximum.accumulate(np.concatenate([[0.0], eqd]))[1:]).min())
            r["pnl_totale_usd"] = float(eqd[-1])
            gg = (x != 0)
            r["giorni_con_operazioni"] = int(gg.sum())
            r["giorni_in_guadagno_fra_quelli_con_operazioni"] = float((x[gg] > 0).mean()) if gg.any() else float("nan")
            if nt:
                r.update({"quota_vinti_netto": float((df["netto"] > 0).mean()), "quota_vinti_lordo": float((df["pnl_lordo"] > 0).mean()),
                          "R_medio_lordo": float(df["R_lordo"].mean()), "R_medio_netto": float(df["R_netto"].mean()),
                          "quota_obiettivo": float((df["esito"] == "obiettivo").mean()), "quota_stop": float((df["esito"] == "stop").mean()),
                          "quota_nessuno": float((df["esito"] == "nessuno").mean()), "costo_medio_usd": float((df["spese"] + df["tassa"]).mean()),
                          "costo_medio_bp": float(((df["spese"] + df["tassa"]) / (df["q"] * df["prezzo_in"]) * 1e4).mean()),
                          "lordo_medio_usd": float(df["pnl_lordo"].mean()), "netto_medio_usd": float(df["netto"].mean()),
                          "valore_medio_usd": float((df["q"] * df["prezzo_in"]).mean()), "perdita_massima_singola_usd": float(df["netto"].min()),
                          "operazioni_per_giorno_con_segnali": nt / max(1, df["data"].nunique())})
            out[n] = r
            registra({**righe[n], **{k: r.get(k, "") for k in ("giorni", "inizio", "operazioni", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto",
                                                                  "probabilita", "p_sconto_4", "p_sconto_52", "giorni_in_guadagno", "costo_medio_usd")},
                      "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])), "quota_vinti": r.get("quota_vinti_netto", ""), "r_medio": r.get("R_medio_netto", ""),
                      "esito": "calcolata", "note": "; ".join(r["motivi"])}) if scrivi else None
        if scrivi:
            pd.DataFrame(serie).to_csv(RIS / "serie_nette.csv.gz")
            pd.concat([miss[n]["df"].assign(variante=n) for n in var_nomi]).to_csv(RIS / "operazioni.csv.gz", index=False)
            (RIS / "risultati.json").write_text(json.dumps({"varianti": out, "giorni_mancanti_dati": mancanti_tot, "giorni_chiusura_anticipata": early_giorni,
                                                             "sharpe_famiglia_19_n": len(sh52) - 4}, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
        print(f"fatto in {time.time()-t0:.0f}s; giorni {len(giorni_idx)}; simboli senza dati {mancanti_tot}; giorni a chiusura anticipata {len(early_giorni)}")
        for n in var_nomi:
            r = out[n]
            print(f"{n:24s} op {r['operazioni']:6d} Sharpe {r['sharpe']:6.2f} annuo(somma) {r['annuo_somma']*100:6.1f}% disc {r['discesa_max']*100:6.1f}% t {r['t_robusto']:5.2f} "
                  f"p4 {r['p_sconto_4']:.2f} p52 {r['p_sconto_52']:.2f} esame {'SI' if r['passa_esame_e_confronto'] else 'no'}")
        return out
    except Exception as ex:
        tb = traceback.format_exc()
        print(tb[-1500:])
        if scrivi:
            for n in var_nomi:
                registra({**righe[n], "esito": "FALLITA", "note": (str(ex) + " | " + tb.replace("\n", " | "))[:400]})
        raise


if __name__ == "__main__":
    main(prova="--prova" in sys.argv, secco="--secco" in sys.argv)
