"""Prova 357, periodo chiuso (PROVA_357.md, «Il periodo chiuso» e «Correzione dopo la revisione», punto 3). **Solo la versione A, una volta sola.**
Scritto il 1° gennaio 2027 prima di ogni apertura; da salvare in git e far rivedere prima. Stesso codice dello sviluppo (`prova_357.py`) con altre date e altri dati.

Uso:  python3 -m research.insieme.prova_357_chiuso secco <crolli.pkl dello sviluppo>   # solo 2021-2024: deve ridare la A salvata
      python3 -m research.insieme.prova_357_chiuso apri                                # UNA VOLTA; solo con l'apertura della 357 scritta
`apri` rifiuta se: l'apertura non e' in research/vault/aperture.json, il codice non e' committato, i risultati ci sono gia', i criteri 1-8 di A non sono tutti si'.
Non scarica candele: usa quelle a 5 minuti in casa (sviluppo e apertura della 348) e si ferma se ne manca una di Bitcoin. Il funding dei mesi che mancano in casa lo prende
dall'archivio pubblico, come il programma del periodo chiuso della 348."""
from __future__ import annotations

import json
import pickle
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.insieme import prova_323 as m3
from research.insieme import prova_357 as p
from research.programma7 import duecentosettantacinquesima as d275
from research.programma7 import trecentoduesima as d302
from research.programma7 import trecentoquarantottesima as m348
from research.programma7 import trecentoquarantottesima_vault as v8
from research.src import prove, vault

PROVA, OUT = 357, p.RIS / "chiuso"
PRIMO_SVILUPPO, NS_SVILUPPO = 18631, 208                     # 4 gennaio 2021
PRIMO_CHIUSO, NS_CHIUSO = 20087, 104                         # 30 dicembre 2024 - 27 dicembre 2026
G0_CROLLI = 20058                                            # 1 dicembre 2024: un mese intero prima, le entrate contano dal 30 dicembre


def imposta(primo: int, ns: int, controlla: bool) -> None:
    """Sposta il periodo in `prova_357` e in `prova_323.numeri` (date, settimane, anni)."""
    p.PRIMO, p.NS, p.ND, p.CONTROLLA = primo, ns, 7 * ns, controlla
    p.GIORNI = np.arange(primo, primo + p.ND)
    p.LUNEDI = p.GIORNI[::7]
    m3.ANNO = pd.to_datetime(p.GIORNI * 86400, unit="s").year.to_numpy()
    m3.ANNI = tuple(sorted(set(int(a) for a in m3.ANNO)))
    p.numeri = m3.numeri


def contesto(pan: dict, ore_di) -> tuple:
    """Quello che serve a F5 (come `duecentottantaduesima_chiuso.contesto_aperto`) e i pesi di F5TL (`trecentoduesima.pesi`, SQ-C)."""
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = ore_di(s)
        return cache[s]

    simboli = pan["simboli"]
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig_s), -se.funding_7(pan, lun), np.nan), ps["U"], sig_s)
    ctx5 = {"W5": W5, "R": ps["R"], "F": ps["F"], "simboli": simboli, "costo": sc.costi_moneta(simboli), "lunedi": ps["lunedi"], "ore": ore}
    cx = {"pan": pan, "ps": ps, "ctx5": ctx5, "lun": lun, "sig_s": sig_s, "W5": W5}
    return cx, d302.pesi(cx)[0]["SQ-C"]


def crolli_chiusi() -> dict:
    """Le entrate possibili dei crolli nel periodo chiuso, con il motore della 348 (`trecentoquarantottesima_vault.motore`) e il suo universo salvato."""
    vault._deve_essere_aperto(PROVA)
    fine_g = PRIMO_CHIUSO + 7 * NS_CHIUSO + 1                # un giorno oltre l'ultima domenica: le ultime uscite
    pan = vault.pannello_aperto(PROVA)
    u = {"2024-12": json.loads((m348.RIS / "universo.json").read_text())["2024-12"], **json.loads((v8.OUT / "universo.json").read_text())}
    u = {m: x for m, x in u.items() if m <= "2026-12"}
    mesi = [str(m) for m in pd.period_range("2025-01", "2026-12", freq="M")]
    reg, _ = v8.funding_chiuso(mesi)
    cartelle = [v8.DATI_PROVA, v8.DATIV]
    for m in ["2024-12", *mesi]:
        assert any((c / m348.BTC / f"{m}.npz").exists() for c in cartelle), f"mancano le candele a 5 minuti di Bitcoin di {m}: mi fermo, decide la sessione principale"
    F = v8.filtri()
    with v8.motore(G0_CROLLI, fine_g, cartelle, lambda col: vault.ore_aperte(PROVA, col), reg, True):
        rac = {}
        m348.calcola("C", False, pan, u, F, raccolta=rac, solo_copertura=True)
        cand, f = rac["cand"], rac["funding"]
        rg = {(c["s"], c["t"]): [(k, r, pc, pb, chi) for chi in (c["s"], m348.BTC) for k, r, pc, pb in f(chi, c["t"], c["u"])] for c in cand}
        C = {}
        for s in sorted({c["s"] for c in cand} | {m348.BTC}):
            base, _, al = m348.sc.simbolo_base(s, pan.get("rilanci"))
            a = m348.cinque(base)
            if al is not None:
                a[:, max(0, min(m348.N, (al - G0_CROLLI) * 288)):] = np.nan
            C[s] = pd.Series(a[3]).ffill().to_numpy()
        N = int(m348.N)
    senza = sorted({f"{s} {m}" for m, x in u.items() for s in x if not any((c / m348.sc.simbolo_base(s, pan.get("rilanci"))[0] / f"{m}.npz").exists() for c in cartelle)})
    return dict(cand=cand, reg=rg, C=C, u=u, filtri=F, G0=G0_CROLLI, N=N, senza_file=senza)


def corse(cx: dict, W: np.ndarray, cr: dict, apri: bool) -> dict:
    """La A e le due F5TL: quella della sua prova (senza minimi) e quella passata per il conto unico (minimi a 1.000 USDT)."""
    conto = p.Conto(cx, cr)
    w5, q = p.QB["A"]
    return {"A": conto.insieme(W, w5, q, apri=apri), "F5TL_della_prova": conto.f5(W, minimo=np.zeros(W.shape[1]), apri=apri), "F5TL_nel_conto": conto.f5(W, apri=apri)}


def criterio(mis: dict, sviluppo: dict) -> dict:
    a = mis["A"]
    c = {"netto_positivo": bool(a["finale"] > 1), "sharpe_almeno_meta": bool(a["sharpe"] >= 0.5 * sviluppo["sharpe"]),
         "discesa_entro_1,5_volte": bool(a["discesa"] >= 1.5 * sviluppo["discesa"])}
    for k in ("F5TL_della_prova", "F5TL_nel_conto"):                          # «guadagno non piu' basso con discesa non peggiore», o 5 punti in meno a guadagno pari
        b = mis[k]
        c[f"contro_{k}"] = bool(a["annuo"] >= b["annuo"] and a["discesa"] >= b["discesa"])
    c["passa"] = all(c.values())
    return c


def secco(file_crolli: str) -> None:
    imposta(PRIMO_SVILUPPO, NS_SVILUPPO, True)
    cx, W = contesto(vault.pannello_sviluppo(), vault.ore_sviluppo)
    _, sett, _ = m3.carica()
    assert W.shape == sett["F5TL"].shape and np.abs(W - sett["F5TL"]).max() < 1e-12, "i pesi di F5TL non tornano"
    r = corse(cx, W, pickle.load(open(file_crolli, "rb")), apri=False)
    salvata = pd.read_csv(p.RIS / "giorni_A.csv.gz")["rendimento"].to_numpy()
    s = float(np.abs(r["A"]["rg"] - salvata).max())
    print("secco: scarto massimo di un giorno dalla A salvata", s, "| F5TL", float(np.abs(r["F5TL_della_prova"]["rg"] - m3.salvata("F5TL")["rendimento"].to_numpy()).max()))
    assert s < 1e-9


def pronto_per_aprire() -> dict:
    if str(PROVA) not in vault.aperture():
        raise vault.PeriodoChiuso("la prova 357 non è in research/vault/aperture.json")
    if (OUT / "misure.json").exists():
        raise SystemExit("FERMO: i risultati del periodo chiuso ci sono già (si calcola una volta sola)")
    file = [str(Path(__file__).resolve()), str(Path(p.__file__).resolve()), str(Path(m348.__file__).resolve()), str(Path(v8.__file__).resolve())]
    stato = subprocess.run(["git", "status", "--porcelain", "--"] + file, capture_output=True, text=True, cwd=Path(__file__).parent).stdout.strip()
    if stato:
        raise SystemExit(f"FERMO: codice non committato: {stato}")
    v = json.loads((p.RIS / "riepilogo.json").read_text())["versioni"]["A"]
    no = [k for k in ("c1", "c2", "c3", "c4", "c5", "c6", "c7", "c8") if not v["criteri"].get(k)]
    if no:
        raise SystemExit(f"FERMO: A non passa lo sviluppo ({', '.join(no)})")
    return v["misure"]


def apri() -> None:
    sviluppo = pronto_per_aprire()
    OUT.mkdir(parents=True, exist_ok=True)
    cm = d275.commit()
    try:
        imposta(PRIMO_CHIUSO, NS_CHIUSO, False)
        cr = crolli_chiusi()
        cx, W = contesto(vault.pannello_aperto(PROVA), lambda s: vault.ore_aperte(PROVA, s))
        r = corse(cx, W, cr, apri=True)
        mis = {k: p.misure(x) for k, x in r.items()}
        esito = criterio(mis, sviluppo)
        pd.DataFrame({k: x["rg"] for k, x in r.items()}, index=pd.Index(p.GIORNI, name="giorno")).to_csv(OUT / "vault_giorni.csv.gz")
        (OUT / "misure.json").write_text(json.dumps({"criterio": esito, "misure": mis, "entrate": len(r["A"]["presi"]), "non_fatte": r["A"]["conti"],
                                                     "monete_mese_senza_candele_a_5_minuti": cr["senza_file"], "commit": cm}, indent=1, default=d275.conv))
        prove.registra(p.ID, "A_chiuso", {"versione": "A", "periodo": "2024-12-30..2026-12-27"}, m3.SCALA, p.ND, {"misure": mis["A"], "criterio": esito},
                       "PASSA" if esito["passa"] else "NON PASSA", note="periodo chiuso", seme=m3.SEME, commit=cm)
    except BaseException as e:
        prove.registra(p.ID, "A_chiuso_errore", {"versione": "A", "periodo": "chiuso"}, m3.SCALA, 0, {}, "errore", note=repr(e)[:300], seme=m3.SEME, commit=cm)
        raise
    print("criterio", esito, {k: (round(v["annuo"], 3), round(v["discesa"], 3)) for k, v in mis.items()})


if __name__ == "__main__":
    if sys.argv[1] == "secco":
        secco(sys.argv[2])
    elif sys.argv[1] == "apri":
        apri()
    else:
        raise SystemExit("passi: secco <crolli.pkl> | apri")
