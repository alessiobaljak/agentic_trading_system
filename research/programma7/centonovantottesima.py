"""Programma 7, prova 198 (CENTONOVANTOTTESIMA.md): il funding estremo come evento.

Evento = secondo regolamento di fila con il funding equivalente a 8 ore >= S (A 0,15%, B 0,30%); un evento per moneta ogni 14 giorni;
short la moneta e long il Bitcoin dall'apertura del giorno dopo, uscita a +30% contro (massimo orario) o a 7 giorni. Solo periodo di
sviluppo (fino al 31 dicembre 2024, research/VAULT.md).

Uso: python3 -m research.programma7.centonovantottesima
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma5.strumenti import motore5 as m5
from research.programma6 import seconda as sc
from research.programma6 import sesta as se
from research.programma6 import terza as te
from research.programma6 import ventiseiesima as v26
from research.programma6 import ventunesima as vu
from research.programma6.motore import TAKER
from research.src import vault
from research.src.dati import funding_da_zip
from research.src.prove import registra

QUI = Path(__file__).parent
RIS = QUI / "risultati_centonovantottesima"
ID = "centonovantottesima"
VARIANTI = {"A": 0.0015, "B": 0.0030}
GIORNI, STOP, DISTANZA, ESISTE, QUOTA = 7, 0.30, 14, 30, 0.05
SEME, N_CONTROLLO, N_BOOT = 198, 500, 10000
CUT_MS = (vault.GIORNO_FINE + 1) * 86_400_000


def funding_sviluppo(pan: dict) -> dict:
    """Per moneta: tabella (ts, ore, tasso) dei regolamenti fino al 31 dicembre 2024 (i file mensili dal 2025 non si aprono)."""
    out = {}
    for s in pan["simboli"]:
        righe = []
        for f in sorted((sc.DATI / s / "funding").glob("*.zip")):
            m = re.search(r"(\d{4})-(\d{2})$", f.stem)
            if m and (int(m[1]), int(m[2])) >= (2025, 1):
                continue
            righe += funding_da_zip(f)
        if righe:
            df = pd.DataFrame(righe, columns=["ts", "ore", "tasso"]).drop_duplicates("ts").sort_values("ts")
            out[s] = df[df.ts < CUT_MS].reset_index(drop=True)
    return out


class Ctx:
    def __init__(self):
        self.pan = vault.pannello_sviluppo()
        self.sim = self.pan["simboli"]
        self.T = int(self.pan["close"].shape[0])
        self.t0 = int(self.pan["t0"])
        self.jb = self.sim.index("BTCUSDT")
        self.V = np.nan_to_num(self.pan["quote_volume"])
        self.primo = np.isfinite(self.pan["close"]).argmax(axis=0)
        self.fund = funding_sviluppo(self.pan)
        self.costo = sc.costi_moneta(self.sim)
        self._ore = {}
        self._fa = {}

    def ore(self, s: str):
        if s not in self._ore:
            o = vault.ore_sviluppo(s)
            self._ore[s] = (o.index.to_numpy(np.int64), o["open"].to_numpy(float), o["high"].to_numpy(float),
                            o["close"].to_numpy(float)) if len(o) else None
        return self._ore[s]

    def fa(self, s: str):
        if s not in self._fa:
            d = self.fund.get(s)
            if d is None:
                self._fa[s] = (np.array([], np.int64), np.array([0.0]))
            else:
                self._fa[s] = (d.ts.to_numpy(np.int64), np.concatenate([[0.0], np.cumsum(d.tasso.to_numpy(float))]))
        return self._fa[s]

    def somma_funding(self, s: str, a_ms: int, b_ms: int) -> float:
        ts, cs = self.fa(s)
        return float(cs[np.searchsorted(ts, b_ms, "left")] - cs[np.searchsorted(ts, a_ms, "left")])


def eventi_fe(c: Ctx, S: float) -> list:
    """(simbolo, giorno g del secondo regolamento, indice del pannello): il primo di ogni 14 giorni, con i filtri delle regole."""
    out = []
    for s, df in c.fund.items():
        if s in ("BTCUSDT", "ETHUSDT"):
            continue
        j = c.sim.index(s)
        eq = (df.tasso * 8 / df.ore).to_numpy()
        ts = df.ts.to_numpy()
        fl = eq >= S
        ultimo = -10 ** 9
        for k in np.flatnonzero(fl[1:] & fl[:-1]) + 1:
            g = int(ts[k]) // 86_400_000 - c.t0
            if g - ultimo < DISTANZA:
                continue
            ultimo = g                                  # il primo evento della finestra la apre, anche se poi non si puo' fare
            e = g + 1
            if (0 <= g < c.T - 1 and c.primo[j] <= g - ESISTE and c.V[g, j] > 0 and e + GIORNI <= c.T
                    and np.isfinite(c.pan["open"][e, j]) and np.isfinite(c.pan["open"][e, c.jb])):
                out.append((s, g))
    return out


def operazione(c: Ctx, s: str, e: int) -> dict:
    """Short la moneta e long il Bitcoin dall'apertura del giorno e (indice pannello); uscita a +30% (massimo orario) o a 7 giorni."""
    j, jb, O = c.sim.index(s), c.jb, c.pan["open"]
    p0, b0 = float(O[e, j]), float(O[e, jb])
    h0 = (c.t0 + e) * 24
    liv = p0 * (1 + STOP)
    uscita_stop, p1, b1, h_us = False, None, None, None
    oc, ob = c.ore(s), c.ore("BTCUSDT")
    daily = False
    if oc is not None and ob is not None:
        idx, o, h, cl = oc
        a, z = np.searchsorted(idx, h0), np.searchsorted(idx, h0 + 24 * GIORNI)
        if z - a < 24 * GIORNI:
            daily = True                                # ore mancanti nella finestra: si ripiega sul massimo giornaliero
        else:
            hit = np.flatnonzero(h[a:z] >= liv)
            if len(hit):
                k = a + int(hit[0])
                h_us, uscita_stop = int(idx[k]), True
                p1 = max(liv, float(o[k]))
                ib = np.searchsorted(ob[0], h_us)
                b1 = float(ob[3][ib]) if ib < len(ob[0]) and ob[0][ib] == h_us else float("nan")
                if not np.isfinite(b1):
                    daily = True
                    uscita_stop = False
    else:
        daily = True
    ripiego = daily
    if daily:
        H, C_ = c.pan["high"], c.pan["close"]
        uscita_stop, p1, b1 = False, None, None
        for d in range(e, e + GIORNI):
            if np.isfinite(H[d, j]) and H[d, j] >= liv:
                uscita_stop, p1, b1, h_us = True, max(liv, float(O[d, j])), float(C_[d, jb]), (c.t0 + d + 1) * 24 - 1
                break
    if uscita_stop:
        exit_ms = (h_us + 1) * 3_600_000
    else:
        x = e + GIORNI
        p1, b1 = vu._prezzo(O, c.pan["close"], x, j), vu._prezzo(O, c.pan["close"], x, jb)
        exit_ms = (c.t0 + x) * 86_400_000
    entry_ms = (c.t0 + e) * 86_400_000
    rc, rb = p1 / p0 - 1, b1 / b0 - 1
    fc, fb = c.somma_funding(s, entry_ms, exit_ms), c.somma_funding("BTCUSDT", entry_ms, exit_ms)
    costo = 2 * (c.costo[j] + c.costo[jb])
    prezzo, fund = rb - rc, fc - fb
    return {"netto": float(prezzo + fund - costo), "prezzo": float(prezzo), "funding": float(fund), "costo": float(costo),
            "stop": bool(uscita_stop), "ripiego_giornaliero": bool(ripiego), "durata_ore": float((exit_ms - entry_ms) / 3_600_000)}


def tabella(c: Ctx, ev: list, e4: dict) -> pd.DataFrame:
    righe = []
    for s, g in ev:
        e = g + 1
        r = operazione(c, s, e)
        r |= {"data": sc.data(g + c.t0), "giorno": g + c.t0, "annuncio": int((g + c.t0 + 3) // 7), "simbolo": s,
              "anche_E4": any(abs(g - x) <= 3 for x in e4.get(s, []))}
        righe.append(r)
    return pd.DataFrame(righe)


def eventi_e4(c: Ctx) -> list:
    out = []
    for s, df in c.fund.items():
        o, ts, r = df.ore.to_numpy(), df.ts.to_numpy(), df.tasso.to_numpy()
        for k in np.flatnonzero(o[1:] < o[:-1]):
            segno = np.sign(r[k + 1]) if r[k + 1] != 0 else np.sign(r[k])
            if segno > 0:
                out.append((s, int(ts[k + 1]), 1))
    return out


def lunedi(giorno: int) -> int:
    return int(giorno - ((giorno + 3) % 7))


def serie_settimane(df: pd.DataFrame, col_giorno: str, col: str = "netto") -> pd.Series:
    """La serie settimanale (indice = lunedi' in giorni dall'epoca) in frazione del conto: QUOTA per operazione, nella settimana dell'ingresso."""
    ingresso = df[col_giorno].to_numpy() + 1
    s = pd.Series(df[col].to_numpy() * QUOTA, index=[lunedi(int(x)) for x in ingresso]).groupby(level=0).sum()
    # l'ultima settimana intera finisce al piu' il 31 dicembre 2024 (lunedi' + 6)
    ultimo = max(m for m in range(lunedi(vault.GIORNO_FINE) - 14, lunedi(vault.GIORNO_FINE) + 1, 7) if m + 6 <= vault.GIORNO_FINE)
    primo = lunedi(sc.giorno(2020, 1, 6))
    tutte = pd.Index(range(primo, ultimo + 1, 7))
    return s.reindex(tutte, fill_value=0.0).rename("netto")


def numeri(x: pd.Series) -> dict:
    v = x.to_numpy(float)
    sd = v.std(ddof=1)
    eq = np.cumprod(1 + v)
    return {"settimane": int(len(v)), "annuo": float(v.mean() * 52), "sharpe52": float(v.mean() / sd * np.sqrt(52)) if sd > 0 else 0.0,
            "discesa_max": float((eq / np.maximum.accumulate(eq) - 1).min())}


def g1_settimane(log=print) -> pd.Series | None:
    """G1 (PRIMA.md) con il pannello di sviluppo, dal 4 gennaio 2021, per settimane intere fino al 31 dicembre 2024."""
    try:
        from research.programma6 import cinquantaseiesima as cs
        from research.programma6 import ottava as ot
        from research.programma6 import ventiquattresima as vq
        from research.programma7 import prima as pr
        pan = vault.pannello_sviluppo()
        ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
        giorni = np.arange(se.INIZIO, vault.GIORNO_FINE + 1, dtype=np.int64)
        idx = giorni - pan["t0"]
        lun = pr.lunedi_del_giorno(giorni)
        ok = np.isin(lun, ps["lunedi"])
        giorni, idx = giorni[ok], idx[ok]
        Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
        sig = ot.sigma_30(pan, idx)
        W = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
        R, F = sc.rendimenti(pan)[idx], np.nan_to_num(pan["funding"][idx])
        costo = sc.costi_moneta(pan["simboli"])
        d = te.conto(W, R, F, costo)
        spese, _, _, _ = cs.spese_a_limite(W, R, giorni, pan["simboli"], costo)
        d["spese"] = spese
        d["netto"] = d["lordo"] - d["spese"] - d["funding"]
        sett = pr.per_settimana(d, giorni)["netto"]
        return sett[sett.index + 6 <= vault.GIORNO_FINE]
    except Exception as ex:  # noqa: BLE001
        log(f"[198] G1 non calcolabile: {type(ex).__name__}: {ex}")
        return None


def controllo(c: Ctx, df: pd.DataFrame, osservata: float) -> dict:
    """Stessa moneta in giorni a caso (stesse regole di ingresso, non entro 14 giorni da un evento vero); seme fisso."""
    rng = np.random.default_rng(SEME)
    cand = {}
    for s in df.simbolo.unique():
        j = c.sim.index(s)
        veri = df[df.simbolo == s].giorno.to_numpy() - c.t0
        buoni = [g for g in range(0, c.T - 1) if c.primo[j] <= g - ESISTE and c.V[g, j] > 0 and g + 1 + GIORNI <= c.T
                 and np.isfinite(c.pan["open"][g + 1, j]) and np.isfinite(c.pan["open"][g + 1, c.jb])
                 and not (np.abs(veri - g) < DISTANZA).any()]
        cand[s] = np.array(buoni)
    medie = []
    for _ in range(N_CONTROLLO):
        v = []
        for s in df.simbolo:
            if len(cand[s]):
                g = int(rng.choice(cand[s]))
                v.append(operazione(c, s, g + 1)["netto"])
        medie.append(np.mean(v))
    m = np.array(medie)
    return {"media": float(m.mean()), "p5": float(np.percentile(m, 5)), "p95": float(np.percentile(m, 95)),
            "quota_sopra_osservata": float((m >= osservata).mean()), "estrazioni": N_CONTROLLO}


def esame(df: pd.DataFrame) -> dict:
    d = df.sort_values("giorno")
    x = d["netto"]
    b = vu.bootstrap_annunci(d, "netto", n=N_BOOT, seme=SEME)
    meta = len(d) // 2
    tot = float(x.sum())
    e = {"eventi": int(len(d)), "settimane": b["annunci"], "media": b["media"], "basso": b["basso"], "alto": b["alto"], "p": b["p"],
         "prima_meta": float(x.iloc[:meta].mean()), "seconda_meta": float(x.iloc[meta:].mean()),
         "senza_5_migliori": float(x.sort_values(ascending=False).iloc[5:].mean()), "vinti": float((x > 0).mean()),
         "mediana": float(x.median()), "peggiore": float(x.min()), "migliore": float(x.max()), "stop": int(d["stop"].sum()),
         "media_prezzo": float(d["prezzo"].mean()), "media_funding": float(d["funding"].mean()), "costo_medio": float(d["costo"].mean()),
         "durata_media_ore": float(d["durata_ore"].mean()),
         "peso_massimo_evento": (float(x.max() / tot) if tot > 0 else None),
         "evento_massimo": f"{d.loc[x.idxmax(), 'simbolo']} {d.loc[x.idxmax(), 'data']}",
         "per_anno": {a: {"eventi": int(len(g)), "media": float(g["netto"].mean())} for a, g in d.groupby(d["data"].str[:4])}}
    return e


def esegui(log=print) -> dict:
    c = Ctx()
    RIS.mkdir(exist_ok=True)
    ev4 = eventi_e4(c)
    e4 = {}
    for s, ms, _ in ev4:
        e4.setdefault(s, []).append(ms // 86_400_000 - c.t0)
    # E4 (prova 26) per la correlazione: stesse regole di quella prova, sul pannello di sviluppo
    t26 = v26.tabella(c.pan, ev4, -1)
    t26["giorno"] = pd.to_datetime(t26["data"]).map(lambda d: int(d.timestamp() // 86400))
    s_e4 = serie_settimane(t26, "giorno", "r7")
    g1 = g1_settimane(log)
    out = {"E4_eventi_sviluppo": int(len(t26))}
    for nome, S in VARIANTI.items():
        par = {"S_equivalente_8_ore": S, "uscita": "+30% massimo orario o 7 giorni", "distanza_giorni": DISTANZA, "quota_conto": QUOTA,
               "sviluppo_fino_al": "2024-12-31"}
        try:
            ev = eventi_fe(c, S)
            df = tabella(c, ev, e4)
            df.to_csv(RIS / f"eventi_{nome}.csv", index=False)
            vault.controlla_serie(df.set_index("giorno")["netto"], "giorni")
            nuovi = df[~df.anche_E4]
            r = {"tutti": esame(df), "non_E4": esame(nuovi) if len(nuovi) else None}
            r["E4_nei_FE"] = {"eventi": int(df.anche_E4.sum()), "media": float(df[df.anche_E4]["netto"].mean()) if df.anche_E4.any() else None}
            r["eventi_per_anno"] = {a: int(n) for a, n in df.groupby(df["data"].str[:4]).size().items()}
            r["eventi_non_E4_per_anno"] = {a: int(n) for a, n in nuovi.groupby(nuovi["data"].str[:4]).size().items()}
            r["cancello_0"] = {"non_E4": int(len(nuovi)), "minimo": 60, "superato": bool(len(nuovi) >= 60)}
            sett = serie_settimane(nuovi, "giorno")
            vault.controlla_serie(sett, "settimane")
            sett.to_frame().to_csv(RIS / f"settimane_{nome}.csv.gz")
            r["serie_non_E4"] = numeri(sett)
            anni = (vault.GIORNO_FINE - sc.giorno(2020, 1, 1) + 1) / 365.25
            r["guadagno_anno_su_1000_USDT"] = float(nuovi["netto"].sum() * QUOTA * 1000 / anni)
            r["eventi_l_anno"] = float(len(nuovi) / anni)
            comuni = sett.index.intersection(g1.index) if g1 is not None else []
            r["correlazione_G1"] = float(np.corrcoef(sett[comuni], g1[comuni])[0, 1]) if g1 is not None and len(comuni) > 10 else None
            r["settimane_comuni_G1"] = int(len(comuni))
            ce = sett.index.intersection(s_e4.index)
            r["correlazione_E4"] = float(np.corrcoef(sett[ce], s_e4[ce])[0, 1]) if s_e4[ce].std() > 0 else None
            r["controllo_giorni_a_caso"] = controllo(c, nuovi, r["non_E4"]["media"])
            r["operazioni_con_ripiego_giornaliero"] = int(nuovi["ripiego_giornaliero"].sum())
            q = r["non_E4"]
            r["condizioni"] = {"p_0_01": bool(q["p"] <= 0.01), "due_meta": bool(q["prima_meta"] > 0 and q["seconda_meta"] > 0),
                               "senza_5_migliori": bool(q["senza_5_migliori"] > 0),
                               "intervallo_ok": not (q["basso"] <= 0 and q["media"] < 0.02),
                               "peso_evento_massimo_ok": bool(q["peso_massimo_evento"] is None or q["peso_massimo_evento"] <= 0.25) if q["media"] > 0 else False,
                               "correlazione_G1_sotto_0_3": bool(r["correlazione_G1"] is not None and r["correlazione_G1"] < 0.3),
                               "almeno_60_non_E4": bool(len(nuovi) >= 60)}
            r["promettente"] = bool(all(r["condizioni"].values()))
            out[nome] = r
            registra(ID, nome, par, "eventi a 7 giorni (uscita +30% orario), settimane per il bootstrap", len(nuovi),
                     {"media": q["media"], "p": q["p"], "vinti": q["vinti"], "corr_G1": r["correlazione_G1"], "promettente": r["promettente"]},
                     "ok", note="giudizio sugli eventi non E4", seme=SEME)
            log(f"[198] {nome}: {len(nuovi)} eventi non E4, media {100 * q['media']:+.2f}%, p {q['p']:.4f}, promettente {r['promettente']}")
        except Exception as ex:  # noqa: BLE001
            registra(ID, nome, par, "eventi a 7 giorni", 0, {}, "errore", note=f"{type(ex).__name__}: {ex}"[:300], seme=SEME)
            raise
    (RIS / "esame.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return out


if __name__ == "__main__":
    esegui(log=lambda x: print(x, flush=True))
    print("198 FINITA", flush=True)
