"""Prova 037: preparazione dei prezzi, segnale dei due fattori e conto giorno per giorno. Vedi AMBIGUITA.md."""
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese

QUI = Path(__file__).resolve().parent
TMP = QUI.parent / "dati" / "p037"
NY = "America/New_York"
VALUTE = "AUD CAD CHF CZK EUR GBP HUF JPY MXN NOK NZD PLN SEK SGD ZAR".split()
CON_LIRA = sorted(VALUTE + ["TRY"])
LEVA = 2.0
ZONE = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo",
        "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}


def coppia(v):
    return v + "USD" if v in ("EUR", "GBP", "AUD", "NZD") else "USD" + v


def diretta(v):
    return coppia(v).endswith("USD")


def calendario_lungo():
    g = pd.bdate_range("2014-01-01", "2024-12-31")
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def utc(giorni, ora, minuto, zona=NY):
    t = pd.DatetimeIndex(giorni) + pd.Timedelta(hours=ora, minutes=minuto)
    return t.tz_localize(zona).tz_convert("UTC").tz_localize(None).as_unit("ns")


def prepara(valute, minuti=True):
    """Per ogni valuta: prezzo delle 16:00 (segnale), delle 17:00 (valutazione), primo prezzo dalle 3:10 (entrata), chiusure al minuto 2016-2024."""
    cal = calendario_lungo(); t16, t17, t310 = utc(cal, 16, 0), utc(cal, 17, 0), utc(cal, 3, 10)
    fuori = {"cal": cal, "p16": {}, "eta16": {}, "p17": {}, "eta17": {}, "te": {}, "pe": {}, "min": {}}
    un = np.timedelta64(1, "m")
    for v in valute:
        d = dati.minuti(coppia(v), range(2014, 2025))
        i = d.index.as_unit("ns").to_numpy(); o = d["o"].to_numpy(); c = d["c"].to_numpy()
        for nome, eta, t in (("p16", "eta16", t16), ("p17", "eta17", t17)):
            k = np.searchsorted(i, (t - pd.Timedelta(minutes=1)).to_numpy(), side="right") - 1
            if (k < 0).any(): raise ValueError(f"{v}: manca il prezzo iniziale")
            fuori[nome][v] = c[k]; fuori[eta][v] = (t.to_numpy() - i[k] - un) / un
        k = np.searchsorted(i, t310.to_numpy(), side="left"); k = np.minimum(k, len(i) - 1)
        fuori["te"][v] = i[k]; fuori["pe"][v] = o[k]
        if minuti:
            m = d.index >= pd.Timestamp("2015-12-31")
            fuori["min"][v] = pd.Series(d["c"].to_numpy()[m], index=d.index[m].as_unit("ns"))
    for nome in ("p16", "eta16", "p17", "eta17", "te", "pe"):
        fuori[nome] = pd.DataFrame(fuori[nome], index=cal)
    fuori["t16"], fuori["t310"] = t16, t310
    return fuori


def tassi_lunghi():
    """Tabella comune più la storia 2013-2015, con lo stesso spostamento di un giorno di spese.tassi()."""
    a = pd.read_csv(TMP / "tassi_storia.csv", index_col=0, parse_dates=True)
    b = pd.read_csv(QUI.parent / "tassi.csv", index_col=0, parse_dates=True)
    d = pd.concat([a[a.index < b.index[0]][b.columns], b])
    d = d.reindex(pd.date_range(d.index[0], d.index[-1] + pd.Timedelta(days=1))).ffill()
    d = d.shift(1).bfill() / 100
    comune = spese.tassi(); g = comune.index[comune.index >= "2016-01-01"]
    if not np.allclose(d.loc[g, comune.columns], comune.loc[g]): raise ValueError("tassi diversi dalla tabella comune")
    return d


def rendimenti(P, valute):
    """Rendimento giornaliero di ogni valuta contro dollaro: prezzo di mezzo alle 16:00 più differenza dei tassi (360 giorni)."""
    cal = P["cal"]; r = tassi_lunghi().reindex(cal)
    S = {}
    for v in valute:
        mezzo = P["p16"][v].to_numpy() * (1 + spese.differenza(coppia(v), P["t16"]) / 2)
        S[v] = mezzo if diretta(v) else 1 / mezzo
    S = pd.DataFrame(S, index=cal)
    giorni = pd.Series(cal, index=cal).diff().dt.days
    carry = r[valute].sub(r["USD"], axis=0).mul(giorni, axis=0) / 360
    return (S / S.shift(1) - 1 + carry).iloc[1:], r


def lista_interessi(r, giorno, valute):
    ordine = sorted(valute, key=lambda v: (-round(float(r.at[giorno, v]), 8), v))
    w = pd.Series(0.0, index=valute); w[ordine[:5]] = 0.1; w[ordine[-5:]] = -0.1
    return w


def decisioni(cal, passo):
    """Ultimo giorno di scambio di ogni mese ('M') o settimana ('W'), fino a quelli che hanno un'entrata dopo."""
    chiave = cal.to_period("M" if passo == "M" else "W-SUN")
    ultimi = pd.Series(cal, index=cal).groupby(chiave).max()
    return pd.DatetimeIndex([g for g in ultimi if g < cal[-1]])


def segnali(P, valute, versione, somma=False):
    """Per ogni giorno di decisione dal dicembre 2015: (segno o peso del fattore dollaro, del fattore interessi, lista interessi)."""
    R, r = rendimenti(P, valute); cal = P["cal"]
    D = decisioni(cal, "W" if versione == "C" else "M")
    liste = {d: lista_interessi(r, d, valute) for d in D}
    fd = R.mean(axis=1); fi = pd.Series(np.nan, index=R.index)
    for k, d in enumerate(D):
        fine = D[k + 1] if k + 1 < len(D) else cal[-1]
        m = (R.index > d) & (R.index <= fine)
        fi[m] = R[m].to_numpy() @ liste[d].to_numpy()

    def comp(f, dopo, fino):
        x = f[(f.index > dopo) & (f.index <= fino)]
        if x.isna().any() or not len(x): raise ValueError(f"memoria incompleta fino al {fino.date()}")
        return float(x.sum()) if somma else float((1 + x).prod() - 1)

    fuori = {}
    for k, d in enumerate(D):
        if d < pd.Timestamp("2015-12-20"): continue
        s = []
        for f in (fd, fi):
            if versione == "A": s.append(np.sign(comp(f, D[k - 1], d)))
            elif versione == "B": s.append(np.mean([np.sign(comp(f, D[k - m], d)) for m in (1, 3, 12)]))
            else:
                pos = R.index.get_loc(d); s.append(np.sign(comp(f, R.index[pos - 21], d)))
        fuori[d] = (float(s[0]), float(s[1]), liste[d])
    return fuori


def bersagli(sg, valute, quali=(1, 1)):
    return {d: LEVA * (quali[0] * md / len(valute) + quali[1] * mi * lista) for d, (md, mi, lista) in sg.items()}


def momenti_forti():
    d = pd.read_csv(QUI.parent / "banche_centrali.csv")
    t = [pd.Timestamp(f"{x} {o}").tz_localize(ZONE[b]).tz_convert("UTC").tz_localize(None) for b, x, o in zip(d["banca"], d["data"], d["ora_locale"])]
    return np.array(sorted(t), dtype="datetime64[ns]")


def forte(t, banche):
    """Per 3 entro 5 minuti da un dato forte o da una riunione di banca centrale."""
    u = pd.Timestamp(t).tz_localize("UTC"); cinque = pd.Timedelta(minutes=5)
    orari = [(NY, 8, 30), (NY, 10, 0), (NY, 14, 0), ("Europe/London", 12, 0),
             ("Europe/London", 7, 0) if u.year >= 2020 else ("Europe/London", 9, 30),
             ("Europe/Berlin", 13, 45) if u < pd.Timestamp("2022-07-01", tz="UTC") else ("Europe/Berlin", 14, 15)]
    for z, h, m in orari:
        loc = u.tz_convert(z)
        ev = (loc.tz_localize(None).normalize() + pd.Timedelta(hours=h, minutes=m)).tz_localize(z)
        if abs(u - ev) <= cinque: return 3.0
    t64 = np.datetime64(pd.Timestamp(t), "ns")
    return 3.0 if (np.abs(banche - t64) <= np.timedelta64(5, "m")).any() else 1.0


def simula(P, valute, bers, *, molt_diff=1.0, extra_lira=0.0, cambio_momento=False, dentro=False, fino=None, da=None):
    """bers: giorno di decisione -> peso di ogni valuta (frazione del conto, positivo = lunghi la valuta). Restituisce giorni, ordini e riassunto."""
    cal = P["cal"]; n = len(valute); coppie = [coppia(v) for v in valute]; dr = np.array([diretta(v) for v in valute])
    giorni = cal[(cal >= (da or "2016-01-01")) & (cal <= (fino or "2024-12-31"))]
    banche = momenti_forti()
    # entrate programmate: per ogni decisione il primo giorno di scambio dopo
    prog = {}
    for d, w in bers.items():
        k = cal.get_loc(d) + 1
        if k < len(cal) and giorni[0] <= cal[k] <= giorni[-1]: prog[cal[k]] = w[valute].to_numpy(float)
    P17 = P["p17"][valute]; P0 = P17.shift(1)
    TE, PE = P["te"][valute], P["pe"][valute]
    notti = {s: np.column_stack([spese.notte(c, giorni, s) for c in coppie]) for s in (1, -1)}
    tass = spese.tassi().reindex(giorni, method="ffill")
    diffz = np.column_stack([(tass[c[:3]] - tass[c[3:]]).to_numpy() for c in coppie])
    num_notti = np.column_stack([np.where(giorni.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1) for c in coppie])
    u = np.zeros(n); E = 10000.0; attesa = {}; righe = []; ordini = []; aperta = [None] * n
    peggiore = (0.0, None); leva_max = 0.0; ritardi = []; forti = 0; ritardo_entrata = 0
    for j, g in enumerate(giorni):
        p0 = P0.loc[g].to_numpy(float); p1 = P17.loc[g].to_numpy(float)
        fx = np.where(dr, 1.0, 1.0 / p0)
        if g in prog:
            te = TE.loc[g].to_numpy(); pe = PE.loc[g].to_numpy(float); w = prog[g]
            gg = (pd.DatetimeIndex(te).tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)).normalize()
            oggi = np.array(gg <= g)
            pe_fx = fx if not cambio_momento else np.where(dr, 1.0, 1.0 / pe)
            E_ent = E + float(np.sum(np.where(oggi, u * (pe - p0) * pe_fx, 0.0)))
            leva_max = max(leva_max, float(np.abs(w).sum()))
            for i in range(n):
                attesa[i] = (w[i] * E_ent, E_ent, pd.Timestamp(te[i]), max(g, gg[i]), pe[i])
                rit = (pd.Timestamp(te[i]) - P["t310"][cal.get_loc(g)]).total_seconds() / 60
                ritardi.append(rit); ritardo_entrata += rit > 5
        eseg = {}
        for i, (V, E_ent, t, quando, px) in list(attesa.items()):
            if quando <= g: eseg[i] = (V, E_ent, t, px); del attesa[i]
        prezzo = np.zeros(n); costo_d = np.zeros(n); costo_s = np.zeros(n); vecchio = u.copy(); pz = p0.copy(); info = {}
        for i, (V, E_ent, t, px) in eseg.items():
            nuovo = V / px if dr[i] else -V
            delta = nuovo - u[i]
            nozionale = abs(delta) * (px if dr[i] else 1.0)
            k3 = forte(t, banche) if nozionale > 1e-6 else 1.0
            forti += k3 > 1
            if delta > 0: costo_d[i] = molt_diff * k3 * float(spese.differenza(coppie[i], [t])[0]) * nozionale
            costo_s[i] = k3 * spese.scarto(coppie[i]) * nozionale
            pz[i] = px
            info[i] = (t, E_ent, V / E_ent, (delta * px if dr[i] else -delta) / E_ent, nozionale > 1e-6)
        for i, (t, E_ent, peso, scambiato, vero) in info.items():
            nuovo = peso * E_ent / pz[i] if dr[i] else -peso * E_ent
            if cambio_momento:
                prezzo[i] = u[i] * (pz[i] - p0[i]) * (1.0 if dr[i] else 1.0 / pz[i]) + nuovo * (p1[i] - pz[i]) * (1.0 if dr[i] else 1.0 / p1[i])
            else:
                prezzo[i] = u[i] * (pz[i] - p0[i]) * fx[i] + nuovo * (p1[i] - pz[i]) * fx[i]
            u[i] = nuovo
        fermi = np.array([i not in eseg for i in range(n)])
        fx_f = fx if not cambio_momento else np.where(dr, 1.0, 1.0 / p1)
        prezzo = np.where(fermi, u * (p1 - p0) * fx_f, prezzo)
        valore = np.abs(u) * np.where(dr, p1, 1.0)
        lato = np.where(u >= 0, 1, -1)
        tasso = np.where(u > 0, notti[1][j], notti[-1][j]) * valore
        tasso = np.where(u == 0, 0.0, tasso)
        solo_diff = lato * diffz[j] / 360 * num_notti[j] * valore * (u != 0)
        if extra_lira:
            for i, v in enumerate(valute):
                if v == "TRY" and u[i] > 0: tasso[i] -= extra_lira / 360 * num_notti[j, i] * valore[i]
        if g == giorni[-1] and fino is None:      # spese per chiudere tutto l'ultimo giorno
            t = P["t16"][cal.get_loc(g)]
            for i in range(n):
                if u[i] == 0: continue
                noz = abs(u[i]) * (p1[i] if dr[i] else 1.0); k3 = forte(t, banche)
                if u[i] < 0: costo_d[i] += molt_diff * k3 * float(spese.differenza(coppie[i], [t])[0]) * noz
                costo_s[i] += k3 * spese.scarto(coppie[i]) * noz
        netto = prezzo + tasso - costo_d - costo_s
        if dentro:
            inizio = P["t16"][cal.get_loc(g) - 1] + pd.Timedelta(hours=1); fine = P["t16"][cal.get_loc(g)] + pd.Timedelta(hours=1)
            pezzi = {}
            for i, v in enumerate(valute):
                s = P["min"][v]; a, b = s.index.searchsorted(inizio), s.index.searchsorted(fine)
                pezzi[i] = s.iloc[a:b]
            M = pd.DataFrame(pezzi)
            if len(M):
                M = M.sort_index().ffill()
                for i in range(n): M[i] = M[i].fillna(p0[i])
                X = M.to_numpy(float); tt = M.index.to_numpy()
                tot = np.zeros(len(tt))
                for i in range(n):
                    if i in eseg:
                        t, px = np.datetime64(eseg[i][2], "ns"), eseg[i][3]
                        prima = vecchio[i] * (X[:, i] - p0[i]) * fx[i]
                        dopo = vecchio[i] * (px - p0[i]) * fx[i] + u[i] * (X[:, i] - px) * fx[i] - costo_d[i] - costo_s[i]
                        tot += np.where(tt < t, prima, dopo)
                    else:
                        tot += u[i] * (X[:, i] - p0[i]) * fx[i]
                m = min(float(tot.min()), float(netto.sum())) / E
                if m < peggiore[0]: peggiore = (m, g)
        for i in range(n):
            # riga dell'ordine: raccoglie i guadagni della quantità fino al prossimo ordine sulla stessa coppia
            if i in info:
                t, E_ent, peso, scambiato, vero = info[i]
                if aperta[i] is not None:
                    o = aperta[i]; prima = vecchio[i] * (pz[i] - p0[i]) * fx[i]
                    o["prezzo"] += prima / o["base"]; prezzo_nuovo = prezzo[i] - prima
                    ordini.append(o)
                else:
                    prezzo_nuovo = prezzo[i]
                aperta[i] = {"ora_utc": t, "coppia": coppie[i], "base": E_ent, "quantita_valuta": peso, "scambiato": scambiato, "eseguito": int(vero),
                             "prezzo": prezzo_nuovo / E_ent, "interessi": tasso[i] / E_ent, "differenza": -costo_d[i] / E_ent, "scarto": -costo_s[i] / E_ent}
            elif aperta[i] is not None:
                o = aperta[i]; o["prezzo"] += prezzo[i] / o["base"]; o["interessi"] += tasso[i] / o["base"]
                o["differenza"] -= costo_d[i] / o["base"]; o["scarto"] -= costo_s[i] / o["base"]
        riga = {"giorno": g, "netto": netto.sum() / E, "prezzo": prezzo.sum() / E, "interessi_incassati": np.maximum(tasso, 0).sum() / E,
                "interessi_pagati": np.minimum(tasso, 0).sum() / E, "differenziale": solo_diff.sum() / E, "margine": (tasso - solo_diff).sum() / E,
                "differenza": -costo_d.sum() / E, "scarto": -costo_s.sum() / E}
        for i, v in enumerate(valute):
            riga["v_" + v] = netto[i] / E; riga["vp_" + v] = prezzo[i] / E; riga["vi_" + v] = max(tasso[i], 0) / E; riga["vo_" + v] = min(tasso[i], 0) / E
            riga["vm_" + v] = (tasso[i] - solo_diff[i]) / E; riga["vd_" + v] = -costo_d[i] / E; riga["vs_" + v] = -costo_s[i] / E
        righe.append(riga)
        E += float(netto.sum())
    ordini += [o for o in aperta if o is not None]
    G = pd.DataFrame(righe).set_index("giorno")
    O = pd.DataFrame(ordini).sort_values(["ora_utc", "coppia"]).drop(columns="base")
    info = {"peggiore_dentro": peggiore, "leva_max": leva_max, "ritardi_oltre_5": int(ritardo_entrata), "ritardo_max_min": max(ritardi) if ritardi else 0,
            "ordini_in_orario_forte": int(forti), "ordini": int(O["eseguito"].sum())}
    return G, O, info
