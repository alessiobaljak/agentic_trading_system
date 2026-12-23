"""Prova 295 (DUECENTONOVANTACINQUESIMA.md, regole 12d4f93, ambiguità chiuse in 7b2ac5b): comprare nella giornata di forte rialzo.

Tre varianti (GF-A, GF-B, GF-C), periodo dal 4 gennaio 2021 al 29 dicembre 2024, dati solo con research/src/vault.py.
Uso (dalla radice del repo):  python3 -m research.programma7.duecentonovantacinquesima
"""
from __future__ import annotations

import json
import sys
import time
import traceback
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast, seconda as sc, terza as te
from research.programma7 import prima as pr
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import anni_neg, comp, disc, riferimento_g1, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentonovantacinquesima"
ID = "duecentonovantacinquesima"
SEME, SEME_224, GIRI_224, ESTRAZIONI = 295, 224, 200, 1000
K, FIN, PANIERE, MIN_MONETE, MIN_GIORNI = 1.5, 30, 20, 15, 25
TAKER = 0.0005
PRIMO, ULTIMO = sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 29)
D0 = PRIMO - FIN                              # primo giorno caricato
ND = vault.GIORNO_FINE - D0 + 1               # fino al 31 dicembre 2024
LUNEDI = np.arange(PRIMO, ULTIMO + 1, 7)
NG = ULTIMO - PRIMO + 1
VARIANTI = ("GF-A", "GF-B", "GF-C")


def anno(g: int) -> int:
    return pd.Timestamp(int(g) * 86400, unit="s").year


class Dati:
    def __init__(self):
        pan = vault.pannello_sviluppo()
        self.pan, self.sim, self.t0 = pan, pan["simboli"], int(pan["t0"])
        ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
        giorni = np.arange(D0, ULTIMO + 1)
        Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
        self.paniere = {}
        for k, g in enumerate(giorni):
            i = g - self.t0
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                vm = np.nan_to_num(np.nanmean(pan["quote_volume"][i - FIN:i], axis=0))
            c = np.flatnonzero(Ud[k])
            self.paniere[int(g)] = [int(j) for j in c[np.argsort(-vm[c], kind="stable")][:PANIERE]]
        self.jb, self.je = self.sim.index("BTCUSDT"), self.sim.index("ETHUSDT")
        idx = np.arange(D0 * 24, (D0 + ND) * 24)
        self.O, self.C, self.CF, self.F, self.costo = {}, {}, {}, {}, {}
        for j in sorted({j for v in self.paniere.values() for j in v} | {self.jb, self.je}):
            s = self.sim[j]
            o = vault.ore_sviluppo(s)
            a = o[["open", "close"]].reindex(idx).to_numpy(float) if len(o) else np.full((len(idx), 2), np.nan)
            self.O[j], self.C[j] = a[:, 0], a[:, 1]
            self.CF[j] = pd.Series(a[:, 1]).ffill().to_numpy()
            base, dal, al = sc.simbolo_base(s, pan.get("rilanci"))
            f = sc._regolamenti(base, False)[0]
            m = (f["ts"].to_numpy(np.int64) + 30_000) // 60_000
            ok = m < (vault.GIORNO_FINE + 1) * 1440          # niente funding del periodo chiuso
            if dal is not None:
                ok &= m >= dal * 1440
            if al is not None:
                ok &= m < al * 1440
            ordine = np.argsort(m[ok], kind="stable")
            self.F[j] = (m[ok][ordine], f["tasso"].to_numpy(float)[ok][ordine])
            self.costo[j] = TAKER + float(sc.m5.scarto(s))

    def percorso(self, g: int, j: int):
        """Rendimento dall'apertura delle 00:00 a ogni chiusura oraria del giorno (chiusure mancanti = ultima vista del giorno)."""
        k = (g - D0) * 24
        o0 = self.O[j][k]
        c = self.C[j][k:k + 24]
        if not np.isfinite(o0) or not np.isfinite(c).any():
            return None
        return pd.Series(c).ffill().fillna(o0).to_numpy() / o0 - 1

    def prezzo(self, j: int, ora: int) -> float:
        """Apertura dell'ora (ora assoluta); se manca, l'ultima chiusura prima."""
        k = ora - D0 * 24
        p = self.O[j][k]
        return float(p) if np.isfinite(p) else float(self.CF[j][k - 1])


def segnali(d: Dati) -> dict:
    """Per 'BTC', 'ETH', 'paniere': {giorno: prima ora sopra la soglia (0..23) o None} per i soli giorni con la soglia."""
    giorni = np.arange(D0, ULTIMO + 1)
    out = {}
    for nome in ("BTC", "ETH", "paniere"):
        P = []
        for g in giorni:
            if nome == "paniere":
                v = [x for x in (d.percorso(int(g), j) for j in d.paniere[int(g)]) if x is not None]
                P.append(np.mean(v, axis=0) if len(v) >= MIN_MONETE else None)
            else:
                P.append(d.percorso(int(g), d.jb if nome == "BTC" else d.je))
        r = np.array([np.nan if p is None else p[23] for p in P])
        s = {}
        for k in range(FIN, len(giorni)):
            prima = r[k - FIN:k]
            prima = prima[np.isfinite(prima)]
            if P[k] is None or len(prima) < MIN_GIORNI:
                continue
            sopra = np.flatnonzero(P[k] > prima.mean() + K * prima.std(ddof=1))
            s[int(giorni[k])] = int(sopra[0]) if len(sopra) else None
        out[nome] = s
    return out


def gamba(d: Dati, monete: list, g: int, h: int, dur: int):
    """Posizione su ``monete`` (pesi uguali, nozionale 1): entrata all'apertura dell'ora h+1 del giorno g, uscita alle 00:00 di g+dur.
    Ritorna None se nessuna moneta ha il prezzo d'entrata."""
    ora_in, ora_out = g * 24 + h + 1, (g + dur) * 24
    k = ora_in - D0 * 24
    vive = [j for j in monete if np.isfinite(d.O[j][k])]
    if not vive:
        return None
    n = ora_out - ora_in
    lordo, fund = np.zeros(n), np.zeros(n)          # valori alla chiusura di ogni ora tenuta
    costo_in = costo_out = lordo_fin = 0.0
    w = 1 / len(vive)
    for j in vive:
        p0 = float(d.O[j][k])
        px = d.prezzo(j, ora_out)
        lordo += w * (np.nan_to_num(d.CF[j][k:k + n], nan=p0) / p0 - 1)
        lordo_fin += w * (px / p0 - 1)
        costo_in += w * d.costo[j]
        costo_out += w * d.costo[j] * px / p0
        m, t = d.F[j]
        a, b = np.searchsorted(m, ora_in * 60, "right"), np.searchsorted(m, ora_out * 60, "right")
        for q in range(a, b):
            pos = int(-(-m[q] // 60)) - 1 - ora_in          # l'ora alla cui fine (o dentro la quale) cade il regolamento
            fund[pos:] += w * t[q] * d.prezzo(j, int(m[q] // 60)) / p0
    lordo[-1] = lordo_fin
    return {"g": g, "h": h, "dur": dur, "ora_in": ora_in, "lordo_h": lordo, "fund_h": fund, "costo_in": costo_in, "costo_out": costo_out,
            "lordo": lordo_fin, "funding": float(fund[-1]), "spese": costo_in + costo_out,
            "netto": lordo_fin - costo_in - costo_out - float(fund[-1]), "monete": len(vive), "scelte": len(monete)}


def eventi(d: Dati, seg: dict) -> dict:
    validi = {n: {g: h for g, h in s.items() if h is not None and h <= 22 and PRIMO <= g <= ULTIMO} for n, s in seg.items()}
    ev = {}
    ev["GF-A"] = []
    for nome, j in (("BTC", d.jb), ("ETH", d.je)):
        for g, h in sorted(validi[nome].items()):
            e = gamba(d, [j], g, h, 1)
            ev["GF-A"].append(e | {"chi": nome, "peso": 0.5})
    ev["GF-B"] = [gamba(d, d.paniere[g], g, h, 1) | {"chi": "paniere", "peso": 1.0} for g, h in sorted(validi["paniere"].items())]
    pos, fine = [], -1
    for g, h in sorted(validi["paniere"].items()):
        if g < fine:
            fine = g + 2
            pos[-1][2] = fine - pos[-1][0]
        else:
            fine = g + 2
            pos.append([g, h, 2])
    ev["GF-C"] = [gamba(d, d.paniere[g], g, h, dur) | {"chi": "paniere", "peso": 1.0} for g, h, dur in pos]
    giorni_segnale = {"GF-A": len(set(validi["BTC"]) | set(validi["ETH"])), "GF-B": len(validi["paniere"]), "GF-C": len(validi["paniere"])}
    return ev, giorni_segnale


def conto(lista: list, leva: float = 1.0) -> dict:
    """Conto ora per ora dal 4 gennaio 2021; quantità fisse dall'entrata all'uscita, nozionale = leva x peso x conto alle 00:00."""
    nh = (NG + 3) * 24
    per_giorno = {}
    for e in lista:
        per_giorno.setdefault(e["g"], []).append(e)
    H = np.full(nh, np.nan)
    E, fino, spese, fund = 1.0, PRIMO, 0.0, 0.0
    spese_giorno = []
    for g in sorted(per_giorno):
        gruppo = per_giorno[g]
        assert g >= fino, "posizioni sovrapposte"
        dur = max(e["dur"] for e in gruppo)
        a, b = (fino - PRIMO) * 24, (g - PRIMO) * 24
        H[a:b] = E
        v = np.full(dur * 24, E)
        for e in gruppo:
            i = e["h"] + 1
            x = leva * e["peso"]
            val = x * (e["lordo_h"] - e["costo_in"] - e["fund_h"])
            val[-1] -= x * e["costo_out"]
            v[i:i + len(val)] += E * val
            v[i + len(val):] += E * val[-1]
            spese_giorno.append(x * E * e["spese"])
            spese += x * e["spese"]
            fund += x * e["funding"]
        H[b:b + dur * 24] = v
        E, fino = float(v[-1]), g + dur
    H[(fino - PRIMO) * 24:] = E
    Eg = H[23::24][:NG].copy()
    coda = float(H[-1] / Eg[-1] - 1) if len(H) else 0.0
    if coda != 0:                                   # uscita di una posizione GF-C oltre il 29 dicembre: nell'ultimo giorno
        Eg[-1] = H[-1]
    r = Eg / np.concatenate([[1.0], Eg[:-1]]) - 1
    Hv = np.concatenate([[1.0], H])
    return {"r": pd.Series(r, index=np.arange(PRIMO, ULTIMO + 1)), "E": Eg, "coda": coda, "spese": spese, "funding": fund,
            "discesa_oraria": float((Hv / np.maximum.accumulate(Hv) - 1).min()), "minimo_orario": float(Hv.min()),
            "ore_dentro": int(sum(len(e["lordo_h"]) * e["peso"] for e in lista))}


def settimane_di(r: pd.Series) -> pd.Series:
    return (1 + r).groupby(ast._lunedi(r.index)).prod() - 1


def a_caso(d: Dati, v: str, lista: list, seg: dict, alla_lettera: bool) -> dict:
    """Giorni a caso dello stesso anno, stessa ora d'entrata e durata. ``alla_lettera``: nessun segnale in tutto il giorno."""
    rng = np.random.default_rng(SEME)
    cache = {}

    def netto(chi, g, h, dur):
        k = (chi, g, h, dur)
        if k not in cache:
            monete = d.paniere[g] if chi == "paniere" else [d.jb if chi == "BTC" else d.je]
            e = gamba(d, monete, g, h, dur)
            cache[k] = None if e is None else e["netto"]
        return cache[k]

    def libero(chi, g, h):
        s = seg[chi]
        if g not in s:
            return False
        return s[g] is None if alla_lettera else (s[g] is None or s[g] > h)

    gruppi = {}                                      # GF-A: un solo giorno estratto per giorno di calendario
    for e in lista:
        gruppi.setdefault(e["g"], []).append(e)
    fine_max = ULTIMO + (2 if v == "GF-C" else 1)
    somme = np.zeros(ESTRAZIONI)
    n_amm = []
    for g, gr in sorted(gruppi.items()):
        ore = {e["chi"]: e["h"] for e in gr}
        if v == "GF-A":
            hmax = max(ore.values())
            controlli = {c: ore.get(c, hmax) for c in ("BTC", "ETH")}
        else:
            controlli = dict(ore)
        amm = [x for x in range(PRIMO, ULTIMO + 1) if anno(x) == anno(g) and x != g and x + gr[0]["dur"] <= fine_max
               and all(libero(c, x, h) for c, h in controlli.items()) and all(netto(e["chi"], x, e["h"], e["dur"]) is not None for e in gr)]
        n_amm.append(len(amm))
        scelti = rng.integers(0, len(amm), ESTRAZIONI)
        for e in gr:
            val = np.array([netto(e["chi"], x, e["h"], e["dur"]) for x in amm])
            somme += val[scelti]
    medie = somme / len(lista)
    vero = float(np.mean([e["netto"] for e in lista]))
    return {"vero": vero, "media_caso": float(medie.mean()), "p95": float(np.percentile(medie, 95)),
            "percentile_del_vero": float((medie < vero).mean() * 100), "passa": bool(vero > np.percentile(medie, 95)),
            "giorni_ammessi_minimo": int(min(n_amm))}


def base_settimane(percorso: Path) -> pd.Series:
    x = pd.read_csv(percorso)
    s = pd.Series(x["rendimento"].to_numpy(float), index=x["giorno"].to_numpy(np.int64))
    vault.controlla_serie(s)
    return settimane_di(s).reindex(LUNEDI)


def compagna(c: pd.Series, b: pd.Series, q: pd.Series) -> dict:
    """I cinque criteri della prova 224, senza modifiche."""
    assert not b.isna().any() and not c.isna().any()
    rif = riferimento_g1(b, q)
    m = 0.8 * b + 0.2 * c
    sb, sm, sr = sharpe(b), sharpe(m), sharpe(rif)
    rng = np.random.default_rng(SEME_224)
    gains = np.array([sharpe(0.8 * b.to_numpy() + 0.2 * rng.permutation(c.to_numpy())) - sb for _ in range(GIRI_224)])
    p95 = float(np.percentile(gains, 95))
    m73 = 0.7 * b + 0.3 * c
    r = {"correlazione": float(np.corrcoef(b, c)[0, 1]), "sharpe_base": sb, "sharpe_miscela": sm, "sharpe_rif_btc": sr,
         "composto_base": comp(b), "composto_miscela": comp(m), "composto_rif_btc": comp(rif),
         "discesa_base": disc(b), "discesa_miscela": disc(m), "discesa_rif_btc": disc(rif),
         "anni_neg_base": anni_neg(b), "anni_neg_miscela": anni_neg(m), "guadagno_sharpe": sm - sb, "p95_caso": p95,
         "c1_sharpe_piu_0_10": bool(sm - sb >= 0.10), "c2_discesa": bool(disc(m) >= disc(b)),
         "c3_anni_negativi": bool(anni_neg(m) <= anni_neg(b)), "c4_meglio_rif_btc": bool(sm > sr and disc(m) >= disc(rif)),
         "c5_contro_il_caso": bool(sm - sb > p95),
         "sensibilita_70_30": {"sharpe": sharpe(m73), "discesa": disc(m73), "composto": comp(m73)}}
    r["passa_scelta"] = bool(r["correlazione"] <= 0.5 and all(r[x] for x in (
        "c1_sharpe_piu_0_10", "c2_discesa", "c3_anni_negativi", "c4_meglio_rif_btc", "c5_contro_il_caso")))
    return r


def main() -> int:
    t_inizio = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    d = Dati()
    seg = segnali(d)
    ev, giorni_segnale = eventi(d, seg)
    basi = {"F5": base_settimane(QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz"),
            "F5T": base_settimane(QUI / "risultati_duecentottantanovesima" / "confronto_T1s_F5.csv.gz")}
    q = quota(d.pan, pd.Index(LUNEDI), False)
    j = d.jb
    btc = pd.Series([d.pan["open"][x + 7 - d.t0, j] / d.pan["open"][x - d.t0, j] - 1 for x in LUNEDI], index=LUNEDI)
    ris, serie = {}, {}
    for v in VARIANTI:
        lista = ev[v]
        c = conto(lista)
        r, w = c["r"], settimane_di(c["r"]).reindex(LUNEDI)
        vault.controlla_serie(r)
        vault.controlla_serie(w, "settimane")
        pd.DataFrame({"giorno": r.index, "rendimento": r.to_numpy(), "capitale_fine_giorno": c["E"]}).to_csv(RIS / f"giorni_{v}.csv.gz", index=False)
        serie[f"295 {v}"] = w
        pd.DataFrame([{k: e[k] for k in ("chi", "g", "h", "dur", "monete", "scelte", "lordo", "spese", "funding", "netto")} |
                      {"data": sc.data(e["g"]), "ora_entrata": e["h"] + 1} for e in lista]).to_csv(RIS / f"elenco_eventi_{v}.csv", index=False)
        per_anno = {}
        for a in range(2021, 2025):
            x = [e for e in lista if anno(e["g"]) == a]
            per_anno[a] = {"eventi": len(x), "lorda": float(np.mean([e["lordo"] for e in x])), "netta": float(np.mean([e["netto"] for e in x]))}
        migliori = sorted(range(len(lista)), key=lambda i: -lista[i]["netto"])[:5]
        senza = conto([e for i, e in enumerate(lista) if i not in migliori])
        tre = conto(lista, 3.0)
        pd.DataFrame({"giorno": tre["r"].index, "rendimento": tre["r"].to_numpy(), "capitale_fine_giorno": tre["E"]}).to_csv(RIS / f"descrittivo_300_{v}.csv.gz", index=False)
        su, giu = btc > 0.05, btc < -0.05
        sd = r.std(ddof=1)
        ris[v] = {
            "giorni_di_segnale": giorni_segnale[v], "cancello0": giorni_segnale[v] >= 40, "eventi": len(lista),
            "ora_entrata_media": float(np.mean([e["h"] + 1 for e in lista])), "durata_media_giorni": float(np.mean([e["dur"] for e in lista])),
            "media_lorda": float(np.mean([e["lordo"] for e in lista])), "media_netta": float(np.mean([e["netto"] for e in lista])),
            "media_funding": float(np.mean([e["funding"] for e in lista])), "media_spese": float(np.mean([e["spese"] for e in lista])),
            "per_anno": per_anno, "composto": comp(r), "per_anno_composto_settimane": ast.per_anno_composto(w),
            "sharpe_52": sharpe(w), "sharpe_365": float(r.mean() / sd * np.sqrt(365)), "discesa_oraria": c["discesa_oraria"],
            "discesa_giornaliera": disc(r), "discesa_settimanale": disc(w), "spese_annue": c["spese"] / 4, "funding_annuo": c["funding"] / 4,
            "quota_tempo_dentro": c["ore_dentro"] / (NG * 24), "uscita_oltre_il_29_dicembre": c["coda"],
            "senza_5_migliori": {"composto": comp(senza["r"]), "sharpe_52": sharpe(settimane_di(senza["r"])),
                                 "media_netta": float(np.mean([e["netto"] for i, e in enumerate(lista) if i not in migliori]))},
            "btc_su": {"settimane": int(su.sum()), "media": float(w[su].mean())},
            "btc_giu": {"settimane": int(giu.sum()), "media": float(w[giu].mean())},
            "correlazioni": {"F5": float(np.corrcoef(w, basi["F5"])[0, 1]), "F5T": float(np.corrcoef(w, basi["F5T"])[0, 1]),
                             "Bitcoin": float(np.corrcoef(w, btc)[0, 1])},
            "al_300": {"composto": comp(tre["r"]), "sharpe_52": sharpe(settimane_di(tre["r"])), "discesa_oraria": tre["discesa_oraria"],
                       "minimo_orario_del_conto": tre["minimo_orario"], "per_anno": ast.per_anno_composto(settimane_di(tre["r"]))},
            "caso": a_caso(d, v, lista, seg, False), "caso_alla_lettera": a_caso(d, v, lista, seg, True),
            "compagne": {nb: compagna(w, b, q) for nb, b in basi.items()},
            "monete_non_comprate": int(sum(e["scelte"] - e["monete"] for e in lista)),
        }
        print(f"[{v}] {time.time() - t_inizio:.0f}s", file=sys.stderr, flush=True)
    ex = ast.esame(serie, list(serie))
    for v in VARIANTI:
        cand = ex["candidate"][f"295 {v}"]
        e = cand["in_vigore"]
        ris[v]["esame"] = {k: e[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "per_anno", "ogni_anno_positivo")}
        ris[v]["esame"]["non_ufficiale_regola_prima"] = cand["non_ufficiali"]["regola_fino_al_27_novembre"]["esito"]
        ris[v]["esame"]["famiglia"] = cand["gruppo"]
    basi_info = {nb: {"composto": comp(b), "sharpe_52": sharpe(b), "discesa": disc(b)} for nb, b in basi.items()}
    (RIS / "esame.json").write_text(json.dumps({k: ex[k] for k in ("in_vigore", "candidate")}, indent=1, default=str))
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "seme": SEME, "basi": basi_info, "varianti": ris}, indent=1,
                                                   default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    for v in VARIANTI:
        x = ris[v]
        passa_sola = x["esame"]["esito"] == "PROMETTENTE" and x["caso"]["passa"]
        comp_si = [nb for nb, r in x["compagne"].items() if r["passa_scelta"] and x["caso"]["passa"]]
        esito = "PROMETTENTE" if passa_sola else (f"compagna di {' e '.join(comp_si)}" if comp_si else "non passa")
        prove.registra(ID, v, {"variante": v, "k": K, "finestra": FIN, "paniere": PANIERE, "periodo": "2021-01-04..2024-12-29", "leva": 1},
                       "giornaliera con candele a 1 ora", x["eventi"],
                       json.loads(json.dumps({k: x[k] for k in ("composto", "sharpe_52", "discesa_oraria", "media_netta", "media_lorda")} |
                                             {"probabilita": x["esame"]["probabilita"], "t": x["esame"]["t"], "caso_percentile": x["caso"]["percentile_del_vero"],
                                              "caso_percentile_lettera": x["caso_alla_lettera"]["percentile_del_vero"]},
                                             default=lambda o: o.item())),
                       esito, note="commit = regole chiuse; codice della prova non ancora committato", seme=SEME, commit=cm)
        print(f"{v}: ev {x['eventi']} netta {100 * x['media_netta']:+.2f}% comp {100 * x['composto']:+.1f}% sh {x['sharpe_52']:.2f} disc {100 * x['discesa_oraria']:.1f}% "
              f"caso {x['caso']['percentile_del_vero']:.1f}/{x['caso_alla_lettera']['percentile_del_vero']:.1f} esame {x['esame']['probabilita']:.2f} t {x['esame']['t']:.2f} -> {esito}")
    print(f"tempo {time.time() - t_inizio:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        for v in VARIANTI:
            prove.registra(ID, v, {"variante": v}, "giornaliera con candele a 1 ora", 0, {}, "errore",
                           note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
