"""Prova 368 (TRECENTOSESSANTOTTESIMA.md): larghezza del mercato a mezzogiorno, paniere di 20 monete fino a mezzanotte.
Uso, dalla radice: python3 -m research.programma7.trecentosessantottesima
Per il periodo chiuso, solo a prova aperta: le.apri(368) e DAL/AL nuovi."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6 import asticella
from research.src import lettori as le, vault
from research.src.prove import registra

OUT = Path(__file__).resolve().parent / "risultati_trecentosessantottesima"
PROVA, SEME = "trecentosessantottesima", 368
EPOCA = pd.Timestamp("1970-01-01")
DAL, AL = (pd.Timestamp("2021-01-01") - EPOCA).days, (pd.Timestamp("2024-12-31") - EPOCA).days
H0, HF = DAL * 24, (AL + 1) * 24
VERSIONI = {"A": (1, -1), "B": (1,), "C": (-1,)}
anno = lambda d: (EPOCA + pd.Timedelta(days=int(d))).year


def prepara():
    pan = le.giornaliere()
    t0, nomi, qv = int(pan["t0"]), pan["simboli"], pan["quote_volume"]
    vivo = np.isfinite(pan["close"]) & (qv > 0)
    uni, paniere = {}, {}
    for d in range(DAL, AL + 1):
        i = d - t0
        ok = np.flatnonzero(vivo[i - 30:i].all(0))
        med = np.round(np.median(qv[i - 30:i, ok], axis=0), 12)
        ordine = [int(j) for _, _, j in sorted((-m, nomi[j], j) for m, j in zip(med, ok))][:100]
        uni[d] = ordine
        paniere[d] = [j for j in ordine if nomi[j] not in ("BTCUSDT", "ETHUSDT")][:20]
    usate = sorted({j for v in uni.values() for j in v})
    n_ore = HF - H0
    px = {k: np.full((n_ore, len(nomi)), np.nan) for k in le.OHLC}
    fun, senza_ore, senza_fun = {}, [], []
    for j in usate:
        try:
            o = le.ore(nomi[j])
        except le.DatoMancante:
            senza_ore.append(nomi[j])
            continue
        o = o[(o.index >= H0) & (o.index < HF)]
        for k in le.OHLC:
            px[k][o.index.to_numpy(dtype=np.int64) - H0, j] = o[k].to_numpy()
        try:
            f = le.funding(nomi[j])
            ore_f = -(-np.round(f["ts"].to_numpy() / 60_000).astype(np.int64) // 60)
            fun[j] = {}
            for h, t in zip(ore_f.tolist(), f["tasso"].tolist()):
                fun[j][h] = fun[j].get(h, 0.0) + t
        except le.DatoMancante:
            senza_fun.append(nomi[j])
            fun[j] = {}
    giorno_vivo = np.repeat(vivo[DAL - t0:AL - t0 + 1], 24, axis=0)
    scambia = np.isfinite(px["open"]) & giorno_vivo                      # ora in cui si può eseguire
    ultima = np.where(scambia, px["close"], np.nan)
    ultima = pd.DataFrame(ultima).ffill().to_numpy()                     # ultima chiusura con scambi
    stim = pan["funding_stimato"]
    return dict(t0=t0, nomi=nomi, uni=uni, paniere=paniere, px=px, fun=fun, scambia=scambia, ultima=ultima, vivo=vivo,
                stim=stim, senza_ore=senza_ore, senza_fun=senza_fun)


def segnali(D):
    px, sig, righe, ferme, mancanti = D["px"], {}, [], 0, 0
    for d in range(DAL, AL + 1):
        h = d * 24 - H0
        u = D["uni"][d]
        o, c = px["open"][h, u], px["close"][h + 11, u]
        blocco = {k: px[k][h:h + 12][:, u] for k in le.OHLC}
        esiste = np.isfinite(blocco["open"])
        piatta = (blocco["high"] == blocco["low"]) & (blocco["open"] == blocco["close"]) & (blocco["open"] == blocco["high"])
        ferma = (piatta | ~esiste).all(0) & esiste.any(0)
        ha = np.isfinite(o) & np.isfinite(c)
        dentro = ha & ~ferma
        ferme += int((ha & ferma).sum())
        mancanti += int((~ha).sum())
        n, su = int(dentro.sum()), int((c[dentro] > o[dentro]).sum())
        sig[d] = 1 if n and 10 * su >= 9 * n else (-1 if n and 10 * su <= n else 0)
        righe.append((d, len(u), n, su, sig[d]))
    return sig, righe, ferme, mancanti


def filtri():
    return json.loads((Path(vault.RADICE) / "research" / "src" / "minimi_binance.json").read_text())["filtri"]


def uscita(D, j, h_voluta):
    """(ora dell'uscita, prezzo, tipo). Prima apertura con scambi dall'ora voluta; se non ce n'è, ultima chiusura."""
    i = h_voluta - H0
    if h_voluta < HF:
        dopo = np.flatnonzero(D["scambia"][i:, j])
        if len(dopo):
            k = i + int(dopo[0])
            return k + H0, D["px"]["open"][k, j], "a tempo" if k == i else "prima apertura dopo"
        ult = np.flatnonzero(D["scambia"][:, j])[-1]
        if anno(AL) and ult + H0 < HF - 25:
            return int(ult) + H0 + 1, D["px"]["close"][ult, j], "moneta sparita"
    return HF, D["ultima"][-1, j], "fine periodo"


def simula(D, sig, lati, F, h_in=12, h_out=0, scarto=None, peggiori=False):
    nomi, px, scambia, ultima, fun = D["nomi"], D["px"], D["scambia"], D["ultima"], D["fun"]
    cassa, aperte, ops, giorni, conta = 1000.0, [], [], [], {"sotto_minimo": 0, "senza_candela": 0, "in_posizione": 0, "funding_mancante": 0}
    prima, peggio = 1000.0, []

    def costo(j):
        s = scarto if scarto is not None else (0.0001 if nomi[j] in ("BTCUSDT", "ETHUSDT", "SOLUSDT") else 0.0002)
        return 0.0005 + s

    for d in range(DAL, AL + 1):
        spese = funding = lordo = 0.0
        segnale = sig[d] if sig[d] in lati else 0
        minimo = None
        valore = lambda p, prezzo: p["lato"] * p["q"] * (prezzo - p["pin"])

        def regola(H):
            nonlocal cassa, funding
            for p in aperte:
                if p["h_in"] < H <= p["h_out"]:
                    t = fun.get(p["j"], {}).get(H)
                    if t is None:
                        continue
                    i = min(H - H0, HF - H0 - 1)
                    prezzo = px["open"][i, p["j"]] if H < HF and np.isfinite(px["open"][i, p["j"]]) else ultima[i, p["j"]]
                    f = p["lato"] * p["q"] * prezzo * t
                    cassa -= f
                    funding += f
                    p["funding"] += f

        def chiudi(p, prezzo):
            nonlocal cassa, spese, lordo
            g = valore(p, prezzo)
            s = p["q"] * prezzo * costo(p["j"])
            cassa += g - s
            spese += s
            lordo += g - p["segnato"]
            p["spese"] += s
            ops.append((d, p["d_in"], nomi[p["j"]], p["lato"], p["nozionale"], g, p["spese"], p["funding"], g - p["spese"] - p["funding"],
                        p["tipo"], p["h_out"] - p["h_in"], p["stimato"]))

        for h in range(24):
            H = d * 24 + h
            i = H - H0
            if not aperte and not (segnale and h == h_in):
                continue
            if h:
                regola(H)
            for p in [p for p in aperte if p["h_out"] == H]:
                chiudi(p, p["pout"])
                aperte.remove(p)
            if segnale and h == h_in:
                equita = cassa + sum(valore(p, ultima[i - 1, p["j"]]) for p in aperte)
                nuove = []
                for j in D["paniere"][d]:
                    if any(p["j"] == j for p in aperte):
                        conta["in_posizione"] += 1
                        continue
                    if not scambia[i, j]:
                        conta["senza_candela"] += 1
                        continue
                    pin = px["open"][i, j]
                    f = F.get(nomi[j].split("_prima_del_")[0], {})
                    q = equita / 20 / pin
                    if f.get("passo"):
                        q = np.floor(q / f["passo"] + 1e-9) * f["passo"]
                    if q <= 1e-9 or q < f.get("quantita_minima", 0) - 1e-12 or q * pin < f.get("valore_minimo", 5.0):
                        conta["sotto_minimo"] += 1
                        continue
                    ho, po, tipo = uscita(D, j, (d + 1) * 24 + h_out)
                    stimato = bool(D["stim"][d - D["t0"], j])
                    s = q * pin * costo(j)
                    p = dict(j=j, lato=segnale, q=q, pin=pin, h_in=H, h_out=ho, pout=po, tipo=tipo, d_in=d, nozionale=q * pin,
                             spese=s, funding=0.0, segnato=0.0, stimato=stimato)
                    if stimato:                                          # punto 40: 0,05% a sfavore per regolamento che manca
                        k = sum(1 for x in (d * 24 + 16, d * 24 + 24) if x not in fun.get(j, {}))
                        m = 0.0005 * k * q * pin
                        conta["funding_mancante"] += k
                        cassa -= m
                        funding += m
                        p["funding"] += m
                    nuove.append(p)
                    cassa -= s
                    spese += s
                aperte += nuove
            if peggiori and aperte:
                v = cassa + sum(valore(p, (px["low"] if p["lato"] > 0 else px["high"])[i, p["j"]] if scambia[i, p["j"]] else ultima[i, p["j"]])
                                for p in aperte)
                minimo = v if minimo is None else min(minimo, v)
        H = (d + 1) * 24
        if H < HF:
            regola(H)
        else:
            for p in list(aperte):
                chiudi(p, p["pout"])
                aperte.remove(p)
        for p in aperte:
            m = valore(p, ultima[d * 24 + 23 - H0, p["j"]])
            lordo += m - p["segnato"]
            p["segnato"] = m
        equita = cassa + sum(p["segnato"] for p in aperte)
        giorni.append((d, equita / prima - 1, lordo / prima, spese / prima, funding / prima, equita))
        peggio.append(min(equita, minimo) if minimo is not None else equita)
        prima = equita
        if equita <= 0:
            conta["conto_a_zero"] = d
            break
    g = pd.DataFrame(giorni, columns=["giorno", "netto", "lordo", "spese", "funding", "conto"]).set_index("giorno")
    o = pd.DataFrame(ops, columns=["uscita", "entrata", "moneta", "lato", "nozionale", "lordo", "spese", "funding", "netto", "tipo",
                                   "ore", "funding_stimato"]).set_index("uscita")
    g["peggiore"] = peggio
    return g, o, conta


def settimane(g):
    x = g["netto"]
    lun = ((x.index + 3) // 7) * 7 - 3
    w = (1 + x).groupby(lun).prod() - 1
    n = x.groupby(lun).size()
    return w[(n == 7) & (w.index >= DAL)].rename("netto").rename_axis("settimana")


def discesa(serie, basso=None):
    picco = np.maximum.accumulate(np.r_[1000.0, serie])[:-1]
    picco = np.maximum(picco, 1000.0)
    return float((np.asarray(serie if basso is None else basso) / picco - 1).min())


def misure(g, o):
    r, w = g["netto"], settimane(g)
    m = dict(composto=float(g["conto"].iloc[-1] / 1000 - 1), somma=float(r.sum()), lordo=float(g["lordo"].sum()), spese=float(g["spese"].sum()),
             funding=float(g["funding"].sum()), sharpe_365=float(r.mean() / r.std(ddof=1) * np.sqrt(365)) if r.std() else 0.0,
             sharpe_52=float(w.mean() / w.std(ddof=1) * np.sqrt(52)) if w.std() else 0.0,
             discesa=discesa(g["conto"].to_numpy()), discesa_peggiori=discesa(g["conto"].to_numpy(), g["peggiore"].to_numpy()),
             operazioni=len(o), giorni_operati=int(o["entrata"].nunique()))
    if len(o):
        x = o["netto"] / o["nozionale"]
        m |= dict(vinte=float((x > 0).mean()), vincita_media=float(x[x > 0].mean()), perdita_media=float(x[x <= 0].mean()),
                  netto_medio=float(x.mean()), lordo_medio=float((o["lordo"] / o["nozionale"]).mean()),
                  costo_medio=float((o["spese"] / o["nozionale"]).mean()), funding_medio=float((o["funding"] / o["nozionale"]).mean()),
                  ore_medie=float(o["ore"].mean()), peggiore_lordo=float((o["lordo"] / o["nozionale"]).min()))
    return m


def main():
    D = prepara()
    F = filtri()
    sig, righe, ferme, mancanti = segnali(D)
    pd.DataFrame(righe, columns=["giorno", "universo", "contate", "sopra", "segnale"]).set_index("giorno").to_csv(OUT / "giorni_segnale.csv")
    casi = {a: [sum(1 for d, s in sig.items() if anno(d) == a and s == v) for v in (1, -1)] for a in range(anno(DAL), anno(AL) + 1)}
    R = {"casi_su_giu": casi, "monete_ferme_tolte": ferme, "monete_senza_prezzi": mancanti, "senza_ore": D["senza_ore"],
         "senza_funding": D["senza_fun"], "versioni": {}}
    print("casi", casi, "ferme", ferme, "senza prezzi", mancanti, flush=True)
    serie = {}
    for v, lati in VERSIONI.items():
        g, o, conta = simula(D, sig, lati, F, peggiori=True)
        w = settimane(g)
        for s, t in ((g, "giorni"), (w, "settimane")):
            vault.controlla_serie(s, t)
        w.to_csv(OUT / f"settimane_{v}.csv")
        g.to_csv(OUT / f"giorni_{v}.csv")
        o.to_csv(OUT / f"operazioni_{v}.csv")
        serie[v] = w
        x = {"base": misure(g, o), "conta": conta}
        x["per_anno"] = {}
        for a in casi:
            gg = g[[anno(d) == a for d in g.index]]
            oo = o[[anno(d) == a for d in o["entrata"]]]
            mm = dict(composto=float((1 + gg["netto"]).prod() - 1), **{k: float(gg[k].sum()) for k in ("netto", "lordo", "spese", "funding")},
                      operazioni=len(oo), giorni_operati=int(oo["entrata"].nunique()))
            if len(oo):
                y = oo["netto"] / oo["nozionale"]
                mm |= dict(vinte=float((y > 0).mean()), netto_medio=float(y.mean()), lordo_medio=float((oo["lordo"] / oo["nozionale"]).mean()))
            x["per_anno"][a] = mm
        x["per_lato"] = {int(l): {"operazioni": len(q), "lordo_medio": float((q["lordo"] / q["nozionale"]).mean()),
                                  "netto_medio": float((q["netto"] / q["nozionale"]).mean())} for l, q in o.groupby("lato")}
        x["uscite"] = o["tipo"].value_counts().to_dict()
        z = o.assign(r=o["netto"] / o["nozionale"]).nsmallest(5, "r")
        x["peggiori_operazioni"] = [[int(i), t.moneta, int(t.lato), float(t.r)] for i, t in z.iterrows()]
        x["peggiori_giorni"] = [[int(i), float(t)] for i, t in g["netto"].nsmallest(5).items()]
        senza = g["netto"].copy()
        senza[senza.nlargest(5).index] = 0.0
        x["senza_5_migliori"] = float((1 + senza).prod() - 1)
        x["senza_settimana_migliore"] = float((1 + w.drop(w.idxmax())).prod() - 1)
        x["netto_senza_funding_stimato"] = float(o.loc[~o["funding_stimato"], "netto"].sum())
        x["fuori_esame"] = {int(d): float(g.loc[d, "netto"]) for d in [DAL, DAL + 1, DAL + 2, AL - 1, AL]}
        for nome, kw in (("severo", dict(scarto=0.001)), ("ritardo", dict(h_in=13, h_out=1))):
            gk, ok, _ = simula(D, sig, lati, F, **kw)
            x[nome] = misure(gk, ok)
            x[nome]["per_anno"] = {a: float(gk[[anno(d) == a for d in gk.index]]["netto"].sum()) for a in casi}
        R["versioni"][v] = x
        print(v, {k: round(x["base"][k], 4) for k in ("composto", "somma", "lordo", "spese", "funding", "sharpe_52", "discesa", "operazioni")}, flush=True)
    es = asticella.esame(serie, list(serie), base=({}, []))["candidate"]
    for v in VERSIONI:
        e = es[v]["in_vigore"]
        R["versioni"][v]["esame"] = {**es[v]["misure"], **{k: e[k] for k in ("t", "probabilita", "settimane_efficaci", "t_semplice", "per_anno", "ogni_anno_positivo", "esito")}}
    # controllo a caso: 200 scorrimenti circolari diversi, uguali per A, B e C
    giorni = list(range(DAL, AL + 1))
    base = np.array([sig[d] for d in giorni])
    salti = np.random.default_rng(SEME).choice(np.arange(1, len(giorni)), size=200, replace=False)
    caso = {v: [] for v in VERSIONI}
    for n, k in enumerate(salti):
        s = dict(zip(giorni, np.roll(base, int(k)).tolist()))
        for v, lati in VERSIONI.items():
            g, o, _ = simula(D, s, lati, F)
            m = misure(g, o)
            caso[v].append((int(k), m["composto"], m["sharpe_52"], m["somma"], m["lordo"]))
    for v, c in caso.items():
        t = pd.DataFrame(c, columns=["salto", "composto", "sharpe_52", "somma", "lordo"])
        t.to_csv(OUT / f"controllo_caso_{v}.csv", index=False)
        vero = R["versioni"][v]["base"]
        R["versioni"][v]["caso"] = {k: {"estrazioni_sotto_il_vero": int((t[k] < vero[k]).sum()), "mediana": float(t[k].median()),
                                        "p95": float(t[k].quantile(0.95))} for k in ("composto", "sharpe_52", "somma", "lordo")}
    (OUT / "misure.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float))
    commit = None
    for v, lati in VERSIONI.items():
        x = R["versioni"][v]
        e, b = x["esame"], x["base"]
        registra(PROVA, v, {"lati": list(lati), "soglia_su": 0.9, "soglia_giu": 0.1, "ora_entrata": 12, "paniere": 20, "dal": int(DAL), "al": int(AL)},
                 "1 ora", b["operazioni"], {**{k: round(b[k], 5) for k in ("composto", "somma", "lordo", "spese", "funding", "sharpe_52", "discesa")},
                 "t": round(e["t"], 3), "probabilita": round(e["probabilita"], 3)}, e["esito"], seme=SEME,
                 note="calcolo secondo TRECENTOSESSANTOTTESIMA.md, punti chiusi prima")
        print(v, "t", round(e["t"], 2), "p", round(e["probabilita"], 3), {a: round(q, 3) for a, q in e["per_anno"].items()}, e["esito"])


if __name__ == "__main__":
    try:
        main()
    except Exception as ex_:
        registra(PROVA, "interrotta", {"errore": type(ex_).__name__}, "1 ora", 0, {}, "ERRORE", note=str(ex_)[:200], seme=SEME)
        raise
