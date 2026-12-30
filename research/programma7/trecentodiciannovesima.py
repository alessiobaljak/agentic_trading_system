"""Prova 319 (regole TRECENTODICIANNOVESIMA.md, con «Chiuso prima del calcolo»): ordine d'acquisto a scatto sul massimo di sempre.
Solo periodo di sviluppo (2021-2024). Le candele a pronti le ha scaricate `trecentodiciannovesima_scarico.py`: qui non si scarica niente.
Uso: python3 -W ignore -m research.programma7.trecentodiciannovesima --cancello            (solo conteggi, nessun rendimento)
     python3 -W ignore -m research.programma7.trecentodiciannovesima [--registra]          (cancello, poi il calcolo)
"""
import hashlib
import json
import re
import sys
import warnings
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella, seconda as sc
from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305
from research.programma7.duecentocinquesima import quota
from research.programma7.trecentodiciannovesima_scarico import DATI, ELENCO
from research.src import prove, vault

warnings.simplefilter("ignore", RuntimeWarning)
QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentodiciannovesima"
ID = "trecentodiciannovesima"
P257, P289 = QUI / "risultati_duecentocinquantasettesima", QUI / "risultati_duecentottantanovesima"
BASI = {"F5": P257 / "base_F5.csv.gz", "F5T": P289 / "confronto_T1s_F5.csv.gz", "G1": P257 / "base_G1.csv.gz"}
ESCLUSE = {"BTCDOMUSDT", "DEFIUSDT", "USDCUSDT", "BUSDUSDT", "TUSDUSDT", "FDUSDUSDT", "USDPUSDT"}
G0, G1 = sc.giorno(2021, 1, 1), sc.giorno(2024, 12, 31)
NG = G1 - G0 + 1
NH = NG * 24
H0 = G0 * 24
ANNI = (2021, 2022, 2023, 2024)
ANNO = np.array([int(sc.data(G0 + i)[:4]) for i in range(NG)])
TAKER, CAPITALE, QUOTA, TETTO_MINIMO, POSTI = 0.0005, 1000.0, 0.10, 0.20, 10
VARIANTI = {"A": {"uscita": "trascinata 3s", "giorni": 30}, "B": {"uscita": "fissa entrata x (1-3s)", "giorni": 7},
            "C": {"uscita": "fissa P x (1-s)", "giorni": 30}}
ATTESI = {"scatti": (124, 1, 6, 29), "con_pronti": (124, 0, 4, 15), "settimane": (33, 1, 5, 18), "riferimento": (114, 50, 155, 123),
          "monete": 88, "giorni": 116, "massimo_in_un_giorno": 6}


class Dati:
    def __init__(self):
        p = vault.pannello_sviluppo()
        self.pan, self.t0 = p, int(p["t0"])
        self.H, self.C, self.V = p["high"], p["close"], p["quote_volume"]
        self.sim = list(p["simboli"])
        self.base = [sc.simbolo_base(s, p["rilanci"]) for s in self.sim]
        n, m = self.C.shape
        assert self.t0 + n - 1 == G1
        med = pd.DataFrame(np.where(self.V > 0, self.V, np.nan)).rolling(30, min_periods=30).median().shift(1).to_numpy()
        fuori = np.array([b[0] in ESCLUSE for b in self.base])
        self.med, self.U = med, np.zeros((n, m), bool)
        for t in range(G0 - self.t0, n):
            c = np.flatnonzero(np.isfinite(med[t]) & ~fuori)
            self.U[t, c[np.argsort(-med[t, c], kind="stable")][:100]] = True
        self.col = [int(j) for j in np.flatnonzero(self.U.any(0))]
        fin = np.isfinite(self.C)
        self.primo = fin.argmax(0) + self.t0
        self.ultimo = np.array([self.t0 + (np.flatnonzero(self.V[:, j] > 0).max() if (self.V[:, j] > 0).any() else 0) for j in range(m)])
        # candele orarie sulla griglia 2021-2024
        self.ore = {}
        for j in self.col:
            nome, (b, dal, al) = self.sim[j], self.base[j]
            x = np.full((4, NH), np.nan)
            o = vault.ore_sviluppo(b)
            if len(o):
                o = o.dropna()
                h = o.index.to_numpy(np.int64)
                k = (h >= H0) & (h < H0 + NH) & (h // 24 <= self.ultimo[j])
                if dal is not None:
                    k &= h // 24 >= dal
                if al is not None:
                    k &= h // 24 < al
                x[:, h[k] - H0] = o[["open", "high", "low", "close"]].to_numpy(float)[k].T
            self.ore[j] = x
        # candele a pronti
        elenco = json.loads(ELENCO.read_text())
        self.coppie = elenco["coppie"]
        self._file = {}

    def file_pronti(self, c: str) -> pd.DataFrame:
        if c not in self._file:
            f = DATI / f"{c}.csv"
            assert hashlib.sha256(f.read_bytes()).hexdigest() == self.coppie[c]["sha256"], f"impronta diversa: {c}"
            x = pd.read_csv(f)
            assert x.giorno.max() <= G1
            self._file[c] = x
        return self._file[c]

    def pronti(self, j: int, filtrati: bool):
        """(giorni, massimi) a pronti prima del primo giorno del perpetuo, e il motivo se scartati."""
        nome = self.sim[j]
        b, dal, al = self.base[j]
        rilancio = self.pan["rilanci"].get(b)
        if ("_prima_del_" in nome or nome in self.pan["rilanci"]) and not (filtrati and rilancio and rilancio >= "2025"):
            return None, "rilancio"
        senza = re.sub(r"^(1000000|1000|1M)(?=[A-Z])", "", b)
        fatt = {"1000000": 1e6, "1000": 1e3, "1M": 1e6}
        scelta = None
        for c in dict.fromkeys([b, senza]):
            if c in self.coppie:
                scelta = c
                break
        if scelta is None:
            return None, "nessuna coppia"
        k = 1.0 if scelta == b else fatt[re.match(r"^(1000000|1000|1M)", b).group(1)]
        x = self.file_pronti(scelta)
        g = x.giorno.to_numpy(np.int64)
        hi, cl, op = x.high.to_numpy(float) * k, x.close.to_numpy(float) * k, x.open.to_numpy(float) * k
        primo = int(self.primo[j])
        if not (g < primo).any():
            return None, "nessun giorno prima del perpetuo"
        inizio = 0
        if filtrati:
            perp = self.C[:, j]
            comuni = [i for i in range(len(g)) if g[i] >= primo and np.isfinite(perp[g[i] - self.t0])][:7]
            if not comuni:
                return None, "scartati: senza giorni in comune"
            r = float(np.median([cl[i] / perp[g[i] - self.t0] for i in comuni]))
            if not 0.9 <= r <= 1.1:
                return None, f"scartati: rapporto {r:.3g}"
            for i in range(1, comuni[0] + 1):
                if g[i] - g[i - 1] > 1 and not 1 / 3 <= op[i] / cl[i - 1] <= 3:
                    inizio = i
        m = (g < primo) & (np.arange(len(g)) >= inizio)
        if not m.any():
            return None, "scartati: tagliati tutti dal buco"
        return (g[m], hi[m]), ("tagliati al buco" if inizio else "usati")


def scatti(d: Dati, filtrati: bool, novanta: bool) -> list:
    """Tutti gli scatti (prima del limite dei posti): un dizionario per scatto, ordinati per ora e volume mediano."""
    out = []
    n = d.C.shape[0]
    for j in d.col:
        sp, _ = d.pronti(j, filtrati)
        fin = np.flatnonzero(np.isfinite(d.H[:, j]))
        g = fin + d.t0
        hi = d.H[fin, j]
        if sp is not None:
            g, hi = np.concatenate([sp[0], g]), np.concatenate([sp[1], hi])
        O, Hh = d.ore[j][0], d.ore[j][1]
        blocco = -10 ** 9
        for t in range(G0, G1 + 1):
            it = t - d.t0
            if it >= n or not d.U[it, j] or t - blocco <= 30:
                continue
            k = int(np.searchsorted(g, t))                      # candele fino a t-1
            if k < 180:
                continue
            ath = hi[:k].max()
            if novanta:
                a = int(np.searchsorted(g, t - 90))
                if a >= k:
                    continue
                P = hi[a:k].max()
                quando = g[a:k][hi[a:k] >= P].max()
                if P > 0.9 * ath:
                    continue
            else:
                P = ath
                quando = g[:k][hi[:k] >= P].max()
            if quando > t - 30:
                continue
            i = (t - G0) * 24
            sopra = np.flatnonzero(Hh[i:i + 24] > P)
            if not len(sopra):
                continue
            blocco = t
            C = d.C[max(0, it - 31):it, j]
            r = np.diff(np.log(C))
            r = r[np.isfinite(r)]
            h = i + int(sopra[0])
            out.append({"h": h, "t": t, "j": j, "P": float(P), "vol": float(d.med[it, j]), "moneta": d.sim[j],
                        "s": float(np.std(r, ddof=1)) if len(r) >= 20 else None, "apertura": float(O[h]),
                        "pronti": bool(sp is not None)})
    return sorted(out, key=lambda x: (x["h"], -x["vol"], x["moneta"]))


def conteggi(lista: list, rif: list) -> dict:
    a = lambda x: int(ANNO[x["t"] - G0])
    return {"scatti": tuple(sum(a(x) == y for x in lista) for y in ANNI),
            "con_pronti": tuple(sum(a(x) == y and x["pronti"] for x in lista) for y in ANNI),
            "settimane": tuple(len({(x["t"] + 3) // 7 for x in lista if a(x) == y}) for y in ANNI),
            "riferimento": tuple(sum(a(x) == y for x in rif) for y in ANNI),
            "monete": len({x["moneta"] for x in lista}), "giorni": len({x["t"] for x in lista}),
            "massimo_in_un_giorno": max(Counter(x["t"] for x in lista).values(), default=0)}


def cancello(c: dict) -> list:
    fuori = []
    for k, v in ATTESI.items():
        for i, (a, b) in enumerate(zip(np.atleast_1d(v), np.atleast_1d(c[k]))):
            if abs(int(a) - int(b)) > max(1.0, 0.01 * a):
                fuori.append(f"{k}[{i}] atteso {a} contato {b}")
    return fuori


def regolamenti(d: Dati, j: int) -> dict:
    """{ora della griglia: tasso}, solo archivio."""
    b, dal, al = d.base[j]
    a = sc._regolamenti(b, api=False)[0]
    h = np.round(a["ts"].to_numpy(np.int64) / 3_600_000).astype(np.int64)
    k = (h >= H0) & (h < H0 + NH)
    if dal is not None:
        k &= h // 24 >= dal
    if al is not None:
        k &= h // 24 < al
    out = {}
    for x, r in zip(h[k] - H0, a["tasso"].to_numpy(float)[k]):
        out[int(x)] = out.get(int(x), 0.0) + float(r)
    return out


def scarto_di(base: str) -> float:
    return 0.0001 if base in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002


def simula(d: Dati, lista: list, v: str, fondi: dict, ritardo: bool = False, severo: bool = False) -> dict:
    H_max = VARIANTI[v]["giorni"]
    ingressi, fine_ore = {}, {}
    for j in d.col:
        ok = np.flatnonzero(np.isfinite(d.ore[j][3]))
        fine_ore[j] = int(ok[-1]) if len(ok) else -1
    for x in lista:
        h = x["h"]
        if ritardo:
            dopo = np.flatnonzero(np.isfinite(d.ore[x["j"]][0][h + 1:]))
            if not len(dopo):
                continue
            h = h + 1 + int(dopo[0])
        ingressi.setdefault(h, []).append(x)
    cassa, pos, ops = CAPITALE, {}, []
    eq_prima, cancellati = CAPITALE, -1
    conta = Counter()
    E, peggio = np.zeros(NG), np.zeros(NG)
    voci = {k: np.zeros(NG) for k in ("spese", "funding")}
    esposizione, max_pos = 0.0, 0
    minimo_giorno = {}

    def chiudi(j, h, grezzo, tipo, stop=False):
        nonlocal cassa
        p = pos.pop(j)
        b = d.base[j][0]
        sl = 0.002 if severo and stop else scarto_di(b)
        prezzo = grezzo * (1 - sl)
        comm = TAKER * p["q"] * prezzo
        lordo = p["q"] * (grezzo - p["grezzo"])
        spese = p["spese"] + comm + p["q"] * (grezzo - prezzo)
        cassa += p["q"] * (prezzo - p["fill"]) - comm
        g = h // 24
        voci["spese"][g] += comm + p["q"] * (grezzo - prezzo)
        netto = lordo - spese - p["funding"]
        ops.append({"giorno_uscita": G0 + g, "moneta": d.sim[j], "entrata_ora": p["h"], "uscita_ora": h, "P": p["P"], "s": p["s"],
                    "prezzo_entrata": p["fill"], "prezzo_uscita": prezzo, "tipo": tipo, "nozionale": p["q"] * p["fill"],
                    "lordo": lordo, "spese": spese, "funding": p["funding"], "netto": netto, "sul_nozionale": netto / (p["q"] * p["fill"]),
                    "sul_capitale": netto / p["capitale"], "giorni": (h - p["h"]) / 24, "pronti": p["pronti"], "stessa_ora": h == p["h"],
                    "scatto_giorno": p["t"]})

    for h in range(NH):
        g, ora = h // 24, h % 24
        # funding e uscite all'apertura
        for j in list(pos):
            p = pos[j]
            O, Lo = d.ore[j][0, h], d.ore[j][2, h]
            if h > p["h"]:
                r = fondi[j].get(h)
                if r is not None:
                    paga = r * p["q"] * (O if np.isfinite(O) else p["ultimo"])
                    cassa -= paga
                    p["funding"] += paga
                    voci["funding"][g] += paga
                elif ora in (0, 8, 16):
                    conta["funding_mancanti"] += 1
            if ora == 0 and v == "A" and h > p["h"]:
                p["stop"] = max(p["fill"], p["massimo"]) * (1 - 3 * p["s"])
            if not np.isfinite(O):
                conta["ore_mancanti_in_posizione"] += 1
                continue
            if p["da_chiudere"]:
                chiudi(j, h, O, "stop", True)
            elif h >= p["scadenza"]:
                chiudi(j, h, O, "tempo")
            elif not ritardo and h > p["h"] and O <= p["stop"]:
                chiudi(j, h, O, "stop", True)
        if len(pos) >= POSTI:
            cancellati = g
        # scatti
        for x in ingressi.get(h, []):
            j = x["j"]
            giorno_ordine = x["t"] - G0
            if len(pos) >= POSTI or cancellati == giorno_ordine:
                conta["saltati_posti_pieni"] += 1
                continue
            if x["s"] is None:
                conta["saltati_senza_s"] += 1
                continue
            assert j not in pos
            b = d.base[j][0]
            cap = cassa + sum(q["q"] * (q["ultimo"] - q["fill"]) for q in pos.values())
            minimo = 100.0 if b == "BTCUSDT" else 20.0 if b == "ETHUSDT" else 5.0
            if cap <= 0 or minimo > TETTO_MINIMO * cap:
                conta["saltati_minimo"] += 1
                continue
            noz = max(QUOTA * cap, minimo)
            conta["al_minimo"] += int(noz > QUOTA * cap)
            O = d.ore[j][0, h]
            grezzo = O if ritardo else max(x["P"], O)
            sl = 0.002 if severo else scarto_di(b)
            fill = grezzo * (1 + sl)
            q = noz / fill
            comm = TAKER * noz
            cassa -= comm
            voci["spese"][g] += comm + q * (fill - grezzo)
            s = x["s"]
            stop = x["P"] * (1 - s) if v == "C" else fill * (1 - 3 * s)
            pos[j] = {"h": h, "q": q, "fill": fill, "grezzo": grezzo, "stop": stop, "massimo": fill, "s": s, "P": x["P"], "ultimo": fill,
                      "scadenza": (giorno_ordine + H_max) * 24 + (1 if ritardo else 0), "spese": comm + q * (fill - grezzo), "funding": 0.0,
                      "capitale": cap, "pronti": x["pronti"], "da_chiudere": False, "t": x["t"]}
            conta["entrate"] += 1
            if len(pos) >= POSTI:
                cancellati = giorno_ordine
        max_pos = max(max_pos, len(pos))
        # stop dentro l'ora, serie finite, fine periodo
        for j in list(pos):
            p = pos[j]
            O, Hi, Lo, Cl = d.ore[j][:, h]
            if np.isfinite(Cl):
                p["ultimo"] = Cl
                p["massimo"] = max(p["massimo"], Hi)
                if Lo <= p["stop"]:
                    if ritardo:
                        p["da_chiudere"] = True
                    else:
                        chiudi(j, h, p["stop"], "stop", True)
                        continue
            if h == NH - 1:
                conta["chiusure_fine_senza_ora"] += int(not np.isfinite(Cl))
                chiudi(j, h, p["ultimo"], "fine periodo")
            elif h >= fine_ore[j]:
                chiudi(j, h, p["ultimo"], "serie finita" if d.ultimo[j] < G1 else "ore finite")
        eq = cassa + sum(q["q"] * (q["ultimo"] - q["fill"]) for q in pos.values())
        if pos:
            esposizione = max(esposizione, sum(q["q"] * q["ultimo"] for q in pos.values()) / eq)
        if ora == 23:
            E[g] = eq
            w = cassa
            for j, p in pos.items():
                lo = d.ore[j][2, g * 24:g * 24 + 24]
                lo = lo[max(0, p["h"] - g * 24):]
                lo = lo[np.isfinite(lo)]
                w += p["q"] * ((lo.min() if len(lo) else p["ultimo"]) - p["fill"])
            peggio[g] = min(w, eq)
    assert not pos and abs(E[-1] - cassa) < 1e-6
    ret = E / np.concatenate([[CAPITALE], E[:-1]]) - 1
    netto_ops = sum(o["netto"] for o in ops)
    assert abs(netto_ops - (E[-1] - CAPITALE)) < 1e-6, (netto_ops, E[-1] - CAPITALE)
    # lordo per giorno a valore di mercato (netto + spese + funding), così i conti per anno tornano anche a cavallo d'anno
    voci["lordo"] = np.diff(np.concatenate([[CAPITALE], E])) + voci["spese"] + voci["funding"]
    giorni = np.arange(G0, G1 + 1)
    gs = pd.Series(ret, index=giorni)
    w = ((1 + gs).groupby(asticella._lunedi(giorni)).prod() - 1).reindex(d295.LUNEDI)
    assert len(w) == 208 and not w.isna().any()
    return {"ops": pd.DataFrame(ops), "E": E, "ret": gs, "w": w, "peggio": peggio, "voci": voci, "conta": dict(conta),
            "esposizione": float(esposizione), "max_posizioni": max_pos}


def discesa(E: np.ndarray, basso: np.ndarray | None = None) -> float:
    picco = np.maximum.accumulate(np.concatenate([[CAPITALE], E]))
    x = E if basso is None else basso
    return float(min(0.0, (x / picco[:-1] - 1).min()))


def per_operazione(o: pd.DataFrame) -> dict:
    if not len(o):
        return {"entrate": 0}
    v, p = o[o.netto > 0].sul_nozionale, o[o.netto <= 0].sul_nozionale
    return {"entrate": int(len(o)), "durata_media_giorni": float(o.giorni.mean()), "quota_vinte": float((o.netto > 0).mean()),
            "vincita_media": float(v.mean()) if len(v) else None, "perdita_media": float(p.mean()) if len(p) else None,
            "media_netta": float(o.sul_nozionale.mean()), "uscite": {k: int(n) for k, n in o.tipo.value_counts().items()},
            "uscite_nell_ora_d_entrata": int(o.stessa_ora.sum()),
            "peggiori": [{"moneta": r.moneta, "uscita": sc.data(int(r.giorno_uscita)), "sul_nozionale": float(r.sul_nozionale),
                          "sul_capitale": float(r.sul_capitale)} for r in o.nsmallest(5, "sul_nozionale").itertuples()]}


def misure(d: Dati, s: dict, lista: list) -> dict:
    o, E = s["ops"], s["E"]
    anno_op = ANNO[o.scatto_giorno.to_numpy() - G0] if len(o) else np.array([])
    out = {"finale": float(E[-1] / CAPITALE - 1), "discesa_giornaliera": discesa(E), "discesa_prezzi_peggiori": discesa(E, s["peggio"]),
           "sharpe_52": d305.sharpe(s["w"]), "esposizione_massima": s["esposizione"], "massimo_posizioni": s["max_posizioni"],
           "conteggi": s["conta"], "per_operazione": per_operazione(o), "per_anno": {}}
    for y in ANNI:
        m = ANNO == y
        i = np.flatnonzero(m)
        inizio = CAPITALE if i[0] == 0 else E[i[0] - 1]
        x = per_operazione(o[anno_op == y] if len(o) else o)
        x.update({"netto": float(E[i[-1]] / inizio - 1), "discesa": float((np.concatenate([[inizio], E[i]]) / np.maximum.accumulate(np.concatenate([[inizio], E[i]])) - 1).min()),
                  **{k: float(s["voci"][k][i].sum() / inizio) for k in s["voci"]},
                  "scatti": int(sum(ANNO[z["t"] - G0] == y for z in lista))})
        out["per_anno"][y] = x
    out["dieci_giorni_peggiori"] = [(sc.data(int(g)), float(r)) for g, r in s["ret"].nsmallest(10).items()]
    k = o.pronti.astype(bool) if len(o) else []
    out["con_storia_a_pronti"] = per_operazione(o[k]) if len(o) else {}
    out["senza_storia_a_pronti"] = per_operazione(o[~k]) if len(o) else {}
    return out


def main():
    RIS.mkdir(exist_ok=True)
    d = Dati()
    lett, lett_r = scatti(d, False, False), scatti(d, False, True)
    c_lett = conteggi(lett, lett_r)
    fuori = cancello(c_lett)
    filt, filt_r = scatti(d, True, False), scatti(d, True, True)
    c_filt = conteggi(filt, filt_r)
    motivi = {}
    for j in d.col:
        motivi.setdefault(d.pronti(j, True)[1], []).append(d.sim[j])
    chiavi = lambda L: {(x["moneta"], x["t"]) for x in L}
    senza_ore = sorted(d.sim[j] for j in d.col if not np.isfinite(d.ore[j][3]).any())
    info = {"attesi": ATTESI, "cancello_alla_lettera": c_lett, "fuori_scarto": fuori, "con_il_filtro": c_filt,
            "solo_alla_lettera": sorted((m, sc.data(t)) for m, t in chiavi(lett) - chiavi(filt)),
            "solo_con_il_filtro": sorted((m, sc.data(t)) for m, t in chiavi(filt) - chiavi(lett)),
            "pronti_nel_calcolo": {k: sorted(v) for k, v in motivi.items()},
            "rilanci_dal_2025_trattati_normali": sorted(d.sim[j] for j in d.col if "_prima_del_" in d.sim[j] and d.sim[j][-10:] >= "2025"),
            "colonne_in_universo": len(d.col), "colonne_senza_ore": senza_ore}
    (RIS / "cancello.json").write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n")
    print("cancello alla lettera", c_lett)
    print("con il filtro        ", c_filt)
    print("fuori scarto:", fuori or "nessuno")
    if fuori or "--cancello" in sys.argv:
        return 1 if fuori else 0

    q = quota(d.pan, pd.Index(d295.LUNEDI), False)
    basi = {n: d295.base_settimane(f) for n, f in BASI.items()}
    fondi = {j: regolamenti(d, j) for j in {x["j"] for x in filt + filt_r}}
    out, serie = {}, {}
    for v in VARIANTI:
        s = simula(d, filt, v, fondi)
        m = misure(d, s, filt)
        serie[f"319 {v}"] = s["w"]
        vault.controlla_serie(s["w"], "settimane")
        vault.controlla_serie(s["ret"])
        s["w"].rename("netto").rename_axis("settimana").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        o = s["ops"].sort_values("giorno_uscita", kind="stable").copy()
        for k in ("entrata_ora", "uscita_ora"):
            o[k] = pd.to_datetime((o[k] + H0) * 3600, unit="s").astype(str)
        o.to_csv(RIS / f"operazioni_{v}.csv.gz", index=False)
        pd.DataFrame({"netto": s["ret"], "capitale": s["E"], "prezzi_peggiori": s["peggio"]},
                     index=s["ret"].index).rename_axis("giorno").to_csv(RIS / f"giorni_{v}.csv.gz")
        m["compagne"] = {n: d305.compagna(s["w"], b, q) | {"correlazione": float(np.corrcoef(b, s["w"])[0, 1])} for n, b in basi.items()}
        m["controlli"] = {}
        for nome, extra in (("ritardo", {"ritardo": True}), ("scarto_severo", {"severo": True})):
            z = simula(d, filt, v, fondi, **extra)
            x = misure(d, z, filt)
            m["controlli"][nome] = {k: x[k] for k in ("finale", "discesa_giornaliera", "sharpe_52", "conteggi")} | {
                "media_netta": x["per_operazione"].get("media_netta"), "per_anno": {y: a["netto"] for y, a in x["per_anno"].items()}}
        z = simula(d, filt_r, v, fondi)
        x = misure(d, z, filt_r)
        z["w"].rename("netto").rename_axis("settimana").to_frame().to_csv(RIS / f"riferimento90_{v}.csv.gz")
        m["riferimento_90"] = {k: x[k] for k in ("finale", "discesa_giornaliera", "sharpe_52", "conteggi", "per_operazione")} | {
            "per_anno": {y: a["netto"] for y, a in x["per_anno"].items()},
            "compagne": {n: d305.compagna(z["w"], b, q) for n, b in basi.items()}}
        out[v] = m
    es = asticella.esame(serie, list(serie), base=({}, []))
    for v in VARIANTI:
        c = es["candidate"][f"319 {v}"]
        out[v]["esame"] = {**c["in_vigore"], "misure": c["misure"]}
    (RIS / "misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")
    if "--registra" in sys.argv:
        for v, p in VARIANTI.items():
            m, e = out[v], out[v]["esame"]
            prove.registra(ID, v, {**p, "universo": 100, "quota": QUOTA, "posti": POSTI, "capitale": CAPITALE, "filtro_pronti": True},
                           "1h", m["per_operazione"]["entrate"],
                           {"finale": m["finale"], "discesa": m["discesa_giornaliera"], "sharpe": m["sharpe_52"], "t_robusto": e["t"],
                            "probabilita": e["probabilita"], "per_anno": m["per_anno"] and {y: a["netto"] for y, a in m["per_anno"].items()},
                            "compagne_passate": [n for n, r in m["compagne"].items() if r["passa"]]},
                           e["esito"], note="commit = regole chiuse; codice non ancora committato", seme=d305.SEME)
    for v in VARIANTI:
        m, e = out[v], out[v]["esame"]
        print(v, " ".join(f"{y} {100 * a['netto']:+.1f}%" for y, a in m["per_anno"].items()), f"tot {100 * m['finale']:+.1f}% t {e['t']:.2f} "
              f"p {e['probabilita']:.2f} disc {100 * m['discesa_giornaliera']:.1f}% {e['esito']} | ritardo {100 * m['controlli']['ritardo']['finale']:+.1f}% "
              f"severo {100 * m['controlli']['scarto_severo']['finale']:+.1f}% rif90 {100 * m['riferimento_90']['finale']:+.1f}%",
              "| compagna", {n: "".join(k[0] if r[k] else "-" for k in r if k[:2] in ("a_", "b_", "c_", "d_", "e_")) for n, r in m["compagne"].items()})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
