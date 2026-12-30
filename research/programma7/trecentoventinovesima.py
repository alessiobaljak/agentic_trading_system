"""Prova 329 (TRECENTOVENTINOVESIMA.md con «Chiuso prima del calcolo», commit debfc27): l'accensione della marea. Quando a metà settimana
le piccole salgono quasi tutte e più del Bitcoin, si comprano fino al lunedì contro Bitcoin venduto. Varianti A, B, C. Solo sviluppo.

Uso:  python3 -W ignore -m research.programma7.trecentoventinovesima [--registra]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella, seconda as sc
from research.programma7 import duecentonovantacinquesima as d295, ottantaseiesima as o86, trecentocinquesima as d305
from research.programma7.duecentocinquesima import quota
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentoventinovesima"
P257, P289 = QUI / "risultati_duecentocinquantasettesima", QUI / "risultati_duecentottantanovesima"
BASI = {"F5": P257 / "base_F5.csv.gz", "F5T": P289 / "confronto_T1s_F5.csv.gz", "G1": P257 / "base_G1.csv.gz"}
CAPITALE, TAKER = 1000.0, 0.0005
PER_MONETA = {"A": 50.0, "B": 50.0, "C": 10.0}
ANNI = (2021, 2022, 2023, 2024)
ATTESI = (19, 10, 10, 13)
LUNEDI = np.arange(sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 29), 7)


def anno(g: int) -> int:
    return pd.Timestamp(int(g) * 86400, unit="s").year


class Dati:
    def __init__(self):
        p = vault.pannello_sviluppo()
        self.pan, self.t0, self.sim = p, int(p["t0"]), list(p["simboli"])
        self.O, self.H, self.L, self.C, self.V, self.F = (p[k] for k in ("open", "high", "low", "close", "quote_volume", "funding"))
        assert self.t0 + len(self.C) - 1 <= vault.GIORNO_FINE
        self.F = np.nan_to_num(self.F)
        self.jb = self.sim.index("BTCUSDT")
        self.vivo = np.isfinite(self.O) & np.isfinite(self.C) & (np.nan_to_num(self.V) > 0)
        self.CF = pd.DataFrame(np.where(self.vivo, self.C, np.nan)).ffill().to_numpy()
        self.escl = np.array([s in sc.ESCLUSI or s == "BTCUSDT" for s in self.sim])
        self.scarto = np.array([sc.m5.scarto(sc.simbolo_base(s, p.get("rilanci"))[0]) for s in self.sim])
        self.vmin, _, self.qmin = o86.carica_filtri(self.sim, "vero")

    def universo(self, m: int) -> np.ndarray:
        """Le monete (dalla più scambiata) del lunedì di indice m: media del volume dei 30 giorni prima, tutti sopra zero."""
        fin = self.V[m - 30:m]
        ok = ~self.escl & np.isfinite(self.C[m - 1]) & (np.nan_to_num(fin) > 0).all(axis=0)
        c = np.flatnonzero(ok)
        return c[np.argsort(-fin[:, c].mean(axis=0), kind="stable")][:100]

    def segnale(self, m: int, U: np.ndarray):
        for k in (1, 2, 3, 4):
            d = m + k
            r = self.C[d, U] / self.O[m, U] - 1
            v = np.isfinite(r) & (np.nan_to_num(self.V[d, U]) > 0)
            rb = self.C[d, self.jb] / self.O[m, self.jb] - 1
            if v.sum() and (r[v] > 0).sum() >= 0.75 * v.sum() - 1e-9 and np.median(r[v]) - rb >= 0.02 - 1e-12:
                return d
        return None

    def scegli(self, variante: str, m: int, d: int, U: np.ndarray):
        """Le monete della variante con il solo noto alla chiusura di d, e le monete alla pari sul 20° posto."""
        if variante == "C":
            return U, 0
        if variante == "A":
            x = self.F[d - 6:d + 1][:, U].sum(axis=0)
        else:
            x = self.C[d, U] / self.O[m, U] - 1
            x = np.where(np.isfinite(x) & (np.nan_to_num(self.V[d, U]) > 0), x, -np.inf)
        o = np.argsort(-x, kind="stable")
        pari = 0
        if len(o) > 20 and np.isclose(x[o[19]], x[o[20]], rtol=0, atol=1e-12):
            pari = int(np.isclose(x, x[o[19]], rtol=0, atol=1e-12).sum())
        return U[o[:20]], pari

    def gamba(self, j: int, e: int, x: int):
        """Entrata all'apertura di e, uscita all'apertura di x (o la prima dopo; moneta finita: ultima chiusura)."""
        p_in = self.O[e, j]
        dopo = np.flatnonzero(self.vivo[x:, j])
        if len(dopo):
            fine = x + int(dopo[0])
            p_out, tipo = self.O[fine, j], "a tempo" if fine == x else "prima apertura dopo"
        else:
            fine, p_out, tipo = x, self.CF[x - 1, j], "ultima chiusura"
        gg = np.arange(e, fine)
        pr = np.where(np.isfinite(self.O[gg, j]), self.O[gg, j], self.CF[gg, j])
        fund = np.cumsum(self.F[gg, j] * pr / p_in)
        return p_in, p_out, fund, fine, tipo

    def settimana(self, m: int, e: int, monete, amt: float, cont: dict):
        x = m + 7
        gg = np.arange(e, x)
        legs, B = [], 0.0
        basso = np.zeros(len(gg))
        for j in monete:
            if not self.vivo[e, j]:
                cont["senza_candela_entrata"] += 1
                continue
            if amt < self.vmin[j] - 1e-9 or amt / self.O[e, j] < self.qmin[j] - 1e-12:
                cont["sotto_minimo"] += 1
                cont["per_moneta_sotto"][self.sim[j]] = cont["per_moneta_sotto"].get(self.sim[j], 0) + 1
                continue
            p_in, p_out, fund, fine, tipo = self.gamba(j, e, x)
            c = TAKER + self.scarto[j]
            lordo = amt * (p_out / p_in - 1)
            spese = c * amt * (1 + p_out / p_in)
            fu = -amt * (fund[-1] if len(fund) else 0.0)
            legs.append((fine, self.sim[j], 1, e, p_in, p_out, amt, lordo, spese, fu, tipo))
            B += amt
            low = np.where(self.vivo[gg, j], self.L[gg, j], self.CF[gg, j]) / p_in
            basso += amt * (low - 1) - c * amt * (1 + low) - amt * fund[:len(gg)]
        if not legs:
            return [], 0.0
        jb = self.jb
        assert B >= self.vmin[jb], B
        p_in, p_out, fund, fine, tipo = self.gamba(jb, e, x)
        c = TAKER + self.scarto[jb]
        legs.append((fine, "BTCUSDT", -1, e, p_in, p_out, B, -B * (p_out / p_in - 1), c * B * (1 + p_out / p_in), B * fund[-1], tipo))
        hi = self.H[gg, jb] / p_in
        basso += -B * (hi - 1) - c * B * (1 + hi) + B * fund[:len(gg)]
        tot = sum(l[7] - l[8] + l[9] for l in legs) / CAPITALE
        return legs, float(min(basso.min() / CAPITALE, tot))

    def calcola(self, variante: str, **kw):
        righe, ops = [], []
        cont = {"senza_candela_entrata": 0, "sotto_minimo": 0, "per_moneta_sotto": {}, "pari": [], "sett_meno_100": 0}
        ritardo, giovedi = kw.get("ritardo", 0), kw.get("giovedi", False)
        for lun in LUNEDI:
            m = int(lun) - self.t0
            U = self.universo(m)
            d = m + 2 if giovedi else self.segnale(m, U)
            r = {"lunedi": int(lun), "netto": 0.0, "lordo": 0.0, "spese": 0.0, "funding": 0.0, "peggiore": 0.0, "aperta": False,
                 "giorno_segnale": -1, "monete": 0, "durata": 0, "comprato": 0.0}
            if d is not None:
                e = d + 1 + ritardo
                monete, pari = self.scegli(variante, m, d, U)
                if pari:
                    cont["pari"].append(pari)
                cont["sett_meno_100"] += int(len(U) < 100)
                legs, peg = self.settimana(m, e, monete, PER_MONETA[variante], cont)
                if legs:
                    lo, sp, fu = (sum(l[i] for l in legs) / CAPITALE for i in (7, 8, 9))
                    r.update(netto=lo - sp + fu, lordo=lo, spese=sp, funding=fu, peggiore=peg, aperta=True, giorno_segnale=d - m,
                             monete=len(legs) - 1, durata=m + 7 - e, comprato=sum(l[6] for l in legs[:-1]))
                    ops += [(l[0] + self.t0, int(lun), l[1], l[2], l[3] + self.t0, *l[4:]) for l in legs]
            righe.append(r)
        o = pd.DataFrame(ops, columns=["giorno_uscita", "lunedi", "moneta", "verso", "giorno_entrata", "prezzo_entrata", "prezzo_uscita",
                                       "valore", "lordo_usdt", "spese_usdt", "funding_usdt", "uscita"])
        return pd.DataFrame(righe).set_index("lunedi"), o, cont


def blocco(w: pd.DataFrame, o: pd.DataFrame) -> dict:
    a = w[w.aperta]
    v, p = a.netto[a.netto > 0], a.netto[a.netto <= 0]
    E = np.concatenate([[1.0], np.cumprod(1 + w.netto.to_numpy())])
    picco = np.maximum.accumulate(E)
    g = o[o.moneta != "BTCUSDT"]
    return {"netto_composto": float(E[-1] - 1), "netto_somma": float(w.netto.sum()), "lordo": float(w.lordo.sum()),
            "spese": float(w.spese.sum()), "funding": float(w.funding.sum()), "settimane": len(w), "entrate_settimane": int(len(a)),
            "entrate_monete": int(len(g)), "durata_media_giorni": float(a.durata.mean()), "media_settimana_aperta": float(a.netto.mean()),
            "quota_vinte": float((a.netto > 0).mean()), "vincita_media": float(v.mean()) if len(v) else 0.0,
            "perdita_media": float(p.mean()) if len(p) else 0.0, "uscite": o.uscita.value_counts().to_dict(),
            "settimana_peggiore": float(a.netto.min()), "perdita_dentro_la_settimana": float(a.peggiore.min()),
            "discesa": float((E / picco - 1).min()),
            "discesa_prezzi_peggiori": float((E[:-1] * (1 + w.peggiore.to_numpy()) / picco[:-1] - 1).min()),
            "monete_quota_vinte": float(((g.lordo_usdt - g.spese_usdt + g.funding_usdt) > 0).mean())}


def misure(w, o, cont) -> dict:
    anni = np.array([anno(x) for x in w.index])
    lun_o = o.lunedi.map(anno)
    r = blocco(w, o)
    r["per_anno"] = {a: blocco(w[anni == a], o[lun_o == a]) for a in ANNI}
    r["cinque_peggiori"] = [{"lunedi": sc.data(int(i)), "netto": float(x)} for i, x in w.netto[w.aperta].nsmallest(5).items()]
    r["cinque_migliori"] = [{"lunedi": sc.data(int(i)), "netto": float(x)} for i, x in w.netto[w.aperta].nlargest(5).items()]
    cinque = w.netto[w.aperta].nlargest(5).index
    r["composto_senza_le_5_migliori"] = float(np.prod(1 + w.netto.drop(cinque)) - 1)
    r["conteggi"] = {**{k: cont[k] for k in ("senza_candela_entrata", "sotto_minimo", "sett_meno_100")},
                     "parita": len(cont["pari"]), "monete_alla_pari": cont["pari"],
                     "sotto_minimo_per_moneta": cont["per_moneta_sotto"],
                     "giorno_del_segnale": {int(k): int(v) for k, v in w.giorno_segnale[w.aperta].value_counts().sort_index().items()},
                     "comprato_medio": float(w.comprato[w.aperta].mean())}
    return r


def gruppi(w: pd.DataFrame, b: pd.Series) -> dict:
    out = {}
    for nome, m in (("sotto_-5", b < -0.05), ("da_-5_a_0", (b >= -0.05) & (b < 0)), ("da_0", b >= 0)):
        m = m.to_numpy()
        a = m & w.aperta.to_numpy()
        out[nome] = {"settimane": int(m.sum()), "con_posizione": int(a.sum()),
                     "media_con_posizione": float(w.netto[a].mean()) if a.any() else None, "media_tutte": float(w.netto[m].mean()),
                     "quota_vinte": float((w.netto[a] > 0).mean()) if a.any() else None,
                     "per_anno": {an: [int((a & (np.array([anno(x) for x in w.index]) == an)).sum()),
                                       float(w.netto[a & (np.array([anno(x) for x in w.index]) == an)].mean())
                                       if (a & (np.array([anno(x) for x in w.index]) == an)).any() else None] for an in ANNI}}
    return out


def main() -> int:
    RIS.mkdir(exist_ok=True)
    d = Dati()
    assert len(LUNEDI) == 208
    trovati = [0, 0, 0, 0]
    for lun in LUNEDI:
        m = int(lun) - d.t0
        if d.segnale(m, d.universo(m)) is not None:
            trovati[anno(lun) - 2021] += 1
    if tuple(trovati) != ATTESI:
        raise SystemExit(f"cancello non superato: {trovati} contro {ATTESI}")
    print("cancello", trovati)

    basi = {n: d295.base_settimane(f) for n, f in BASI.items()}
    q = quota(d.pan, pd.Index(LUNEDI), False)
    out, serie, pesi = {}, {}, {}
    for nome, kw in (("A", {}), ("B", {}), ("C", {}), ("riferimento_giovedi", {"giovedi": True}), ("A_ritardo", {"ritardo": 1})):
        v = "A" if nome not in PER_MONETA else nome
        w, o, cont = d.calcola(v, **kw)
        r = misure(w, o, cont)
        r["gruppi_F5"] = gruppi(w, basi["F5"])
        out[nome] = r
        s = w.netto.rename("netto")
        vault.controlla_serie(s, "settimane")
        vault.controlla_serie(o.set_index("giorno_uscita").lordo_usdt)
        if nome in PER_MONETA:
            serie["329 " + nome] = s
            s.to_frame().to_csv(RIS / f"settimane_{nome}.csv.gz")
            o.sort_values("giorno_uscita", kind="stable").to_csv(RIS / f"operazioni_{nome}.csv.gz", index=False, float_format="%.10g")
        else:
            o.sort_values("giorno_uscita", kind="stable").to_csv(RIS / f"controllo_{nome}.csv.gz", index=False, float_format="%.10g")
    es = asticella.esame(serie, list(serie), base=({}, []))
    for v in PER_MONETA:
        c = es["candidate"]["329 " + v]
        out[v]["esame"] = {**c["in_vigore"], "misure": c["misure"]}
        out[v]["compagna"] = {}
        for n, b in basi.items():
            r = d305.compagna(serie["329 " + v], b, q)
            r["correlazione"] = float(np.corrcoef(b, serie["329 " + v])[0, 1])
            out[v]["compagna"][n] = r
    (RIS / "misure.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n")

    if "--registra" in sys.argv:
        for v in PER_MONETA:
            m, e = out[v], out[v]["esame"]
            passa = [n for n, c in m["compagna"].items() if c["passa"]]
            prove.registra("trecentoventinovesima", v, {"variante": v, "monete": 20 if v != "C" else 100, "usdt_a_moneta": PER_MONETA[v],
                                                        "soglia_quota": 0.75, "scarto_btc": 0.02}, "1d", m["entrate_settimane"],
                           {"netto_composto": round(m["netto_composto"], 4), "discesa": round(m["discesa"], 4),
                            "sharpe_52": round(e["misure"]["sharpe"], 3), "t_robusto": round(e["t"], 3),
                            "probabilita": round(e["probabilita"], 4),
                            "per_anno_composto": {str(a): round(x["netto_composto"], 4) for a, x in m["per_anno"].items()},
                            "compagna_passa": passa},
                           "passa" if passa or e["esito"] == "PROMETTENTE" else "no",
                           f"solo sviluppo 2021-2024; n = settimane aperte; da sola: {e['esito']}")
    for k, m in out.items():
        e = m.get("esame")
        print(k, "netto %+.3f disc %.3f" % (m["netto_composto"], m["discesa"]),
              " ".join("%+.3f" % x["netto_composto"] for x in m["per_anno"].values()), "n", m["entrate_settimane"],
              "media %+.4f" % m["media_settimana_aperta"],
              ("t %.2f p %.3f sh %.2f %s" % (e["t"], e["probabilita"], e["misure"]["sharpe"], e["esito"])) if e else "")
    return 0


if __name__ == "__main__":
    sys.exit(main())
