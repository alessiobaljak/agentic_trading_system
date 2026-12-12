"""Prova 23: i riacquisti con i dati puliti (regole: REGOLE.md; letture: VERIFICA.md). Lancio dalla radice: python3 -m stock.ricerca.prova_023.prova
Riusa senza modificarli i file della prova 22 (segnali22, simula_variante, gamba_spy) e della 18 (fabbrica, conto, misure_variante).
Cambia solo il denominatore: capitalizzazione = azioni (copertina) x chiusura NON aggiustata del giorno di deposito, poi mossa dalla chiusura
aggiustata SOLO per frazionamenti. Scrive varianti.csv (in sola aggiunta), risultati/. A schermo al massimo 20 righe."""
from __future__ import annotations

import csv
import json
import os
import subprocess
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto, fabbrica as fb
from stock.ricerca.prova_018.prova import misure_variante
from stock.ricerca.prova_022 import segnali22 as sg
from stock.ricerca.prova_022.prova import simula_variante
from stock.ricerca.prova_023.griglia import griglia

QUI = Path(__file__).parent
RADICE = QUI.parents[2]
DATI = RADICE / "stock/ricerca/dati"
SECCA = os.environ.get("P23_PROVA_SECCA")
BASE = Path(SECCA) if SECCA else QUI
RIS = BASE / "risultati"
CSV = BASE / "varianti.csv"
N_UFFICIALE = 111          # 108 della prova 22 + 3 di questa
OBSOLESCENZA_PREZZO = 10   # giorni di calendario fra il giorno del prezzo e il deposito (VERIFICA.md punto 3)
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto",
         "discesa_max", "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "esito", "note"]


def commit() -> str:
    c = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    return f"{c} (regole 30478d1; codice della prova non ancora committato)"


def registra(riga: dict) -> None:
    CSV.parent.mkdir(parents=True, exist_ok=True)
    nuovo = not CSV.exists()
    with CSV.open("a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CAMPI)
        if nuovo:
            w.writeheader()
        w.writerow({k: riga.get(k, "") for k in CAMPI})


# ------------------------------------------------------------------------------------------------ prezzi non aggiustati e solo frazionamenti
def matrici_prezzi(pann) -> tuple[np.ndarray, np.ndarray]:
    """Chiusure non aggiustate e aggiustate solo per frazionamenti, stessa forma del pannello (T x N)."""
    out = []
    for f in ("p20_raw_universo", "p20_split_universo"):
        d = pd.read_csv(DATI / f"{f}.csv.gz", parse_dates=["ora"], dtype={"simbolo": str}, keep_default_na=False)
        vault.controlla_serie(d.set_index("ora"))
        m = d.pivot(index="ora", columns="simbolo", values="Close").reindex(index=pann.date, columns=pann.simboli)
        out.append(m.to_numpy(float))
    raw, spl = out
    assert (np.isfinite(raw) == np.isfinite(pann.C)).all(), "le chiusure non aggiustate non hanno le stesse celle del pannello"
    assert (np.isfinite(spl) == np.isfinite(pann.C)).all()
    return raw, spl


def _giorni(d: np.datetime64) -> int:
    return int(d.astype("datetime64[D]").astype(np.int64))


class Cap:
    """Capitalizzazione giornaliera (T x N) e, per ogni cella, la data di deposito del documento delle azioni e la data del prezzo usato."""

    def __init__(self, pann, dati, raw, spl):
        date = pann.date.to_numpy("datetime64[D]")
        T, N = pann.T, len(pann.simboli)
        self.M = np.full((T, N), np.nan)
        self.filed = np.full((T, N), -1, np.int64)
        self.prezzo = np.full((T, N), -1, np.int64)
        self.stat = {"eventi_azioni": 0, "senza_prezzo_al_deposito": 0, "prezzo_vecchio": 0, "deposito_prima_del_pannello": 0, "pari_data_valori_diversi": 0,
                     "eventi_usati": 0}
        for j, (_, ft) in dati.items():
            a = sg.azioni_eventi(ft)
            if a.empty:
                continue
            n0 = len(a)
            a = a.sort_values(["filed", "val"])
            self.stat["pari_data_valori_diversi"] += int((a.groupby("filed")["val"].nunique() > 1).sum())
            a = a.drop_duplicates("filed", keep="last")          # lo stesso giorno vale il valore piu' grande
            ev = []
            for r in a.itertuples(index=False):
                self.stat["eventi_azioni"] += 1
                d = np.datetime64(r.filed, "D")
                riga = int(np.searchsorted(date, d, side="right"))          # primo giorno di borsa dopo il deposito
                if riga >= T:
                    continue
                assert date[riga] > d
                pf = riga - 1                                                  # ultimo giorno di borsa <= deposito
                if pf < 0:
                    self.stat["deposito_prima_del_pannello"] += 1
                    continue
                if not np.isfinite(raw[pf, j]) or not np.isfinite(spl[pf, j]):
                    self.stat["senza_prezzo_al_deposito"] += 1
                    continue
                if (d - date[pf]).astype(int) > OBSOLESCENZA_PREZZO:
                    self.stat["prezzo_vecchio"] += 1
                    continue
                scad = int(np.searchsorted(date, d + np.timedelta64(sg.VALIDITA_GIORNI, "D"), side="right"))
                ev.append((riga, scad, float(r.val) * float(raw[pf, j]), pf, _giorni(d), float(spl[pf, j])))
            ev.sort(key=lambda e: (e[0], e[4]))
            for k, (riga, scad, cap_f, pf, fd, sp_f) in enumerate(ev):
                fine = scad if k + 1 == len(ev) else min(scad, ev[k + 1][0])
                if fine > riga:
                    self.M[riga:fine, j] = cap_f * spl[riga:fine, j] / sp_f
                    self.filed[riga:fine, j] = fd
                    self.prezzo[riga:fine, j] = _giorni(date[pf])
                    self.stat["eventi_usati"] += 1


def numeratore_riacquisti(dati: dict, pann) -> tuple[np.ndarray, np.ndarray, sg.Eventi]:
    """Come sg.riacquisti (somma di 4 trimestri consecutivi, primo deposito) ma restituisce anche la data di deposito di ogni cella."""
    ev = sg.Eventi(pann)
    for j, (_, ft) in dati.items():
        q = sg.trimestri_flusso(ft, "PaymentsForRepurchaseOfCommonStock")
        if len(q) < 4:
            continue
        e = pd.to_datetime(q["end"]).to_numpy("datetime64[D]")
        for i in range(3, len(q)):
            passi = np.diff(e[i - 3:i + 1]).astype(int)
            if passi.min() >= 70 and passi.max() <= 115:
                ev.aggiungi_deposito(j, q["filed"][i], q["val"][i - 3:i + 1].sum())
    M = ev.matrice()
    sg.controlla_deposito(ev, M)
    F = np.full(M.shape, -1, np.int64)
    for j, lst in ev.ev.items():
        lst = sorted(lst, key=lambda e: (e[0], e[3]))
        for k, (r, scad, v, d) in enumerate(lst):
            fine = scad if k + 1 == len(lst) else min(scad, lst[k + 1][0])
            if fine > r:
                F[r:fine, j] = _giorni(d)
    return M, F, ev


def controllo_date(pann, segnale, cap: Cap, F_riac: np.ndarray) -> dict:
    """Su TUTTE le celle con segnale: nessun deposito con data > t-1 (giorno di calendario prima), il prezzo della capitalizzazione e' di un giorno <= deposito."""
    t = pann.date.to_numpy("datetime64[D]").astype(np.int64)[:, None] - 1
    ok = np.isfinite(segnale)
    assert (cap.filed[ok] >= 0).all() and (F_riac[ok] >= 0).all(), "cella con segnale senza data di deposito"
    tt = np.broadcast_to(t, segnale.shape)
    assert (cap.filed[ok] <= tt[ok]).all(), "capitalizzazione con un deposito dopo t-1"
    assert (F_riac[ok] <= tt[ok]).all(), "riacquisti con un deposito dopo t-1"
    assert (cap.prezzo[ok] <= cap.filed[ok]).all(), "prezzo della capitalizzazione dopo il deposito"
    cella_cap = np.isfinite(cap.M)
    assert (cap.filed[cella_cap] <= tt[cella_cap]).all()
    return {"celle_con_segnale_controllate": int(ok.sum()), "celle_con_capitalizzazione_controllate": int(cella_cap.sum())}


# ------------------------------------------------------------------------------------------------ esecuzione
def esegui() -> dict:
    RIS.mkdir(parents=True, exist_ok=True)
    rip = os.environ.get("P23_RIPETIZIONE", "")
    if CSV.exists() and not rip:
        raise SystemExit("varianti.csv esiste gia': il registro e' in sola aggiunta; per una ripetizione dichiarata: P23_RIPETIZIONE=<motivo>")
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    pann = fb.Pannello.da_dati()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    dati = sg.carica(pann)
    raw, spl = matrici_prezzi(pann)
    cap = Cap(pann, dati, raw, spl)
    num, F_riac, _ = numeratore_riacquisti(dati, pann)
    segnale = num / np.where(cap.M > 0, cap.M, np.nan)
    ctrl = controllo_date(pann, segnale, cap, F_riac)
    # segnale della prova 22 (stesso pannello) per la diagnostica dell'effetto del denominatore
    azioni22, _ = sg.azioni_matrice(dati, pann)
    segnale22, _ = sg.riacquisti(dati, pann, azioni22)
    amm = pann.ammessi
    con_cik = np.zeros(pann.C.shape[1], bool)
    con_cik[list(dati)] = True
    giornalieri = pd.read_csv(DATI / "giornalieri_universo_500.csv.gz", usecols=["simbolo"], dtype={"simbolo": str}, keep_default_na=False)["simbolo"]
    simb_cik = set(pann.simboli[con_cik])
    cop = {"quota_righe_prezzo_giorno_con_cik_prima_e_dopo": float(giornalieri.isin(simb_cik).mean()),
           "simboli_totali": int(len(pann.simboli)), "simboli_con_cik_e_dati": int(con_cik.sum()),
           "quota_azioni_giorno_ammesse_con_cik_prima_e_dopo": float(amm[:, con_cik].sum() / amm.sum()),
           "quota_azioni_giorno_ammesse_con_segnale_22": float((amm & np.isfinite(segnale22)).sum() / amm.sum()),
           "quota_azioni_giorno_ammesse_con_segnale_23": float((amm & np.isfinite(segnale)).sum() / amm.sum()),
           "celle_segnale_in_comune": int((np.isfinite(segnale) & np.isfinite(segnale22)).sum()),
           "celle_solo_22": int((~np.isfinite(segnale) & np.isfinite(segnale22)).sum()),
           "celle_solo_23": int((np.isfinite(segnale) & ~np.isfinite(segnale22)).sum()),
           "correlazione_di_rango_media_giornaliera_22_23": None}
    # correlazione di rango media per giorno fra i due segnali sulle celle in comune (diagnostica)
    a = pd.DataFrame(np.where(amm, segnale22, np.nan)).rank(axis=1)
    b = pd.DataFrame(np.where(amm, segnale, np.nan)).rank(axis=1)
    cc = a.corrwith(b, axis=1)
    cop["correlazione_di_rango_media_giornaliera_22_23"] = float(cc.dropna().mean())
    # rapporto fra le due capitalizzazioni (celle in comune), per capire quanto pesa il denominatore
    cap22 = azioni22 * pann.C
    ok = np.isfinite(cap.M) & np.isfinite(cap22) & (cap22 > 0)
    rap = cap.M[ok] / cap22[ok]
    cop["rapporto_cap_23_su_22_quantili_5_50_95"] = [float(x) for x in np.quantile(rap, [0.05, 0.5, 0.95])]
    cop["celle_con_rapporto_oltre_2_volte"] = int(((rap > 2) | (rap < 0.5)).sum())

    serie, miss, errori = {}, {}, []
    corpo = {}
    for v in griglia():
        vn = v["nome"]
        base = {"ora_utc": ora(), "prova": 23, "variante": vn, "note": ("RIPETIZIONE: " + rip) if rip else "", "parametri": json.dumps(v, ensure_ascii=False),
                "scala_di_tempo": "giorni di borsa, entrata alla chiusura", "commit": cm, "seme": fb.SEME}
        try:
            r, info = simula_variante(segnale, v, pann)
            mm = misure_variante(r, spy)
            serie[vn] = r["netta"]
            miss[vn] = {"nome": vn, "famiglia": v["famiglia"], "ruolo": v["ruolo"], "H": v["tenuta"], **mm, **info,
                        "giorni_senza_posizione": int((r["esposizione"] == 0).sum()), "giorni_totali_pannello": int(pann.T)}
            registra({**base, **{k: mm[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita",
                                                     "beta", "sharpe_senza_costi", "costo_bp_giorno")},
                      "anni_non_positivi": ",".join(map(str, mm["anni_non_positivi"])), "esito": "calcolata",
                      "note": (("RIPETIZIONE; " if rip else "") + "; ".join(mm["motivi"]))})
        except Exception as ex:
            errori.append(vn)
            registra({**base, "esito": "FALLITA", "note": ("RIPETIZIONE; " if rip else "") + (str(ex) + " | " + traceback.format_exc(limit=3).replace("\n", " | "))[:400]})
    # ---- diagnostica: la principale con il denominatore della 22 (non e' una variante, non conta nel numero)
    diag = {}
    try:
        v0 = griglia()[0]
        r0, info0 = simula_variante(segnale22, v0, pann)
        m0 = misure_variante(r0, spy)
        diag = {k: m0[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta", "costo_bp_giorno",
                                   "p_batte_spy")} | {"anni_non_positivi": m0["anni_non_positivi"], "giorni_con_posizione": info0["giorni_con_posizione"]}
        serie_diag = r0["netta"]
        registra({"ora_utc": ora(), "prova": 23, "variante": "DIAGNOSTICA|denominatore_prova_22|" + v0["nome"], "parametri": json.dumps(v0, ensure_ascii=False),
                  "scala_di_tempo": "giorni di borsa, entrata alla chiusura", "commit": cm, "seme": fb.SEME,
                  **{k: m0[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta", "sharpe_senza_costi",
                                        "costo_bp_giorno")},
                  "anni_non_positivi": ",".join(map(str, m0["anni_non_positivi"])), "esito": "diagnostica",
                  "note": "NON e' una variante e non conta nel numero: stessa regola con la capitalizzazione della prova 22 (effetto del solo cambio b)"})
    except Exception as ex:
        registra({"ora_utc": ora(), "prova": 23, "variante": "DIAGNOSTICA|denominatore_prova_22", "esito": "FALLITA", "note": str(ex)[:300], "commit": cm, "seme": fb.SEME})
    # ---- conto delle prove: ufficiale N = 111 con V dei 111 Sharpe (108 della 22 + 3); non ufficiale N = 3 con V dei 3
    o22 = json.loads((QUI.parent / "prova_022/risultati/risultati.json").read_text(encoding="utf-8"))
    sh22 = [m["sharpe"] for m in o22["variabili"].values()]
    assert len(sh22) == 108
    sh_new = [m["sharpe"] for m in miss.values()]
    sh111 = sh22 + sh_new
    n_var = len(sh_new)
    soglia_uff = conto.soglia_sharpe(sh111, N_UFFICIALE) if n_var else float("nan")
    soglia_3 = conto.soglia_sharpe(sh_new, 3) if n_var > 2 else float("nan")
    s22 = pd.read_csv(QUI.parent / "prova_022/risultati/serie_nette.csv.gz", index_col=0, parse_dates=True)
    assert s22.shape[1] == 108
    tutte = {**{c: s22[c] for c in s22.columns}, **serie}
    gr = conto.gruppi(tutte) if n_var else []
    v_gr = conto.v_simmetrica(gr)
    gruppo_di = {}
    for k, g in enumerate(gr):
        for m_ in g["membri"]:
            if m_ in serie:
                gruppo_di[m_] = {"gruppo": k, "membri_della_22": [x for x in g["membri"] if x not in serie][:3], "n_membri": len(g["membri"]),
                                 "sharpe_gruppo": g["sharpe"]}
    for vn, m in miss.items():
        m["p_sconto"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh111, N_UFFICIALE)
        m["p_sconto_n3"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], sh_new, 3) if n_var > 2 else float("nan")
        m["p_famiglie"] = conto.sharpe_corretto(m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"], v_gr, len(gr)) if len(v_gr) > 2 else float("nan")
        base_ok = bool(not m["motivi"] and -0.3 <= m["beta"] <= 0.3 and m["esame"]["confronto_spy"]["sharpe_piu_alto"] and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA)
        m["candidata"] = bool(base_ok and m["p_sconto"] >= es.SOGLIA_PROBABILITA)
        m["candidata_con_n3_non_ufficiale"] = bool(base_ok and m["p_sconto_n3"] >= es.SOGLIA_PROBABILITA)
        m["candidata_con_famiglie_non_ufficiale"] = bool(base_ok and m["p_famiglie"] >= es.SOGLIA_PROBABILITA)
        m["gruppo"] = gruppo_di.get(vn)
    tabella = pd.DataFrame(serie)
    vault.controlla_serie(tabella)
    tabella.to_csv(RIS / "serie_nette.csv.gz")
    if diag:
        vault.controlla_serie(serie_diag)
        serie_diag.rename("diagnostica_denominatore_22").to_frame().to_csv(RIS / "serie_diagnostica_22.csv.gz")
    out = {"soglia_sharpe_ufficiale_n111": soglia_uff, "soglia_sharpe_n3": soglia_3, "n_varianti": n_var, "n_ufficiale": N_UFFICIALE, "falliti": errori,
           "gruppi_su_111_serie": len(gr), "v_gruppi": v_gr, "copertura": cop, "controlli_data": ctrl, "stat_azioni": cap.stat, "diagnostica_denominatore_22": diag,
           "variabili": {vn: {k: v for k, v in m.items() if k != "esame"} for vn, m in miss.items()},
           "per_anno": {vn: m_["esame"]["per_anno"] for vn, m_ in miss.items()}}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = esegui()
    print(f"varianti calcolate {o['n_varianti']}, fallite {len(o['falliti'])}, candidate {sum(m['candidata'] for m in o['variabili'].values())}, celle controllate {o['controlli_data']}")
    for vn, m in o["variabili"].items():
        print(f"{vn[-32:]:32s} Sh {m['sharpe']:.2f} t {m['t_robusto']:.2f} ann {m['annuo_composto']:.3f} dd {m['discesa_max']:.3f} p111 {m['p_sconto']:.2f} p3 {m['p_sconto_n3']:.2f} cand {m['candidata']}")
    print("diagnostica 22:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in o["diagnostica_denominatore_22"].items() if k in ("sharpe", "t_robusto", "annuo_composto")})
