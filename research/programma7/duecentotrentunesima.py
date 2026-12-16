"""Prova 231 (GX): il funding di Gate.io contro quello di Binance, al contrario, fra le monete (regole in `DUECENTOTRENTUNESIMA.md`,
commit cd137f3). Solo periodo di sviluppo (fino al 31 dicembre 2024), solo i mesi 202301-202412 di Gate.

Uso: python3 -m research.programma7.duecentotrentunesima [fase1|tutto]
"""
from __future__ import annotations

import gzip
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import cinquantaseiesima as cs
from research.programma6 import cinquantunesima as cu
from research.programma6 import ottava as ot
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import tipi_gate as tg
from research.programma6 import ventisettesima as vt
from research.programma6 import ventiquattresima as vq
from research.programma7 import prima as g1
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentotrentunesima"
ID = "duecentotrentunesima"
SEME = 231
MESI = [f"{a}{m:02d}" for a in (2023, 2024) for m in range(1, 13)]
GIRI = 200
PESO_BTC, COSTO_MERCATO = 0.80, 0.0005
ULTIMO_LUN = 20080                          # ultimo lunedi' con la settimana finita entro il 31 dicembre 2024 (23 dicembre 2024); controllato in `contesti`
VARIANTI = {"A": {"N": 7, "cadenza": "giorno"}, "B": {"N": 7, "cadenza": "lunedi"}, "C": {"N": 28, "cadenza": "lunedi"}}


# ----------------------------------------------------------------------------- Gate
def _leggi(nome: str, cartella: str, mesi=MESI) -> list:
    righe = []
    for m in mesi:
        f = vt.DATI / cartella / m / f"{nome}-{m}.csv.gz"
        if f.exists():
            righe += [r.split(",") for r in gzip.decompress(f.read_bytes()).decode().split() if r]
    return righe


def contratti_gate() -> list:
    nomi = set()
    for m in MESI:
        d = vt.DATI / "funding_applies" / m
        if d.exists():
            nomi |= {f.name.rsplit("-", 1)[0] for f in d.glob("*.csv.gz")}
    return sorted(nomi)


def abbina(nome: str, simboli: set):
    base = nome[:-5]
    for c in (f"{base}USDT", f"1000{base}USDT", f"1000000{base}USDT"):
        if c in simboli:
            return c
    return None


def funding_gate(pan: dict, log=print) -> tuple:
    """GF[T, S]: funding di Gate per giorno di tenuta (NaN dove nessun regolamento), solo mesi 2023-2024; abbinamenti, conflitti."""
    simboli = pan["simboli"]
    sset, t0, T = set(simboli), int(pan["t0"]), pan["close"].shape[0]
    tipi = tg.carica()
    GF = np.full((T, len(simboli)), np.nan)
    abb, conflitti, tolti_tipo, senza_binance = {}, [], 0, 0
    prima_moneta = sc.giorno(2023, 1, 1)
    for nome in contratti_gate():
        if not tg.moneta(nome, tipi):
            tolti_tipo += 1
            continue
        s = abbina(nome, sset)
        if s is None:
            senza_binance += 1
            continue
        if s in abb.values():
            conflitti.append((nome, s, [k for k, v in abb.items() if v == s][0]))
            continue                                             # «se due nomi possibili esistono, vale il primo» (per Gate: il primo in ordine di nome)
        righe = _leggi(nome, "funding_applies")
        if not righe:
            continue
        g = vt.funding_giorni(righe)
        g = g[(g.index >= max(t0, prima_moneta)) & (g.index < t0 + T)]
        if len(g):
            GF[g.index.to_numpy() - t0, simboli.index(s)] = g.to_numpy()
            abb[nome] = s
    log(f"[231] contratti Gate {len(contratti_gate())}, tolti per tipo {tolti_tipo}, senza Binance {senza_binance}, abbinati {len(abb)}, conflitti {len(conflitti)}")
    return GF, abb, conflitti


def somma_n(M: np.ndarray, idx: np.ndarray, N: int, tutti: bool) -> np.ndarray:
    """Somma di M nei N giorni prima di ogni idx; con ``tutti`` solo dove tutti i N giorni ci sono."""
    z = np.vstack([np.zeros((1, M.shape[1])), np.cumsum(np.nan_to_num(M), axis=0)])
    c = np.vstack([np.zeros((1, M.shape[1])), np.cumsum(np.isfinite(M), axis=0)])
    s = z[idx] - z[idx - N]
    if tutti:
        s = np.where((c[idx] - c[idx - N]) == N, s, np.nan)
    return s


def binance_n(pan: dict, idx: np.ndarray, N: int) -> np.ndarray:
    return se.funding_7(pan, idx) if N == 7 else np.round(somma_n(pan["funding"], idx, N, False), 12)


def segnale(pan: dict, GF: np.ndarray, idx: np.ndarray, N: int) -> np.ndarray:
    return np.round(somma_n(GF, idx, N, True) - binance_n(pan, idx, N), 12)


# ----------------------------------------------------------------------------- ordini a limite (come cs.spese_a_limite, piu' veloce)
class Ore:
    def __init__(self):
        self.c = {}

    def get(self, s: str):
        if s not in self.c:
            b = vault.ore_sviluppo(s)
            if b.empty:
                self.c[s] = None
            else:
                self.c[s] = (b.index.to_numpy(np.int64), b["open"].to_numpy(float), b["high"].to_numpy(float), b["low"].to_numpy(float),
                             np.isfinite(b[["open", "high", "low", "close"]].to_numpy(float)).all(axis=1))
        return self.c[s]

    def ore_di(self, s: str) -> pd.DataFrame:                    # per il controllo contro cs.spese_a_limite
        return vault.ore_sviluppo(s)


ORE = Ore()


def spese_limite(W, R, lunedi, simboli, costo) -> np.ndarray:
    D = cu.variazioni(W, R)
    spese = np.zeros(W.shape[0])
    for j in np.flatnonzero(np.abs(D).sum(axis=0) > 0):
        ws = np.flatnonzero(np.abs(D[:, j]) > 1e-9)
        dw = D[ws, j]
        ora = lunedi[ws].astype(np.int64) * 24
        b = ORE.get(simboli[j])
        if b is None:
            spese[ws] += np.abs(dw) * costo[j]
            continue
        ix, o, h, l, ok = b
        p0 = np.searchsorted(ix, ora)
        p1 = np.searchsorted(ix, ora + 1)
        v0 = (p0 < len(ix)) & (ix[np.minimum(p0, len(ix) - 1)] == ora)
        v1 = (p1 < len(ix)) & (ix[np.minimum(p1, len(ix) - 1)] == ora + 1)
        q0, q1 = np.minimum(p0, len(ix) - 1), np.minimum(p1, len(ix) - 1)
        buono = v0 & v1 & ok[q0] & ok[q1]
        compra = dw > 0
        oo, hh, ll, pp = o[q0], h[q0], l[q0], o[q1]
        preso = np.where(compra, ll < oo, hh > oo)
        with np.errstate(all="ignore"):
            contro = np.where(compra, pp / oo - 1, 1 - pp / oo)
        c = np.where(preso, cs.MAKER, costo[j] + contro)
        c = np.where(buono, c, costo[j])
        spese[ws] += np.abs(dw) * c
    return spese


def conto(W, R, F, costo, lunedi, simboli) -> pd.DataFrame:
    d = te.conto(W, R, F, costo)
    d["spese"] = spese_limite(W, R, lunedi, simboli, costo)
    d["netto"] = d["lordo"] - d["spese"] - d["funding"]
    d["netto_doppio"] = d["lordo"] - 2 * d["spese"] - d["funding"]
    return d


# ----------------------------------------------------------------------------- misure
def misure(s: pd.DataFrame, btc: pd.Series) -> dict:
    x = s["netto"]
    n = te.numeri_settimana(x)
    date = pd.to_datetime(s.index.to_numpy() * 86400, unit="s")
    eqv = np.cumprod(1 + x.to_numpy(float))
    n["composto_annuo"] = float(eqv[-1] ** (52 / len(x)) - 1)
    n["rendimento_composto"] = float(eqv[-1] - 1)
    n["per_anno"] = {int(a): float(x[date.year == a].mean() * 52) for a in sorted(set(date.year))}
    n["per_anno_composto"] = ast.per_anno_composto(x)
    n["spese_annue"], n["funding_annuo"] = float(s["spese"].mean() * 52), float(s["funding"].mean() * 52)
    n["giro_medio"] = float(s["giro"].mean())
    n["costo_medio_per_giro"] = float(s["spese"].sum() / max(1e-12, s["giro"].sum()))
    n["long_annuo"], n["short_annuo"] = float(s["long"].mean() * 52), float(s["short"].mean() * 52)
    b = btc.reindex(s.index).fillna(0.0).to_numpy()
    n["corr_btc"] = float(np.corrcoef(b, x.to_numpy())[0, 1])
    return n


def sh(x) -> float:
    return ast.sharpe(pd.Series(np.asarray(x, float)))


def disc(x) -> float:
    e = np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])
    return float((e / np.maximum.accumulate(e) - 1).min())


def rango(M: np.ndarray, U: np.ndarray) -> np.ndarray:
    return pd.DataFrame(np.where(U, M, np.nan)).rank(axis=1, pct=True).to_numpy()


def corr_rango(a: np.ndarray, b: np.ndarray, U: np.ndarray, minimo: int = 10) -> float:
    ra, rb = rango(a, U), rango(b, U)
    out = []
    for k in range(a.shape[0]):
        ok = np.isfinite(ra[k]) & np.isfinite(rb[k])
        if ok.sum() >= minimo and ra[k, ok].std() > 0 and rb[k, ok].std() > 0:
            out.append(np.corrcoef(ra[k, ok], rb[k, ok])[0, 1])
    return float(np.mean(out)) if out else float("nan")


def quota_lato(W: np.ndarray, Wr: np.ndarray) -> dict:
    out = {}
    for nome, segno in (("long", 1), ("short", -1)):
        q = []
        for k in range(W.shape[0]):
            a, b = (W[k] * segno) > 0, (Wr[k] * segno) > 0
            if a.any():
                q.append((a & b).sum() / a.sum())
        out[nome] = float(np.mean(q)) if q else float("nan")
    return out


def reg(idv, par, n, mis, esito, note=""):
    return prove.registra(ID, idv, par, "settimana/giorno", n, mis, esito, note=note, seme=SEME)


# ----------------------------------------------------------------------------- preparazione
def prepara(log=print) -> dict:
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    GF, abb, conflitti = funding_gate(pan, log)
    simboli, t0, T = pan["simboli"], int(pan["t0"]), pan["close"].shape[0]
    # abbinate per mese
    per_mese = {}
    for m in MESI:
        a = sc.giorno(int(m[:4]), int(m[4:]), 1)
        z = sc.giorno(int(m[:4]) + (m[4:] == "12"), int(m[4:]) % 12 + 1, 1)
        blocco = GF[a - t0:z - t0]
        per_mese[m] = int(np.isfinite(blocco).any(axis=0).sum())
    primo_mese = next((m for m in MESI if per_mese[m] >= 40), None)
    # prima data con almeno 40 monete con 28 giorni di funding di Gate
    giorni = np.arange(sc.giorno(2023, 1, 1), t0 + T, dtype=np.int64)
    n28 = (np.isfinite(somma_n(GF, giorni - t0, 28, True))).sum(axis=1)
    pos = np.flatnonzero(n28 >= 40)
    D0 = int(giorni[pos[0]]) if len(pos) else None
    return {"pan": pan, "ps": ps, "GF": GF, "abb": abb, "conflitti": conflitti, "per_mese": per_mese, "primo_mese": primo_mese, "D0": D0,
            "n28": {int(g): int(n) for g, n in zip(giorni[::30], n28[::30])}}


def controllo_unita(log=print) -> dict:
    out = {}
    for c in ("BTC_USDT", "ETH_USDT", "SOL_USDT"):
        r = [float(x[1]) for x in _leggi(c, "funding_applies", [m for m in MESI if m.startswith("2024")])]
        out[c] = {"regolamenti": len(r), "mediana_assoluta": float(np.median(np.abs(r))) if r else None}
    out["ok"] = all(v["mediana_assoluta"] is not None and 1e-5 <= v["mediana_assoluta"] <= 1e-3 for v in out.values() if isinstance(v, dict))
    return out


# ----------------------------------------------------------------------------- contesti delle varianti
def contesti(P: dict) -> dict:
    pan, ps, GF = P["pan"], P["ps"], P["GF"]
    t0, D0 = int(pan["t0"]), P["D0"]
    assert int(ps["lunedi"][-1]) == ULTIMO_LUN and ULTIMO_LUN + 6 <= vault.GIORNO_FINE < ULTIMO_LUN + 13, (int(ps["lunedi"][-1]), ULTIMO_LUN)
    costo = sc.costi_moneta(pan["simboli"])
    Rg = sc.rendimenti(pan)
    giorni = np.arange(D0, ULTIMO_LUN + 7, dtype=np.int64)
    k0 = int(np.searchsorted(ps["lunedi"], D0))
    lun = ps["lunedi"][k0:]
    d = {"giorno": {"dec": giorni, "idx": giorni - t0, "U": g1.universo_del_giorno(giorni, ps["lunedi"], ps["U"]),
                    "R": Rg[giorni - t0], "F": np.nan_to_num(pan["funding"][giorni - t0])},
         "sett": {"dec": lun, "idx": lun - t0, "U": ps["U"][k0:], "R": ps["R"][k0:], "F": ps["F"][k0:]}}
    for c in d.values():
        c["sig"] = ot.sigma_30(pan, c["idx"])
        c["costo"], c["simboli"] = costo, pan["simboli"]
    d["fb7_g"] = binance_n(pan, d["giorno"]["idx"], 7)
    d["fb7_s"] = binance_n(pan, d["sett"]["idx"], 7)
    ctx = {}
    for v, par in VARIANTI.items():
        c = d["giorno" if par["cadenza"] == "giorno" else "sett"]
        x = segnale(pan, GF, c["idx"], par["N"])
        ctx[v] = {**c, "x": x, "Ur": c["U"] & np.isfinite(x), "N": par["N"], "cadenza": par["cadenza"]}
    return ctx, d


def pesi(ct, U, sig):
    return vq.pesi_banda(np.where(np.isfinite(sig) & U, ct, np.nan), U, sig)


def periodo_a_settimane(df: pd.DataFrame, c: dict, cadenza: str) -> pd.DataFrame:
    if cadenza == "giorno":
        return g1.per_settimana(df, c["dec"])
    out = df.copy()
    out.index = c["dec"]
    return out


def esegui_conto(c: dict, W: np.ndarray, cadenza: str) -> tuple:
    d = conto(W, c["R"], c["F"], c["costo"], c["dec"], c["simboli"])
    return d, periodo_a_settimane(d, c, cadenza)


def controllo_veloce_spese(c: dict, W: np.ndarray) -> float:
    """Differenza massima fra le spese a limite veloci e quelle di cinquantaseiesima.spese_a_limite (controllo del codice)."""
    s1 = spese_limite(W, c["R"], c["dec"], c["simboli"], c["costo"])
    s2 = cs.spese_a_limite(W, c["R"], c["dec"], c["simboli"], c["costo"], ore_di=ORE.ore_di)[0]
    return float(np.abs(s1 - s2).max())


# ----------------------------------------------------------------------------- cancello 0
def cancello(P, ctx, d, pan) -> dict:
    out = {}
    close, qv = pan["close"], pan["quote_volume"]
    W_ref = {}
    cg, cw = d["giorno"], d["sett"]
    W_ref["G1_giorno"] = pesi(-d["fb7_g"], cg["U"], cg["sig"])
    W_ref["F5_sett"] = pesi(-d["fb7_s"], cw["U"], cw["sig"])
    pos_giorno_di_lunedi = np.searchsorted(cg["dec"], cw["dec"])
    pos_lun_del_giorno = np.searchsorted(cw["dec"], g1.lunedi_del_giorno(cg["dec"]))
    for v, c in ctx.items():
        W = pesi(c["x"], c["Ur"], c["sig"])
        c["W"] = W
        attivi = (np.abs(W).sum(axis=1) > 0)
        if v == "A":
            rifs = {"G1": (W_ref["G1_giorno"], slice(None)), "F5": (W_ref["F5_sett"][pos_lun_del_giorno], slice(None))}
            fb7 = d["fb7_g"]
        else:
            rifs = {"G1": (W_ref["G1_giorno"][pos_giorno_di_lunedi], slice(None)), "F5": (W_ref["F5_sett"], slice(None))}
            fb7 = d["fb7_s"]
        o = {"giorni_decisione": int(len(W)), "giorni_con_posizioni": int(attivi.sum()),
             "giorni_saltati_meno_di_20": int((c["Ur"].sum(axis=1) < te.MIN_MONETE).sum()),
             "monete_con_segnale_mediana": float(np.median(c["Ur"].sum(axis=1)))}
        for nome, (Wr, _) in rifs.items():
            o[f"quota_stesso_lato_{nome}"] = quota_lato(W[attivi], Wr[attivi])
        o["corr_rango_x_punteggio_F5"] = corr_rango(c["x"], -fb7, c["Ur"])
        idx = c["idx"]
        with np.errstate(all="ignore"):
            r7 = close[idx - 1] / close[idx - 8] - 1
            r28 = close[idx - 1] / close[idx - 29] - 1
            vol = np.log(np.nanmean(np.stack([qv[idx - k] for k in range(1, 31)]), axis=0))
        o["corr_rango_x_rend7"] = corr_rango(c["x"], r7, c["Ur"])
        o["corr_rango_x_rend28"] = corr_rango(c["x"], r28, c["Ur"])
        o["corr_rango_x_ln_volume30"] = corr_rango(c["x"], vol, c["Ur"])
        q = [o[f"quota_stesso_lato_{n}"][l] for n in ("G1", "F5") for l in ("long", "short")]
        stop = []
        if max(q) > 0.35:
            stop.append("quota stesso lato sopra 35%")
        if o["corr_rango_x_punteggio_F5"] > 0.30:
            stop.append("correlazione con il punteggio di F5 sopra +0,30")
        elif o["corr_rango_x_punteggio_F5"] < -0.30:
            o["nota"] = "è il contrario di F5"
        for k in ("corr_rango_x_rend7", "corr_rango_x_rend28"):
            if abs(o[k]) > 0.6:
                stop.append(f"{k} sopra 0,6 in valore assoluto")
        if abs(o["corr_rango_x_ln_volume30"]) > 0.6:
            stop.append("correlazione con il volume sopra 0,6")
        o["si_ferma"], o["motivi"] = bool(stop), stop
        out[v] = o
    return out


# ----------------------------------------------------------------------------- fase 1: abbinamento, unita', cancello 0 (prima di ogni rendimento)
def fase1(log=print) -> dict:
    RIS.mkdir(exist_ok=True)
    u = controllo_unita()
    (RIS / "unita.json").write_text(json.dumps(u, indent=1), encoding="utf-8")
    reg("unita", {"coin": ["BTC_USDT", "ETH_USDT", "SOL_USDT"], "anno": 2024, "limiti": [1e-5, 1e-3]}, 3,
        {k: v["mediana_assoluta"] for k, v in u.items() if isinstance(v, dict)}, "passato" if u["ok"] else "fallito",
        "mediana del valore assoluto del tasso per regolamento")
    if not u["ok"]:
        return {"fermata": "unita"}
    P = prepara(log)
    ab = {"abbinate": len(P["abb"]), "per_mese": P["per_mese"], "primo_mese_con_40": P["primo_mese"], "D0": P["D0"],
          "D0_data": sc.data(P["D0"]), "conflitti": P["conflitti"], "abbinamento": P["abb"]}
    (RIS / "abbinamento.json").write_text(json.dumps(ab, indent=1, ensure_ascii=False), encoding="utf-8")
    reg("abbinamento", {"regola": "XYZ_USDT->XYZUSDT|1000XYZUSDT|1000000XYZUSDT", "mesi": "202301-202412"}, len(P["abb"]),
        {"abbinate": len(P["abb"]), "primo_mese_con_40": P["primo_mese"], "D0": ab["D0_data"], "conflitti": len(P["conflitti"])}, "calcolato")
    ctx, d = contesti(P)
    g = cancello(P, ctx, d, P["pan"])
    (RIS / "cancello0.json").write_text(json.dumps(g, indent=1, ensure_ascii=False), encoding="utf-8")
    for v, o in g.items():
        reg(f"{v}_cancello0", {**VARIANTI[v], "regola": "cancello 0 contro F5 e G1"}, o["giorni_decisione"],
            {k: o[k] for k in o if k not in ("motivi",)}, "FERMATA" if o["si_ferma"] else "passato", "; ".join(o["motivi"]))
        if o["si_ferma"]:
            reg(v, {**VARIANTI[v], "verso": "long x alto"}, 0, {}, "non_calcolata", "fermata dal cancello 0 prima di ogni rendimento")
    return {"unita": u, "ab": ab, "cancello": g}


if __name__ == "__main__":
    try:
        r = fase1()
        ferme = [v for v, o in r.get("cancello", {}).items() if o["si_ferma"]]
        print("FASE 1:", "FERMATA" if ferme or "fermata" in r else "passata", ferme)
        for v, o in r.get("cancello", {}).items():
            print(v, f"quota G1 {o['quota_stesso_lato_G1']}", f"quota F5 {o['quota_stesso_lato_F5']}", f"corr F5 {o['corr_rango_x_punteggio_F5']:.2f}")
    except Exception as e:  # noqa: BLE001
        reg("fase1", {}, 0, {"errore": repr(e)}, "fallita", traceback.format_exc()[-400:])
        raise
