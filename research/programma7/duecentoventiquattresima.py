"""Prova 224 (DUECENTOVENTIQUATTRESIMA.md, regole 1b6f215): le compagne di F5 e di G1.
Scelta solo sul 2021-2024 (dal 4 gennaio 2021 al 23 dicembre 2024); conferma 2025-2026 solo per le serie delle prove prima della 184.
Uso (dalla radice del repo):  python3 -m research.programma7.duecentoventiquattresima
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc
from research.programma7.duecentocinquesima import quota
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentoventiquattresima"
ID = "duecentoventiquattresima"
SEME = 224
PRIMO = sc.giorno(2021, 1, 4)           # 18631
ULTIMO = vault.GIORNO_FINE - 6          # ultimo lunedi' con la settimana finita entro il 31 dicembre 2024 (20080)
CONF0 = sc.giorno(2025, 1, 6)           # primo lunedi' della conferma
LUNEDI = np.arange(PRIMO, ULTIMO + 1, 7)
PESO = 0.80
COSTO_MERCATO = 0.0005
GIRI = 200


def sharpe(x) -> float:
    return ast.sharpe(pd.Series(np.asarray(x, float)))


def eq(x):
    return np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])


def disc(x) -> float:
    e = eq(x)
    return float((e / np.maximum.accumulate(e) - 1).min())


def comp(x) -> float:
    return float(eq(x)[-1] - 1)


def anni_neg(x: pd.Series) -> int:
    return int(sum(v < 0 for v in ast.per_anno_composto(x).values()))


def serie_del(s: pd.Series, idx) -> pd.Series:
    return s.reindex(idx).fillna(0.0).astype(float)


def numero(k: str) -> int:
    return int(re.match(r"(\d+)", k).group(1))


def riferimento_g1(g1: pd.Series, q: pd.Series) -> pd.Series:
    """80% G1 + 20% Bitcoin tenuto, ribilanciato ogni lunedi', con 0,05% sullo spostamento (lettura 3 di VERIFICA.md)."""
    b, x = g1.to_numpy(float), q.to_numpy(float)
    r = PESO * b + (1 - PESO) * x
    wq = (1 - PESO) * (1 + x) / (PESO * (1 + b) + (1 - PESO) * (1 + x))
    spost = np.abs(wq - (1 - PESO))
    spost[-1] = 0.0
    return pd.Series(r - COSTO_MERCATO * spost, index=g1.index)


def scambio(base: pd.Series, comps: dict, idx) -> pd.Series:
    """Quote fissate al primo lunedi' di ogni trimestre proporzionali allo Sharpe delle 26 settimane prima (sotto zero = 0)."""
    serie = {"_base": base} | comps
    nomi = list(serie)
    out, quote, q_prec = [], None, None
    for d in idx:
        data = pd.Timestamp(int(d) * 86400, unit="s")
        trim = (data.year, (data.month - 1) // 3)
        if trim != q_prec:
            w = np.array([max(sharpe(serie_del(serie[n], np.arange(d - 26 * 7, d, 7))), 0.0) for n in nomi])
            quote = w / w.sum() if w.sum() > 0 else np.array([1.0] + [0.0] * (len(nomi) - 1))
            q_prec = trim
        out.append(sum(quote[i] * float(serie[n].get(d, 0.0)) for i, n in enumerate(nomi)))
    return pd.Series(out, index=idx)


def misure(x: pd.Series) -> dict:
    return {"settimane": int(len(x)), "rendimento_composto": comp(x), "discesa_max": disc(x), "sharpe_52": sharpe(x),
            "anni_negativi": anni_neg(x), "per_anno_composto": ast.per_anno_composto(x)}


def main() -> int:
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    prove.registra(ID, "avvio_2", {"nota": "secondo avvio"}, "settimanale", 0, {}, "errore",
                   note="il primo avvio si e' interrotto dopo 13 righe per un id con '/' (errore del codice di registrazione, corretto); le righe seguenti sono il giro completo",
                   seme=SEME, commit=cm)
    nuove = ast.serie_nuove()
    sch = {}                                    # tutte le serie, subito tagliate a fine 2024 per le prove dalla 184
    tagliate = []
    for k, s in nuove.items():
        s = s.astype(float)
        if numero(k) >= 184:
            if s.index.max() > ULTIMO:
                tagliate.append(k)
            s = s[s.index <= ULTIMO]
        sch[k] = s
    f5 = pd.read_csv(QUI.parent / "programma6" / "risultati_ventiquattresima" / "settimane_F5.csv.gz", index_col=0)["netto"]
    g1 = sch["57 G1"]
    basi = {"F5": f5, "G1": g1}
    pesca = vault.pannello_sviluppo()
    piena = sc.pannello()
    a205 = pd.read_csv(QUI / "risultati_duecentocinquesima" / "settimane_A.csv.gz", index_col=0)["netto"]
    risultati, righe_tutte = {}, {}
    for nb, base_full in basi.items():
        fine_base = int(base_full.index.max())
        b = serie_del(base_full, LUNEDI)
        conf_idx = np.arange(CONF0, fine_base + 1, 7)
        bc = serie_del(base_full, conf_idx)
        # riferimenti con Bitcoin (sviluppo con il pannello tagliato, conferma con il pannello intero, solo per la base)
        qd = quota(pesca, pd.Index(LUNEDI), False)
        qc = quota(piena, pd.Index(conf_idx), False)
        if nb == "F5":
            rif_d = a205.reindex(LUNEDI)
            rif_d2 = PESO * b + (1 - PESO) * qd                      # con la F5 della 24 (controllo di lettura)
            rif_c = PESO * bc + (1 - PESO) * qc
            ctrl_a = float(np.abs(rif_d - (PESO * f5.reindex(LUNEDI) + (1 - PESO) * qd)).max())
        else:
            rif_d = riferimento_g1(b, qd)
            rif_d2 = rif_d
            rif_c = riferimento_g1(bc, qc)
            ctrl_a = 0.0
        sb, db, nb_neg = sharpe(b), disc(b), anni_neg(b)
        sr, dr, sr2, dr2 = sharpe(rif_d), disc(rif_d), sharpe(rif_d2), disc(rif_d2)
        scr, dcr = sharpe(rif_c), disc(rif_c)
        righe = []
        for k, s in sch.items():
            if k == "57 G1" and nb == "G1":
                continue
            pres = s[(s.index >= PRIMO) & (s.index <= ULTIMO)]
            if len(pres) < 150:
                continue
            c = serie_del(s, LUNEDI)
            corr = float(np.corrcoef(b, c)[0, 1])
            if not np.isfinite(corr):
                continue
            r = {"candidata": k, "prova": numero(k), "settimane_sviluppo": int(len(pres)), "settimane_non_zero": int((c != 0).sum()),
                 "correlazione": corr}
            if corr > 0.5 or abs(corr) > 0.9999:
                r["esito"] = "esclusa: correlazione sopra 0,5 con la base"
                righe.append(r)
                continue
            m = PESO * b + (1 - PESO) * c
            sm = sharpe(m)
            rng = np.random.default_rng(SEME)
            cv = c.to_numpy()
            gains = np.array([sharpe(PESO * b.to_numpy() + (1 - PESO) * rng.permutation(cv)) - sb for _ in range(GIRI)])
            p95 = float(np.percentile(gains, 95))
            r |= {"sharpe_base": sb, "sharpe_miscela": sm, "discesa_base": db, "discesa_miscela": disc(m),
                  "anni_neg_base": nb_neg, "anni_neg_miscela": anni_neg(m), "sharpe_rif_btc": sr, "discesa_rif_btc": dr,
                  "guadagno_vero": sm - sb, "p95_caso": p95,
                  "c1_sharpe_piu_0_10": bool(sm - sb >= 0.10), "c2_discesa": bool(disc(m) >= db),
                  "c3_anni_negativi": bool(anni_neg(m) <= nb_neg),
                  "c4_meglio_rif_btc": bool(sm > sr and disc(m) >= dr),
                  "c4_con_rif_ricalcolato": bool(sm > sr2 and disc(m) >= dr2),
                  "c5_contro_il_caso": bool(sm - sb > p95)}
            r["passa_scelta"] = all(r[x] for x in ("c1_sharpe_piu_0_10", "c2_discesa", "c3_anni_negativi", "c4_meglio_rif_btc", "c5_contro_il_caso"))
            r["scelta_cambia_con_rif_ricalcolato"] = bool(r["c4_meglio_rif_btc"] != r["c4_con_rif_ricalcolato"])
            # conferma: solo prove prima della 184
            if not r["passa_scelta"]:
                r["conferma"] = "non serve"
            elif numero(k) >= 184:
                r["conferma"] = "conferma da fare (periodo chiuso, non aperto)"
            else:
                fine_c = min(fine_base, int(s.index.max()))
                ci = np.arange(CONF0, fine_c + 1, 7)
                r["settimane_conferma"] = int(len(ci))
                if len(ci) < 26:
                    r["conferma"] = "non valutabile (meno di 26 settimane)"
                else:
                    bcc, cc = serie_del(base_full, ci), serie_del(s, ci)
                    mc = PESO * bcc + (1 - PESO) * cc
                    rifc = rif_c.reindex(ci)
                    r |= {"conf_composto_miscela": comp(mc), "conf_composto_base": comp(bcc), "conf_discesa_miscela": disc(mc),
                          "conf_discesa_base": disc(bcc), "conf_sharpe_miscela": sharpe(mc), "conf_sharpe_rif_btc": sharpe(rifc),
                          "conf_sharpe_base": sharpe(bcc)}
                    ok = comp(mc) >= comp(bcc) and disc(mc) >= disc(bcc) and sharpe(mc) > sharpe(rifc)
                    r["conferma"] = "si" if ok else "no"
                    r["conferma_finestra_corta"] = bool(fine_c < fine_base)
            righe.append(r)
        t = pd.DataFrame(righe).sort_values("sharpe_miscela", ascending=False, na_position="last")
        t.to_csv(RIS / f"tabella_{nb}.csv", index=False)
        righe_tutte[nb] = t
        pas = t[t.get("passa_scelta", False) == True] if "passa_scelta" in t else t.iloc[0:0]  # noqa: E712
        pas2 = pas[pas["conferma"] == "si"]
        # miscele che passano: file
        for _, r in pas.iterrows():
            k = r["candidata"]
            nome = re.sub(r"[^A-Za-z0-9]+", "_", k)
            m = PESO * b + (1 - PESO) * serie_del(sch[k], LUNEDI)
            m.rename("netto").to_frame().to_csv(RIS / f"miscela_{nb}_{nome}.csv.gz")
            if r["conferma"] == "si":
                ci = np.arange(CONF0, min(fine_base, int(sch[k].index.max())) + 1, 7)
                mc = PESO * serie_del(base_full, ci) + (1 - PESO) * serie_del(sch[k], ci)
                mc.rename("netto").to_frame().to_csv(RIS / f"miscela_{nb}_{nome}_conferma.csv.gz")
        # le due miscele nuove
        nuovi = {}
        compagne = {r["candidata"]: sch[r["candidata"]] for _, r in pas2.iterrows()}
        if compagne:
            n = len(compagne)
            idx_all = np.arange(PRIMO, fine_base + 1, 7)
            ba = serie_del(base_full, idx_all)
            fisso = 0.7 * ba + 0.3 * sum(serie_del(s, idx_all) for s in compagne.values()) / n
            scam = scambio(base_full, compagne, idx_all)
            ds, dc = idx_all <= ULTIMO, idx_all >= CONF0
            per = {}
            for nome, x in (("quote_fisse", fisso), ("scambio_trimestre", scam), ("base_sola", ba)):
                xs = pd.Series(x.to_numpy()[ds], index=idx_all[ds])
                xc = pd.Series(x.to_numpy()[dc], index=idx_all[dc])
                per[nome] = {"scelta": misure(xs), "conferma": misure(xc)}
            for nome, x in (("quote_fisse", fisso), ("scambio_trimestre", scam)):
                pd.Series(x.to_numpy()[ds], index=idx_all[ds], name="netto").to_frame().to_csv(RIS / f"miscela_{nb}_{nome}.csv.gz")
                pd.Series(x.to_numpy()[dc], index=idx_all[dc], name="netto").to_frame().to_csv(RIS / f"miscela_{nb}_{nome}_conferma.csv.gz")
            per["scambio_batte_quote_fisse"] = {p: bool(per["scambio_trimestre"][p]["sharpe_52"] > per["quote_fisse"][p]["sharpe_52"])
                                                for p in ("scelta", "conferma")}
            per["compagne"] = list(compagne)
            nuovi = per
        risultati[nb] = {"base": misure(b), "base_conferma": misure(bc), "riferimento_btc": misure(rif_d), "riferimento_btc_conferma": misure(rif_c),
                         "riferimento_ricalcolato_con_F5_24": misure(rif_d2), "controllo_205A_contro_ricalcolo_max_diff": ctrl_a,
                         "candidate_totali": int(len(t)), "escluse_correlazione": int((t["esito"].notna()).sum()) if "esito" in t else 0,
                         "candidate_valutate": int(t["sharpe_miscela"].notna().sum()), "passano_scelta": int(len(pas)),
                         "passano_scelta_e_conferma": int(len(pas2)), "passano_scelta_conferma_da_fare": int((pas["conferma"].str.startswith("conferma da fare")).sum()),
                         "elenco_passano_scelta": [{k: (None if (isinstance(v, float) and not np.isfinite(v)) else v) for k, v in r.items()}
                                                   for r in pas.to_dict("records")],
                         "miscele_nuove": nuovi}
        # registro delle varianti
        for r in t.to_dict("records"):
            esito = ("passa scelta+conferma" if r.get("conferma") == "si" else "passa scelta, conferma da fare" if r.get("passa_scelta") and numero(r["candidata"]) >= 184
                     else "passa scelta, non la conferma" if r.get("passa_scelta") else "esclusa" if r.get("esito") else "non passa")
            ms = {k: (None if isinstance(v, float) and not np.isfinite(v) else v) for k, v in r.items() if k not in ("candidata",)}
            prove.registra(ID, re.sub(r"[^A-Za-z0-9_-]+", "_", f"{nb}_{r['candidata']}"), {"base": nb, "candidata": r["candidata"], "peso_base": PESO, "giri_caso": GIRI},
                           "settimanale (lunedi' - domenica), scelta 2021-01-04 .. 2024-12-23", len(LUNEDI), ms, esito,
                           note="miscela di serie; ribilancio senza costo", seme=SEME, commit=cm)
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "serie_tagliate_al_2024": tagliate, "risultati": risultati}, indent=1,
                                                   default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    for nb, r in risultati.items():
        print(f"{nb}: valutate {r['candidate_valutate']}/{r['candidate_totali']} passano scelta {r['passano_scelta']} "
              f"(+conferma {r['passano_scelta_e_conferma']}, da fare {r['passano_scelta_conferma_da_fare']}) | base Sharpe {r['base']['sharpe_52']:.2f} "
              f"disc {r['base']['discesa_max']:.3f} | rif BTC {r['riferimento_btc']['sharpe_52']:.2f} {r['riferimento_btc']['discesa_max']:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
