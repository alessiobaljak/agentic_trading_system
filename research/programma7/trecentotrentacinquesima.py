"""Prova 335 (TRECENTOTRENTACINQUESIMA.md con «Chiuso prima del calcolo», commit 9abe1e3): il flusso degli acquisti a mercato di tutto il
mercato, su Bitcoin ed Ether. A (media 1 giorno), B (7 giorni), C (7 giorni, deciso la domenica). 2021-2024 sui perpetui
(research/src/vault.py), 2018-2020 a pronti (research/data/p335 per il flusso, pannello della 332 per i prezzi).

Uso (dalla radice del repo):  python3 -W ignore -m research.programma7.trecentotrentacinquesima
Il cancello (tabella dei casi) si controlla prima di ogni rendimento. Le righe del registro si scrivono una volta sola.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma7 import duecentonovantacinquesima as d295, trecentocinquesima as d305, trecentodiciottesima as m318
from research.programma7 import trecentotrentacinquesima_scarico as sca335, trecentotrentaduesima as s332
from research.programma7.duecentocinquesima import quota
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_trecentotrentacinquesima"
ID = "trecentotrentacinquesima"
SEME, ESTRAZIONI = 380, 200
VARIANTI = {"A": (1, False), "B": (7, False), "C": (7, True)}
SCALA = "giorno (segnale alla chiusura di d, ordine all'apertura di d+1)"
MINIMI, PASSO = np.array([50.0, 20.0]), 0.001
COSTO, COSTO_ALLORA = 0.0005 + 0.0001, 0.001 + 0.0005          # commissione + scarto, per lato
CAPITALE = 1000.0
CANCELLO = {"A": [(171, 194, 35), (213, 152, 82), (162, 203, 89), (179, 187, 95)],
            "B": [(159, 206, 13), (189, 176, 12), (171, 194, 25), (178, 188, 27)],
            "C": [(146, 219, 7), (239, 126, 8), (182, 183, 9), (185, 181, 19)]}


def giorno(s: str) -> int:
    return (pd.Timestamp(s) - pd.Timestamp(0)).days


def data(g) -> str:
    return str(pd.Timestamp(int(g), unit="D").date())


def anni_di(g) -> np.ndarray:
    return pd.to_datetime(np.asarray(g) * 86400, unit="s").year.to_numpy()


# ---------------------------------------------------------------- dati e segnale
def dati_perpetui() -> dict:
    p = vault.pannello_sviluppo()
    V, TB = p["quote_volume"].copy(), p["taker_buy_quote_volume"].copy()
    via = [p["simboli"].index(s) for s in p["non_monete"] if s in p["simboli"]]
    V[:, via] = np.nan
    j = [p["simboli"].index(s) for s in ("BTCUSDT", "ETHUSDT")]
    g = np.arange(V.shape[0]) + int(p["t0"])
    return {"g": g, "F": flusso(V, TB, g), "O": p["open"][:, j], "C": p["close"][:, j], "H": p["high"][:, j], "L": p["low"][:, j],
            "fund": p["funding"][:, j], "inizio": giorno("2021-01-04"), "fine": giorno("2024-12-30"), "anni": (2021, 2022, 2023, 2024),
            "costo": COSTO, "pan": p, "monete": len(p["simboli"]) - len(via)}


def flusso(V, TB, g) -> pd.Series:
    """F(d) = somma(2 x acquisti a mercato - volume) / somma(volume) sulle monete con il dato quel giorno."""
    ok = np.isfinite(V) & np.isfinite(TB)
    v, b = np.where(ok, V, 0.0), np.where(ok, TB, 0.0)
    with np.errstate(invalid="ignore"):
        return pd.Series((2 * b - v).sum(1) / v.sum(1), index=g)


def dati_pronti() -> dict:
    elenco = json.loads((QUI / f"{ID}_scarico.json").read_text())["coppie"]
    for c, info in elenco.items():
        assert hashlib.sha256((sca335.DATI / f"{c}.csv").read_bytes()).hexdigest() == info["sha256"], f"impronta diversa: {c}"
    pan = s332.pannello()
    t0, T = int(pan["t0"]), pan["close"].shape[0]
    coppie = [c for c in sorted(elenco) if c != "BTCUSDT" and c[:-3] not in s332.FUORI and not c[:-3].endswith(("UP", "DOWN", "BULL", "BEAR"))]
    assert len(coppie) == 274
    V, TB = np.full((T, 275), np.nan), np.full((T, 275), np.nan)
    prezzo = np.full(T, np.nan)
    for k, c in enumerate(["BTCUSDT"] + coppie):
        d = pd.read_csv(sca335.DATI / f"{c}.csv")
        i = (d["open_time"] // 86_400_000).to_numpy(int) - t0
        assert i.min() >= 0 and i.max() < T and len(set(i)) == len(i), c
        if k == 0:
            prezzo[i] = d["close"].to_numpy()
            fatt = 1.0
        else:
            fatt = prezzo[i]
        V[i, k] = d["quote_volume"].to_numpy() * fatt
        TB[i, k] = d["taker_buy_quote_volume"].to_numpy() * fatt
    j = [pan["simboli"].index(s) for s in ("BTCUSDT", "ETHUSDT")]
    g = np.arange(T) + t0
    fuori = int((np.isfinite(V) & ((TB > V * (1 + 1e-9)) | (TB < 0))).sum())
    return {"g": g, "F": flusso(V, TB, g), "O": pan["open"][:, j], "C": pan["close"][:, j], "H": None, "L": None,
            "fund": np.zeros((T, 2)), "inizio": giorno("2018-01-01"), "fine": giorno("2020-12-28"), "anni": (2018, 2019, 2020),
            "costo": COSTO_ALLORA, "anomalie": fuori}


def segnale(x: pd.Series, k: int, domenica: bool) -> pd.Series:
    """Lo stato dopo la decisione alla chiusura di d (indice = d): +1, -1, 0 prima del primo superamento."""
    m = x.rolling(k).mean()
    sd = m.rolling(90).std(ddof=1)
    z = ((m - m.rolling(90).mean()) / sd).where(sd > 0)
    s = pd.Series(np.where(z > 0.5, 1.0, np.where(z < -0.5, -1.0, np.nan)), index=x.index)
    if domenica:
        s = s.where(pd.to_datetime(s.index * 86400, unit="s").dayofweek == 6)
    return s.ffill().fillna(0.0)


def tenuta(d: dict, stato: pd.Series, ritardo: int = 0) -> np.ndarray:
    """La posizione voluta nei giorni di tenuta [inizio, fine): decisa alla chiusura del giorno prima."""
    g = np.arange(d["inizio"], d["fine"])
    return stato.reindex(g - 1 - ritardo).to_numpy()


def conta_casi(d: dict, stato: pd.Series) -> list:
    """Come la tabella delle regole: per giorno di chiusura d, comprato, venduto e cambi nell'anno di d."""
    cambi = (stato != stato.shift(1)).to_numpy()
    y = anni_di(stato.index)
    return [(int((stato[y == a] > 0).sum()), int((stato[y == a] < 0).sum()), int(cambi[y == a].sum())) for a in d["anni"]]


# ---------------------------------------------------------------- il conto
def conto(d: dict, pos: np.ndarray, costo: float, completo: bool = False) -> dict:
    a, n = d["inizio"] - int(d["g"][0]), d["fine"] - d["inizio"]
    O = d["O"][a:a + n + 1]
    fund = d["fund"][a:a + n]
    assert len(O) == n + 1 and np.isfinite(O).all()
    lunedi = (np.arange(d["inizio"], d["fine"]) + 3) % 7 == 0
    E = np.empty(n + 1)
    E[0] = CAPITALE
    lordo, spese, funding = np.zeros(n), np.zeros(n), np.zeros(n)
    q = [0.0, 0.0]
    verso, saltati = 0.0, 0
    ops, op = [], None
    peggio, esposto = np.empty(n), np.zeros(n)
    Ol, fl, pl = O.tolist(), fund.tolist(), pos.tolist()
    for h in range(n):
        e, p = E[h], pl[h]
        chiusa = aperta = 0.0
        if p != verso or lunedi[h]:
            for j in (0, 1):
                px = Ol[h][j]
                nuova = p * (int(0.5 * e / px / PASSO + 1e-9) * PASSO)
                delta = abs(nuova - q[j])
                if delta < 1e-12:
                    continue
                if p != verso:          # cambio di verso: la vecchia si chiude sempre; la nuova si apre solo se arriva al minimo
                    if p != 0 and abs(nuova) * px < MINIMI[j]:
                        saltati += 1
                        nuova, delta = 0.0, abs(q[j])
                elif p != 0 and delta * px < MINIMI[j]:
                    saltati += 1
                    continue
                if p != verso:          # la parte che chiude va all'operazione di prima, quella che apre alla nuova
                    chiusa += abs(q[j]) * px * costo
                    aperta += abs(nuova) * px * costo
                else:
                    aperta += delta * px * costo
                q[j] = nuova
        if p != verso:
            if op is not None:
                op["netto"] -= chiusa
                op["spese"] += chiusa
                op["uscita"] = d["inizio"] + h
                ops.append(op)
            op = None if p == 0 else {"entrata": d["inizio"] + h, "verso": int(p), "conto": e, "lordo": 0.0, "spese": 0.0,
                                      "funding": 0.0, "netto": 0.0}
            verso = p
        g = q[0] * (Ol[h + 1][0] - Ol[h][0]) + q[1] * (Ol[h + 1][1] - Ol[h][1])
        f = q[0] * Ol[h][0] * fl[h][0] + q[1] * Ol[h][1] * fl[h][1]
        if op is not None:
            op["lordo"] += g
            op["spese"] += aperta
            op["funding"] += f
            op["netto"] += g - aperta - f
        lordo[h], spese[h], funding[h] = g, chiusa + aperta, f
        E[h + 1] = e + g - chiusa - aperta - f
        esposto[h] = (abs(q[0]) * Ol[h][0] + abs(q[1]) * Ol[h][1]) / e
        if completo and d["H"] is not None:
            X = d["L"][a + h] if p > 0 else d["H"][a + h]
            peggio[h] = e - chiusa - aperta - f + q[0] * (X[0] - Ol[h][0]) + q[1] * (X[1] - Ol[h][1])
    assert np.isfinite(E).all() and (E > 0).all()
    if op is not None:
        op["uscita"] = d["fine"]
        ops.append(op)
    giorni = np.arange(d["inizio"], d["fine"])
    lun = giorni[::7]
    base = E[:-1:7]
    w = pd.Series(E[7::7] / base - 1, index=lun, name="netto")
    assert len(w) == n // 7 == len(d["anni"]) * 52
    out = {"w": w, "giorni": pd.Series(E[1:] / E[:-1] - 1, index=giorni), "E": E, "saltati": saltati}
    if not completo:
        return out
    out["voci"] = {k: pd.Series(np.add.reduceat(v, np.arange(0, n, 7)) / base, index=lun) for k, v in
                   (("lordo", lordo), ("spese", spese), ("funding", funding))}
    assert np.allclose(w, out["voci"]["lordo"] - out["voci"]["spese"] - out["voci"]["funding"])
    t = pd.DataFrame(ops)
    for k in ("lordo", "spese", "funding", "netto"):
        t[k] = t[k] / t["conto"]
    t["durata"] = t["uscita"] - t["entrata"]
    out["ops"] = t[["uscita", "entrata", "verso", "durata", "lordo", "spese", "funding", "netto"]].rename(
        columns={"uscita": "giorno_uscita", "entrata": "giorno_entrata"})
    pos_ser = pd.Series(pos, index=giorni)
    cambi = (pos_ser * pos_ser.shift(1)) < 0
    out["cambi"] = cambi
    out["esposizione_max"], out["esposizione_media"] = float(esposto.max()), float(esposto.mean())
    out["giorni_fermi"] = int((pos == 0).sum())
    picco = np.maximum.accumulate(E)
    out["calo_giornaliero"] = float((E / picco - 1).min())
    if d["H"] is not None:
        out["peggio"] = {"giorno": float((peggio / E[:-1] - 1).min()),
                         "settimana": float((np.minimum.reduceat(peggio, np.arange(0, n, 7)) / base - 1).min()),
                         "calo_massimo": float((peggio / picco[:-1] - 1).min())}
    return out


def per_anno_w(w: pd.Series, anni) -> dict:
    y = np.asarray(ast._anni(w)[1])
    return {a: float(w[y == a].sum()) for a in anni}


def misure_ops(t: pd.DataFrame) -> dict:
    x = t["netto"]
    su, giu = x[x > 0], x[x <= 0]
    m = lambda s, f: float(getattr(s, f)()) if len(s) else None
    return {"operazioni": len(t), "durata_media": m(t["durata"], "mean"), "quota_vinte": float((x > 0).mean()) if len(x) else None,
            "vincita_media": m(su, "mean"), "perdita_media": m(giu, "mean"), "operazione_peggiore": m(x, "min")}


def a_caso(d: dict, pos: np.ndarray, settimanale: bool, vero: float) -> dict:
    """Spostamenti circolari delle posizioni tenute dentro ogni anno; la C a settimane intere (anno del lunedi')."""
    passo = 7 if settimanale else 1
    unita = pos[::passo]
    anni = anni_di(np.arange(d["inizio"], d["fine"], passo))
    rng = np.random.default_rng(SEME)
    netti = []
    for _ in range(ESTRAZIONI):
        u = unita.copy()
        for a in d["anni"]:
            i = np.flatnonzero(anni == a)
            u[i] = np.roll(unita[i], int(rng.integers(1, len(i))))
        netti.append(float(conto(d, np.repeat(u, passo), d["costo"])["w"].sum()))
    netti = np.array(netti)
    return {"estrazioni": ESTRAZIONI, "percentile_del_vero": float((netti < vero).mean() * 100), "media": float(netti.mean()),
            "p05": float(np.quantile(netti, .05)), "p95": float(np.quantile(netti, .95))}


def prova(d: dict, v: str) -> dict:
    k, dom = VARIANTI[v]
    stato = segnale(d["F"], k, dom)
    pos = tenuta(d, stato)
    c = conto(d, pos, d["costo"], completo=True)
    w, ops = c["w"], c["ops"]
    anni = d["anni"]
    y_op = anni_di(ops["giorno_entrata"])
    y_w = np.asarray(ast._anni(w)[1])
    voci = {n: per_anno_w(s, anni) for n, s in c["voci"].items()}
    cambi_y = anni_di(c["cambi"].index)
    r = {"netto": float(w.sum()), "composto": comp(w), "discesa_settimanale": disc(w), "discesa_giornaliera": c["calo_giornaliero"],
         "sharpe_52": sharpe(w), "settimana_peggiore": float(w.min()), "giorno_peggiore": float(c["giorni"].min()),
         "lordo": float(c["voci"]["lordo"].sum()), "spese": float(c["voci"]["spese"].sum()), "funding": float(c["voci"]["funding"].sum()),
         "cambi": int(c["cambi"].sum()), "aggiustamenti_saltati": c["saltati"], "giorni_fermi": c["giorni_fermi"],
         "esposizione_max": c["esposizione_max"], "esposizione_media": c["esposizione_media"], "prezzi_peggiori": c.get("peggio"),
         **misure_ops(ops),
         "per_anno": {a: {"netto": float(w[y_w == a].sum()), "composto": comp(w[y_w == a]), "lordo": voci["lordo"][a],
                          "spese": voci["spese"][a], "funding": voci["funding"][a], "cambi": int(c["cambi"][cambi_y == a].sum()),
                          "settimana_peggiore": float(w[y_w == a].min()), **misure_ops(ops[y_op == a])} for a in anni}}
    # i cinque controlli
    rit = conto(d, tenuta(d, stato, 1), d["costo"])["w"]
    r["ritardo"] = {"netto": float(rit.sum()), "per_anno": per_anno_w(rit, anni)}
    rend = pd.DataFrame(d["C"], index=d["g"])
    rend = (rend / rend.shift(1) - 1).mean(axis=1, skipna=False)
    pp = tenuta(d, segnale(rend, k, dom))
    wp = conto(d, pp, d["costo"])["w"]
    r["prezzo"] = {"netto": float(wp.sum()), "per_anno": per_anno_w(wp, anni), "giorni_uguali": float((pp == pos).mean())}
    r["caso"] = a_caso(d, pos, dom, r["netto"])
    migliori = c["giorni"].nlargest(5)
    r["senza_5_giorni"] = float(w.sum() - migliori.sum())
    r["cinque_giorni_migliori"] = [(data(i), float(x)) for i, x in migliori.items()]
    for nome, p in (("solo_comprato", np.where(pos > 0, pos, 0.0)), ("solo_venduto", np.where(pos < 0, pos, 0.0))):
        x = conto(d, p, d["costo"])["w"]
        r[nome] = {"netto": float(x.sum()), "per_anno": per_anno_w(x, anni)}
    return {"mis": r, "w": w, "ops": ops, "stato": stato, "pos": pos}


def main() -> int:
    t_in = time.time()
    RIS.mkdir(exist_ok=True)
    cm = prove._commit()
    D = dati_perpetui()
    casi = {v: conta_casi(D, segnale(D["F"], *VARIANTI[v])) for v in VARIANTI}
    if casi != CANCELLO:
        print("cancello NON passa", casi)
        return 2
    print("cancello passa")
    P = dati_pronti()
    ris, serie = {}, {}
    for v in VARIANTI:
        x, y = prova(D, v), prova(P, v)
        std = conto(P, y["pos"], COSTO)["w"]
        ris[v] = {"2021_2024": x["mis"], "2018_2020": y["mis"],
                  "2018_2020_costi_di_partenza": {"netto": float(std.sum()), "per_anno": per_anno_w(std, P["anni"])}}
        serie[v] = x["w"]
        vault.controlla_serie(x["w"], "settimane")
        x["w"].rename_axis("lunedi").to_frame().to_csv(RIS / f"settimane_{v}.csv.gz")
        y["w"].rename_axis("lunedi").to_frame().to_csv(RIS / f"controllo_settimane_{v}.csv.gz")
        ops = x["ops"].set_index("giorno_uscita")
        vault.controlla_serie(ops)
        ops.to_csv(RIS / f"operazioni_{v}.csv.gz", float_format="%.10g")
        y["ops"].set_index("giorno_uscita").to_csv(RIS / f"controllo_operazioni_{v}.csv.gz", float_format="%.10g")

    # esami
    bt = vault.pannello_sviluppo()
    q = quota(bt, pd.Index(d295.LUNEDI), False)
    basi = {n: d295.base_settimane(f) for n, f in m318.BASI.items()}
    f5 = basi["F5"]
    gruppi = {"F5 sotto -5%": f5 < -0.05, "F5 da -5% a 0": (f5 >= -0.05) & (f5 < 0), "F5 da 0 in su": f5 >= 0}
    ex = ast.esame({f"335 {v}": s for v, s in serie.items()}, [f"335 {v}" for v in serie])
    for v, w in serie.items():
        r = ris[v]
        assert w.index.equals(f5.index)
        e = ex["candidate"][f"335 {v}"]["in_vigore"]
        r["esame_da_sola"] = {k: e[k] for k in ("esito", "probabilita", "t", "per_anno", "ogni_anno_positivo", "settimane_usate")}
        r["gruppi_F5"] = {n: {"settimane": int(s.sum()), "media": float(w[s].mean())} for n, s in gruppi.items()}
        veto = not r["gruppi_F5"]["F5 sotto -5%"]["media"] > 0
        r["compagne"] = {}
        for n, b in basi.items():
            c = d305.compagna(w, b, q)
            c["correlazione"] = float(np.corrcoef(b, w)[0, 1])
            c["veto_F5_sotto_5"] = veto
            c["esito"] = bool(c["passa"] and not veto)
            r["compagne"][n] = c
        r["passa_da_sola"] = e["esito"] == "PROMETTENTE"
        r["passa_compagna"] = [n for n, c in r["compagne"].items() if c["esito"]]
        r["netto_2018_2020_positivo"] = r["2018_2020"]["netto"] > 0
        r["verso_il_periodo_chiuso"] = bool((r["passa_da_sola"] or r["passa_compagna"]) and r["netto_2018_2020_positivo"])
        mancano = {n: sum(not c[k] for k in ("a_sharpe_piu_0_10", "b_discesa", "c_anni_negativi", "d_meglio_base_piu_btc", "e_contro_il_caso"))
                   for n, c in r["compagne"].items()}
        r["criteri_mancanti"] = mancano
        r["da_rifare_con_i_giorni_del_2022"] = bool(r["passa_da_sola"] or r["passa_compagna"] or 1 in mancano.values())

    puro = lambda o: json.loads(json.dumps(o, default=lambda z: z.item() if hasattr(z, "item") else str(z)))
    (RIS / "risultati.json").write_text(json.dumps(puro({"commit": cm, "seme": SEME, "casi": casi, "monete_perpetui": D["monete"],
                                                        "acquisti_fuori_limite_a_pronti": P["anomalie"], "varianti": ris}), indent=1, ensure_ascii=False))

    reg = prove.CARTELLA / f"{ID}.csv"
    gia = set(pd.read_csv(reg)["id_variante"]) if reg.exists() else set()
    for v, (k, dom) in VARIANTI.items():
        if v in gia:
            continue
        r = ris[v]
        x = r["2021_2024"]
        prove.registra(ID, v, {"variante": v, "k": k, "solo_domenica": dom, "fascia": 0.5, "finestra": 90,
                               "periodo": "2021-01-04..2024-12-29", "controllo": "2018-01-01..2020-12-27"}, SCALA, x["operazioni"],
                       puro({"netto": x["netto"], "composto": x["composto"], "sharpe_52": x["sharpe_52"], "discesa": x["discesa_giornaliera"],
                             "t": r["esame_da_sola"]["t"], "probabilita": r["esame_da_sola"]["probabilita"],
                             "netto_2018_2020": r["2018_2020"]["netto"], "compagna": r["passa_compagna"],
                             "F5_sotto_5": r["gruppi_F5"]["F5 sotto -5%"]["media"]}),
                       "passa" if r["passa_da_sola"] or r["passa_compagna"] else "non passa",
                       note="regole chiuse 9abe1e3; codice non ancora committato", seme=SEME, commit=cm)

    for v, r in ris.items():
        a, b = r["2021_2024"], r["2018_2020"]
        print(v, "netto", " ".join(f"{100 * x['netto']:+.1f}" for x in [*b["per_anno"].values(), *a["per_anno"].values()]),
              f"| tot {100 * a['netto']:+.1f} / {100 * b['netto']:+.1f} | t {r['esame_da_sola']['t']:.2f} p {r['esame_da_sola']['probabilita']:.2f} {r['esame_da_sola']['esito']}",
              "| F5", " ".join(f"{100 * g['media']:+.2f}" for g in r["gruppi_F5"].values()), "| compagna", r["passa_compagna"], r["criteri_mancanti"])
    print(f"tempo {time.time() - t_in:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
