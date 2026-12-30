"""Prova 331 (TRECENTOTRENTUNESIMA.md con «Chiuso prima del calcolo», commit feb44ff): le sorelle (330) e la marea (329) accanto a F5,
F5 con la tendenza e G1 solo quando scattano. Versioni A (sorelle), B (marea), C (tutte e due). Solo sviluppo 2021-2024.

Uso:  python3 -W ignore -m research.programma7.trecentotrentunesima [--registra]
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma7 import (duecentonovantacinquesima as d295, trecentodiciottesima as d318, trecentoventinovesima as d329,
                                 trecentotrentesima as d330)
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import anni_neg, comp, disc, riferimento_g1, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentotrentunesima"
ID = "trecentotrentunesima"
SEME, GIRI = 331, 200
Q, LEVA, PASSO = 0.2, 1.5, 3 * 0.0007
VERSIONI = {"A": ("sorelle",), "B": ("marea",), "C": ("sorelle", "marea")}
ANNI = (2021, 2022, 2023, 2024)
LUNEDI = d295.LUNEDI
D0, N = int(LUNEDI[0]), 208 * 7
GIORNI = np.arange(D0, D0 + N)
ANNO_G = pd.to_datetime(GIORNI * 86400, unit="s").year.to_numpy()
ANNO_W = pd.to_datetime(LUNEDI * 86400, unit="s").year.to_numpy()
ATTIVI = {"sorelle": (348, 284, 285, 312), "marea": (76, 38, 37, 53)}


# ------------------------------------------------------------------ compagne giorno per giorno
def vuoto() -> dict:
    return {k: np.zeros(N) for k in ("lordo", "spese", "funding", "u", "lungo", "btc_qta", "btc_tenuto", "btc_spese")}


def chiudi(v: dict) -> dict:
    v["c"] = v["lordo"] - v["spese"] + v["funding"]          # funding qui e' il contributo al conto (positivo = incassato)
    return v


def sorelle_giorni(d, pos: list) -> dict:
    """Il conto della 330 (`trecentotrentesima.conto`, stessi passaggi) senza la somma settimanale."""
    T, b = d.C.shape[0], d.b
    Ob, Fb = d.O[:, b], d.F[:, b]
    lordo, spese_m, spese_b, fund, target, lungo = (np.zeros(T) for _ in range(6))
    n_ap, eventi = np.zeros(T, int), np.zeros(T, bool)
    entrate = {}
    for p in pos:
        j, e, z = p["j"], p["e"], p["z"]
        q, qb, c = d330.TAGLIA / p["p_in"], d330.TAGLIA / Ob[e], d330.TAKER + d.scarto[j]
        P = np.where(np.isfinite(d.O[e:z + 1, j]), d.O[e:z + 1, j], d.CF[e - 1:z, j])
        P[0], P[-1] = p["p_in"], p["p_out"]
        lordo[e:z] += q * np.diff(P)
        fund[e:z] += d.F[e:z, j] * q * P[:-1]
        spese_m[e] += c * d330.TAGLIA
        spese_m[z - 1] += c * q * p["p_out"]
        target[e:z] += qb
        lungo[e:z] += q * P[:-1]
        n_ap[e:z] += 1
        eventi[e] = eventi[z] = True
        entrate[(e + d.t0, d.sim[j])] = entrate.get((e + d.t0, d.sim[j]), 0.0) + d330.TAGLIA
    vero, V = 0.0, np.zeros(T)
    for g in range(d.primo, d.fine + 1):
        if eventi[g]:
            t, p = target[g], Ob[g]
            prima = vero
            diff = (t - vero) * p
            if t < 1e-12:
                vero = 0.0
            elif diff > 1e-9:
                vero = vero + d330.MIN_BTC / p if diff < d330.MIN_BTC - 1e-9 else t
            elif diff < -1e-9:
                vero = t
            ordine = (vero - prima) * p
            spese_b[g if ordine > 0 else g - 1] += abs(ordine) * (d330.TAKER + d.scarto[b])
        V[g] = vero
    s = slice(d.primo, d.fine)
    assert d.primo + d.t0 == D0 and d.fine - d.primo == N
    dOb = np.r_[np.diff(Ob), 0.0]
    out = vuoto()
    out["lordo"] = (lordo[s] - V[s] * dOb[s]) / 1000
    out["spese"] = (spese_m[s] + spese_b[s]) / 1000
    out["funding"] = -(fund[s] - V[s] * Ob[s] * Fb[s]) / 1000
    out["u"] = n_ap[s] * d330.TAGLIA / 1000
    out["lungo"], out["btc_qta"], out["btc_tenuto"], out["btc_spese"] = lungo[s], target[s], V[s], spese_b[s]
    out["entrate"], out["posizioni"] = entrate, len(pos)
    return chiudi(out)


def gambe_salvate(d, v: str) -> list:
    """Le gambe della 329 come salvate: (moneta, verso, entrata, uscita, prezzo entrata, prezzo uscita, valore)."""
    o = pd.read_csv(d329.RIS / f"operazioni_{v}.csv.gz")
    return [(d.sim.index(x.moneta), int(x.verso), int(x.giorno_entrata) - d.t0, int(x.giorno_uscita) - d.t0, float(x.prezzo_entrata),
             float(x.prezzo_uscita), float(x.valore)) for x in o.itertuples()]


def gambe_ritardate(d, v: str) -> tuple:
    """Stessa scelta, entrata un giorno dopo e uscita il martedi' (mai oltre il 30 dicembre 2024)."""
    o = pd.read_csv(d329.RIS / f"operazioni_{v}.csv.gz")
    ultima = D0 + N - d.t0                                    # apertura del 30 dicembre 2024
    out, saltate = [], 0
    for lun, g in o.groupby("lunedi"):
        m = int(lun) - d.t0
        x = min(m + 8, ultima)
        B, e = 0.0, None
        for r in g[g.verso == 1].itertuples():
            j, e = d.sim.index(r.moneta), int(r.giorno_entrata) - d.t0 + 1
            if e >= x or not d.vivo[e, j]:
                saltate += 1
                continue
            p_in, p_out, _, fine, _ = d.gamba(j, e, x)
            assert fine <= ultima
            out.append((j, 1, e, fine, p_in, p_out, float(r.valore)))
            B += float(r.valore)
        if B > 0:
            p_in, p_out, _, fine, _ = d.gamba(d.jb, e, x)
            out.append((d.jb, -1, e, fine, p_in, p_out, B))
    return out, saltate


def marea_giorni(d, gambe: list) -> dict:
    out = vuoto()
    k0 = D0 - d.t0
    entrate, n = {}, 0
    for j, verso, e, z, p_in, p_out, amt in gambe:
        i, f = e - k0, z - k0
        assert 0 <= i < f <= N
        gg = np.arange(e, z)
        pr = np.where(np.isfinite(d.O[gg, j]), d.O[gg, j], d.CF[gg, j])
        P = np.r_[pr, p_out]
        P[0] = p_in
        c = d329.TAKER + d.scarto[j]
        out["lordo"][i:f] += verso * amt * np.diff(P) / p_in / 1000
        out["funding"][i:f] += -verso * amt * d.F[gg, j] * pr / p_in / 1000
        sp_in, sp_out = c * amt / 1000, c * amt * p_out / p_in / 1000
        out["spese"][i] += sp_in
        out["spese"][f - 1] += sp_out
        if verso == 1:
            out["u"][i:f] += amt / 1000
            out["lungo"][i:f] += amt * P[:-1] / p_in
            entrate[(e + d.t0, d.sim[j])] = entrate.get((e + d.t0, d.sim[j]), 0.0) + amt
            n += 1
        else:
            out["btc_qta"][i:f] += amt / p_in
            out["btc_tenuto"][i:f] += amt / p_in
            out["btc_spese"][i] += sp_in * 1000
            out["btc_spese"][f - 1] += sp_out * 1000
    out["entrate"], out["posizioni"] = entrate, n
    return chiudi(out)


def media(tre: list) -> dict:
    out = {k: sum(x[k] for x in tre) / 3 for k in ("lordo", "spese", "funding", "c", "u", "lungo", "btc_qta", "btc_tenuto", "btc_spese")}
    out["entrate"] = {}
    for x in tre:
        for k, v in x["entrate"].items():
            out["entrate"][k] = out["entrate"].get(k, 0.0) + v / 3
    out["posizioni"] = sum(x["posizioni"] for x in tre)
    return out


# ------------------------------------------------------------------ il conto insieme
def settimane(r: np.ndarray) -> pd.Series:
    return d295.settimane_di(pd.Series(r, index=GIORNI)).reindex(LUNEDI)


def frazione_base(cs: list) -> np.ndarray:
    return 1 - sum(Q * x["u"] for x in cs)


def passaggi(f: np.ndarray) -> np.ndarray:
    out = np.abs(np.diff(np.r_[1.0, f])) * PASSO
    out[-1] += abs(1 - f[-1]) * PASSO
    return out


def guadagno_compagne(cs: list) -> np.ndarray:
    return sum(Q * LEVA * x["c"] for x in cs)


def insieme(b: np.ndarray, cs: list) -> np.ndarray:
    f = frazione_base(cs)
    return f * b + guadagno_compagne(cs) - passaggi(f)


def annuo(x) -> float:
    x = np.asarray(x, float)
    return float((1 + comp(x)) ** (52 / len(x)) - 1)


def mis(x: pd.Series) -> dict:
    return {"annuo": annuo(x), "composto": comp(x), "discesa": disc(x), "sharpe": sharpe(x), "anni_negativi": anni_neg(x),
            "per_anno": ast.per_anno_composto(x), "settimana_peggiore": float(x.min())}


def criteri(b_g: np.ndarray, cs: list, q: pd.Series) -> dict:
    b = settimane(b_g)
    rif = riferimento_g1(b, q)
    f = frazione_base(cs)
    gc, cp = guadagno_compagne(cs), passaggi(f)
    m = settimane(f * b_g + gc - cp)
    fissa = settimane((1 - Q * len(cs)) * b_g + gc)
    mb, mm, mr, mf = mis(b), mis(m), mis(rif), mis(fissa)
    gain = mm["sharpe"] - mb["sharpe"]
    rng = np.random.default_rng(SEME)
    F, G, C = f.reshape(208, 7), gc.reshape(208, 7), cp.reshape(208, 7)
    gains = []
    for _ in range(GIRI):
        p = rng.permutation(208)
        gains.append(sharpe(settimane(F[p].ravel() * b_g + G[p].ravel() - C[p].ravel())) - mb["sharpe"])
    p95 = float(np.percentile(gains, 95))
    c = {"a": gain >= 0.10, "b": mm["discesa"] >= mb["discesa"], "c": mm["anni_negativi"] <= mb["anni_negativi"],
         "d": mm["sharpe"] > mr["sharpe"] and mm["discesa"] >= mr["discesa"], "e": gain > p95,
         "f": mm["sharpe"] > mf["sharpe"], "g": mm["composto"] >= mb["composto"]}
    return {"versione": mm, "base": mb, "base_piu_btc": mr, "quota_fissa": mf, "guadagno_sharpe": gain, "p95_caso": p95,
            "percentile": float((np.array(gains) < gain).mean() * 100), "criteri": {k: bool(v) for k, v in c.items()},
            "si": int(sum(c.values()))}


def alla_discesa(x: pd.Series, bersaglio: float) -> dict:
    basso, alto = 0.0, 1.0
    while disc(alto * x) > bersaglio and alto < 20:
        alto *= 2
    for _ in range(60):
        mz = (basso + alto) / 2
        basso, alto = (mz, alto) if disc(mz * x) > bersaglio else (basso, mz)
    y = basso * x
    return {"fattore": float(basso), "annuo": annuo(y), "discesa": disc(y), "per_anno": ast.per_anno_composto(y)}


def bitcoin_mille(d, cs: list) -> tuple:
    """Conto da 1.000 USDT: ordine netto della media, le vendite sotto 100 non si fanno. Ritorna il cambio di rendimento per giorno."""
    k0 = D0 - d.t0
    Ob = d.O[k0:k0 + N + 1, d.b]
    Fb = d.F[k0:k0 + N, d.b]
    k = 1000 * Q * LEVA / 1000                                # quantita' della compagna (su 1.000) -> quantita' del conto
    T = np.r_[sum(x["btc_qta"] for x in cs) * k, 0.0]
    teorico = sum(x["btc_tenuto"] for x in cs) * k
    V, vero = np.zeros(N), 0.0
    spese = np.zeros(N)
    c = d329.TAKER + d.scarto[d.b]
    vendite = saltate = 0
    for g in range(N + 1):
        prima, t = vero, T[g]
        diff = (t - vero) * Ob[g]
        if g and np.isclose(t, T[g - 1], rtol=0, atol=1e-12):
            pass                                              # l'obiettivo non cambia: nessun ordine
        elif t < 1e-12:
            vero = 0.0
        elif diff > 1e-9:
            vendite += 1
            if diff < 100 - 1e-9:
                saltate += 1
            else:
                vero = t
        elif diff < -1e-9:
            vero = t
        ordine = (vero - prima) * Ob[g]
        if ordine:
            spese[min(g if ordine > 0 else g - 1, N - 1)] += abs(ordine) * c
        if g < N:
            V[g] = vero
    spese_teoriche = sum(x["btc_spese"] for x in cs) * k
    dv = V - teorico
    delta = (-dv * np.diff(Ob) + dv * Ob[:N] * Fb - (spese - spese_teoriche)) / 1000
    return delta, {"vendite": int(vendite), "vendite_non_fatte": int(saltate)}


def monete_mille(d, cs: list, vmin: np.ndarray) -> dict:
    ordini = {}
    for x in cs:
        for k, v in x["entrate"].items():
            ordini[k] = ordini.get(k, 0.0) + v * Q * LEVA       # v su 1.000 della compagna -> USDT di un conto da 1.000
    val = np.array(list(ordini.values()))
    sotto = np.array([v < vmin[d.sim.index(s)] - 1e-9 for (_, s), v in ordini.items()])
    return {"ordini": len(val), "ordini_sotto_minimo": int(sotto.sum()), "quota_valore_non_comprabile": float(val[sotto].sum() / val.sum()),
            "ordine_mediano_usdt": float(np.median(val))}


def salva(s: pd.Series, nome: str, tipo: str) -> None:
    vault.controlla_serie(s, tipo)
    s.to_frame().to_csv(RIS / nome, float_format="%.12g")


def main() -> int:
    t_inizio = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    ds, dm = d330.Dati(), d329.Dati()
    assert ds.sim == dm.sim and ds.t0 == dm.t0

    # ------------------------------------------------ compagne, parita' e cancello
    comp_, rit, parita, salti_rit = {"sorelle": {}, "marea": {}}, {"sorelle": {}, "marea": {}}, {}, {}
    for v, H in d330.VARIANTI.items():
        pos, _ = d330.scegli(ds, H)
        comp_["sorelle"][v] = sorelle_giorni(ds, pos)
        pr, salti = d330.ritardate(ds, pos, H)
        rit["sorelle"][v] = sorelle_giorni(ds, pr)
        salti_rit[f"sorelle_{v}"] = salti["saltate_senza_apertura_o_fine_periodo"]
        comp_["marea"][v] = marea_giorni(dm, gambe_salvate(dm, v))
        g, s = gambe_ritardate(dm, v)
        rit["marea"][v] = marea_giorni(dm, g)
        salti_rit[f"marea_{v}"] = s
    for fam, cartella in (("sorelle", d330.RIS), ("marea", d329.RIS)):
        for v in "ABC":
            salvata = pd.read_csv(cartella / f"settimane_{v}.csv.gz", index_col=0)["netto"].reindex(LUNEDI).to_numpy()
            mia = comp_[fam][v]["c"].reshape(208, 7).sum(axis=1)
            parita[f"{fam}_{v}"] = float(np.max(np.abs(mia - salvata)))
    med = {fam: media([comp_[fam][v] for v in "ABC"]) for fam in comp_}
    med_rit = {fam: media([rit[fam][v] for v in "ABC"]) for fam in rit}
    attivi = {fam: tuple(int((med[fam]["u"][ANNO_G == a] > 1e-12).sum()) for a in ANNI) for fam in med}
    cancello = {"parita_scarto_massimo": parita, "giorni_attivi": attivi,
                "passa": bool(max(parita.values()) < 1e-4 and attivi == ATTIVI)}
    (RIS / "cancello.json").write_text(json.dumps(cancello, indent=1))
    print("parita' massima %.2e" % max(parita.values()), "attivi", attivi, "passa" if cancello["passa"] else "NON passa")
    if not cancello["passa"]:
        return 2

    # ------------------------------------------------ basi e versioni
    basi = {}
    for n, f in d318.BASI.items():
        s = pd.read_csv(f).set_index("giorno")["rendimento"]
        vault.controlla_serie(s)
        basi[n] = s.reindex(GIORNI).to_numpy(float)
        assert np.isfinite(basi[n]).all()
    q = quota(ds.pan, pd.Index(LUNEDI), False)
    f5 = settimane(basi["F5"])
    vmin = dm.vmin
    ris = {}
    for ver, fam in VERSIONI.items():
        cs, cr = [med[x] for x in fam], [med_rit[x] for x in fam]
        f = frazione_base(cs)
        gc, cp = guadagno_compagne(cs), passaggi(f)
        ob = ds.O[D0 - ds.t0:D0 - ds.t0 + N, ds.b]
        esposizione = 3 * f + sum(Q * LEVA * (x["lungo"] + x["btc_tenuto"] * ob) / 1000 for x in cs)
        carico = sum(x["u"] for x in cs)
        delta_btc, n_btc = bitcoin_mille(ds, cs)
        r = {"attivita": {str(a): {"giorni_attivi": int((carico[ANNO_G == a] > 1e-12).sum()), "carico_medio": float(carico[ANNO_G == a].mean()),
                                   "passaggi_costo": float(cp[ANNO_G == a].sum()), "esposizione_massima": float(esposizione[ANNO_G == a].max()),
                                   "compagne_lordo": float(sum(Q * LEVA * x["lordo"] for x in cs)[ANNO_G == a].sum()),
                                   "compagne_spese": float(sum(Q * LEVA * x["spese"] for x in cs)[ANNO_G == a].sum()),
                                   "compagne_funding": float(sum(Q * LEVA * x["funding"] for x in cs)[ANNO_G == a].sum()),
                                   "compagne_netto": float(gc[ANNO_G == a].sum())} for a in ANNI},
             "esposizione_massima": float(esposizione.max()),
             "posizioni_aperte_nelle_tre_varianti": int(sum(x["posizioni"] for x in cs)),
             "mille_monete": monete_mille(ds, cs, vmin), "mille_bitcoin": n_btc, "basi": {}}
        giorni_df = pd.DataFrame(index=pd.Index(GIORNI, name="giorno"))
        for nb, b_g in basi.items():
            x = criteri(b_g, cs, q)
            tot = insieme(b_g, cs)
            giorni_df[nb] = tot
            m, b = settimane(tot), settimane(b_g)
            rif = riferimento_g1(b, q)
            diff = m - b
            x["gruppi_F5"] = {n: {"settimane": int(s.sum()), "differenza_media": float(diff[s].mean())}
                              for n, s in (("sotto_-5", f5 < -0.05), ("da_-5_a_0", (f5 >= -0.05) & (f5 < 0)), ("da_0", f5 >= 0))}
            y = criteri(b_g, cr, q)
            x["ritardo"] = {k: y[k] for k in ("versione", "guadagno_sharpe", "p95_caso", "criteri", "si")}
            s22 = ANNO_W >= 2022
            x["senza_2021"] = {n: {"sharpe": sharpe(z[s22]), "annuo": annuo(z[s22]), "discesa": disc(z[s22])}
                               for n, z in (("versione", m), ("base", b), ("base_piu_btc", rif))}
            x["parita_discesa"] = {"base_piu_btc": alla_discesa(rif, x["versione"]["discesa"]),
                                   "base": alla_discesa(b, x["versione"]["discesa"])}
            x["mille_senza_copertura"] = mis(settimane(tot + delta_btc))
            x["discesa_giornaliera"] = {"versione": disc(tot), "base": disc(b_g)}
            peggiori = np.argsort(tot, kind="stable")[:10]
            x["dieci_giorni_peggiori"] = [{"giorno": str(np.datetime64(int(GIORNI[i]), "D")), "versione": float(tot[i]),
                                           "base_sola": float(b_g[i]), "base_ridotta": float(f[i] * b_g[i]), "compagne": float(gc[i]),
                                           "passaggi": float(cp[i]), "carico": float(carico[i])} for i in peggiori]
            r["basi"][nb] = x
            nome = f"settimane_{ver}.csv.gz" if nb == "F5" else f"miscela_{ver}_{nb}.csv.gz"
            salva(m.rename("netto").rename_axis("lunedi"), nome, "settimane")
        vault.controlla_serie(giorni_df, "giorni")
        giorni_df.to_csv(RIS / f"giorni_{ver}.csv.gz", float_format="%.12g")
        ris[ver] = r
        print(f"[{ver}] {time.time() - t_inizio:.0f}s", flush=True)
    cdf = pd.DataFrame({f"{n}_{fam}": med[fam][k] for fam in med for n, k in (("u", "u"), ("c", "c"))}, index=pd.Index(GIORNI, name="giorno"))
    vault.controlla_serie(cdf, "giorni")
    cdf.to_csv(RIS / "carico.csv.gz", float_format="%.12g")
    passano = [(x["guadagno_sharpe"], v, nb) for v, r in ris.items() for nb, x in r["basi"].items() if x["si"] == 7]
    scelta = max(passano)[1:] if passano else None
    (RIS / "risultati.json").write_text(json.dumps({"commit": cm, "seme": SEME, "cancello": cancello, "salti_ritardo": salti_rit,
                                                    "scelta_periodo_chiuso": scelta, "versioni": ris}, indent=1, default=float))
    registro = prove.CARTELLA / f"{ID}.csv"
    if "--registra" in sys.argv and not (registro.exists() and ",A_F5," in registro.read_text()):
        for v, r in ris.items():
            for nb, x in r["basi"].items():
                no = [k for k, s in x["criteri"].items() if not s]
                esito = "passa" if not no else (f"manca {','.join(no)}" if len(no) <= 2 else "no")
                m = x["versione"]
                prove.registra(ID, f"{v}_{nb}", {"versione": v, "base": nb, "quota": Q, "leva": LEVA, "compagne": list(VERSIONI[v]),
                                                 "periodo": "2021-01-04..2024-12-29"}, "giorno", N,
                               {"annuo": m["annuo"], "discesa": m["discesa"], "sharpe_52": m["sharpe"], "guadagno_sharpe": x["guadagno_sharpe"],
                                "per_anno": {str(a): z for a, z in m["per_anno"].items()}, "criteri": x["criteri"]},
                               esito, note="solo sviluppo; regole chiuse in feb44ff; codice non ancora committato", seme=SEME, commit=cm)
    for v, r in ris.items():
        for nb, x in r["basi"].items():
            m = x["versione"]
            print(v, nb, "annuo %+.1f disc %.1f sh %.2f" % (100 * m["annuo"], 100 * m["discesa"], m["sharpe"]),
                  "si", x["si"], "no:", "".join(k for k, s in x["criteri"].items() if not s))
    print("scelta", scelta, f"tempo {time.time() - t_inizio:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, "giorno", 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
