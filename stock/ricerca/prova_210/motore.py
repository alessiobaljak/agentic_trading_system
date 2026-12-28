"""Prova 210 (REGOLE.md, AMBIGUITA.md): dati delle offerte e conto (SPY più le offerte). Solo fino al 31/12/2024."""
import csv, json
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca import vault
from stock.ricerca.prova_210 import prezzi as P
from stock.ricerca.prova_210.eventi import E

QUI = Path(__file__).resolve().parent
TASSA = 20.60e-6
C_SPY, C_MADRE, C_RIC, SPESA = 0.0002, 0.0002, 0.0005, 100.0
INIZIO = {1: pd.Timestamp("2006-07-03"), 2: pd.Timestamp("2016-01-01")}
FINE = {1: pd.Timestamp("2015-12-31"), 2: pd.Timestamp("2024-12-31")}
CAL = None


def calendario():
    global CAL
    if CAL is None:
        CAL = P.yahoo("SPY").index
    return CAL


def spy_tot():
    return P.yahoo("SPY").tot


def dividendi(simbolo, inizio, fine):
    """Alpaca più i due che mancano (prova 143)."""
    fine = min(pd.Timestamp(fine), vault.FINE_SVILUPPO)
    f = P.D / f"div_{simbolo}_{pd.Timestamp(inizio):%Y%m%d}.json"
    if not f.exists():
        r = requests.get("https://data.alpaca.markets/v1/corporate-actions", timeout=60,
                         params={"symbols": simbolo, "types": "cash_dividend", "start": f"{pd.Timestamp(inizio):%Y-%m-%d}", "end": f"{fine:%Y-%m-%d}"})
        r.raise_for_status()
        f.write_text(json.dumps(r.json().get("corporate_actions", {}).get("cash_dividends", [])))
    s = {}
    for x in json.loads(f.read_text()):
        g = pd.Timestamp(x["ex_date"])
        s[g] = s.get(g, 0.0) + float(x["rate"])
    for x in pd.read_csv(QUI.parent / "prova_143" / "dividendi_mancanti.csv").itertuples():
        g = pd.Timestamp(x.data_stacco)
        if x.simbolo == simbolo and pd.Timestamp(inizio) <= g <= fine and g not in s:
            s[g] = float(x.importo)
    return pd.Series(list(s.values()), index=pd.DatetimeIndex(list(s.keys())), dtype=float)


def scaletta(testo, conv):
    """'v0|data:v1|data:v2' -> [(noto dal, valore)]"""
    out = []
    for i, p in enumerate(testo.split("|")):
        if i == 0:
            out.append((pd.Timestamp("1900-01-01"), conv(p)))
        else:
            d, v = p.split(":")
            out.append((pd.Timestamp(d), conv(v)))
    return out


def noto(sc, d):
    return [v for g, v in sc if g <= d][-1]


def offerte():
    cal = calendario()
    out = []
    for nome, madre, ric, modulo, scad, sconto, tetto, finale, classe, straord in E:
        o = dict(nome=nome, madre=madre, ric=ric, modulo=pd.Timestamp(modulo), scad=scaletta(scad, pd.Timestamp), sconto=float(sconto),
                 tetto=scaletta(tetto, float), finale=float(finale), classe=classe, periodo=1 if modulo < "2016" else 2,
                 straord=float(straord) if straord else 0.0, ex=None)
        fin = o["scad"][-1][1]
        if o["periodo"] == 1:
            m, r = P.yahoo(madre), P.yahoo(ric)
            o["raw"], o["tot"], o["ric_raw"] = m.raw.reindex(cal), m.tot.reindex(cal), r.raw.reindex(cal)
            d = (m["div"] * m.k)
            o["div"] = d[d > 0]
        else:
            anno = o["modulo"].year
            da, a = f"{anno}-01-01", f"{anno + 1}-06-30"
            # LMT: con asof del primo modulo Alpaca si ferma al 15/8/2016 (AMBIGUITA.md 24)
            asof = "2017-06-30" if madre == "LMT" else f"{o['modulo']:%Y-%m-%d}"
            o["raw"] = P.alpaca(madre, da, a, asof, "raw").reindex(cal)
            o["tot"] = P.alpaca(madre, da, a, asof, "all").reindex(cal)
            vendita = cal[cal > fin][9]
            o["ric_raw"] = P.alpaca(ric, f"{o['modulo'] - pd.Timedelta(days=20):%Y-%m-%d}", f"{vendita + pd.Timedelta(days=20):%Y-%m-%d}",
                                    f"{vendita:%Y-%m-%d}", "raw").reindex(cal)
            o["div"] = dividendi(madre, o["modulo"], fin)
            if o["straord"]:
                dv = dividendi(ric, o["modulo"], vendita + pd.Timedelta(days=60))
                ex = dv[(dv - o["straord"]).abs() < 0.01]
                if len(ex) != 1:
                    raise RuntimeError(f"{nome}: stacco del dividendo straordinario non trovato: {dv.to_dict()}")
                o["ex"] = ex.index[0]
        out.append(o)
    return out


def valore_ric(o, d):
    """Valore di un'azione ricevuta alla chiusura di d (classe B -5%, meno il dividendo straordinario non ancora staccato)."""
    x = o["ric_raw"].loc[:d].dropna()
    if not len(x):
        return np.nan
    v = float(x.iloc[-1]) * o["classe"]
    if o["straord"] and d < o["ex"]:
        v -= o["straord"]
    return v


def entrata(o, versione):
    """(giorno, converrebbe, dati). versione: 'V0'/'V1' = 8 sedute, 'V3' = 4, 'V2' = seduta dopo il primo modulo."""
    cal = calendario()
    prima = cal[cal > o["modulo"]][0]
    if versione == "V2":
        d = prima
    else:
        n = 4 if versione == "V3" else 8
        d = None
        for g in cal[(cal >= prima) & (cal <= o["scad"][-1][1])]:
            sedute = cal[cal < noto(o["scad"], g)]
            if sedute[-n] <= prima and g == prima:      # offerta più corta di n sedute
                d = prima
                break
            if g == sedute[-n]:
                d = g
                break
        if d is None:
            raise RuntimeError(f"{o['nome']}: entrata non trovata")
    pm, pr = float(o["raw"].loc[d]), valore_ric(o, d)
    tetto = noto(o["tetto"], d)
    rapporto = min(tetto, pm / (1 - o["sconto"]) / pr)
    return d, bool(rapporto * pr >= 1.03 * pm), dict(prezzo_madre=pm, valore_ricevuta=pr, tetto=tetto, valore_per_azione=rapporto * pr,
                                                     premio=rapporto * pr / pm - 1, tetto_toccato_entrata=pm / (1 - o["sconto"]) / pr > tetto)


def posizione(o, versione, attesa=5):
    """Operazione sull'offerta, o None se non conviene."""
    cal = calendario()
    d, ok, info = entrata(o, versione)
    fin = o["scad"][-1][1]
    usc = cal[cal > fin][attesa - 1]
    return dict(o=o, tipo="offerta", e=d, x=usc, fin=fin, ok=ok, **info)


def simula(pos, periodo, quota=1.0, iniziale=10_000.0, spesa=SPESA):
    """pos = operazioni (offerte o acquisti a caso). Ritorna rendimenti giornalieri e le operazioni fatte."""
    cal = calendario()
    giorni = cal[(cal >= INIZIO[periodo]) & (cal <= FINE[periodo])]
    spy = spy_tot()
    g_spy = (spy / spy.shift(1) - 1).reindex(giorni).to_numpy()
    entrate = {}
    for p in pos:
        if p["ok"] and INIZIO[periodo] <= p["e"] <= FINE[periodo]:
            entrate.setdefault(p["e"], []).append(p)
    S, aperte, fatte, valori = iniziale, [], [], []

    def vale(p, g):
        o = p["o"]
        if p["tipo"] == "caso":
            return p["q"] * p["pm"] * float(o["tot"].loc[:g].iloc[-1]) / float(o["tot"].loc[p["e"]])
        if g <= p["fin"]:
            return p["q"] * float(o["raw"].loc[:g].dropna().iloc[-1])
        return p["q"] * o["finale"] * valore_ric(o, g)

    def metti_in_spy(v):          # soldi che rientrano nello SPY (o ne escono, se negativi)
        nonlocal S
        S += v * (1 - C_SPY)

    for i, g in enumerate(giorni):
        S *= 1 + g_spy[i]
        for p in list(aperte):
            o = p["o"]
            if p["tipo"] == "offerta" and p["e"] < g <= p["fin"] and g in o["div"].index:
                d = p["q"] * float(o["div"].loc[g])
                p["divid"] += d
                metti_in_spy(d)
            if g == p["x"]:
                if p["tipo"] == "caso":
                    netto = vale(p, g) * (1 - C_MADRE - TASSA)
                else:
                    netto = vale(p, g) * (1 - C_RIC - TASSA) - spesa
                p["incassato"] = netto
                if netto >= 0:
                    metti_in_spy(netto)
                else:
                    S += netto / (1 - C_SPY - TASSA)
                aperte.remove(p)
                fatte.append(p)
        nuove = entrate.get(g, [])
        for base in nuove:
            p = dict(base)
            E_ = S + sum(vale(a, g) for a in aperte)
            qt = quota / 2 if (aperte or len(nuove) > 1) else quota
            pm = float(p["o"]["raw"].loc[g])
            q = min(99, int(qt * E_ // pm))
            serve = lambda n: n * pm * (1 + C_MADRE) / (1 - C_SPY - TASSA)
            while q > 0 and serve(q) > S:
                q -= 1
            if q <= 0:
                continue
            S -= serve(q)
            p.update(q=q, pm=pm, divid=0.0, conto=E_)
            aperte.append(p)
        valori.append(S + sum(vale(a, g) for a in aperte))
    if aperte:
        raise RuntimeError(f"posizioni ancora aperte a fine periodo: {[a['o']['nome'] for a in aperte]}")
    eq = pd.Series(valori, index=giorni)
    r = eq / eq.shift(1).fillna(iniziale) - 1
    return r, fatte


def per_offerta(p, spesa=SPESA):
    """Guadagno di una operazione oltre lo SPY degli stessi giorni, sui soldi impegnati."""
    spy = spy_tot()
    impegnato = p["q"] * p["pm"]
    costo = impegnato * (1 + C_MADRE)
    spese_spy = costo * (C_SPY + TASSA) + max(p["incassato"], 0) * C_SPY
    netto = p["incassato"] + p["divid"] - costo - spese_spy
    s = float(spy.loc[p["x"]] / spy.loc[p["e"]] - 1)
    return dict(nome=p["o"]["nome"], madre=p["o"]["madre"], ricevuta=p["o"]["ric"], entrata=str(p["e"].date()), uscita=str(p["x"].date()),
                sedute=int(len(calendario()[(calendario() > p["e"]) & (calendario() <= p["x"])])), azioni=p["q"], prezzo=round(p["pm"], 4),
                impegnato=round(impegnato, 2), quota_del_conto=round(impegnato / p["conto"], 4), dividendi=round(p["divid"], 2),
                guadagno_netto=round(netto, 2), resa=netto / impegnato, spy=s, oltre_spy=netto / impegnato - s)
