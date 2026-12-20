#!/usr/bin/env python3
"""Audit della prova 282 (F5 con la tendenza, stop al minuto sul prezzo mark, tetto per moneta 50% e 30%; regole
`research/programma7/DUECENTOTTANTADUESIMA.md` con `verifica_duecentottantaduesima.md`, «Chiuso prima del calcolo» e «Correzione dei limiti»;
codice `duecentottantaduesima.py`; risultati 58447da / merge 337ed2b), 20 dicembre 2026. Solo il periodo di sviluppo (fino al 29 dicembre 2024).

Uso (dalla radice del repository):
    python3 -I audits/repro/prova282_2026-12-20.py <parti separate da virgola> --cache DIR
Parti:
  `rifai`    il `main` della prova con i risultati dirottati in <cache>/ris e il registro spento; confronto con i file della prova.
  `vicini`   giorni letti al minuto: quanto il conto e' arrivato vicino alla soglia senza stop; giorni a rischio NON letti: valore prudente
             e chiusure orarie contro la soglia; scarto fra il massimo al minuto e quello orario; scarto di fine giorno per moneta.
  `riempi`   i giorni a rischio non letti (file giornalieri del mark assenti) riempiti con i file MENSILI del mark (stessa fonte,
             data.binance.vision, `monthly/markPriceKlines`); le 4 serie al minuto rifatte; confronto mensile/giornaliero dove ci sono tutti e due.
  `apertura` (dopo `riempi`) le monete senza candele orarie nella settimana: livello del giorno dalla chiusura giornaliera (il motore usa 1).
  `massimo`  (dopo `riempi`) il massimo del conto portato nei giorni letti alzato dell'1, 2 e 3% (il bot lo aggiorna ogni minuto anche nei
             giorni che il motore vede solo all'ora).
  `riparti`  (dopo `riempi`) la ripartenza del conto vero (primo lunedi' dopo il giorno dello stop) al posto di lun_ok(D + 3).
  `costi`    (dopo `riempi`) tutti gli ordini a mercato e il 27% a mercato.
  `sensi`    (dopo `riempi`) tetto +-10/20% (C: 24, 27, 33, 36%; B: 40, 45, 55, 60%) e stop a -31,5% e -38,5%, con lo stop al minuto.
  `tetto`    controllo indipendente della ridistribuzione; monete per lato; peso a meta' settimana.
  `misure`   concentrazione, climi, esposizione, sortino, durata della discesa (serie salvate della prova).
  `rischio`  stop: valore al minuto contro la soglia; caduta peggiore di un minuto; esposizione lorda in settimana; distanza dalla liquidazione.
  `dati`     monete tenute: funding stimato, volumi a zero, buchi dell'archivio, ore mancanti; minuti mancanti nei file del mark.
  `esame`    l'esame rifatto con le serie salvate: con e senza le serie della 282 due volte nel mazzo, con la famiglia in V.
  `combinato` (dopo `riempi`) livello delle monete senza candele orarie + massimo alzato dell'1% e del 2%, con l'esame delle serie che escono.
  `bot`      (dopo `riempi`) il controllo piu' vicino al bot: funding gia' incassato nel valore + livello delle monete senza candele orarie +
             massimo alzato dello 0,3% (mediana) o dell'1%; con l'esame.
  `lorda`    esposizione lorda in settimana solo nelle ore in mercato, fino allo stop.
  `limite`   il filtro contro il mark: minimo al minuto / valore prudente dell'ora, massimo al minuto / massimo per eccesso.
Esiti del 20 dicembre 2026: `prova282_2026-12-20_esito_<parte>.json` (rifai, vicini, riempi, apertura, massimo, riparti, costi, sensi, tetto,
misure, rischio, dati, esame, combinato, bot, lorda, limite). Tempo: `rifai` 5 minuti, `esame` 10, `sensi` 10 (scarica circa 8.500 file nuovi).
I file del mark della prova (`research/.../risultati_duecentottantaduesima/mark_1m/`) si leggono e basta; ogni file nuovo va in <cache>/mark.
Esiti in `audits/repro/prova282_2026-12-20_esito_<parte>.json`. Non scrive fuori da `audits/` e dalla cartella di cache. Mai il registro.
"""
from __future__ import annotations

import argparse
import datetime as dt
import inspect
import io
import json
import math
import sys
import time
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(RADICE))
ARG = argparse.ArgumentParser()
ARG.add_argument("parti")
ARG.add_argument("--cache", required=True)
A_ = ARG.parse_args()
CACHE = Path(A_.cache)
CACHE.mkdir(parents=True, exist_ok=True)
MIO = CACHE / "mark"
MIO.mkdir(parents=True, exist_ok=True)

from research.src import prove  # noqa: E402

prove.registra = lambda *a, **k: None          # l'auditor non scrive mai nel registro delle varianti
from research.programma6 import asticella as ast  # noqa: E402
from research.programma6 import seconda as sc  # noqa: E402
from research.programma6 import sesta as se  # noqa: E402
from research.programma6 import terza as te  # noqa: E402
from research.programma7 import duecentottantaduesima as b  # noqa: E402
from research.programma7 import duecentocinquantasettesima as d257  # noqa: E402
from research.programma7 import duecentosettantottesima as d278  # noqa: E402
from research.programma7 import duecentosettantacinquesima as d275  # noqa: E402

ORIG = b.MARK                                   # sola lettura
RIS_P = b.RIS                                   # risultati della prova, sola lettura
T0 = time.time()
URL_M = "https://data.binance.vision/data/futures/um/monthly/markPriceKlines/{s}/1m/{s}-1m-{m}.zip"
b.MAX_GIORNI, b.MAX_FILE = 10 ** 6, 10 ** 7     # i limiti della prova valgono per la prova, non per i controlli dell'audit


def log(*a):
    print(f"[{time.time() - T0:6.0f}s]", *a, flush=True)


def salva(parte, out):
    f = QUI / f"prova282_2026-12-20_esito_{parte}.json"
    f.write_text(json.dumps(out, indent=1, default=b.conv, ensure_ascii=False))
    log("scritto", f.name)


def data_di(g):
    return (dt.date(1970, 1, 1) + dt.timedelta(days=int(g))).isoformat()


# ------------------------------------------------------------------------------------------------------------- i minuti del mark
class MarkA(b.Mark):
    """Come `Mark` della prova, ma legge la cartella della prova senza scriverci; i file nuovi (e i giorni presi dai file mensili quando
    il giornaliero non c'e') vanno in <cache>/mark."""
    riempi = False

    def __init__(self):
        self.cache, self.richiesti, self.giorni = {}, set(), set()
        self.scaricati = self.assenti = self.errori_rete = 0
        self.da_mese = 0
        self.da_mese_chiavi = set()
        self.mesi = {}

    def _da_mese(self, simb, data):
        m = data[:7]
        ch = (simb, m)
        if ch not in self.mesi:
            fm = MIO / f"{simb}-1m-{m}.mese.npz"
            fa = MIO / f"{simb}-1m-{m}.mese.assente"
            if fm.exists():
                z = np.load(fm)
                self.mesi[ch] = (z["giorni"], z["o0"], z["c"])
            elif fa.exists():
                self.mesi[ch] = None
            else:
                import requests
                r = None
                for prova in range(4):
                    try:
                        r = requests.get(URL_M.format(s=simb, m=m), timeout=120)
                        if r.status_code in (200, 404):
                            break
                    except Exception:
                        r = None
                    time.sleep(1.5 * (prova + 1))
                if r is None or r.status_code != 200:
                    if r is not None and r.status_code == 404:
                        fa.write_text("404")
                    self.mesi[ch] = None
                else:
                    with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                        with z.open(z.namelist()[0]) as fh:
                            y = pd.read_csv(fh, header=None, usecols=[0, 1, 2, 3, 4])
                    y = y[pd.to_numeric(y[0], errors="coerce").notna()].astype(float)
                    tt = y[0].to_numpy(np.int64)
                    if len(tt) and tt.max() > 1e14:
                        tt = tt // 1000
                    gi = tt // 86400000
                    G, O0, CC = [], [], []
                    for g in sorted(set(gi.tolist())):
                        if g > b.ULTIMO_GIORNO:
                            continue
                        s_ = gi == g
                        mi = (tt[s_] // 60000) % 1440
                        o = pd.DataFrame({"o": y[1].to_numpy()[s_], "c": y[4].to_numpy()[s_]}, index=mi)
                        o = o[~o.index.duplicated()].reindex(np.arange(1440)).ffill().bfill()
                        if np.isfinite(o.to_numpy()).all() and o["o"].iloc[0] > 0:
                            G.append(g)
                            O0.append(float(o["o"].iloc[0]))
                            CC.append(o["c"].to_numpy())
                    np.savez_compressed(fm, giorni=np.array(G, np.int64), o0=np.array(O0), c=np.array(CC) if CC else np.zeros((0, 1440)))
                    self.mesi[ch] = (np.array(G, np.int64), np.array(O0), np.array(CC))
        v = self.mesi[ch]
        if v is None:
            return None
        g = (dt.date.fromisoformat(data) - dt.date(1970, 1, 1)).days
        ii = np.flatnonzero(v[0] == g)
        if not len(ii):
            return None
        self.da_mese += 1
        self.da_mese_chiavi.add((simb, data))
        return float(v[1][ii[0]]), v[2][ii[0]]

    def _scarica(self, simb, data):
        for base in (ORIG, MIO):
            fn = base / f"{simb}-1m-{data}.npz"
            if fn.exists():
                z = np.load(fn)
                return float(z["o0"]), z["c"]
        assente = (ORIG / f"{simb}-1m-{data}.assente").exists() or (MIO / f"{simb}-1m-{data}.assente").exists()
        if not assente:
            import requests
            for prova in range(4):
                try:
                    r = requests.get(b.URL.format(s=simb, d=data), timeout=60)
                    if r.status_code == 200:
                        self.scaricati += 1
                        return b.Mark._compatta(r.content, MIO / f"{simb}-1m-{data}.npz")
                    if r.status_code == 404:
                        (MIO / f"{simb}-1m-{data}.assente").write_text("404")
                        self.assenti += 1
                        assente = True
                        break
                except Exception:
                    pass
                time.sleep(1.5 * (prova + 1))
            else:
                self.errori_rete += 1
                return None
        if assente and self.riempi:
            return self._da_mese(simb, data)
        return None


# ------------------------------------------------------------------------------------------------------------- il motore con i ganci
_SRC = inspect.getsource(b.simula_m)
_GANCI = [
    ("A = C[d * 24 - 1, q] if d > 0 else 1.0", "A = _G['A'](k, d, q, j, C) if _G.get('A') else (C[d * 24 - 1, q] if d > 0 else 1.0)"),
    ("rm = np.maximum.accumulate(np.maximum(run_max, vm))", "rm = np.maximum.accumulate(np.maximum(run_max * _G.get('alza', 1.0), vm))"),
    ("colpo = vm <= np.maximum(SOGLIA_STOP * rm, SOGLIA_STOP * cap_fase)",
     "colpo = vm <= np.maximum(SOGLIA_STOP * rm, SOGLIA_STOP * cap_fase)\n"
     "                    _G['vicini'].append((k, d, float((vm / np.maximum(SOGLIA_STOP * rm, SOGLIA_STOP * cap_fase)).min()), float(vm.max() / max(run_max, 1e-12)),"
     " float(vm.max()), float(capS * V[d * 24:(d + 1) * 24].max()), float(np.abs(rel[1439] - C[d * 24 + 23]).max()) if len(nz) else 0.0,"
     " [(simboli[nz[qq]], float(rel[1439, qq]), float(C[d * 24 + 23, qq]), float(abs(w[qq]))) for qq in np.flatnonzero(np.abs(rel[1439] - C[d * 24 + 23]) > 0.05)]))"),
    ("quota = mancano / np.abs(w).sum()",
     "quota = mancano / np.abs(w).sum()\n"
     "                if quota > QUOTA_MANCANTE:\n"
     "                    _thr = MARGINE_RISCHIO * np.maximum(SOGLIA_STOP * ecc_t, SOGLIA_STOP * cap_fase)\n"
     "                    _G['non_letti'].append((k, d, float(quota), float((Vp[d * 24:(d + 1) * 24] / (_thr[d * 24:(d + 1) * 24] / MARGINE_RISCHIO)).min()),"
     " float((capS * V[d * 24:(d + 1) * 24] / np.maximum(SOGLIA_STOP * np.maximum.accumulate(np.maximum(run_max, capS * V[d * 24:(d + 1) * 24])), SOGLIA_STOP * cap_fase)).min())))"),
]
_GANCI += [
    ("rm = np.maximum.accumulate(np.maximum(run_max * _G.get('alza', 1.0), vm))",
     "rm = np.maximum.accumulate(np.maximum(run_max * _G.get('alza', 1.0), vm))\n"
     "                    _G.setdefault('limite', []).append((k, d, float((vm.reshape(24, 60).min(axis=1) / Vp[d * 24:(d + 1) * 24]).min()),"
     " float((vm.reshape(24, 60).max(axis=1) / np.maximum.accumulate(np.maximum(ecc, np.maximum(Vb, capS * V)))[d * 24:(d + 1) * 24]).max())))"),
    ("vm = capS * Vm", "vm = capS * (Vm - (P['fund'][k] * (d * 24 + (np.arange(1440) + 1) / 60) / H if _G.get('fund') else 0.0))"),
    ("v = capS * V[t]", "v = capS * (V[t] - (P['fund'][k] * (t + 1) / H if _G.get('fund') else 0.0))"),
]
for vecchio, nuovo in _GANCI:
    assert _SRC.count(vecchio) == 1, vecchio
    _SRC = _SRC.replace(vecchio, nuovo)
_SRC = _SRC.replace("def simula_m(P, modo, mark=None):", "def simula_g(P, modo, mark=None):")
_NS = dict(vars(b))
_G = {"vicini": [], "non_letti": []}
_NS["_G"] = _G
exec(compile(_SRC, "simula_g", "exec"), _NS)
simula_g = _NS["simula_g"]


def precarica(P, mark):
    """Scarico in parallelo dei file dei giorni a rischio del percorso orario (solo accelerazione: gli stessi file li chiederebbe il motore)."""
    from concurrent.futures import ThreadPoolExecutor
    s = b.simula_m(P, "ora")
    chiavi = sorted({(sc.simbolo_base(P["simboli"][j])[0], data_di(int(P["day0"][k]) + d)) for k, d in s["rischio"] for j in P["nz"][k]})
    chiavi = [ch for ch in chiavi if not (ORIG / f"{ch[0]}-1m-{ch[1]}.npz").exists() and not (MIO / f"{ch[0]}-1m-{ch[1]}.npz").exists()
              and not (ORIG / f"{ch[0]}-1m-{ch[1]}.assente").exists() and not (MIO / f"{ch[0]}-1m-{ch[1]}.assente").exists()]
    for ch in chiavi:
        assert (dt.date.fromisoformat(ch[1]) - dt.date(1970, 1, 1)).days <= b.ULTIMO_GIORNO
    if chiavi:
        with ThreadPoolExecutor(12) as ex_:
            list(ex_.map(lambda ch: mark._scarica(*ch), chiavi))
    return len(chiavi)


def corri(P, mark, **ganci):
    if _G.get("_precarica", True):
        n = precarica(P, mark)
        if n:
            log("precaricati", n)
    _G.clear()
    _G.update({"vicini": [], "non_letti": []})
    _G.update(ganci)
    s = simula_g(P, "minuto", mark)
    return s, {"vicini": list(_G["vicini"]), "non_letti": list(_G["non_letti"])}


# ------------------------------------------------------------------------------------------------------------- contesto
_CX = {}


def contesto():
    if _CX:
        return _CX
    from research.programma6 import ottava as ot
    cx = d275.contesto()
    pan, ps = cx["pan"], cx["ps"]
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    righe = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    giorni_F = (int(ps["lunedi"][righe[0]]) + np.arange(208 * 7)).astype(np.int64)
    anno_g = pd.to_datetime(giorni_F * 86400, unit="s").year.to_numpy()
    lun_s = (int(giorni_F[0]) + 7 * np.arange(208)).astype(np.int64)
    W5 = cx["W5"]
    tend = d278.tendenze278(pan, lun)["T1"]
    WT = d275.pesi_sm(W5, sig_s, tend, "s")[0]
    Wv = {"R": W5, "A": WT, "B": b.tetto(WT, 0.50)[0], "C": b.tetto(WT, 0.30)[0]}
    _CX.update({"cx": cx, "pan": pan, "ps": ps, "righe": righe, "giorni_F": giorni_F, "anno_g": anno_g, "lun_s": lun_s, "W5": W5, "WT": WT,
                "Wv": Wv, "sig_s": sig_s, "tend": tend, "P": {}})
    log("contesto pronto")
    return _CX


def periodi_di(nome, W=None, costi="tocco"):
    c = contesto()
    ch = (nome, costi)
    if W is None and ch in c["P"]:
        return c["P"][ch]
    Wx = c["Wv"][nome] if W is None else W
    P = b.periodi(c["cx"], Wx)
    if costi != "tocco":
        cx = c["cx"]
        righe = c["righe"]
        nrow = int(righe[-1]) + 1
        d = te.conto(Wx[:nrow] * b.MM, cx["ps"]["R"][:nrow], cx["ps"]["F"][:nrow], cx["costo"])
        sp_m = d["spese"].to_numpy()[righe[0]:nrow]
        ap_m = (lambda k, Wx=Wx: float((np.abs(Wx[righe[k]] * b.MM) * cx["costo"]).sum()))
        if costi == "mercato":
            P = {**P, "sp_n": sp_m, "apertura": ap_m}
        elif costi == "misto27":
            ap_n = P["apertura"]
            P = {**P, "sp_n": 0.73 * P["sp_n"] + 0.27 * sp_m, "apertura": (lambda k, ap_n=ap_n, ap_m=ap_m: 0.73 * ap_n(k) + 0.27 * ap_m(k))}
    if W is None:
        c["P"][ch] = P
    return P


def numeri(s, nome=""):
    c = contesto()
    g, anno_g = c["giorni_F"], c["anno_g"]
    mt, rg, wk = b.metriche(s, g, None)
    i21 = int(np.flatnonzero(anno_g == 2021)[-1])
    m22 = anno_g >= 2022
    dd, dd22 = b.discese_minuto(s, 208, anno_g)
    return {"composto_2021_2024": float(s["E"][-1] - 1), "composto_2022_2024": float(s["E"][-1] / s["E"][i21] - 1),
            "sharpe_2022_2024": float(rg[m22].mean() / rg[m22].std(ddof=1) * math.sqrt(365)), "sharpe_2021_2024": mt["sharpe_365"],
            "per_anno": mt["per_anno_composto"], "discesa_minuto": dd, "discesa_minuto_2022_2024": dd22,
            "stop": [(data_di(e["giorno"]), e["ora"], e["minuto"], round(e["valore_conto"], 4)) for e in s["eventi"]],
            "giorni_letti": s["stat"]["giorni_letti"], "non_letti": len(s["stat"]["giorni_non_letti_per_monete_mancanti"]),
            "stop_orari_nei_non_letti": s["stat"]["stop_orari_nei_giorni_non_letti"], "costo_annuo": mt["costo_annuo_punti"],
            "_rg": rg, "_wk": wk}


def criteri(Rn, An, Xn):
    """I 5 punti della regola sul 2022-2024 (senza l'esame, che si fa a parte), come `main` della prova."""
    pa, pr_ = Xn["per_anno"], Rn["per_anno"]
    ar = An["composto_2022_2024"] - Rn["composto_2022_2024"]
    vant = (Xn["composto_2022_2024"] - Rn["composto_2022_2024"]) / ar if ar > 0 else None
    d = Xn["_wk"] - Rn["_wk"]
    lun_s = contesto()["lun_s"]
    s22 = lun_s >= sc.giorno(2022, 1, 3)
    n_eff = len(d[s22]) * ast.rapporto_robusto(d[s22], ast.RITARDI)
    t22 = float(d[s22].mean() / (d[s22].std(ddof=1) / math.sqrt(n_eff)))
    return {"p1": bool(Xn["composto_2022_2024"] > Rn["composto_2022_2024"] and sum(pa[a] > pr_[a] for a in (2022, 2023, 2024)) >= 2),
            "p2": bool(Xn["sharpe_2022_2024"] >= Rn["sharpe_2022_2024"]), "p3": bool(Xn["discesa_minuto"] >= Rn["discesa_minuto"] - 0.03),
            "anni_positivi": bool(all(z > 0 for z in pa.values())), "p5_vantaggio": vant, "p5": bool(vant is not None and vant >= 0.70),
            "diff_settimana_2022_2024_punti": float(d[s22].mean() * 100), "t_diff_2022_2024": t22}


def senza_(o):
    return {k: v for k, v in o.items() if not k.startswith("_")}


def quattro(mark, costi="tocco", Wmod=None, **ganci):
    out, extra = {}, {}
    for nome in ("R", "A", "B", "C"):
        P = periodi_di(nome, costi=costi) if Wmod is None else periodi_di(nome, Wmod[nome], costi=costi)
        s, ex = corri(P, mark, **ganci)
        out[nome] = numeri(s, nome)
        extra[nome] = {"s": s, **ex}
    for x in ("B", "C"):
        out[x]["criteri"] = criteri(out["R"], out["A"], out[x])
    return out, extra


# ------------------------------------------------------------------------------------------------------------- parti
def parte_rifai():
    """Il main della prova, dirottato."""
    ris = CACHE / "ris"
    ris.mkdir(exist_ok=True)
    b.RIS = ris
    b.Mark = MarkA
    rc = b.main()
    b.RIS = RIS_P
    out = {"codice_di_ritorno": rc}
    t_m = json.loads((ris / "tabella.json").read_text())
    t_p = json.loads((RIS_P / "tabella.json").read_text())
    e_m = json.loads((ris / "esame.json").read_text())
    e_p = json.loads((RIS_P / "esame.json").read_text())
    dif = {}
    for x in ("A", "B", "C"):
        for k in ("composto_2021_2024", "composto_2022_2024", "sharpe_2022_2024", "discesa_al_minuto"):
            dif[f"{x}_{k}"] = abs(t_m["tabella"][x][k] - t_p["tabella"][x][k])
    for x in ("B", "C"):
        n = f"F5T_{x}_282"
        dif[f"{x}_probabilita"] = (e_m["candidate"][n]["in_vigore"]["probabilita"], e_p["candidate"][n]["in_vigore"]["probabilita"])
        dif[f"{x}_t"] = (e_m["candidate"][n]["in_vigore"]["t"], e_p["candidate"][n]["in_vigore"]["t"])
        dif[f"{x}_gruppo_rifatto"] = len(e_m["candidate"][n]["gruppo"])
        dif[f"{x}_gruppo_prova"] = len(e_p["candidate"][n]["gruppo"])
        dif[f"{x}_282_due_volte"] = sorted(z for z in e_m["candidate"][n]["gruppo"] if "282" in z)
        dif[f"{x}_esito"] = [t_m["tabella"][x]["esito"], t_p["tabella"][x]["esito"]]
    dif["N"] = (e_m["in_vigore"]["famiglie"], e_p["in_vigore"]["famiglie"])
    for f in ("giorni_F5T_A.csv.gz", "giorni_F5T_B.csv.gz", "giorni_F5T_C.csv.gz", "giorni_F5_R_minuto.csv.gz", "giorni_F5_R_ora.csv.gz", "giorni_F5T_A_ora.csv.gz"):
        a, p_ = pd.read_csv(ris / f), pd.read_csv(RIS_P / f)
        dif[f] = float(np.abs(a["capitale_fine_giorno"].to_numpy() / p_["capitale_fine_giorno"].to_numpy() - 1).max())
    out["differenze"] = dif
    log(json.dumps(dif, default=b.conv)[:1500])
    salva("rifai", out)


def _mark(riempi):
    m = MarkA()
    m.riempi = riempi
    return m


_R = {}


def base_riempita():
    if "riempi" not in _R:
        m = _mark(True)
        o, ex = quattro(m)
        _R["riempi"] = (o, ex, m)
    return _R["riempi"]


def parte_vicini():
    m = _mark(False)
    o, ex = quattro(m)
    out = {}
    for nome in ("R", "A", "B", "C"):
        vic = ex[nome]["vicini"]
        nl = ex[nome]["non_letti"]
        P = periodi_di(nome)
        senza = [v for v in vic if v[2] > 1.0]
        senza.sort(key=lambda v: v[2])
        rapp = np.array([v[4] / v[5] for v in vic if v[5] > 0])
        out[nome] = {"numeri": senza_(o[nome]),
                     "letti_senza_stop_piu_vicini": [(data_di(int(P["day0"][k]) + d), round(r, 4)) for k, d, r, *_ in senza[:8]],
                     "letti_minimo_rapporto_senza_stop": senza[0][2] if senza else None,
                     "massimo_minuto_su_massimo_orario_del_giorno": {"mediana": float(np.median(rapp)), "p90": float(np.percentile(rapp, 90)), "massimo": float(rapp.max())},
                     "scarto_fine_giorno_oltre_5pc": [(data_di(int(P["day0"][k]) + d), sc_) for k, d, _, _, _, _, _, sc_ in vic if sc_][:12],
                     "giorni_con_scarto_oltre_5pc": int(sum(1 for v in vic if v[7])),
                     "non_letti": [(data_di(int(P["day0"][k]) + d), round(q, 3), round(vp, 4), round(vh, 4)) for k, d, q, vp, vh in nl],
                     "non_letti_prudente_sotto_soglia": int(sum(1 for v in nl if v[3] <= 1.0)),
                     "non_letti_chiusure_orarie_sotto_1_03": int(sum(1 for v in nl if v[4] <= 1.03))}
        log(nome, out[nome]["letti_minimo_rapporto_senza_stop"], out[nome]["non_letti_prudente_sotto_soglia"], out[nome]["massimo_minuto_su_massimo_orario_del_giorno"])
    salva("vicini", out)


def parte_riempi():
    o, ex, m = base_riempita()
    base = json.loads((RIS_P / "tabella.json").read_text())
    out = {"giorni_presi_dai_mensili": m.da_mese, "file_nuovi_giornalieri": m.scaricati, "assenti_anche_mensili": int(sum(1 for v in m.mesi.values() if v is None))}
    for nome in ("R", "A", "B", "C"):
        out[nome] = senza_(o[nome])
        out[nome]["vicini_min"] = min((v[2] for v in ex[nome]["vicini"] if v[2] > 1), default=None)
    out["prova"] = {x: {k: base["tabella"][x][k] for k in ("composto_2021_2024", "composto_2022_2024", "sharpe_2022_2024", "discesa_al_minuto", "stop")} for x in ("A", "B", "C")}
    out["prova"]["R"] = base["base_minuto"]["R_minuto"]
    # confronto mensile / giornaliero: per alcune monete e giorni con il giornaliero nella cartella della prova
    conf = []
    for (simb, data) in sorted(m.da_mese_chiavi)[:400]:
        g = (dt.date.fromisoformat(data) - dt.date(1970, 1, 1)).days
        for dd in (-1, 1, -2, 2):
            d2 = data_di(g + dd)
            fn = ORIG / f"{simb}-1m-{d2}.npz"
            if fn.exists():
                z = np.load(fn)
                r = m._da_mese(simb, d2)
                if r is not None:
                    conf.append(float(np.abs(r[1] / z["c"] - 1).max()))
                break
    out["mensile_contro_giornaliero"] = {"coppie": len(conf), "scarto_massimo": max(conf) if conf else None, "scarto_mediano": float(np.median(conf)) if conf else None}
    log({k: (v["composto_2021_2024"], v["composto_2022_2024"], v["stop"], v["non_letti"]) for k, v in out.items() if k in ("R", "A", "B", "C")})
    log({x: o[x]["criteri"] for x in ("B", "C")})
    log(out["mensile_contro_giornaliero"], m.da_mese, m.scaricati)
    salva("riempi", out)


def _A_giorno():
    """Per le monete senza candele orarie nella settimana (C uguale a 1 fino all'ultima ora): livello di fine giorno dalla chiusura giornaliera."""
    c = contesto()
    pan = c["pan"]
    t0 = int(pan["t0"])
    Cd, Od = pan["close"], pan["open"]
    cache = {}

    def A(k, d, q, j, C):
        if d == 0:
            return 1.0
        if np.all(C[:-1, q] == 1.0):
            day0 = int(c["lun_s"][k])
            i = day0 - t0
            o0 = Od[i, j]
            x = Cd[i + d - 1, j]
            if np.isfinite(o0) and o0 > 0 and np.isfinite(x):
                cache[(k, j)] = 1
                return float(x / o0)
        return C[d * 24 - 1, q]
    return A, cache


def parte_apertura():
    o0, ex0, m = base_riempita()
    A, ca = _A_giorno()
    o, ex = quattro(m, A=A)
    out = {"monete_settimana_corrette": len(ca)}
    for nome in ("R", "A", "B", "C"):
        out[nome] = {k: senza_(o[nome])[k] for k in ("composto_2021_2024", "composto_2022_2024", "sharpe_2022_2024", "discesa_minuto", "stop")}
        out[nome]["scarto_fine_giorno_oltre_5pc_giorni"] = int(sum(1 for v in ex[nome]["vicini"] if v[7]))
        out[nome]["scarto_fine_giorno_massimo"] = float(max((v[6] for v in ex[nome]["vicini"]), default=0))
    for x in ("B", "C"):
        out[x]["criteri"] = o[x]["criteri"]
    log({k: (v["composto_2022_2024"], v["stop"]) for k, v in out.items() if k in ("R", "A", "B", "C")})
    salva("apertura", out)


def parte_massimo():
    o0, ex0, m = base_riempita()
    out = {}
    for alza in (1.01, 1.02, 1.03):
        o, ex = quattro(m, alza=alza)
        out[str(alza)] = {x: {"composto_2022_2024": o[x]["composto_2022_2024"], "composto_2021_2024": o[x]["composto_2021_2024"], "stop": o[x]["stop"]} for x in ("R", "A", "B", "C")}
        for x in ("B", "C"):
            out[str(alza)][x]["criteri"] = o[x]["criteri"]
        log(alza, {x: (round(o[x]["composto_2022_2024"], 2), len(o[x]["stop"])) for x in ("R", "A", "B", "C")})
    salva("massimo", out)


def parte_riparti():
    o0, ex0, m = base_riempita()
    vecchio = _NS["lun_ok"]
    _NS["lun_ok"] = lambda x: vecchio(x - 2)          # lun_ok(D + 3) -> primo lunedi' >= D + 1 (conto vero, 12 dicembre)
    try:
        o, ex = quattro(m)
    finally:
        _NS["lun_ok"] = vecchio
    out = {"giorni_della_settimana_degli_stop_base": {x: [(s_[0], dt.date.fromisoformat(s_[0]).strftime("%A")) for s_ in o0[x]["stop"]] for x in ("R", "A", "B", "C")}}
    for x in ("R", "A", "B", "C"):
        out[x] = {k: senza_(o[x])[k] for k in ("composto_2021_2024", "composto_2022_2024", "sharpe_2022_2024", "discesa_minuto", "stop")}
    for x in ("B", "C"):
        out[x]["criteri"] = o[x]["criteri"]
    log({x: (round(o[x]["composto_2022_2024"], 2), o[x]["stop"]) for x in ("R", "A", "B", "C")})
    salva("riparti", out)


def parte_costi():
    o0, ex0, m = base_riempita()
    out = {}
    for costi in ("mercato", "misto27"):
        o, ex = quattro(m, costi=costi)
        out[costi] = {x: {k: senza_(o[x])[k] for k in ("composto_2021_2024", "composto_2022_2024", "sharpe_2022_2024", "discesa_minuto", "stop", "costo_annuo")} for x in ("R", "A", "B", "C")}
        for x in ("B", "C"):
            out[costi][x]["criteri"] = o[x]["criteri"]
        log(costi, {x: (round(o[x]["composto_2022_2024"], 2), len(o[x]["stop"]), round(o[x]["costo_annuo"], 4)) for x in ("R", "A", "B", "C")})
        _R[f"costi_{costi}"] = o
    salva("costi", out)


def parte_sensi():
    o0, ex0, m = base_riempita()
    c = contesto()
    out = {"tetto": {}, "stop": {}}
    for cc in (0.24, 0.27, 0.30, 0.33, 0.36, 0.40, 0.45, 0.50, 0.55, 0.60):
        W = b.tetto(c["WT"], cc)[0]
        P = periodi_di("X", W)
        s, ex = corri(P, m)
        n = numeri(s)
        out["tetto"][str(cc)] = {k: senza_(n)[k] for k in ("composto_2021_2024", "composto_2022_2024", "sharpe_2022_2024", "discesa_minuto", "stop")}
        out["tetto"][str(cc)]["criteri"] = criteri(o0["R"], o0["A"], n)
        log("tetto", cc, round(n["composto_2022_2024"], 2), n["stop"])
    vecchia = _NS["SOGLIA_STOP"]
    for st_ in (0.315, 0.385):
        _NS["SOGLIA_STOP"] = 1 - st_
        b.SOGLIA_STOP = 1 - st_
        try:
            o, ex = quattro(m)
        finally:
            _NS["SOGLIA_STOP"] = vecchia
            b.SOGLIA_STOP = vecchia
        out["stop"][str(st_)] = {x: {k: senza_(o[x])[k] for k in ("composto_2021_2024", "composto_2022_2024", "sharpe_2022_2024", "discesa_minuto", "stop")} for x in ("R", "A", "B", "C")}
        for x in ("B", "C"):
            out["stop"][str(st_)][x]["criteri"] = o[x]["criteri"]
        log("stop", st_, {x: (round(o[x]["composto_2022_2024"], 2), len(o[x]["stop"])) for x in ("R", "A", "B", "C")})
    out["file_nuovi"] = m.scaricati
    salva("sensi", out)


def parte_tetto():
    c = contesto()
    WT, righe = c["WT"], c["righe"]
    out = {}
    for cc in (0.50, 0.30):
        Wc, cont = b.tetto(WT, cc)
        X, Y = WT * b.MM, Wc * b.MM
        # controllo indipendente: per lato, il taglio con la proporzione comune (riempimento ad acqua) min(c, lam * x) con la somma del lato
        err, n_tetto, n_lato_min, sposta = 0.0, [], [], []
        for r in righe:
            for sgn in (1, -1):
                idx = np.flatnonzero(np.sign(X[r]) == sgn)
                if not len(idx):
                    continue
                x = np.abs(X[r, idx])
                tot = x.sum()
                lo, hi = 1.0, 1e6
                if np.minimum(cc, hi * x).sum() < tot - 1e-12:
                    z = np.minimum(cc, x * 1e6)
                else:
                    for _ in range(200):
                        mid = (lo + hi) / 2
                        if np.minimum(cc, mid * x).sum() < tot:
                            lo = mid
                        else:
                            hi = mid
                    z = np.minimum(cc, hi * x)
                err = max(err, float(np.abs(np.abs(Y[r, idx]) - z).max()))
                n_tetto.append(int((np.abs(Y[r, idx]) >= cc - 1e-9).sum()))
                n_lato_min.append(len(idx))
                sposta.append(float(np.abs(np.abs(Y[r, idx]) - x).sum() / 2))
        an = pd.to_datetime(c["ps"]["lunedi"][righe] * 86400, unit="s").year.to_numpy()
        out[str(cc)] = {"scarto_dal_controllo_indipendente": err, "monete_a_tetto_per_lato_media": float(np.mean(n_tetto)), "monete_a_tetto_per_lato_max": int(max(n_tetto)),
                        "lati_con_almeno_una_a_tetto": float(np.mean(np.array(n_tetto) > 0)), "monete_per_lato_min": int(min(n_lato_min)),
                        "peso_spostato_per_lato_medio": float(np.mean(sposta)), "peso_spostato_per_lato_max": float(max(sposta)),
                        "segni_uguali": bool(np.all(np.sign(X[righe]) == np.sign(Y[righe]))), "somma_lati_uguale": float(np.abs(np.abs(X[righe]).sum(1) - np.abs(Y[righe]).sum(1)).max()),
                        "netto_uguale": float(np.abs(X[righe].sum(1) - Y[righe].sum(1)).max()), "contanti_max": float(cont[righe].max()),
                        "lunedi_con_tetto_attivo_per_anno": {int(a): float(np.mean([(np.abs(Y[r]) >= cc - 1e-9).any() for r in righe[an == a]])) for a in sorted(set(an))}}
        # nessuno sguardo avanti: la riga r con il tetto dipende solo dalla riga r
        r0 = int(righe[100])
        uno = b.tetto(WT[r0:r0 + 1], cc)[0]
        out[str(cc)]["riga_da_sola_uguale"] = bool(np.allclose(uno[0], Wc[r0], atol=1e-15))
        log(cc, out[str(cc)])
    salva("tetto", out)


def parte_misure():
    c = contesto()
    g = c["giorni_F"]
    pan = c["pan"]
    btc = pan["simboli"].index("BTCUSDT")
    t0 = int(pan["t0"])
    Cb = pan["close"][g - t0, btc]
    Cb0 = pan["close"][g[0] - t0 - 1, btc]
    rb = np.diff(np.concatenate([[Cb0], Cb])) / np.concatenate([[Cb0], Cb])[:-1]
    mese = pd.to_datetime(g * 86400, unit="s").to_period("M")
    rb_m = pd.Series(rb).groupby(mese).apply(lambda x: float(np.prod(1 + x) - 1))
    clima = rb_m.map(lambda x: "rialzo" if x > 0.10 else ("ribasso" if x < -0.10 else "laterale"))
    out = {"definizione_climi": "mese solare di Bitcoin (chiusura su chiusura, composto) oltre +10% rialzo, sotto -10% ribasso, altrimenti laterale"}
    for nome, f in (("R", "giorni_F5_R_minuto.csv.gz"), ("A", "giorni_F5T_A.csv.gz"), ("B", "giorni_F5T_B.csv.gz"), ("C", "giorni_F5T_C.csv.gz")):
        d = pd.read_csv(RIS_P / f)
        rg = d["rendimento"].to_numpy()
        for per, msk in (("2021_2024", np.ones(len(g), bool)), ("2022_2024", g >= sc.giorno(2022, 1, 1))):
            r_ = rg[msk]
            mm = mese[msk]
            E2 = np.concatenate([[1.0], np.cumprod(1 + r_)])
            dd = E2 / np.maximum.accumulate(E2) - 1
            lunga = cur = 0
            for x in dd < 0:
                cur = cur + 1 if x else 0
                lunga = max(lunga, cur)
            lg_ = np.log1p(r_)
            top5 = np.argsort(r_)[-5:]
            rm = pd.Series(r_).groupby(mm).apply(lambda x: float(np.prod(1 + x) - 1))
            top3m = rm.sort_values().index[-3:]
            s5 = r_.copy()
            s5[top5] = 0
            s3 = r_.copy()
            s3[np.isin(mm, top3m)] = 0
            cl = {}
            for k_ in ("rialzo", "laterale", "ribasso"):
                mk = np.isin(mm, clima[clima == k_].index)
                cl[k_] = {"mesi": int(len(set(mm[mk]))), "media_giorno_punti": float(r_[mk].mean() * 100) if mk.any() else None, "composto": float(np.prod(1 + r_[mk]) - 1)}
            out.setdefault(nome, {})[per] = {
                "composto": float(E2[-1] - 1), "sharpe": float(r_.mean() / r_.std(ddof=1) * math.sqrt(365)),
                "sortino": float(r_.mean() / math.sqrt((np.minimum(r_, 0) ** 2).mean()) * math.sqrt(365)), "volatilita_annua": float(r_.std(ddof=1) * math.sqrt(365)),
                "discesa_fine_giorno": float(dd.min()), "durata_discesa_piu_lunga_giorni": int(lunga), "giorni_fermi": int((r_ == 0).sum()),
                "quota_log_5_giorni_migliori": float(lg_[top5].sum() / lg_.sum()), "composto_senza_5_giorni_migliori": float(np.prod(1 + s5) - 1),
                "quota_log_3_mesi_migliori": float(lg_[np.isin(mm, top3m)].sum() / lg_.sum()), "mesi_migliori": [(str(x), float(rm[x])) for x in top3m],
                "composto_senza_3_mesi_migliori": float(np.prod(1 + s3) - 1), "climi": cl, "giorni_positivi": float((r_ > 0).mean())}
    # differenza settimanale C - R e C - A: le 5 settimane migliori
    lun_s = c["lun_s"]
    E = {}
    for nome, f in (("R", "giorni_F5_R_minuto.csv.gz"), ("A", "giorni_F5T_A.csv.gz"), ("C", "giorni_F5T_C.csv.gz"), ("B", "giorni_F5T_B.csv.gz")):
        e = np.concatenate([[1.0], pd.read_csv(RIS_P / f)["capitale_fine_giorno"].to_numpy()])
        E[nome] = e[7::7] / e[:-7:7] - 1
    for a_, b_ in (("C", "R"), ("C", "A"), ("B", "A")):
        dlt = E[a_] - E[b_]
        m22 = lun_s >= sc.giorno(2022, 1, 3)
        top = np.argsort(dlt[m22])[-5:]
        bot = np.argsort(dlt[m22])[:5]
        lw = np.log1p(E[a_][m22]) - np.log1p(E[b_][m22])
        out[f"differenza_{a_}_{b_}_2022_2024"] = {"media_punti": float(dlt[m22].mean() * 100), "settimane_diverse": int((np.abs(dlt[m22]) > 1e-12).sum()),
                                                 "settimane_migliori": [(data_di(int(lun_s[m22][k])), float(dlt[m22][k])) for k in top],
                                                 "settimane_peggiori": [(data_di(int(lun_s[m22][k])), float(dlt[m22][k])) for k in bot],
                                                 "quota_log_5_migliori": float(lw[top].sum() / lw.sum()) if lw.sum() != 0 else None, "somma_log": float(lw.sum())}
    log({k: v for k, v in out.items() if k.startswith("differenza")})
    salva("misure", out)


def parte_rischio():
    o, ex, m = base_riempita()
    c = contesto()
    out = {}
    for nome in ("R", "A", "B", "C"):
        s = ex[nome]["s"]
        P = periodi_di(nome)
        seg = s["seg"]
        peggio_min, lorda_max = [], []
        for (k, d), v in seg.items():
            r1 = v[1:] / v[:-1] - 1
            peggio_min.append((float(r1.min()), data_di(int(P["day0"][k]) + d)))
        for k in range(208):
            C, w = P["C"][k], P["w"][k]
            V = 1 + (C - 1) @ w
            lorda_max.append(float((np.abs(w[None, :] * C).sum(1) / np.maximum(V, 1e-9)).max()))
        st_ = []
        for e in s["eventi"]:
            st_.append({"giorno": data_di(e["giorno"]), "ora": e["ora"], "minuto": e["minuto"], "valore_conto": e["valore_conto"], "conto_dopo": e["conto_dopo"]})
        peggio_min.sort()
        out[nome] = {"stop": st_, "caduta_peggiore_di_un_minuto": peggio_min[:3], "lorda_massima_in_settimana": float(max(lorda_max)),
                     "settimane_lorda_oltre_3_5": int(sum(1 for x in lorda_max if x > 3.5)), "peso_massimo_settimana": float(s["peso_sett"].max()),
                     "settimane_peso_oltre_0_5": int((s["peso_sett"] > 0.5).sum()), "settimane_peso_oltre_0_9": int((s["peso_sett"] > 0.9).sum())}
        log(nome, out[nome]["caduta_peggiore_di_un_minuto"][:1], out[nome]["lorda_massima_in_settimana"], out[nome]["peso_massimo_settimana"])
    salva("rischio", out)


def parte_dati():
    from research.programma6 import buchi_archivio as ba
    c = contesto()
    pan = c["pan"]
    t0 = int(pan["t0"])
    righe = c["righe"]
    lg = c["ps"]["lunedi"][righe]
    fs, V = pan["funding_stimato"], pan["quote_volume"]
    out = {}
    for nome in ("R", "C"):
        W = c["Wv"][nome][righe]
        T = W != 0
        n_tot = n_st = n_st_seg = n_zero = n_nan = 0
        peso_st = 0.0
        for k in range(len(righe)):
            i = int(lg[k] - t0)
            for j in np.flatnonzero(T[k]):
                n_tot += 1
                a = bool(fs[i:i + 7, j].any())
                n_st += a
                peso_st += abs(W[k, j]) * b.MM * a
                n_st_seg += bool(fs[i - 7:i, j].any())
                n_zero += bool((np.nan_to_num(V[i:i + 7, j]) == 0).any())
                n_nan += bool((~np.isfinite(pan["close"][i:i + 7, j])).any())
        out[nome] = {"monete_settimana": n_tot, "funding_stimato_nella_settimana": n_st, "peso_medio_con_funding_stimato": peso_st / len(righe),
                     "funding_stimato_nel_segnale": n_st_seg, "volume_zero_nella_settimana": n_zero, "chiusura_mancante_nella_settimana": n_nan}
    W = c["Wv"]["C"][righe]
    tenute = sorted(set(np.flatnonzero((W != 0).any(axis=0)).tolist()))
    buchi = {}
    for j in tenute:
        s = pan["simboli"][j]
        try:
            gg = [x for x in ba.giorni_mancanti(s, int(lg[0]) - 40) if x <= int(lg[-1]) + 6]
        except Exception as e:  # noqa: BLE001
            gg = [f"errore {e!r}"[:80]]
        if gg:
            buchi[s] = [data_di(x) if isinstance(x, (int, np.integer)) else x for x in gg]
    out["buchi_monete_tenute_C"] = {"monete_con_buchi": len(buchi), "monete_tenute": len(tenute), "giorni_moneta": int(sum(len(x) for x in buchi.values())),
                                    "esempi": dict(list(buchi.items())[:15])}
    # minuti mancanti nei file del mark della prova (riempiti con l'ultimo valore): campione di 400 file
    rng = np.random.default_rng(0)
    fl = sorted(ORIG.glob("*.npz"))
    camp = [fl[i] for i in rng.choice(len(fl), size=min(400, len(fl)), replace=False)]
    fermi = [int((np.diff(np.load(f)["c"]) == 0).sum()) for f in camp]
    out["mark_minuti_uguali_al_precedente_campione"] = {"file": len(camp), "mediana": float(np.median(fermi)), "p95": float(np.percentile(fermi, 95)), "massimo": int(max(fermi))}
    out["mark_file_prova"] = {"npz": len(fl), "assenti": len(list(ORIG.glob("*.assente")))}
    log(out)
    salva("dati", out)


def parte_esame():
    """L'esame con le serie salvate della prova: il mazzo di oggi contiene gia' «282 A/B/C» (asticella.py di 58447da)."""
    c = contesto()
    lun_s = c["lun_s"]
    nuove = {}
    for x in ("A", "B", "C"):
        e = np.concatenate([[1.0], pd.read_csv(RIS_P / f"giorni_F5T_{x}.csv.gz")["capitale_fine_giorno"].to_numpy()])
        nuove[f"F5T_{x}_282"] = pd.Series(e[7::7] / e[:-7:7] - 1, index=lun_s)
    bm = ast.mazzo()
    dentro = sorted(k for k in bm[0] if k.startswith("282"))
    out = {"serie_282_gia_nel_mazzo": dentro}

    def es(nv, base):
        cand = [n for n in nv if n.endswith(("B_282", "C_282"))]
        e = ast.esame(nv, cand, base=base)
        r = {"N": e["in_vigore"]["famiglie"], "in_v": e["in_vigore"]["in_v"], "dev_v": e["in_vigore"]["deviazione_v"]}
        for n in cand:
            iv = e["candidate"][n]["in_vigore"]
            r[n] = {"probabilita": iv["probabilita"], "t": iv["t"], "esito": iv["esito"], "gruppo": len(e["candidate"][n]["gruppo"])}
            # famiglia in V
            sr_all = dict(base[0])
            sr_all.update({k: ast.periodo(s) for k, s in nv.items()})
            gr_b = ast._senza(e["gruppi"], sr_all, ast.BOCCIATE_DAL_REVISORE)
            fam = next((g for g in gr_b if n in g["membri"]), None)
            if fam is not None:
                tv = [(g["sharpe"], g["settimane"]) for g in gr_b if g is not fam]
                v = [s_ for s_, w in tv if abs(s_ * math.sqrt(w / 52)) <= 3] + [fam["sharpe"]]
                v += [float(x) for x in base[1] if abs(float(x) * math.sqrt(getattr(x, "settimane", 300) / 52)) <= 3]
                mm = e["candidate"][n]["misure"]
                r[n]["probabilita_famiglia_in_v"] = te.sharpe_corretto(mm["sharpe"], iv["settimane_efficaci"], mm["asimmetria"], mm["curtosi"], v, 52, n_prove=r["N"])
        return r

    out["con_282_due_volte"] = es(nuove, bm)
    bm2 = ({k: v for k, v in bm[0].items() if not k.startswith("282")}, bm[1])
    out["senza_doppioni"] = es(nuove, bm2)
    # l'esame con le serie rifatte coi giorni riempiti dai mensili
    if "riempi" in _R:
        o, ex, m = _R["riempi"]
        nv = {f"F5T_{x}_282": pd.Series(o[x]["_wk"], index=lun_s) for x in ("A", "B", "C")}
        out["giorni_riempiti"] = es(nv, bm2)
    log(out)
    salva("esame", out)


def _esame_serie(o):
    c = contesto()
    lun_s = c["lun_s"]
    bm = ast.mazzo()
    bm2 = ({k: v for k, v in bm[0].items() if not k.startswith("282")}, bm[1])
    nv = {f"F5T_{x}_282": pd.Series(o[x]["_wk"], index=lun_s) for x in ("A", "B", "C")}
    e = ast.esame(nv, ["F5T_B_282", "F5T_C_282"], base=bm2)
    return {n: {k: e["candidate"][n]["in_vigore"][k] for k in ("probabilita", "t", "esito")} for n in ("F5T_B_282", "F5T_C_282")}


def parte_combinato():
    """Le due correzioni insieme (livello delle monete senza candele orarie e massimo alzato dell'1%), e l'esame delle serie che ne escono."""
    o0, ex0, m = base_riempita()
    out = {}
    A, ca = _A_giorno()
    for nome, g in (("apertura", {"A": A}), ("massimo_1", {"alza": 1.01}), ("apertura_e_massimo_1", {"A": A, "alza": 1.01}),
                    ("apertura_e_massimo_2", {"A": A, "alza": 1.02})):
        o, ex = quattro(m, **g)
        out[nome] = {x: {k: senza_(o[x])[k] for k in ("composto_2021_2024", "composto_2022_2024", "sharpe_2022_2024", "discesa_minuto", "stop", "per_anno")} for x in ("R", "A", "B", "C")}
        for x in ("B", "C"):
            out[nome][x]["criteri"] = o[x]["criteri"]
        out[nome]["esame"] = _esame_serie(o)
        log(nome, {x: (round(o[x]["composto_2022_2024"], 2), len(o[x]["stop"])) for x in ("R", "A", "B", "C")}, out[nome]["esame"])
    salva("combinato", out)


def parte_lorda():
    """Esposizione lorda e peso di una moneta in settimana solo nelle ore in mercato, fino allo stop (serie con i giorni riempiti)."""
    o, ex, m = base_riempita()
    out = {}
    for nome in ("R", "A", "B", "C"):
        s = ex[nome]["s"]
        P = periodi_di(nome)
        ev = {int(np.searchsorted(P["day0"], e["giorno"], side="right")) - 1: e for e in s["eventi"]}
        fuori = set()
        for e in s["eventi"]:
            k0 = int(np.searchsorted(P["day0"], e["giorno"], side="right"))
            fuori.update(range(k0, int(e["riparte_periodo"])))
        lorde, nette = [], []
        for k in range(208):
            if k in fuori:
                continue
            C, w = P["C"][k], P["w"][k]
            V = 1 + (C - 1) @ w - P["sp_n"][k]
            tf = H_ if k not in ev else (ev[k]["giorno"] - int(P["day0"][k])) * 24 + ev[k]["ora"] + 1
            X = w[None, :] * C[:tf]
            lorde.append(float((np.abs(X).sum(1) / np.maximum(V[:tf], 1e-9)).max()))
            nette.append(float((np.abs(X.sum(1)) / np.maximum(V[:tf], 1e-9)).max()))
        out[nome] = {"settimane_in_mercato": len(lorde), "lorda_massima": max(lorde), "lorda_p99": float(np.percentile(lorde, 99)),
                     "settimane_lorda_oltre_3_5": int(sum(x > 3.5 for x in lorde)), "netta_massima": max(nette)}
        log(nome, out[nome])
    salva("lorda", out)


H_ = 168
def parte_bot():
    """Il controllo piu' vicino al bot: valore con il funding gia' incassato (il saldo del margine lo contiene), livello delle monete senza
    candele orarie dalla chiusura del giorno, massimo portato nei giorni letti alzato dello 0,3% (mediana dello scarto minuto/ora) o dell'1% (p90)."""
    o0, ex0, m = base_riempita()
    c = contesto()
    out = {"funding_medio_settimana_punti": {}}
    for nome in ("R", "C"):
        P = periodi_di(nome)
        out["funding_medio_settimana_punti"][nome] = float(np.mean(P["fund"]) * 100)
    A, ca = _A_giorno()
    for nome, g in (("solo_funding", {"fund": True}), ("bot_0_3", {"fund": True, "A": A, "alza": 1.003}), ("bot_1", {"fund": True, "A": A, "alza": 1.01})):
        o, ex = quattro(m, **g)
        out[nome] = {x: {k: senza_(o[x])[k] for k in ("composto_2021_2024", "composto_2022_2024", "sharpe_2022_2024", "discesa_minuto", "stop", "per_anno")} for x in ("R", "A", "B", "C")}
        for x in ("B", "C"):
            out[nome][x]["criteri"] = o[x]["criteri"]
        out[nome]["vicini_C"] = sorted(((data_di(int(periodi_di("C")["day0"][k]) + d), round(r, 4)) for k, d, r, *_ in ex["C"]["vicini"] if r > 1), key=lambda z: z[1])[:4]
        out[nome]["esame"] = _esame_serie(o)
        log(nome, {x: (round(o[x]["composto_2022_2024"], 2), len(o[x]["stop"])) for x in ("R", "A", "B", "C")}, out[nome]["esame"], out[nome]["vicini_C"])
    salva("bot", out)


def parte_limite():
    """Il filtro dei giorni a rischio contro il prezzo mark: nei giorni letti, il minimo al minuto di ogni ora diviso il valore prudente dell'ora
    (sotto 1 = il mark e' andato oltre il minimo/massimo orario del prezzo scambiato) e il massimo al minuto diviso il massimo per eccesso."""
    o0, ex0, m = base_riempita()
    out = {}
    for nome in ("R", "A", "B", "C"):
        P = periodi_di(nome)
        _G.clear()
        _G.update({"vicini": [], "non_letti": [], "limite": []})
        s = simula_g(P, "minuto", m)
        lim = _G["limite"]
        r1 = np.array([x[2] for x in lim])
        r2 = np.array([x[3] for x in lim])
        peg = sorted(lim, key=lambda x: x[2])[:5]
        out[nome] = {"giorni_letti": len(lim), "minimo_mark_su_prudente": float(r1.min()), "giorni_sotto_1": int((r1 < 1).sum()), "giorni_sotto_0_97": int((r1 < 0.97).sum()),
                     "peggiori": [(data_di(int(P["day0"][k]) + d), round(a, 4)) for k, d, a, _ in peg],
                     "massimo_mark_su_massimo_per_eccesso": float(r2.max()), "giorni_sopra_1": int((r2 > 1).sum()), "stop": [(data_di(e["giorno"]), e["ora"], e["minuto"]) for e in s["eventi"]]}
        log(nome, out[nome])
    salva("limite", out)


PARTI = {"limite": parte_limite, "bot": parte_bot, "lorda": parte_lorda, "combinato": parte_combinato, "rifai": parte_rifai, "vicini": parte_vicini, "riempi": parte_riempi, "apertura": parte_apertura, "massimo": parte_massimo, "riparti": parte_riparti,
         "costi": parte_costi, "sensi": parte_sensi, "tetto": parte_tetto, "misure": parte_misure, "rischio": parte_rischio, "dati": parte_dati, "esame": parte_esame}
for parte in A_.parti.split(","):
    log("parte", parte)
    PARTI[parte]()
log("finito")
