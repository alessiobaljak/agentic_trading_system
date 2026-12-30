"""Prova 332 (TRECENTOTRENTADUESIMA.md con «Chiuso prima del calcolo», commit 3d55542): le sorelle (330 A, B, C) e la marea (329 B, C) sul
2018-2020, mercato a pronti, coppie in Bitcoin, senza funding e senza minimi. Il codice delle due prove è riusato senza modifiche: qui si
costruisce il pannello, si cambiano le date e i costi. Unico ritocco: in `conto` della 330 il controllo «208 settimane» diventa 156.

Uso (dalla radice del repo):  python3 -W ignore -m research.programma7.trecentotrentaduesima
"""
from __future__ import annotations

import hashlib
import inspect
import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma7 import trecentotrentesima as s330, trecentoventinovesima as m329
from research.programma7.duecentoventiquattresima import comp, disc, sharpe
from research.src import prove, vault

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
DATI = RADICE / "research" / "data" / "p332"
RIS = QUI / "risultati_trecentotrentaduesima"
ID = "trecentotrentaduesima"
SEME, ESTRAZIONI, SOGLIA_CASO = 332, 300, 285
SCALA = "giorno (segnale alla chiusura, entrata all'apertura dopo)"
ANNI = (2018, 2019, 2020)
FUORI = {"TUSD", "PAX", "SUSD", "DAI", "PAXG", "USDC", "USDS", "BUSD", "EUR", "GBP", "AUD", "WBTC", "BTCB", "RENBTC"}
COSTI = {"partenza": None, "allora": (0.001, 0.0005)}            # (commissione, scarto) per lato; None = quelli delle prove di partenza
CANCELLO = {"esplosioni": [310, 242, 293], "entrate": {"A": [920, 990, 1065], "B": [1147, 1135, 1300], "C": [615, 650, 710]},
            "marea": [12, 12, 13]}


def giorno(*a) -> int:
    return (pd.Timestamp(*a) - pd.Timestamp(0)).days


LUNEDI = np.arange(giorno(2018, 1, 1), giorno(2020, 12, 28), 7)


def pannello() -> dict:
    elenco = json.loads((QUI / f"{ID}_scarico.json").read_text())["coppie"]
    D = {}
    for c, info in elenco.items():
        f = DATI / f"{c}.csv"
        assert hashlib.sha256(f.read_bytes()).hexdigest() == info["sha256"], f"impronta diversa: {c}"
        d = pd.read_csv(f)
        d["g"] = (d["open_time"] // 86_400_000).astype(int)
        assert d["g"].is_unique and len(d) == info["righe"] and (d[["open", "close"]] > 0).all().all(), c
        D[c] = d
    t0, fine = min(int(d.g.min()) for d in D.values()), max(int(d.g.max()) for d in D.values())
    assert fine <= giorno(2020, 12, 31)
    T = fine - t0 + 1
    b = D["BTCUSDT"]
    bo, bc, bv = (np.full(T, np.nan) for _ in range(3))
    bo[b.g - t0], bc[b.g - t0], bv[b.g - t0] = b.open, b.close, b.quote_volume
    coppie = [c for c in sorted(D) if c != "BTCUSDT" and c[:-3] not in FUORI and not c[:-3].endswith(("UP", "DOWN", "BULL", "BEAR"))]
    assert len(coppie) == 274
    S = len(coppie) + 1
    O, C, V = (np.full((T, S), np.nan) for _ in range(3))
    O[:, 0], C[:, 0], V[:, 0] = bo, bc, bv
    for k, c in enumerate(coppie, 1):
        d = D[c]
        i = d.g.to_numpy() - t0
        O[i, k] = d.open.to_numpy() * bo[i]
        C[i, k] = d.close.to_numpy() * bc[i]
        V[i, k] = d.quote_volume.to_numpy() * bc[i]
    return {"open": O, "high": np.fmax(O, C), "low": np.fmin(O, C), "close": C, "quote_volume": V, "funding": np.zeros((T, S)),
            "simboli": ["BTCUSDT"] + [c[:-3] + "USDT" for c in coppie], "t0": t0}


def prepara():
    pan = pannello()
    vault.pannello_sviluppo = lambda: pan
    s330.d295.LUNEDI, s330.ANNI = LUNEDI, ANNI
    m329.LUNEDI, m329.ANNI = LUNEDI, ANNI
    src = inspect.getsource(s330.conto)
    assert src.count("len(w) == 208") == 1
    spazio = dict(vars(s330))
    exec(src.replace("len(w) == 208", f"len(w) == {len(LUNEDI)}"), spazio)
    d = s330.Dati()
    d.corr.pop(d.primo - 1, None)                                 # primo segnale il 1° gennaio 2018
    m = m329.Dati()
    m.vmin, m.qmin = np.zeros_like(m.vmin), np.zeros_like(m.qmin)
    return d, m, spazio["conto"]


def cancello(d, m, scelte) -> dict:
    sig = range(d.primo, d.fine - 1)
    espl = [int(sum(d.E[i].sum() for i in sig if d.anni[i] == a)) for a in ANNI]
    entrate = {v: [int(sum(d.anni[p["e"]] == a for p in s[0])) for a in ANNI] for v, s in scelte.items()}
    marea = [0, 0, 0]
    for lun in LUNEDI:
        k = int(lun) - m.t0
        if m.segnale(k, m.universo(k)) is not None:
            marea[m329.anno(lun) - ANNI[0]] += 1
    out = {"esplosioni": espl, "entrate": entrate, "marea": marea}
    out["passa"] = all(out[k] == CANCELLO[k] for k in CANCELLO)
    return out


def metti_costi(d, m, base: dict, quali: str):
    c = COSTI[quali]
    s330.TAKER = m329.TAKER = base["taker"] if c is None else c[0]
    d.scarto = base["scarto_d"] if c is None else np.full_like(base["scarto_d"], c[1])
    m.scarto = base["scarto_m"] if c is None else np.full_like(base["scarto_m"], c[1])


def conto330(d, conto, pos):
    conto.__globals__["TAKER"] = s330.TAKER
    return conto(d, pos, 0.0)


def voci330(d, c) -> dict:
    o, w = c["ops"], c["w"]
    anno_e = d.anni[o["giorno_entrata"].to_numpy() - d.t0]
    anni_w = np.asarray(ast._anni(w)[1])

    def blocco(oo, mask):
        r = s330.misure_op(oo)
        r.pop("peggiore_coi_minimi")
        r |= {f"conto_{n}": float(s[mask].sum()) / 1000.0 for n, s in c["voci"].items()}
        r |= {"netto_su_capitale": float(w[mask].sum()), "settimana_peggiore": float(w[mask].min())}
        return r

    return {"tutto": blocco(o, np.ones(len(w), bool)), "per_anno": {a: blocco(o[anno_e == a], anni_w == a) for a in ANNI},
            "vendite_bitcoin": c["n_bitcoin"], "posizioni_max": c["posizioni_max"]}


def voci329(w, o, cont) -> dict:
    r = m329.misure(w, o, cont)
    for x in [r, *r["per_anno"].values()]:
        x.pop("discesa_prezzi_peggiori")
        x.pop("perdita_dentro_la_settimana")
    return r


def riassunto(w: pd.Series) -> dict:
    anni = np.asarray(ast._anni(w)[1])
    return {"netto": float(w.sum()), "composto": comp(w), "per_anno": {a: float(w[anni == a].sum()) for a in ANNI},
            "discesa": disc(w), "sharpe_52": sharpe(w), "settimana_peggiore": float(w.min()),
            "senza_le_5_migliori": float(w.sum() - w.nlargest(5).sum()),
            "cinque_migliori": [{"lunedi": s330.sc.data(int(i)), "netto": float(x)} for i, x in w.nlargest(5).items()]}


def main() -> int:
    t_in = time.time()
    reg = prove.CARTELLA / f"{ID}.csv"
    nel_registro = reg.exists() and "330A" in set(pd.read_csv(reg)["id_variante"])      # chi riproduce la prova non aggiunge righe
    cm = prove._commit()
    RIS.mkdir(exist_ok=True)
    d, m, conto = prepara()
    base = {"taker": s330.TAKER, "scarto_d": d.scarto.copy(), "scarto_m": m.scarto.copy()}
    assert m329.TAKER == base["taker"] == 0.0005
    scelte = {v: s330.scegli(d, H) for v, H in s330.VARIANTI.items()}
    canc = cancello(d, m, scelte)
    (RIS / "cancello.json").write_text(json.dumps(canc))
    print("cancello", "passa" if canc["passa"] else "NON passa")
    if not canc["passa"]:
        return 2

    serie, vers, ctrl = {}, {}, {}
    for quali in COSTI:
        metti_costi(d, m, base, quali)
        w, mis = {}, {}
        for v, H in s330.VARIANTI.items():
            pos, salti = scelte[v]
            c = conto330(d, conto, pos)
            k = "330" + v
            w[k], mis[k] = c["w"], voci330(d, c) | {"salti": salti}
            for nome, p in (("meno_correlate", s330.scegli(d, H, basse=True)[0]), ("ritardo", s330.ritardate(d, pos, H)[0])):
                w[f"{nome}_{k}"] = conto330(d, conto, p)["w"]
            if quali == "allora":
                c["ops"].sort_values(["giorno_uscita", "giorno_entrata", "moneta"], kind="stable").to_csv(
                    RIS / f"controllo_operazioni_{k}.csv.gz", index=False, float_format="%.10g")
        for v in "BC":
            k = "329" + v
            x, o, cont = m.calcola(v)
            w[k], mis[k] = x.netto, voci329(x, o, cont)
            w[f"ritardo_{k}"] = m.calcola(v, ritardo=1)[0].netto
            g = m.calcola(v, giovedi=True)[0]
            w[f"giovedi_{k}"] = g.netto
            w[f"aperta_{k}"], w[f"aperta_giovedi_{k}"] = x.aperta, g.aperta
            if quali == "allora":
                o.sort_values("giorno_uscita", kind="stable").to_csv(RIS / f"controllo_operazioni_{k}.csv.gz", index=False, float_format="%.10g")
        for pref in ("", "meno_correlate_", "ritardo_"):
            w[pref + "sorelle"] = sum(w[f"{pref}330{v}"] for v in "ABC") / 3
        for pref in ("", "ritardo_", "giovedi_"):
            w[pref + "marea"] = (w[pref + "329B"] + w[pref + "329C"]) / 2
        serie[quali], vers[quali] = w, mis

    # caso (sorelle), solo con i costi di allora: la matrice delle correlazioni diventa casuale dove è calcolabile
    metti_costi(d, m, base, "allora")
    vera, casi = d.corr, []
    for k in range(ESTRAZIONI):
        rng = np.random.default_rng([SEME, k])
        d.corr = {i: (xs, el, np.where(np.isfinite(M), rng.random(M.shape), np.nan)) for i, (xs, el, M) in sorted(vera.items())}
        casi.append(sum(conto330(d, conto, s330.scegli(d, H)[0])["w"] for H in s330.VARIANTI.values()) / 3)
    d.corr = vera
    casi = np.array([x.sum() for x in casi])
    np.savetxt(RIS / "controllo_caso.csv", casi, header="netto", comments="", fmt="%.10g")

    ris = {}
    for quali, w in serie.items():
        nomi = ["330A", "330B", "330C", "329B", "329C", "sorelle", "marea"]
        assert all(len(w[n]) == 156 and not w[n].isna().any() for n in nomi)
        # `esame` taglia le serie nuove alle settimane 2021-2026: le 2018-2020 si passano come mazzo già fatto (`base`), tolte come lui
        # solo le settimane ferme prima della prima operata. Il mazzo contiene solo queste sette serie.
        es = ast.esame(None, nomi, base=({n: w[n].iloc[np.flatnonzero(w[n].to_numpy() != 0)[0]:] for n in nomi}, []))
        r = {}
        for n in nomi:
            e = es["candidate"][n]["in_vigore"]
            r[n] = riassunto(w[n]) | {"esame": {k: e[k] for k in ("esito", "probabilita", "t")}}
        for n, x in vers[quali].items():
            r[n]["misure"] = x
        for n in ("sorelle", "marea"):
            r[n]["ritardo"] = float(w["ritardo_" + n].sum())
        r["sorelle"]["meno_correlate"] = float(w["meno_correlate_sorelle"].sum())
        r["sorelle"]["meno_correlate_per_anno"] = riassunto(w["meno_correlate_sorelle"])["per_anno"]
        for n, pref in (("aperta", ""), ("aperta_giovedi", "giovedi_")):
            a = (w[n + "_329B"] | w[n + "_329C"]).to_numpy()
            r["marea"][pref + "settimane_aperte"] = int(a.sum())
            r["marea"][pref + "media_settimana_aperta"] = float(w[pref + "marea"][a].mean())
        r["marea"]["giovedi_netto"] = float(w["giovedi_marea"].sum())
        ris[quali] = r
        for n in nomi:
            suff = "" if quali == "allora" else "_costi_di_partenza"
            nome = {"sorelle": "media_sorelle", "marea": "media_marea"}.get(n, n)
            s = w[n].rename("netto")
            s.index.name = "lunedi"
            vault.controlla_serie(s, "settimane")
            s.to_frame().to_csv(RIS / f"controllo_settimane_{nome}{suff}.csv.gz")

    criteri = {}
    for quali, r in ris.items():
        S, M = r["sorelle"], r["marea"]
        sopra = int((S["netto"] > casi).sum()) if quali == "allora" else None
        out = {}
        for n, x in (("sorelle", S), ("marea", M)):
            c = {"1_netto_positivo": x["netto"] > 0, "2_due_anni_su_tre": sum(v > 0 for v in x["per_anno"].values()) >= 2,
                 "4_ritardo": x["ritardo"] > 0, "5_senza_5_migliori": x["senza_le_5_migliori"] > 0}
            if n == "marea":
                c["3_meglio_del_riferimento"] = x["media_settimana_aperta"] > x["giovedi_media_settimana_aperta"]
            elif quali == "allora":
                c["3_meglio_del_riferimento"] = sopra >= SOGLIA_CASO and x["netto"] > x["meno_correlate"]
            out[n] = {k: bool(c[k]) for k in sorted(c)}
        criteri[quali] = out
    caso = {"estrazioni": ESTRAZIONI, "battute": int((ris["allora"]["sorelle"]["netto"] > casi).sum()), "media": float(casi.mean()),
            "p05": float(np.quantile(casi, 0.05)), "mediana": float(np.median(casi)), "p95": float(np.quantile(casi, 0.95)),
            "massimo": float(casi.max())}
    confermate = {n: all(c.values()) and len(c) == 5 for n, c in criteri["allora"].items()}
    puro = lambda o: json.loads(json.dumps(o, default=lambda z: z.item() if hasattr(z, "item") else str(z)))
    (RIS / "risultati.json").write_text(json.dumps(puro({"commit": cm, "seme": SEME, "cancello": canc, "criteri": criteri,
                                                        "confermate": confermate, "caso": caso, "costi": ris}), indent=1, ensure_ascii=False))

    for v in ([] if nel_registro else ["330A", "330B", "330C", "329B", "329C"]):
        x = ris["allora"][v]
        comp_n = "sorelle" if v.startswith("330") else "marea"
        n = sum(canc["entrate"][v[-1]]) if comp_n == "sorelle" else x["misure"]["entrate_settimane"]
        prove.registra(ID, v, {"prova_di_partenza": v[:3], "variante": v[-1], "periodo": "2018-01-01..2020-12-28", "mercato": "a pronti",
                               "costi": "0.15% per lato; accanto quelli di partenza", "estrazioni": ESTRAZIONI},
                       SCALA, n, puro({"netto": x["netto"], "per_anno": x["per_anno"], "discesa": x["discesa"], "sharpe_52": x["sharpe_52"],
                                       "t": x["esame"]["t"], "probabilita": x["esame"]["probabilita"],
                                       "netto_costi_di_partenza": ris["partenza"][v]["netto"]}),
                       "confermata" if confermate[comp_n] else "non confermata",
                       note=f"esito della compagna {comp_n} (media delle versioni); regole 3d55542; codice non committato", seme=SEME, commit=cm)

    for n in ["330A", "330B", "330C", "sorelle", "329B", "329C", "marea"]:
        print(n, " | ".join(f"{q} {100 * r[n]['netto']:+.1f}% " + " ".join(f"{100 * v:+.1f}" for v in r[n]["per_anno"].values())
                            for q, r in ris.items()))
    print(criteri, confermate)
    print("caso", {k: round(v, 3) for k, v in caso.items()}, f"tempo {time.time() - t_in:.0f}s")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception:
        prove.registra(ID, "errore", {"variante": "tutte"}, SCALA, 0, {}, "errore",
                       note=traceback.format_exc()[-300:].replace("\n", " | "), seme=SEME)
        raise
