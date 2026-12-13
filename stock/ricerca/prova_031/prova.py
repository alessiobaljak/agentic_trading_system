"""Prova 31 (regole: REGOLE.md; letture: VERIFICA.md). Lancio:
  python3 -m stock.ricerca.prova_031.prova a                 (parte A, 111 varianti: serie e misure su file)
  python3 -m stock.ricerca.prova_031.prova punteggi <a|b|c>  (parte B, un processo per modello)
  python3 -m stock.ricerca.prova_031.prova finale            (esame di tutte le 117, registro varianti.csv, risultati)"""
from __future__ import annotations
import csv, json, subprocess, sys, traceback
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd

from stock.ricerca import vault
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_018 import conto, fabbrica as fb, segnali as sg
from stock.ricerca.prova_018.prova import misure_variante
from stock.ricerca.prova_029 import combinazione as cb
from stock.ricerca.prova_029.prova import carica_settori
from stock.ricerca.prova_031 import griglia as gr
from stock.ricerca.prova_031.pannello31 import pannello31

QUI = Path(__file__).parent
RIS = QUI / "risultati"
CACHE = RIS / "cache"
CSV = QUI / "varianti.csv"
N_TOT = 234
CAMPI = ["ora_utc", "prova", "variante", "parametri", "scala_di_tempo", "commit", "seme", "giorni", "inizio", "sharpe", "annuo_composto", "discesa_max",
         "t_robusto", "probabilita", "anni_non_positivi", "beta", "sharpe_senza_costi", "costo_bp_giorno", "p_sconto_234", "p_sconto_117",
         "sharpe_universo_vecchio", "differenza_sharpe", "esito", "note"]
NOMI_M = {"a": "ridge", "b": "segni", "c": "alberi"}
CAMBI = {False: "ogni giorno", True: "banda 10-20"}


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


def parte_a() -> None:
    CACHE.mkdir(exist_ok=True)
    pann = pannello31()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    serie, miss, errori = {}, {}, {}
    for nome, (fam, f) in sg.tutti().items():
        try:
            P, prima = fb.posizioni(f(pann), pann)
            if prima is None:
                raise RuntimeError("nessun giorno con almeno 50 ammessi con segnale")
            err = None
        except Exception:
            P = prima = None
            err = traceback.format_exc(limit=2).replace("\n", " | ")
        for H in gr.TENUTE:
            vn = f"{nome}|tenuta={H}"
            try:
                if P is None:
                    raise RuntimeError(err)
                r = fb.simula(P, H, pann, prima)
                mm = misure_variante(r, spy)
                serie[vn] = r["netta"]
                miss[vn] = {"nome": nome, "famiglia": fam, "H": H, **{k: v for k, v in mm.items() if k != "esame"}}
            except Exception as ex:
                errori[vn] = str(ex)[:300]
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette_A.csv.gz")
    (RIS / "misure_A.json").write_text(json.dumps({"miss": miss, "errori": errori}, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print("parte A: calcolate", len(miss), "fallite", len(errori))


def punteggi(m: str) -> None:
    CACHE.mkdir(exist_ok=True)
    pann = pannello31()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    sett = carica_settori(pann.simboli)
    X, ok, nomi = cb.prepara(pann, {n: f for n, (_, f) in sg.tutti().items()}, sett)
    sc, peso = cb.punteggi(pann, X, ok, m, log=lambda s: print(s, flush=True) if "-01-" in s else None)
    np.save(CACHE / f"punteggi_{m}.npy", sc)
    (CACHE / f"pesi_{m}.json").write_text(json.dumps({n: float(p) for n, p in zip(nomi, peso)}))
    print("fatto", m, flush=True)


def vecchi() -> dict:
    v18 = json.loads((QUI.parent / "prova_018/risultati/risultati.json").read_text())["variabili"]
    v29 = json.loads((QUI.parent / "prova_029/risultati/risultati.json").read_text())["variabili"]
    out = {f"{m['nome']}|tenuta={m['H']}": m["sharpe"] for m in v18.values()}
    chiavi29 = list(v29)
    k = 0
    for m in "abc":
        for banda in (False, True):
            out[f"combinazione|{m}|{CAMBI[banda]}"] = v29[chiavi29[k]]["sharpe"]
            k += 1
    return out


def finale() -> None:
    if CSV.exists():
        raise SystemExit("varianti.csv esiste gia': registro in sola aggiunta")
    cm = commit()
    ora = lambda: datetime.now(timezone.utc).isoformat(timespec="seconds")
    pann = pannello31()
    vault.controlla_serie(pd.Series(0, index=pann.date))
    spy = pd.Series(pann.spy, index=pann.date).pct_change()
    sett = carica_settori(pann.simboli)
    A = json.loads((RIS / "misure_A.json").read_text())
    serie = {c: s for c, s in pd.read_csv(RIS / "serie_nette_A.csv.gz", index_col=0, parse_dates=True).items()}
    miss, errori = dict(A["miss"]), dict(A["errori"])
    for m in "abc":
        for banda in (False, True):
            vn = f"combinazione|{m}|{CAMBI[banda]}"
            try:
                sc = np.load(CACHE / f"punteggi_{m}.npy")
                W = cb.pesi_portafoglio(sc, pann, sett, banda)
                r = cb.simula_pesi(W, pann)
                mm = misure_variante(r, spy)
                serie[vn] = r["netta"]
                miss[vn] = {"nome": vn, "famiglia": "13 combinazione", "H": 0, **{k: v for k, v in mm.items() if k != "esame"}}
                miss[vn]["pesi_segnali"] = json.loads((CACHE / f"pesi_{m}.json").read_text())
            except Exception as ex:
                errori[vn] = (str(ex) + traceback.format_exc(limit=2).replace("\n", " | "))[:300]
    vec = vecchi()
    assert len(vec) == 117
    sh_nuovi = [m["sharpe"] for m in miss.values()]
    sh_tutti = sh_nuovi + list(vec.values())
    for vn, m in miss.items():
        a = (m["sharpe"], m["giorni_efficaci"], m["asimmetria"], m["curtosi"])
        m["p_234"] = conto.sharpe_corretto(*a, sh_tutti, N_TOT)
        m["p_117"] = conto.sharpe_corretto(*a, sh_nuovi, len(sh_nuovi))
        m["sharpe_vecchio"] = vec.get(vn)
        m["differenza"] = m["sharpe"] - vec[vn] if vn in vec else None
        m["candidata"] = bool(not m["motivi"] and m["p_234"] >= es.SOGLIA_PROBABILITA and -0.3 <= m["beta"] <= 0.3
                              and m["sharpe"] > m["sharpe_spy"] and m["p_batte_spy"] >= es.SOGLIA_PROBABILITA)
    for g in gr.griglia():
        vn = g["nome"]
        # le combinazioni della griglia si chiamano combinazione|ridge|... : le chiavi interne usano a/b/c
        base = {"ora_utc": ora(), "prova": 31, "variante": vn, "scala_di_tempo": "giorni di borsa, entrata alla chiusura", "commit": cm, "seme": fb.SEME}
        chiave = vn if g["parte"] == "A" else f"combinazione|{ {'ridge': 'a', 'segni': 'b', 'alberi': 'c'}[vn.split('|')[1]] }|{vn.split('|')[2]}"
        if chiave in miss:
            m = miss[chiave]
            registra({**base, "parametri": json.dumps({"famiglia": m["famiglia"], "quota": fb.QUOTA, "universo": "500 per valore di borsa"}, ensure_ascii=False),
                      **{k: m[k] for k in ("giorni", "inizio", "sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "beta",
                                           "sharpe_senza_costi", "costo_bp_giorno")},
                      "anni_non_positivi": ",".join(map(str, m["anni_non_positivi"])), "p_sconto_234": m["p_234"], "p_sconto_117": m["p_117"],
                      "sharpe_universo_vecchio": m["sharpe_vecchio"], "differenza_sharpe": m["differenza"],
                      "esito": "calcolata, candidata" if m["candidata"] else "calcolata, non candidata", "note": "; ".join(m["motivi"])})
        else:
            registra({**base, "parametri": "{}", "esito": "FALLITA", "note": errori.get(chiave, "mancante")})
    tab = pd.DataFrame(serie)
    vault.controlla_serie(tab)
    tab.to_csv(RIS / "serie_nette.csv.gz")
    out = {"n_calcolate": len(miss), "falliti": errori, "n_totale_sconto": N_TOT, "variabili": miss}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(f"calcolate {len(miss)}, fallite {len(errori)}, candidate {sum(v['candidata'] for v in miss.values())}")


if __name__ == "__main__":
    {"a": parte_a, "punteggi": lambda: punteggi(sys.argv[2]), "finale": finale}[sys.argv[1]]()
