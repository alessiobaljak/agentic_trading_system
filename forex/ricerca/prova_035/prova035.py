"""Prova 035: fascia difesa dalla banca centrale (regole in REGOLE.md, letture in AMBIGUITA.md).
Uso: python3 prova035.py controllo | tutto"""
from __future__ import annotations
import json, sys, traceback
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.esame import esame, sharpe, mesi_in_guadagno

QUI = Path(__file__).resolve().parent
COPPIE = ["EURDKK", "USDHKD"]
VERSIONI = {"V1": {"vendi": 7.84, "compra": 7.76, "dist": 0.0015},
            "V2": {"vendi": 7.845, "compra": 7.755, "dist": 0.0020},
            "V3": {"vendi": 7.835, "compra": 7.765, "dist": 0.0010}}
PROT_HKD = {-1: 7.87, 1: 7.73}
CENTRO_HKD, PROT_DKK, TEMPO, QUOTA, TETTO, CORR, INIZIALE, SEME = 7.8, 0.01, 120, 2.5, 5.0, 0.03, 10000.0, 35
NS_MIN = 60_000_000_000
FUSI = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": "America/New_York", "NORGES": "Europe/Oslo",
        "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}


def cal_da(inizio="2015-01-01", fine="2024-12-31"):
    g = pd.bdate_range(inizio, fine)
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def ns(x):
    return np.asarray(pd.DatetimeIndex(x).as_unit("ns").asi8)


def istanti_notizie() -> np.ndarray:
    tutti = []
    giorni = pd.date_range("2015-01-01", "2024-12-31")

    def aggiungi(g, ora, fuso):
        if len(g):
            t = (g.normalize() + pd.Timedelta(ora + ":00")).tz_localize(fuso).tz_convert("UTC").tz_localize(None)
            tutti.append(ns(t))

    for ora in ("08:30", "10:00", "14:00"):
        aggiungi(giorni, ora, "America/New_York")
    aggiungi(giorni[giorni.year >= 2020], "07:00", "Europe/London")
    aggiungi(giorni[giorni.year < 2020], "09:30", "Europe/London")
    aggiungi(giorni, "12:00", "Europe/London")
    aggiungi(giorni[giorni <= "2022-06-30"], "13:45", "Europe/Berlin")
    aggiungi(giorni[giorni >= "2022-07-01"], "14:15", "Europe/Berlin")
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    for (banca, ora), g in b.groupby(["banca", "ora_locale"]):
        aggiungi(pd.DatetimeIndex(pd.to_datetime(g["data"])), ora, FUSI[banca])
    return np.unique(np.concatenate(tutti))


class Coppia:
    def __init__(self, nome, notizie):
        self.nome = nome
        d = dati.minuti(nome, range(2015, 2025))
        self.t = ns(d.index)
        self.o, self.h, self.l, self.c = (d[k].to_numpy(float) for k in "ohlc")
        self.diff = spese.differenza(nome, d.index)
        i = np.searchsorted(notizie, self.t)
        prima = np.where(i > 0, self.t - notizie[np.maximum(i - 1, 0)], 10**18)
        dopo = np.where(i < len(notizie), notizie[np.minimum(i, len(notizie) - 1)] - self.t, 10**18)
        self.molt = np.where(np.minimum(prima, dopo) <= 5 * NS_MIN, 3.0, 1.0)
        self.scarto = spese.scarto(nome)
        g = (d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        self.giorno = g
        cal = cal_da()
        # prezzo delle 14:00 di Londra e istante 14:01
        t14 = ns((cal + pd.Timedelta(hours=14)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None))
        self.t1401 = pd.Series(t14 + NS_MIN, index=cal)
        j = np.searchsorted(self.t, t14) - 1
        buono = (j >= 0) & (self.t[np.maximum(j, 0)] >= t14 - 30 * NS_MIN)
        self.p = pd.Series(np.where(buono, self.c[np.maximum(j, 0)], np.nan), index=cal)
        self.d = self.p / self.p.rolling(250, min_periods=200).median().shift(1) - 1
        # conversione in dollari della seconda valuta, noto il giorno prima
        altro = dati.minuti("USD" + nome[3:], range(2015, 2025)) if nome != "USDHKD" else d
        ga = (altro.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)).normalize()
        ch = (1 / altro["c"].groupby(ga).last()).reindex(cal, method="ffill")
        self.cambio = ch.shift(1).bfill()
        # fine di ogni giorno di calendario: 17:00 di New York
        fine = ns((cal + pd.Timedelta(hours=17)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None))
        self.fine = pd.Series(fine, index=cal)


def apri(c: Coppia, i: int, lato: int, molt_diff: float):
    """Prezzo eseguito all'apertura del minuto i; torna (eseguito, prezzo senza spese)."""
    o, m = c.o[i], c.molt[i]
    d, s = c.diff[i] * m * molt_diff, c.scarto * m
    return (o * (1 + d) * (1 + s) if lato > 0 else o * (1 - s)), o


def chiudi(c: Coppia, i: int, lato: int, molt_diff: float):
    o, m = c.o[i], c.molt[i]
    d, s = c.diff[i] * m * molt_diff, c.scarto * m
    return (o * (1 - s) if lato > 0 else o * (1 + d) * (1 + s)), o


def cerca_protezione(c: Coppia, i0: int, lato: int, livello: float, molt_diff: float):
    """Primo minuto da i0 in cui la protezione è toccata: (indice, eseguito, prezzo di vendita senza spese)."""
    blocco = 200_000
    for a in range(i0, len(c.t), blocco):
        b = min(a + blocco, len(c.t))
        if lato > 0:
            tocco = c.l[a:b] <= livello
        else:
            tocco = c.h[a:b] * (1 + c.diff[a:b] * c.molt[a:b] * molt_diff) >= livello
        if tocco.any():
            k = a + int(np.argmax(tocco))
            d, s = c.diff[k] * c.molt[k] * molt_diff, c.scarto * c.molt[k]
            if lato > 0:
                base = min(livello, c.o[k])
                return k, base * (1 - s), base
            base = max(livello, c.o[k] * (1 + d))
            return k, base * (1 + s), base / (1 + d)
    return None, None, None


def corri(coppie: list[Coppia], ver: str, quota=QUOTA, molt_diff=1.0, correzione=True, dentro_giorno=True):
    v = VERSIONI[ver]
    giorni = cal_da("2016-01-01")
    stato = {c.nome: {"pos": None, "blocco": 0} for c in coppie}
    conto, operazioni, serie, per_coppia = INIZIALE, [], [], []
    peggio, leva_max, saltati = [], 0.0, {c.nome: {"senza_p": 0, "senza_entrata": 0} for c in coppie}

    def condizione_centro(c, D, lato):
        p, d = c.p[D], c.d[D]
        if c.nome == "USDHKD":
            return bool(not np.isnan(p) and (p <= CENTRO_HKD if lato < 0 else p >= CENTRO_HKD))
        return bool(not np.isnan(d) and (d <= 0 if lato < 0 else d >= 0))

    def segnale(c, D):
        p, d = c.p[D], c.d[D]
        if c.nome == "USDHKD":
            return 0 if np.isnan(p) else (-1 if p >= v["vendi"] else (1 if p <= v["compra"] else 0))
        return 0 if np.isnan(d) else (-1 if d >= v["dist"] else (1 if d <= -v["dist"] else 0))

    def termina(c, D, eseguito, base, indice, motivo, oggi):
        """Chiude la posizione: oggi[nome] riceve la variazione rispetto all'ultima valutazione."""
        s = stato[c.nome]
        q = s["pos"]
        cu = c.cambio[D]
        valore = q["n"] * q["lato"] * (eseguito / q["entrata"] - 1) * cu / q["ce"]
        oggi[c.nome] += valore - q["segnato"]
        lordo = q["lato"] * (base / q["base"] - 1) * cu / q["ce"]
        prezzo = valore / q["n"]
        operazioni.append({"versione": ver, "coppia": c.nome, "lato": "compra" if q["lato"] > 0 else "vendi",
                           "entrata_utc": pd.Timestamp(q["t"]), "uscita_utc": pd.Timestamp(c.t[indice]), "motivo": motivo,
                           "notti": q["notti"], "lordo": lordo, "differenza_e_scarto": prezzo - lordo,
                           "interessi_incassati": q["inc"] / q["n"], "interessi_pagati": q["pag"] / q["n"],
                           "correzione_hk": q["corr"] / q["n"],
                           "netto": prezzo + (q["inc"] + q["pag"] + q["corr"]) / q["n"]})
        if motivo in ("protezione", "tempo"):
            s["blocco"] = q["lato"]
        s["pos"] = None

    for D in giorni:
        oggi = {c.nome: 0.0 for c in coppie}
        pezzi = {}
        for c in coppie:
            s = stato[c.nome]
            q = s["pos"]
            t1 = int(c.t1401[D])
            i1 = int(np.searchsorted(c.t, t1))
            if np.isnan(c.p[D]):
                saltati[c.nome]["senza_p"] += 1
            if q is not None:
                q["inizio_giorno"] = True
            # protezione toccata prima del controllo di oggi
            if q is not None and q["stop"][0] is not None and q["stop"][0] < i1 and (q["uscita"] is None or q["stop"][0] < q["uscita"][0]):
                k, es, base = q["stop"]
                pezzi[c.nome] = (q, k)
                termina(c, D, es, base, k, "protezione", oggi)
                q = None
            if s["blocco"] and condizione_centro(c, D, s["blocco"]):
                s["blocco"] = 0
            if q is not None and q["uscita"] is None:
                eta = int(giorni.searchsorted(D) - giorni.searchsorted(q["giorno"]))
                motivo = "centro" if condizione_centro(c, D, q["lato"]) else ("tempo" if eta >= TEMPO else None)
                if motivo and i1 < len(c.t):
                    q["uscita"] = (i1, motivo)
            if q is not None and q["uscita"] is not None and c.t[q["uscita"][0]] < c.fine[D]:
                iu, motivo = q["uscita"]
                if q["stop"][0] is not None and q["stop"][0] < iu:
                    k, es, base = q["stop"]
                    motivo, iu = "protezione", k
                else:
                    es, base = chiudi(c, iu, q["lato"], molt_diff)
                pezzi[c.nome] = (q, iu)
                termina(c, D, es, base, iu, motivo, oggi)
                q = None
            if s["pos"] is None and not s["blocco"]:
                lato = segnale(c, D)
                if lato:
                    if i1 >= len(c.t) or c.t[i1] > t1 + 5 * NS_MIN:
                        saltati[c.nome]["senza_entrata"] += 1
                        continue
                    es, base = apri(c, i1, lato, molt_diff)
                    altre = sum(stato[x.nome]["pos"]["n"] for x in coppie if stato[x.nome]["pos"] is not None)
                    n = min(quota * conto, TETTO * conto - altre)
                    if n <= 0:
                        continue
                    livello = PROT_HKD[lato] if c.nome == "USDHKD" else es * (1 - lato * PROT_DKK)
                    s["pos"] = {"lato": lato, "t": int(c.t[i1]), "i": i1, "giorno": D, "entrata": es, "base": base, "n": n,
                                "ce": c.cambio[D], "segnato": 0.0, "notti": 0, "inc": 0.0, "pag": 0.0, "corr": 0.0,
                                "uscita": None, "stop": cerca_protezione(c, i1, lato, livello, molt_diff)}
                    leva_max = max(leva_max, (altre + n) / conto)
        # chiusura del giorno: protezioni, uscite rimaste, valutazione e notte
        for c in coppie:
            s = stato[c.nome]
            q = s["pos"]
            if q is None:
                continue
            j = int(np.searchsorted(c.t, c.fine[D])) - 1
            k = q["stop"][0]
            if k is not None and k <= j and (q["uscita"] is None or k < q["uscita"][0]):
                pezzi[c.nome] = (q, k)
                termina(c, D, q["stop"][1], q["stop"][2], k, "protezione", oggi)
                continue
            if D == giorni[-1]:
                es, base = chiudi(c, j, q["lato"], molt_diff)
                pezzi[c.nome] = (q, j)
                termina(c, D, es, base, j, "fine periodo", oggi)
                continue
            cu = c.cambio[D]
            valore = q["n"] * q["lato"] * (c.c[j] / q["entrata"] - 1) * cu / q["ce"]
            oggi[c.nome] += valore - q["segnato"]
            pezzi[c.nome] = (q, j, q["segnato"])
            q["segnato"] = valore
            inter = float(spese.notte(c.nome, [D], q["lato"])[0]) * q["n"]
            cor = -CORR / 360 * (3 if D.dayofweek == 2 else 1) * q["n"] if (correzione and c.nome == "USDHKD" and q["lato"] < 0) else 0.0
            q["inc" if inter > 0 else "pag"] += inter
            q["corr"] += cor
            q["notti"] += 3 if D.dayofweek == (3 if c.nome in spese.GIOVEDI else 2) else 1
            oggi[c.nome] += inter + cor
        # perdita peggiore dentro il giorno (minuto per minuto, rispetto al conto della chiusura prima)
        if dentro_giorno and any(abs(x) > 0 for x in oggi.values()):
            curve = []
            for c in coppie:
                if c.nome not in pezzi:
                    continue
                q, ultimo = pezzi[c.nome][0], pezzi[c.nome][1]
                inizio = int(np.searchsorted(c.t, c.fine[D] - 24 * 60 * NS_MIN))
                a = max(inizio, q["i"])
                chiusa = stato[c.nome]["pos"] is not q
                b = ultimo if chiusa else ultimo + 1
                prima = pezzi[c.nome][2] if len(pezzi[c.nome]) > 2 else None
                if prima is None:
                    prima = q["segnato"]
                peggior = c.l[a:b] if q["lato"] > 0 else c.h[a:b] * (1 + c.diff[a:b] * molt_diff)
                val = q["n"] * q["lato"] * (peggior / q["entrata"] - 1) * c.cambio[D] / q["ce"] - prima
                ser = pd.Series(val, index=c.t[a:b])
                if chiusa:
                    ser.loc[int(c.t[ultimo])] = oggi[c.nome]
                curve.append(ser.rename(c.nome))
            if curve:
                tot = pd.concat(curve, axis=1).sort_index().ffill().fillna(0.0).sum(axis=1)
                if len(tot):
                    peggio.append((D, min(float(tot.min()), sum(oggi.values()), 0.0) / conto))
        tot = sum(oggi.values())
        serie.append(tot / conto)
        per_coppia.append({n: x / conto for n, x in oggi.items()})
        conto += tot
    x = pd.Series(serie, index=giorni, name="netto")
    return {"x": x, "coppie": pd.DataFrame(per_coppia, index=giorni), "op": pd.DataFrame(operazioni), "conto": conto,
            "peggio": pd.Series(dict(peggio), dtype=float), "leva_max": leva_max, "saltati": saltati}


def registra(riga: dict):
    f = QUI / "varianti.csv"
    riga = {"ora_utc": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), "seme": SEME, **riga}
    pd.DataFrame([riga]).to_csv(f, mode="a", header=not f.exists(), index=False)


COLONNE = ["versione", "prova_di", "coppie", "quota", "differenza_x", "correzione_hk", "esito", "operazioni", "rendimento_annuo",
           "discesa_max", "sharpe", "t_robusto", "probabilita", "anni_in_perdita", "mesi_in_guadagno"]


def controllo(coppie):
    r = corri(coppie, "V1", dentro_giorno=False)
    op = r["op"]
    caso = np.random.default_rng(SEME)
    scelte = [int(caso.choice(op.index[(op.coppia == "USDHKD") & (op.lato == "vendi")])),
              int(caso.choice(op.index[(op.coppia == "USDHKD") & (op.lato == "compra")])),
              int(caso.choice(op.index[op.coppia == "EURDKK"]))]
    per_nome = {c.nome: c for c in coppie}
    for k in scelte:
        o = op.loc[k]
        c = per_nome[o.coppia]
        lato = 1 if o.lato == "compra" else -1
        ie, iu = (int(np.searchsorted(c.t, ns([t])[0])) for t in (o.entrata_utc, o.uscita_utc))
        te, tu = (pd.Timestamp(t, tz="UTC") for t in (o.entrata_utc, o.uscita_utc))
        D = c.giorno[ie]
        ib = ie if lato > 0 else iu
        s = c.scarto * 1e4
        print(f"[{o.coppia} {o.lato}] entrata Londra {te.tz_convert('Europe/London'):%F %H:%M} uscita {tu.tz_convert('Europe/London'):%F %H:%M} motivo {o.motivo}")
        print(f"  p={c.p[D]:.5f} d={c.d[D]*100:.3f}% ; differenza(acquisto) {spese.differenza(o.coppia,[o.entrata_utc if lato>0 else o.uscita_utc])[0]*1e4:.2f} pb x{c.molt[ib]:.0f}, scarto {s:.2f} pb x{c.molt[ie]:.0f}/x{c.molt[iu]:.0f}")
        # ricalcolo indipendente
        dd = c.diff[ib] * c.molt[ib]
        pe = c.o[ie] * ((1 + dd) * (1 + c.scarto * c.molt[ie]) if lato > 0 else (1 - c.scarto * c.molt[ie]))
        pu = c.o[iu] * ((1 - c.scarto * c.molt[iu]) if lato > 0 else (1 + dd) * (1 + c.scarto * c.molt[iu]))
        cal = cal_da("2016-01-01")
        notti = cal[(cal >= D) & (cal < c.giorno[iu])]
        tassi = spese.tassi().reindex(notti, method="ffill")
        marg = 0.0075
        peso = np.where(notti.dayofweek == 2, 3, 1)
        inter = float((((lato * (tassi[o.coppia[:3]] - tassi[o.coppia[3:]]) - marg) / 360).to_numpy() * peso).sum())
        cor = -0.03 / 360 * float(peso.sum()) if (o.coppia == "USDHKD" and lato < 0) else 0.0
        prezzo = lato * (pu / pe - 1) * c.cambio[c.giorno[iu]] / c.cambio[D]
        print(f"  notti {int(peso.sum())} (motore {o.notti}); interessi mano {inter*100:.4f}% motore {(o.interessi_incassati+o.interessi_pagati)*100:.4f}%; correzione mano {cor*100:.4f}% motore {o.correzione_hk*100:.4f}%")
        print(f"  prezzo netto di differenza e scarto: mano {prezzo*100:.4f}% motore {(o.lordo+o.differenza_e_scarto)*100:.4f}%; totale mano {(prezzo+inter+cor)*100:.4f}% motore {o.netto*100:.4f}%")
    print("operazioni per motivo protezione:", int((op.motivo == "protezione").sum()))
    for c in coppie:
        cal = cal_da("2016-01-01")
        if c.nome == "USDHKD":
            zona = np.where(c.p >= 7.84, -1, np.where(c.p <= 7.76, 1, 0))
        else:
            zona = np.where(c.d >= 0.0015, -1, np.where(c.d <= -0.0015, 1, 0))
        z = pd.Series(zona, index=c.p.index)[c.p.notna()]
        nuovi = z[(z != 0) & (z != z.shift(1))].loc["2016":]
        print(c.nome, "ingressi nella zona 2016-2024:", len(nuovi), "per anno", nuovi.groupby(nuovi.index.year).size().to_dict())


def riassunto(r, e, coppie, quota, molt, cor, ver, di):
    return {"versione": ver, "prova_di": di, "coppie": "+".join(c.nome for c in coppie), "quota": quota, "differenza_x": molt, "correzione_hk": cor,
            "esito": e["scritta"], "operazioni": len(r["op"]), "rendimento_annuo": round(e["rendimento_annuo"], 6),
            "discesa_max": round(e["discesa_max"], 6), "sharpe": round(e["sharpe"], 4), "t_robusto": round(e["t_robusto"], 4),
            "probabilita": round(e["probabilita"], 4), "anni_in_perdita": " ".join(map(str, e["anni_in_perdita"])),
            "mesi_in_guadagno": round(e["mesi_in_guadagno"], 2)}


def tutto(coppie):
    lavori = []
    for ver in VERSIONI:
        lavori.append((ver, "gruppo", coppie, QUOTA, 1.0, True))
        lavori.append((ver, "senza correzione", coppie, QUOTA, 1.0, False))
        lavori.append((ver, "differenza doppia", coppie, QUOTA, 2.0, True))
        for c in coppie:
            lavori.append((ver, "coppia da sola 1x", [c], 1.0, 1.0, True))
            lavori.append((ver, "coppia da sola 2,5x", [c], QUOTA, 1.0, True))
    corse = {}
    for ver, di, cc, quota, molt, cor in lavori:
        try:
            r = corri(cc, ver, quota=quota, molt_diff=molt, correzione=cor, dentro_giorno=(di == "gruppo"))
            corse[(ver, di, "+".join(c.nome for c in cc))] = (r, cc, quota, molt, cor)
        except Exception as ex:
            registra({**{k: "" for k in COLONNE}, "versione": ver, "prova_di": di, "coppie": "+".join(c.nome for c in cc), "esito": "errore: " + repr(ex)})
            raise
    gruppo_sh = [sharpe(corse[(v, "gruppo", "EURDKK+USDHKD")][0]["x"]) for v in VERSIONI]
    sole_sh = [sharpe(corse[(v, "coppia da sola 1x", c)][0]["x"]) for v in VERSIONI for c in COPPIE]
    esiti = {}
    for (ver, di, nomi), (r, cc, quota, molt, cor) in corse.items():
        if di.startswith("coppia"):
            sh = sole_sh
        else:
            sh = [sharpe(corse[(v, di, nomi)][0]["x"]) for v in VERSIONI]
        e = esame(r["x"], sh)
        esiti[f"{ver}|{di}|{nomi}"] = e
        registra(riassunto(r, e, cc, quota, molt, cor, ver, di))
    speciali = ["2016-10-07", "2019-01-03", "2024-08-05"]
    extra, righe = {}, []
    for ver in VERSIONI:
        r = corse[(ver, "gruppo", "EURDKK+USDHKD")][0]
        x, op = r["x"], r["op"]
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{ver}.csv")
        op.drop(columns="versione").to_csv(QUI / f"operazioni_{ver}.csv.gz", index=False, float_format="%.8f")
        if ver == "V1":
            r["coppie"].rename_axis("giorno").to_csv(QUI / "serie_coppie_V1.csv.gz", float_format="%.10f")
        for nome in COPPIE:
            o = op[op.coppia == nome]
            sola = esiti[f"{ver}|coppia da sola 1x|{nome}"]
            righe.append({"versione": ver, "coppia": nome, "operazioni": len(o), "contributo_somma": float(r["coppie"][nome].sum()),
                          "netto_medio_operazione": float(o.netto.mean()), "lordo_medio": float(o.lordo.mean()),
                          "differenza_e_scarto_medio": float(o.differenza_e_scarto.mean()), "interessi_incassati_somma": float(o.interessi_incassati.sum()),
                          "interessi_pagati_somma": float(o.interessi_pagati.sum()), "correzione_hk_somma": float(o.correzione_hk.sum()),
                          "sola_rendimento_annuo": sola["rendimento_annuo"], "sola_sharpe": sola["sharpe"], "sola_t": sola["t_robusto"],
                          "sola_esito": sola["scritta"]})
        pg = r["peggio"]
        extra[ver] = {"per_anno": esiti[f"{ver}|gruppo|EURDKK+USDHKD"]["per_anno"], "conto_finale": r["conto"], "leva_max": r["leva_max"],
                      "peggio_dentro_giorno": float(pg.min()), "peggio_giorno": str(pg.idxmin().date()), "saltati": r["saltati"],
                      "speciali": {d: [float(x.get(pd.Timestamp(d), np.nan)), float(pg.get(pd.Timestamp(d), 0.0))] for d in speciali},
                      "motivi": op.groupby(["coppia", "motivo"]).size().rename("n").reset_index().values.tolist(),
                      "lati": op.groupby(["coppia", "lato"]).netto.agg(["size", "sum", "mean"]).reset_index().values.tolist(),
                      "media": {k: float(op[k].mean()) for k in ["lordo", "differenza_e_scarto", "interessi_incassati", "interessi_pagati", "correzione_hk", "netto", "notti"]},
                      "vinte": float((op.netto > 0).mean()), "peggiore_op": float(op.netto.min()), "migliore_op": float(op.netto.max()),
                      "interessi_anno": {k: float(op[k].sum()) for k in ["interessi_incassati", "interessi_pagati", "correzione_hk", "differenza_e_scarto", "lordo", "netto"]},
                      "per_valuta_somma": {n: float(r["coppie"][n].sum()) for n in COPPIE},
                      "per_anno_coppia": {n: r["coppie"][n].groupby(r["coppie"].index.year).sum().round(6).to_dict() for n in COPPIE}}
    pd.DataFrame(righe).to_csv(QUI / "per_coppia.csv", index=False, float_format="%.8f")
    (QUI / "esiti.json").write_text(json.dumps({"esiti": esiti, "extra": extra}, indent=1, default=str), encoding="utf-8")
    for k, e in esiti.items():
        if "|gruppo|" in k:
            print(k, e["scritta"])


if __name__ == "__main__":
    nz = istanti_notizie()
    cc = [Coppia(n, nz) for n in COPPIE]
    {"controllo": controllo, "tutto": tutto}[sys.argv[1]](cc)
