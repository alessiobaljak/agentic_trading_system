"""Prova 38: gli schemi giornalieri dello scanner della skill con la catena della skill, 6 varianti (regole: REGOLE.md, letture: VERIFICA.md).
Lancio dalla radice:  python3 -m stock.ricerca.prova_038.prova [--prova | --secco]
--prova: prova tecnica (giorni di giugno-luglio 2016), niente registro, niente file. --secco: tutti i giorni ma niente registro e niente file.
Senza opzioni: i giorni del 2016-2024, registro in sola aggiunta in varianti.csv, risultati in risultati/. A schermo al massimo 20 righe."""
from __future__ import annotations

import csv
import json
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
from stock.ricerca.prova_037.scarica import f_min, f_p19
from stock.ricerca.prova_038 import motore as mt, schemi as sc
from stock.ricerca.prova_038.scarica import f_p38
from stock.ricerca.prova_038.segnali import calendario

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CSV = QUI / "varianti.csv"
warnings.filterwarnings("ignore")
VARIANTI = [{"nome": f"{i}_{s}", "schemi": [s], "descrizione": f"solo lo schema {s}"} for i, s in enumerate(sc.SCHEMI, 1)]
VARIANTI.append({"nome": "6_tutti_insieme", "schemi": list(sc.SCHEMI), "descrizione": "tutti e cinque gli schemi insieme, un'operazione al massimo per titolo e per giorno, stessi limiti del giorno"})
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "operazioni", "sharpe", "annuo_somma",
         "annuo_composto", "discesa_max", "t_robusto", "probabilita", "p_sconto_6", "p_sconto_58", "anni_non_positivi", "quota_vinti", "r_medio", "giorni_in_guadagno",
         "costo_medio_usd", "esito", "note"]
CAPITALE = mt.BUDGET
LIVELLO = {"breakout_20d": "livello_20d", "bull_flag": "livello_bandiera", "reclaim_ma20": "ma20"}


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
def carica_minuti(g, simboli: list):
    """dict simbolo -> barre al minuto (390, 6) dai file p19, p37 e p38 del giorno."""
    voluti, blocchi = set(simboli), {}
    for f in (f_p19(g), f_min(g), f_p38(g)):
        if f.exists():
            z = np.load(f)
            nomi = z["simboli"].tolist()
            sel = [i for i, s in enumerate(nomi) if s in voluti and s not in blocchi]
            if sel:
                bar = z["barre"]
                for i in sel:
                    blocchi[nomi[i]] = bar[i]
    return blocchi


def mezza_giornata(barre: np.ndarray) -> bool:
    """Chiusura alle 13:00: il volume dalle 13:05 alle 15:59 e' una piccola frazione di quello 12:00-12:59 (i minuti 13:00-13:04 portano l'asta di chiusura e
    restano fuori: con il minuto 13:00 il rapporto dava 0,53 e nessuna mezza giornata veniva riconosciuta). Controllo: le 18 date trovate sono le mezze giornate del 2016-2024."""
    v = np.nan_to_num(barre[:, :, 4].astype(np.float64))
    return bool(v[:, 215:].sum() < 0.15 * v[:, 150:210].sum())


def candidati(g, righe, blocchi: dict, b5: dict, nomi_schemi: list, early: bool):
    """Per un giorno e un insieme di schemi: (T = titoli ordinati per dollari, seg = (slot, oh, ol, cl), barre minuti, n_senza_dati).
    Un titolo con piu' schemi prende il segnale piu' presto (a pari barra l'ordine dell'elenco degli schemi)."""
    ultimo = 35 if early else mt.SLOT_ULTIMO
    migliori = {}                                   # simbolo -> (slot, indice schema, oh, ol, cl)
    senza = 0
    for si, s in enumerate(sc.SCHEMI):
        if s not in nomi_schemi:
            continue
        r = righe[righe[s]]
        r = r[r["simbolo"].isin(b5.keys())]
        senza += int((righe[s].sum()) - len(r))
        if not len(r):
            continue
        x = np.stack([b5[k] for k in r["simbolo"]])
        if s in LIVELLO:
            slot, oh, ol, cl = mt.segnali_livello(x, r[LIVELLO[s]].to_numpy(float), ultimo)
        else:
            slot, oh, ol, cl = mt.segnali(x, None, ultimo)
        for k, sym in enumerate(r["simbolo"]):
            if slot[k] >= 0:
                nuovo = (int(slot[k]), si, float(oh[k]), float(ol[k]), float(cl[k]))
                if sym not in migliori or nuovo[:2] < migliori[sym][:2]:
                    migliori[sym] = nuovo
    dollari = righe.drop_duplicates("simbolo").set_index("simbolo")["dollari"]
    T = sorted(migliori, key=lambda s: (-dollari[s], s))
    slot = np.array([migliori[s][0] for s in T], int)
    oh = np.array([migliori[s][2] for s in T]); ol = np.array([migliori[s][3] for s in T]); cl = np.array([migliori[s][4] for s in T])
    barre = np.stack([blocchi[s] for s in T]) if T else np.zeros((0, 390, 6), np.float32)
    return T, (slot, oh, ol, cl), barre, senza


# ---------------------------------------------------------------- un giorno, una variante (stessa logica della prova 37: giorno_variante senza la macchina del tempo)
def giorno_variante(g, T, barre, early: bool, seg):
    slot, oh, ol, cl = seg
    flat, chius = (205, 210) if early else (mt.MIN_MINUTO_FLAT, 390)
    st = {"segnali": int((slot >= 0).sum()), "rifiuto_piano": 0, "rifiuto_misura": 0, "blocco_rischio": 0, "senza_ingresso": 0,
          "perdita_realizzata_150": 0, "dettaglio": {}}
    prese = []
    for i in sorted(np.flatnonzero(slot >= 0), key=lambda i: (slot[i], i)):
        if len(prese) >= mt.TRADE_GIORNO:
            break
        sym = T[i]
        pi, motivo = mt.piano(cl[i], oh[i], ol[i], 2)
        if pi is None:
            st["rifiuto_piano"] += 1
            continue
        e, stop, target = pi
        f = int(slot[i] + 1) * 5
        cash = CAPITALE + sum(p["pnl_lordo"] for p in prese if p["minuto_out"] < f) - sum(p["q"] * p["prezzo_in"] for p in prese if p["minuto_out"] >= f)
        if sum(p["pnl_lordo"] for p in prese if p["minuto_out"] < f) <= -mt.PERDITA_GIORNO:
            st["perdita_realizzata_150"] += 1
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
                      "R_lordo": lordo / (q * rischio_ps), "R_netto": netto / (q * rischio_ps), "perdita_massima": perdita_massima})
    return prese, st


# ---------------------------------------------------------------- esame
def spy_giornaliero() -> pd.Series:
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31")
    c = spy["Close"].copy()
    c.index = c.index.tz_localize(None).normalize()
    return c.pct_change()


def sharpe_famiglia_19() -> list:
    j = json.loads((QUI.parent / "prova_019" / "risultati" / "risultati.json").read_text(encoding="utf-8"))
    return [m["sharpe"] for m in j["variabili"].values() if m["famiglia"] == "rottura dell'apertura"]


def sharpe_prova_37():
    f = QUI.parent / "prova_037" / "risultati" / "risultati.json"
    if not f.exists():
        return None
    j = json.loads(f.read_text(encoding="utf-8"))
    return [v["sharpe"] for v in j["varianti"].values()]


def main(prova: bool = False, secco: bool = False):
    RIS.mkdir(exist_ok=True)
    scrivi = not (prova or secco)
    t0 = time.time()
    seg_tab = pd.read_csv(RIS / "segnali.csv.gz", parse_dates=["g"], keep_default_na=False, na_values=[""], dtype={"simbolo": str})
    seg_tab = seg_tab[seg_tab["liquido"]]
    for s in sc.SCHEMI:
        seg_tab[s] = seg_tab[s].astype(bool)
    cal = calendario()
    cal = cal[(cal >= "2016-02-01") & (cal <= vault.FINE_SVILUPPO)]      # dal primo mese con universo (come le prove 19 e 37)
    if prova:
        cal = cal[(cal >= "2016-06-01") & (cal <= "2016-07-31")]
    var_nomi = [v["nome"] for v in VARIANTI]
    cm, ora = commit(), (lambda: datetime.now(timezone.utc).isoformat(timespec="seconds"))
    righe_reg = {v["nome"]: {"ora_utc": ora(), "prova": 38, "variante": v["nome"], "parametri": json.dumps({"schemi": v["schemi"]}, ensure_ascii=False),
                             "scala_di_tempo": "giorni per lo schema (chiusure giornaliere), minuti per entrata e uscita (barre da 5 minuti, barre al minuto), in giornata, uscita entro le 15:55",
                             "commit": cm, "seme": "nessuno (la prova non usa numeri a caso)"} for v in VARIANTI}
    try:
        trades = {n: [] for n in var_nomi}
        stat = {n: {"segnali": 0, "rifiuto_piano": 0, "rifiuto_misura": 0, "blocco_rischio": 0, "senza_ingresso": 0, "perdita_realizzata_150": 0,
                    "senza_dati_minuti": 0, "titoli_scansionati_con_schema": 0, "dettaglio": {}} for n in var_nomi}
        gruppi_g = {g: x for g, x in seg_tab.groupby("g")}
        early_giorni = []
        for k, g in enumerate(cal):
            righe = gruppi_g.get(g)
            if righe is None or not len(righe):
                continue
            blocchi = carica_minuti(g, sorted(set(righe["simbolo"])))
            nomi = list(blocchi)
            b5 = {}
            if nomi:
                a5 = mt.agg5(np.stack([blocchi[s] for s in nomi]))
                b5 = {s: a5[i] for i, s in enumerate(nomi)}
            early = mezza_giornata(np.stack([blocchi[s] for s in nomi])) if nomi else False
            if early:
                early_giorni.append(str(g.date()))
            for v in VARIANTI:
                T, seg, barre, senza = candidati(g, righe, blocchi, b5, v["schemi"], early)
                st_v = stat[v["nome"]]
                st_v["senza_dati_minuti"] += senza
                st_v["titoli_scansionati_con_schema"] += int(righe[v["schemi"]].any(axis=1).sum())
                if not len(T):
                    continue
                prese, st = giorno_variante(g, T, barre, early, seg)
                trades[v["nome"]] += prese
                for kk in ("segnali", "rifiuto_piano", "rifiuto_misura", "blocco_rischio", "senza_ingresso", "perdita_realizzata_150"):
                    st_v[kk] += st[kk]
                for kk, val in st["dettaglio"].items():
                    st_v["dettaglio"][kk] = st_v["dettaglio"].get(kk, 0) + val
            if (k + 1) % 250 == 0:
                print(f"{k+1}/{len(cal)} {g.date()} {time.time()-t0:.0f}s", flush=True)
        giorni_idx = cal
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
            miss[n] = {"df": df, "esame": es.esame(x, spy_ret)}
        vault.controlla_serie(pd.DataFrame(serie))
        sh6 = [miss[n]["esame"]["misure"]["sharpe"] for n in var_nomi]
        s37 = sharpe_prova_37()
        sh58 = (sh6 + s37 + sharpe_famiglia_19()) if s37 else None
        out = {}
        for n in var_nomi:
            e, df = miss[n]["esame"], miss[n]["df"]
            m, iv, cs = e["misure"], e["in_vigore"], e["confronto_spy"]
            p6 = conto.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh6, 6)
            p58 = conto.sharpe_corretto(m["sharpe"], iv["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh58, 58) if sh58 else None
            nt = len(df)
            r = {"operazioni": nt, "giorni": m["giorni"], "inizio": str(giorni_idx[0].date()), "sharpe": m["sharpe"], "annuo_somma": m["annuo_somma"],
                 "annuo_composto": m["annuo_composto"], "discesa_max": m["discesa_max"], "t_robusto": iv["t_robusto"], "probabilita": iv["probabilita"],
                 "giorni_efficaci": iv["giorni_efficaci"], "t_robusto_65": e["controllo_65_ritardi"]["t_robusto"], "p_sconto_6": p6, "p_sconto_58": p58,
                 "anni_non_positivi": e["esame"]["anni_non_positivi"], "motivi": e["esame"]["motivi"], "per_anno": e["per_anno"],
                 "p_batte_spy": cs["probabilita_di_battere_lo_spy"], "sharpe_spy": cs["misure"]["sharpe"],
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
                          "valore_medio_usd": float((df["q"] * df["prezzo_in"]).mean()), "perdita_massima_singola_usd": float(df["netto"].min())})
            out[n] = r
            if scrivi:
                registra({**righe_reg[n], **{k: r.get(k, "") for k in ("giorni", "inizio", "operazioni", "sharpe", "annuo_somma", "annuo_composto", "discesa_max", "t_robusto",
                                                                       "probabilita", "p_sconto_6", "p_sconto_58", "giorni_in_guadagno", "costo_medio_usd")},
                          "p_sconto_58": "" if p58 is None else p58, "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"])),
                          "quota_vinti": r.get("quota_vinti_netto", ""), "r_medio": r.get("R_medio_netto", ""), "esito": "calcolata", "note": "; ".join(r["motivi"])})
        if scrivi:
            pd.DataFrame(serie).to_csv(RIS / "serie_nette.csv.gz")
            pd.concat([miss[n]["df"].assign(variante=n) for n in var_nomi]).to_csv(RIS / "operazioni.csv.gz", index=False)
            (RIS / "risultati.json").write_text(json.dumps({"varianti": out, "giorni_chiusura_anticipata": early_giorni, "sconto_58_calcolato": bool(sh58),
                                                             "sharpe_prova_37_usati": s37}, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
        print(f"fatto in {time.time()-t0:.0f}s; giorni {len(giorni_idx)}; giorni a chiusura anticipata {len(early_giorni)}; sconto N=58 {'calcolato' if sh58 else 'non calcolato (manca la prova 37)'}")
        for n in var_nomi:
            r = out[n]
            print(f"{n:22s} op {r['operazioni']:6d} Sharpe {r['sharpe']:6.2f} annuo(somma) {r['annuo_somma']*100:6.1f}% disc {r['discesa_max']*100:6.1f}% t {r['t_robusto']:5.2f} "
                  f"p6 {r['p_sconto_6']:.2f} esame {'SI' if r['passa_esame_e_confronto'] else 'no'}")
        return out
    except Exception as ex:
        tb = traceback.format_exc()
        print(tb[-1500:])
        if scrivi:
            for n in var_nomi:
                registra({**righe_reg[n], "esito": "FALLITA", "note": (str(ex) + " | " + tb.replace("\n", " | "))[:400]})
        raise


if __name__ == "__main__":
    main(prova="--prova" in sys.argv, secco="--secco" in sys.argv)
