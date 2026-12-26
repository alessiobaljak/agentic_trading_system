"""Prova 304 (TRECENTOQUATTRESIMA.md con la sezione «Chiuso prima del calcolo», commit ce4660e): comprare il crollo di tutto il mercato
(z4 orario del Bitcoin <= -3) dentro un rialzo (Bitcoin sopra la media dei 100 giorni), compagna di F5. CM-A (BTC ed ETH) e CM-B (le 20 più
scambiate). CM-C si è fermata al cancello 0 e non si calcola. Dati solo con research/src/vault.py (fino al 31 dicembre 2024).

Uso (dalla radice del repo):  python3 -m research.programma7.trecentoquattresima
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

from research.programma6 import asticella as ast, quarta as qa, seconda as sc, terza as te
from research.programma7 import duecentonovantacinquesima as d295, prima as pr
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import anni_neg, comp, disc, riferimento_g1, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentoquattresima"
ID = "trecentoquattresima"
SEME, GIRI, ESTRAZIONI = 304, 200, 1000
TAKER, SCARTO_LARGO = 0.0005, 0.0015
H, PAUSA, SOGLIA_Z, MEDIA, FIN, PANIERE, MIN_MONETE = 12, 12, -3.0, 100, 30, 20, 15
PRIMO, ULTIMO = sc.giorno(2021, 1, 4), sc.giorno(2024, 12, 29)
LUNEDI = d295.LUNEDI
H0 = sc.giorno(2020, 11, 1) * 24
IDX = np.arange(H0, (vault.GIORNO_FINE + 1) * 24)
N = len(IDX)
A0, B0 = PRIMO * 24 - H0, (ULTIMO + 1) * 24 - H0          # [A0, B0) = le ore del periodo
ANNO = pd.to_datetime(IDX * 3600, unit="s").year.to_numpy()
VARIANTI = ("CM-A", "CM-B")
SCALA = "eventi su candele a 1 ora (12 ore dentro)"


class Dati:
    def __init__(self):
        pan = vault.pannello_sviluppo()
        self.pan, self.sim, self.t0 = pan, pan["simboli"], int(pan["t0"])
        self.ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
        self.jb, self.je = self.sim.index("BTCUSDT"), self.sim.index("ETHUSDT")
        self.cache = {}

    def moneta(self, j: int) -> dict:
        if j not in self.cache:
            s = self.sim[j]
            o = vault.ore_sviluppo(s)
            a = o[["open", "close"]].reindex(IDX).to_numpy(float) if len(o) else np.full((N, 2), np.nan)
            O, C = a[:, 0], a[:, 1]
            CF = pd.Series(C).ffill().to_numpy()
            base, dal, al = sc.simbolo_base(s, self.pan.get("rilanci"))
            f = sc._regolamenti(base, False)[0]
            m = (f["ts"].to_numpy(np.int64) + 30_000) // 60_000
            ok = m < (vault.GIORNO_FINE + 1) * 1440
            if dal is not None:
                ok &= m >= dal * 1440
            if al is not None:
                ok &= m < al * 1440
            ordine = np.argsort(m[ok], kind="stable")
            m, tasso = m[ok][ordine], f["tasso"].to_numpy(float)[ok][ordine]
            # prezzo al pagamento: apertura dell'ora; se manca, l'ultima chiusura prima (come la prova 295)
            k = np.clip(m // 60 - H0, 0, N - 1)
            p = np.where(np.isfinite(O[k]), O[k], CF[np.maximum(k - 1, 0)])
            val = np.where((m // 60 >= H0) & (m // 60 - H0 < N), tasso * p, 0.0)
            self.cache[j] = {"O": O, "C": C, "CF": CF, "m": m, "tasso": tasso, "p": p,
                             "S": np.concatenate([[0.0], np.cumsum(np.nan_to_num(val))]), "scarto": float(sc.m5.scarto(s))}
        return self.cache[j]

    def paniere(self, g: int) -> list:
        i = g - self.t0
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            vm = np.nan_to_num(np.nanmean(self.pan["quote_volume"][i - FIN:i], axis=0))
        c = np.flatnonzero(pr.universo_del_giorno(np.array([g]), self.ps["lunedi"], self.ps["U"])[0])
        return [int(j) for j in c[np.argsort(-vm[c], kind="stable")][:PANIERE]]


def sfoltisci(cond: np.ndarray) -> list:
    out, ultimo = [], -10 ** 9
    for t in np.flatnonzero(cond):
        if t - ultimo >= PAUSA:
            out.append(int(t))
            ultimo = t
    return out


def segnali(d: Dati):
    z = qa.z4(pd.Series(d.moneta(d.jb)["C"], index=IDX))
    C = d.pan["close"][:, d.jb]
    giorni = IDX // 24
    ri = {g: bool(C[g - 1 - d.t0] > C[g - MEDIA - d.t0:g - d.t0].mean()) for g in range(PRIMO, vault.GIORNO_FINE + 1)}
    rial = np.array([ri.get(int(g), False) for g in giorni])
    periodo = IDX >= PRIMO * 24
    crollo = np.nan_to_num(z, nan=0.0) <= SOGLIA_Z
    raw = crollo & rial & periodo
    dentro = lambda l: [t for t in l if t + H < B0]
    return dentro(sfoltisci(raw)), dentro(sfoltisci(crollo & periodo)), raw, rial, z


def composizione(d: Dati, v: str, t: int):
    """[(moneta, peso)] dell'evento, o None se si salta."""
    vive = lambda l: [j for j in l if np.isfinite(d.moneta(j)["O"][t + 1])]
    if v == "CM-A":
        x = vive([d.jb, d.je])
        return [(j, 0.5) for j in x] if x else None
    x = vive(d.paniere(int(IDX[t] // 24)))
    return [(j, 1 / len(x)) for j in x] if len(x) >= MIN_MONETE else None


def evento(d: Dati, monete: list, t: int, largo: bool = False) -> dict:
    ora_in = int(IDX[t]) + 1
    k = t + 1
    lordo_h, fund_h = np.zeros(H), np.zeros(H)
    cin = cout = 0.0
    for j, w in monete:
        x = d.moneta(j)
        p0 = x["O"][k]
        v = np.where(np.isfinite(x["CF"][k:k + H]), x["CF"][k:k + H], p0)
        px = v[-1]
        lordo_h += w * (v / p0 - 1)
        c = TAKER + (SCARTO_LARGO if largo else x["scarto"])
        cin += w * c
        cout += w * c * px / p0
        a, b = np.searchsorted(x["m"], ora_in * 60, "right"), np.searchsorted(x["m"], (ora_in + H) * 60, "right")
        for q in range(a, b):
            pos = int(-(-x["m"][q] // 60)) - 1 - ora_in
            fund_h[pos:] += w * x["tasso"][q] * x["p"][q] / p0
    lordo, fund = float(lordo_h[-1]), float(fund_h[-1])
    return {"t": t, "ora": int(IDX[t]), "giorno_entrata": ora_in // 24, "giorno_uscita": (int(IDX[t]) + H) // 24, "monete": len(monete),
            "lordo_h": lordo_h, "fund_h": fund_h, "costo_in": cin, "costo_out": cout, "lordo": lordo, "funding": fund,
            "spese": cin + cout, "netto": lordo - cin - cout - fund}


def conto(lista: list) -> dict:
    E, H_ = 1.0, np.full(B0 - A0, np.nan)
    fino = 0
    for e in lista:
        i = e["t"] + 1 - A0
        assert i >= fino, "eventi sovrapposti"
        H_[fino:i] = E
        val = e["lordo_h"] - e["costo_in"] - e["fund_h"]
        val[-1] -= e["costo_out"]
        H_[i:i + H] = E * (1 + val)
        E, fino = float(H_[i + H - 1]), i + H
    H_[fino:] = E
    Hv = np.concatenate([[1.0], H_])
    netti = pd.Series([e["netto"] for e in lista], index=[e["giorno_uscita"] for e in lista])
    g = (1 + netti).groupby(level=0).prod() - 1
    giorni = g.reindex(np.arange(PRIMO, ULTIMO + 1), fill_value=0.0)
    w = ((1 + giorni).groupby(ast._lunedi(giorni.index)).prod() - 1).reindex(LUNEDI)
    assert abs(comp(w) - (E - 1)) < 1e-9
    return {"giorni": giorni, "w": w, "finale": E - 1, "discesa_oraria": float((Hv / np.maximum.accumulate(Hv) - 1).min())}


def base_netti(d: Dati, monete: list) -> np.ndarray:
    """Netto di un evento con quelle monete e quei pesi per ogni possibile ora-segnale (NaN se manca una candela d'entrata)."""
    out = np.zeros(N)
    ora = IDX.astype(np.int64)
    for j, w in monete:
        x = d.moneta(j)
        p0 = np.r_[x["O"][1:], np.nan]
        px = np.r_[x["CF"][H:], np.full(H, np.nan)]
        px = np.where(np.isfinite(px), px, p0)
        fund = (x["S"][np.searchsorted(x["m"], (ora + 1 + H) * 60, "right")] - x["S"][np.searchsorted(x["m"], (ora + 1) * 60, "right")]) / p0
        c = TAKER + x["scarto"]
        out += w * (px / p0 - 1 - c * (1 + px / p0) - fund)
    return out


def a_caso(d: Dati, lista: list, comps: list, raw: np.ndarray, rial: np.ndarray) -> dict:
    rng = np.random.default_rng(SEME)
    recenti = np.convolve(raw.astype(int), np.ones(PAUSA + 1, int))[:N]
    ok = np.zeros(N, bool)
    ok[A0:B0 - H] = True
    ok &= rial & (recenti == 0)
    somme, n_amm = np.zeros(ESTRAZIONI), []
    for e, monete in zip(lista, comps):
        val = base_netti(d, monete)
        assert abs(val[e["t"]] - e["netto"]) < 1e-10, "netto a caso diverso dal netto dell'evento"
        amm = np.flatnonzero(ok & (ANNO == ANNO[e["t"]]) & np.isfinite(val))
        n_amm.append(len(amm))
        somme += val[amm[rng.integers(0, len(amm), ESTRAZIONI)]]
    medie = somme / len(lista)
    vero = float(np.mean([e["netto"] for e in lista]))
    return {"vero": vero, "media_caso": float(medie.mean()), "p95": float(np.percentile(medie, 95)),
            "percentile_del_vero": float((medie < vero).mean() * 100), "passa": bool(vero > np.percentile(medie, 95)),
            "ore_ammesse_minimo": int(min(n_amm))}


def descrivi(lista: list, c: dict) -> dict:
    n = np.array([e["netto"] for e in lista])
    per_anno = {}
    for a in range(2021, 2025):
        x = [e for e in lista if pd.Timestamp(e["giorno_uscita"] * 86400, unit="s").year == a]
        nx = [e["netto"] for e in x]
        per_anno[a] = {"eventi": len(x), "media_lorda": float(np.mean([e["lordo"] for e in x])), "media_netta": float(np.mean(nx)),
                       "mediana_netta": float(np.median(nx)), "quota_in_guadagno": float(np.mean(np.array(nx) > 0)),
                       "composto": float(np.prod(1 + np.array(nx)) - 1)}
    per_giorno = pd.Series(n, index=[e["giorno_entrata"] for e in lista]).groupby(level=0).sum().sort_values(ascending=False)
    migliori = list(per_giorno.index[:5])
    resto = [e for e in lista if e["giorno_entrata"] not in migliori]
    cs = conto(resto)
    peggio = min(lista, key=lambda e: e["netto"])
    return {"eventi": len(lista), "giorni_con_acquisto": len({e["giorno_entrata"] for e in lista}),
            "media_lorda": float(np.mean([e["lordo"] for e in lista])), "mediana_lorda": float(np.median([e["lordo"] for e in lista])),
            "media_netta": float(n.mean()), "mediana_netta": float(np.median(n)), "quota_in_guadagno": float((n > 0).mean()),
            "media_spese": float(np.mean([e["spese"] for e in lista])), "media_funding": float(np.mean([e["funding"] for e in lista])),
            "composto": c["finale"], "per_anno": per_anno, "per_anno_composto_settimane": ast.per_anno_composto(c["w"]),
            "discesa_oraria": c["discesa_oraria"], "discesa_settimanale": disc(c["w"]), "sharpe_52": sharpe(c["w"]),
            "quota_tempo_dentro": len(lista) * H / (B0 - A0),
            "evento_peggiore": {"ora_segnale": str(pd.Timestamp(peggio["ora"] * 3600, unit="s")), "netto": peggio["netto"]},
            "cinque_giorni_migliori": [{"data": sc.data(int(g)), "netto": float(per_giorno[g])} for g in migliori],
            "senza_5_giorni_migliori": {"eventi": len(resto), "composto": cs["finale"], "media_netta": float(np.mean([e["netto"] for e in resto])),
                                        "sharpe_52": sharpe(cs["w"])}}


def compagna(c: pd.Series, b: pd.Series, q: pd.Series) -> dict:
    """I criteri (a)-(e): copia di quella della prova 295 con seme 304 e senza il limite di correlazione."""
    assert not b.isna().any() and not c.isna().any()
    rif = riferimento_g1(b, q)
    m = 0.8 * b + 0.2 * c
    sb, sm, sr = sharpe(b), sharpe(m), sharpe(rif)
    rng = np.random.default_rng(SEME)
    gains = np.array([sharpe(0.8 * b.to_numpy() + 0.2 * rng.permutation(c.to_numpy())) - sb for _ in range(GIRI)])
    p95 = float(np.percentile(gains, 95))
    m73 = 0.7 * b + 0.3 * c
    mis = lambda s: {"sharpe": sharpe(s), "discesa": disc(s), "composto": comp(s), "anni_negativi": anni_neg(s),
                     "per_anno": ast.per_anno_composto(s)}
    r = {"base": mis(b), "base_piu_btc": mis(rif), "miscela": mis(m), "miscela_70_30": mis(m73), "guadagno_sharpe": sm - sb, "p95_caso": p95,
         "percentile_del_guadagno": float((gains < sm - sb).mean() * 100),
         "a_sharpe_piu_0_10": bool(sm - sb >= 0.10), "b_discesa": bool(disc(m) >= disc(b)), "c_anni_negativi": bool(anni_neg(m) <= anni_neg(b)),
         "d_meglio_base_piu_btc": bool(sm > sr and disc(m) >= disc(rif)), "e_contro_il_caso": bool(sm - sb > p95)}
    r["passa"] = bool(all(r[x] for x in ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso")))
    return r


def main() -> int:
    t_inizio = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    d = Dati()
    ev_t, ev_senza, raw, rial, z = segnali(d)
    assert len(ev_t) == 77, len(ev_t)
    basi = {"F5": d295.base_settimane(QUI / "risultati_duecentocinquantasettesima" / "base_F5.csv.gz"),
            "F5T": d295.base_settimane(QUI / "risultati_duecentottantanovesima" / "confronto_T1s_F5.csv.gz")}
    q = quota(d.pan, pd.Index(LUNEDI), False)
    btc = pd.Series([d.pan["open"][x + 7 - d.t0, d.jb] / d.pan["open"][x - d.t0, d.jb] - 1 for x in LUNEDI], index=LUNEDI)
    ris, serie = {}, {}
    for v in VARIANTI:
        comps = [composizione(d, v, t) for t in ev_t]
        coppie = [(t, m) for t, m in zip(ev_t, comps) if m is not None]
        lista = [evento(d, m, t) for t, m in coppie]
        c = conto(lista)
        w = c["w"]
        vault.controlla_serie(c["giorni"])
        vault.controlla_serie(w, "settimane")
        serie[f"304 {v}"] = w
        pd.DataFrame({"giorno": c["giorni"].index, "netto": c["giorni"].to_numpy()}).to_csv(RIS / f"giorni_{v}.csv.gz", index=False)
        w.rename("netto").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        pd.DataFrame([{"ora_segnale": str(pd.Timestamp(e["ora"] * 3600, unit="s")), "z4_btc": float(z[e["t"]]), "uscita": sc.data(e["giorno_uscita"]),
                       "monete": e["monete"], "lordo": e["lordo"], "spese": e["spese"], "funding": e["funding"], "netto": e["netto"]}
                      for e in lista]).to_csv(RIS / f"elenco_eventi_{v}.csv", index=False)
        r = descrivi(lista, c)
        r["eventi_saltati"] = len(ev_t) - len(lista)
        r["ore_a_caso"] = a_caso(d, lista, [m for _, m in coppie], raw, rial)
        largo = [evento(d, m, t, True) for t, m in coppie]
        cl = conto(largo)
        ml = float(np.mean([e["netto"] for e in largo]))
        r["scarto_largo"] = {"media_netta": ml, "composto": cl["finale"], "sharpe_52": sharpe(cl["w"]), "discesa_oraria": cl["discesa_oraria"],
                             "passa": bool(ml > 0)}
        senza = [evento(d, m, t) for t, m in ((t, composizione(d, v, t)) for t in ev_senza) if m is not None]
        r["senza_filtro_del_rialzo"] = descrivi(senza, conto(senza))
        r["compagne"] = {nb: compagna(w, b, q) for nb, b in basi.items()}
        su, giu = btc > 0.05, btc < -0.05
        r["settimane_btc"] = {n: {"settimane": int(s.sum()), "variante": float(w[s].mean()), "variante_con_eventi": int((w[s] != 0).sum()),
                                  "F5": float(basi["F5"][s].mean()), "miscela": float((0.8 * basi["F5"] + 0.2 * w)[s].mean()),
                                  "Bitcoin": float(btc[s].mean())} for n, s in (("sopra_+5%", su), ("sotto_-5%", giu))}
        r["correlazioni"] = {n: float(np.corrcoef(w, x)[0, 1]) for n, x in
                             (("F5", basi["F5"]), ("F5T", basi["F5T"]), ("Bitcoin", btc), ("F5_piu_btc", riferimento_g1(basi["F5"], q)))}
        ris[v] = r
        print(f"[{v}] {time.time() - t_inizio:.0f}s", file=sys.stderr, flush=True)

    ex = ast.esame(serie, list(serie))
    for v in VARIANTI:
        cand = ex["candidate"][f"304 {v}"]
        e = cand["in_vigore"]
        ris[v]["esame"] = {k: e[k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "settimane_usate", "per_anno", "ogni_anno_positivo")}
        ris[v]["esame"] |= {"famiglia": cand["gruppo"], "misure": cand["misure"], "non_ufficiali": cand["non_ufficiali"]}
    (RIS / "esame.json").write_text(json.dumps({k: ex[k] for k in ("in_vigore", "candidate")}, indent=1, default=str))
    dj = lambda o: o.item() if hasattr(o, "item") else str(o)
    for v in VARIANTI:
        x = ris[v]
        controlli = x["ore_a_caso"]["passa"] and x["scarto_largo"]["passa"]
        sola, comp_si = x["esame"]["esito"] == "PROMETTENTE", x["compagne"]["F5"]["passa"]
        x["esito"] = ("PROMETTENTE" if controlli and (sola or comp_si) else "non passa")
        x["punti"] = {"controlli": controlli, "da_sola": sola, "compagna_F5": comp_si}
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "seme": SEME, "varianti": ris,
                                                    "CM-C": "inconcludente al cancello 0 (31 giorni, ne servono 40): non calcolata"}, indent=1, default=dj))
    par = lambda v: {"variante": v, "soglia_z4": SOGLIA_Z, "media_giorni": MEDIA, "ore": H, "pausa": PAUSA, "paniere": PANIERE if v == "CM-B" else None,
                     "periodo": "2021-01-04..2024-12-29", "leva": 1}
    puro = lambda o: json.loads(json.dumps(o, default=dj))
    for v in VARIANTI:
        x = ris[v]
        prove.registra(ID, v, par(v), SCALA, x["eventi"],
                       puro({k: x[k] for k in ("media_netta", "mediana_netta", "composto", "sharpe_52", "discesa_oraria", "punti")} |
                            {"probabilita": x["esame"]["probabilita"], "t": x["esame"]["t"], "caso_percentile": x["ore_a_caso"]["percentile_del_vero"],
                             "scarto_largo_media_netta": x["scarto_largo"]["media_netta"]}),
                       x["esito"], note="commit = regole chiuse; codice non ancora committato", seme=SEME, commit=cm)
        s = x["senza_filtro_del_rialzo"]
        prove.registra(ID, f"descrittiva_senza_filtro_{v}", par(v) | {"filtro_rialzo": False}, SCALA, s["eventi"],
                       puro({k: s[k] for k in ("media_netta", "composto", "sharpe_52", "discesa_oraria")}), "descrittiva, senza verdetto",
                       note="non è una variante: da non adottare", seme=SEME, commit=cm)
    prove.registra(ID, "CM-C", {"variante": "CM-C", "soglia_z4_moneta": -5}, SCALA, 31, {"giorni_con_acquisto": 31, "minimo": 40},
                   "inconcludente (cancello 0)", note="nessun rendimento calcolato", seme=SEME, commit=cm)
    for v in VARIANTI:
        x = ris[v]
        f = x["compagne"]["F5"]
        print(f"{v}: ev {x['eventi']} netta {100 * x['media_netta']:+.2f}% med {100 * x['mediana_netta']:+.2f}% comp {100 * x['composto']:+.1f}% "
              f"disc {100 * x['discesa_oraria']:.1f}% caso {x['ore_a_caso']['percentile_del_vero']:.1f} largo {100 * x['scarto_largo']['media_netta']:+.2f}% "
              f"p {x['esame']['probabilita']:.2f} t {x['esame']['t']:.2f}")
        print(f"   compagna F5: sharpe {f['base']['sharpe']:.3f}/{f['base_piu_btc']['sharpe']:.3f}/{f['miscela']['sharpe']:.3f} "
              + " ".join(f"{k[0]}={int(f[k])}" for k in f if k[1] == "_") + f" -> {x['esito']}")
    print(f"tempo {time.time() - t_inizio:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
