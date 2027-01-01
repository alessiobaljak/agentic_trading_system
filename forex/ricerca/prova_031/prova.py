"""Prova 031 (forex/ricerca/prova_031/REGOLE.md). Uso, dalla radice del repository:
  python3 -m forex.ricerca.prova_031.prova scarica     indici da Yahoo (serve INDICI.csv: valuta,simbolo) e controlli dei dati
  python3 -m forex.ricerca.prova_031.prova controllo   tre operazioni a caso da rifare a mano, prima del calcolo intero
  python3 -m forex.ricerca.prova_031.prova tutto       le tre versioni
I file con i prezzi vanno solo in forex/ricerca/dati/p031/."""
import json, random, sys, time, urllib.parse, urllib.request
from pathlib import Path
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE
from forex.ricerca.esame import esame, sharpe, mesi_in_guadagno

QUI = Path(__file__).parent
D = QUI.parent / "dati" / "p031"
SEME = 31
GRUPPO = "EURUSD GBPUSD USDJPY USDCHF AUDUSD NZDUSD USDCAD USDSEK USDNOK".split()
SENZA = {"PLN", "HUF", "CZK"}
COPPIE = [c for c in TUTTE if not {c[:3], c[3:]} & SENZA]
VERSIONI = {"A": (1.5, (8, 0)), "B": (0.5, (8, 0)), "C": (1.5, (12, 30))}      # soglia, entrata a Londra
USCITA = (16, 0)
PESO = 0.5
GIORNI_FORTI = ["2015-01-15", "2016-10-07", "2019-01-03", "2024-08-05"]


def indici() -> dict:
    t = pd.read_csv(QUI / "INDICI.csv", comment="#")
    return dict(zip(t["valuta"], t["simbolo"]))


def scarica():
    D.mkdir(parents=True, exist_ok=True)
    righe = []
    for valuta, s in indici().items():
        f = D / f"indice_{valuta}.csv"
        if not f.exists():
            u = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}"
                 f"?period1={int(pd.Timestamp('2014-12-01').timestamp())}&period2={int(pd.Timestamp('2025-01-01').timestamp()) - 1}&interval=1d")
            r = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60))["chart"]["result"][0]
            t = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(r["meta"]["exchangeTimezoneName"])
            x = pd.DataFrame({"giorno": t.strftime("%Y-%m-%d"), "c": r["indicators"]["quote"][0]["close"]}).dropna()
            x[x["giorno"] <= "2024-12-31"].to_csv(f, index=False)
            time.sleep(3)
        x = leggi(valuta)
        m = x.pct_change().abs()
        buco = x.index.to_series().diff().dt.days
        for a, g in x.groupby(x.index.year):
            righe.append((valuta, s, a, len(g), float(m[m.index.year == a].max()), float(buco[buco.index.year == a].max())))
    t = pd.DataFrame(righe, columns=["valuta", "simbolo", "anno", "giorni", "salto_massimo", "buco_massimo_giorni"])
    t.to_csv(D / "controllo_indici.csv", index=False)
    brutti = t[((t.anno < 2025) & ((t.giorni < 230) & (t.anno >= 2015))) | (t.salto_massimo > 0.15) | (t.buco_massimo_giorni > 12)]
    print(len(t), "righe;", len(brutti), "da guardare")
    print(brutti.head(15).to_string(index=False))


def leggi(valuta) -> pd.Series:
    x = pd.read_csv(D / f"indice_{valuta}.csv", parse_dates=["giorno"]).set_index("giorno")["c"]
    if x.index.has_duplicates or not x.index.is_monotonic_increasing or (x <= 0).any():
        raise ValueError(f"indice {valuta}: date doppie, fuori ordine o chiusure non positive")
    return dati.taglia(x)


def segnali(coppia, r) -> pd.Series:
    """z per giorno di scambio t (calcolato con le chiusure del giorno di calendario() prima)."""
    d = (r[coppia[3:]] - r[coppia[:3]]).dropna()
    d = d[d.index.dayofweek < 5]
    z = d / d.shift(1).rolling(250, min_periods=120).std()
    cal = dati.calendario()
    return pd.Series(z.reindex(cal[:-1]).to_numpy(), index=cal[1:]).dropna()


def istanti(giorni, ora) -> pd.DatetimeIndex:
    t = pd.DatetimeIndex(giorni) + pd.Timedelta(hours=ora[0], minutes=ora[1])
    return t.tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)


def per_tre(coppia, t) -> np.ndarray:
    """3 se l'esecuzione cade entro 5 minuti da un'ora forte (README) o da una decisione di banca centrale della coppia, altrimenti 1."""
    utc = t.tz_localize("UTC")
    forte = np.zeros(len(t), bool)
    for zona, ore in (("America/New_York", [(8, 30), (10, 0), (14, 0)]), ("Europe/London", [(7, 0), (9, 30), (12, 0)]), ("Europe/Berlin", [(13, 45), (14, 15)])):
        x = utc.tz_convert(zona)
        minuto = x.hour * 60 + x.minute
        for h, m in ore:
            vale = np.ones(len(t), bool)
            if (zona, h) == ("Europe/London", 7):
                vale = x.year >= 2020
            if (zona, h) == ("Europe/London", 9):
                vale = x.year < 2020
            if (zona, h) == ("Europe/Berlin", 13):
                vale = x.tz_localize(None) < pd.Timestamp("2022-07-01")
            if (zona, h) == ("Europe/Berlin", 14):
                vale = x.tz_localize(None) >= pd.Timestamp("2022-07-01")
            forte |= np.asarray((abs(minuto - (h * 60 + m)) <= 5) & vale)
    for b in decisioni(coppia):
        forte |= np.asarray(abs(t - b) <= pd.Timedelta(minutes=5))
    return np.where(forte, 3.0, 1.0)


def decisioni(coppia) -> list:
    b = pd.read_csv(QUI.parent / "banche_centrali.csv")
    b.columns = ["banca", "data", "ora", "pagina"]
    zone = {"stati uniti": ("USD", "America/New_York"), "area euro": ("EUR", "Europe/Berlin"), "inghilterra": ("GBP", "Europe/London"),
            "giappone": ("JPY", "Asia/Tokyo"), "australia": ("AUD", "Australia/Sydney"), "svizzera": ("CHF", "Europe/Zurich"),
            "svezia": ("SEK", "Europe/Stockholm"), "norvegia": ("NOK", "Europe/Oslo")}
    sigle = {"fed": "stati uniti", "bce": "area euro", "boe": "inghilterra", "boj": "giappone", "rba": "australia", "snb": "svizzera", "riksbank": "svezia", "norges": "norvegia"}
    fuori = []
    for r in b.itertuples():
        nome = str(r.banca).strip().lower()
        nome = sigle.get(nome, nome)
        if nome not in zone:
            raise ValueError(f"banca non riconosciuta in banche_centrali.csv: {r.banca}")
        valuta, zona = zone[nome]
        if valuta in (coppia[:3], coppia[3:]) and isinstance(r.ora, str):
            fuori.append(pd.Timestamp(f"{r.data} {r.ora}").tz_localize(zona).tz_convert("UTC").tz_localize(None))
    return fuori


def operazioni(coppia, z, soglia, ora, m) -> tuple:
    """Le operazioni di una coppia; ritorna (tabella, giorni saltati per prezzo mancante)."""
    s = z[z.abs() >= soglia]
    giorni = s.index
    lato = np.sign(s.to_numpy()).astype(int)
    te, tu = istanti(giorni, ora), istanti(giorni, USCITA)
    i = m.index.searchsorted(te)
    j = m.index.searchsorted(tu)
    ok = (i < len(m)) & (j < len(m))
    ok[ok] &= np.asarray(m.index[i[ok]] - te[ok] <= pd.Timedelta(minutes=5))
    ok[ok] &= i[ok] < j[ok]
    saltati = int((~ok).sum())
    giorni, lato, i, j = giorni[ok], lato[ok], i[ok], j[ok]
    te, tu = m.index[i], m.index[j]
    pe, pu = m["o"].to_numpy()[i], m["o"].to_numpy()[j]
    tc = te.where(lato > 0, tu)                                      # l'ora in cui si compra
    diff = spese.differenza(coppia, tc) * per_tre(coppia, tc) if len(tc) else np.zeros(0)
    se, su = spese.scarto(coppia) * per_tre(coppia, te), spese.scarto(coppia) * per_tre(coppia, tu)

    def netto(molt):
        compro = np.where(lato > 0, pe, pu) * (1 + diff * molt) * (1 + np.where(lato > 0, se, su))
        vendo = np.where(lato > 0, pu, pe) * (1 - np.where(lato > 0, su, se))
        return lato * (np.where(lato > 0, vendo, compro) / np.where(lato > 0, compro, vendo) - 1)

    notti = np.zeros(len(giorni))
    for k in range(len(giorni)):                                     # solo se l'uscita rimandata passa le 17:00 di New York
        ny = pd.DatetimeIndex([te[k], tu[k]]).tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7)
        a, b = ny.normalize()
        if b > a:
            notti[k] = spese.notte(coppia, pd.bdate_range(a, b - pd.Timedelta(days=1)), int(lato[k])).sum()
    o = pd.DataFrame({"giorno": giorni, "coppia": coppia, "lato": lato, "entrata": te, "uscita": tu,
                      "lordo": lato * (pu / pe - 1), "netto": netto(1) + notti, "netto_doppia": netto(2) + notti,
                      "notte": notti, "differenza": diff, "scarto": se + su})
    o["pe"], o["pu"], o["i"], o["j"] = pe, pu, i, j
    return o, saltati


def cammini(o, m) -> dict:
    """Per ogni giorno, il guadagno della posizione minuto per minuto (frazione del suo valore), spese dell'entrata comprese."""
    c = m["c"]
    fuori = {}
    for r in o.itertuples():
        p = c.iloc[r.i:r.j]
        v = p / (r.pe * (1 + r.differenza + r.scarto / 2)) - 1 if r.lato > 0 else 1 - p * (1 + r.differenza) / (r.pe * (1 - r.scarto / 2))
        fuori[r.giorno] = pd.concat([v, pd.Series([r.netto], index=[r.uscita])])
    return fuori


def prepara():
    r = {v: leggi(v).pct_change().dropna() for v in indici()}
    return {c: segnali(c, r) for c in COPPIE if c[:3] in r and c[3:] in r}


def controllo():
    z = prepara()
    caso = random.Random(SEME)
    tutte = []
    for c in GRUPPO:
        tutte.append(operazioni(c, z[c], *VERSIONI["A"], dati.minuti(c))[0])
    o = pd.concat(tutte, ignore_index=True)
    scelte = [caso.choice(list(o.index[o.lato > 0])), caso.choice(list(o.index[o.lato < 0]))]
    scelte.append(caso.choice([k for k in o.index if k not in scelte]))
    t = o.loc[scelte].drop(columns=["i", "j"])
    r = {v: leggi(v) for v in indici()}
    righe = []
    for x in t.itertuples():
        cal = dati.calendario()
        u = cal[cal.get_loc(x.giorno) - 1]
        righe.append({**x._asdict(), "u": u, "r_base": r[x.coppia[:3]].pct_change()[u], "r_quotata": r[x.coppia[3:]].pct_change()[u], "z": z[x.coppia][x.giorno]})
    pd.DataFrame(righe).T.to_csv(D / "controllo_a_mano.csv", header=False)
    print(pd.DataFrame(righe).T.to_string(header=False))


def registra(riga):
    f = QUI / "varianti.csv"
    pd.DataFrame([{"ora": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M:%S"), **riga}]).to_csv(f, mode="a", header=not f.exists(), index=False)


def tutto():
    z = prepara()
    cal = dati.calendario()
    serie = {v: {} for v in VERSIONI}
    doppie = {v: {} for v in VERSIONI}
    ops = {v: [] for v in VERSIONI}
    strade = {v: {} for v in VERSIONI}
    saltati = {v: {} for v in VERSIONI}
    riassunto = {}
    try:
        for c in z:
            m = dati.minuti(c)
            for v, (soglia, ora) in VERSIONI.items():
                o, saltati[v][c] = operazioni(c, z[c], soglia, ora, m)
                serie[v][c] = o.set_index("giorno")["netto"].reindex(cal, fill_value=0.0)
                doppie[v][c] = o.set_index("giorno")["netto_doppia"].reindex(cal, fill_value=0.0)
                if c in GRUPPO:
                    strade[v][c] = cammini(o, m)
                ops[v].append(o.drop(columns=["pe", "pu", "i", "j"]))
        gruppi = {"gruppo": GRUPPO, "altre": [c for c in z if c not in GRUPPO], "tutte": list(z)}
        sg = {v: sum(serie[v][c] for c in GRUPPO) * PESO for v in VERSIONI}
        sh = [sharpe(sg[v]) for v in VERSIONI]
        per_coppia = []
        for v in VERSIONI:
            o = pd.concat(ops[v], ignore_index=True)
            dollaro = o[o.coppia.isin(GRUPPO)]
            verso = (dollaro.lato * np.where(dollaro.coppia.str[:3] == "USD", 1, -1) * PESO).groupby(dollaro.giorno).sum()
            ris = {}
            for nome, lista in gruppi.items():
                x = sum(serie[v][c] for c in lista) * min(PESO, 4.5 / len(lista))
                e = esame(x, sh)
                oo = o[o.coppia.isin(lista)]
                ris[nome] = {**e, "operazioni": len(oo), "saltate": sum(saltati[v][c] for c in lista),
                             "lordo_medio": oo.lordo.mean(), "netto_medio": oo.netto.mean(),
                             "differenza_media": oo.differenza.mean(), "scarto_medio": oo.scarto.mean(),
                             "notte_pagata": float(oo.notte.clip(upper=0).sum()), "notte_incassata": float(oo.notte.clip(lower=0).sum()),
                             "operazioni_per_anno": oo.groupby(oo.giorno.dt.year).size().to_dict()}
            doppia = sum(doppie[v][c] for c in GRUPPO) * PESO
            ris["differenza_doppia"] = esame(doppia, sh)
            somma = (dollaro.netto * PESO).sum()
            per_valuta = {}
            for r in dollaro.itertuples():
                valuta = r.coppia.replace("USD", "")
                per_valuta[valuta] = per_valuta.get(valuta, 0.0) + r.netto * PESO
            peggio = {}
            for g in sorted({g for c in GRUPPO for g in strade[v][c]}):
                t = pd.concat([strade[v][c][g] for c in GRUPPO if g in strade[v][c]], axis=1).sort_index().ffill().fillna(0.0)
                peggio[g] = float(t.sum(axis=1).min() * PESO)
            p = pd.Series(peggio)
            ris["extra"] = {"per_valuta": per_valuta, "somma": somma, "peggiore_nel_giorno": float(min(p.min(), 0)), "giorno_peggiore_nel_giorno": str(p.idxmin().date()),
                            "giorni_forti": {g: float(sg[v].get(pd.Timestamp(g), np.nan)) for g in GIORNI_FORTI},
                            "verso_dollaro_medio_assoluto": float(verso.abs().mean()), "verso_dollaro_massimo": float(verso.abs().max()),
                            "leva_massima": float(dollaro.groupby("giorno").size().max() * PESO)}
            riassunto[v] = ris
            shp = [sharpe(serie[v][c]) for c in z]
            for c in z:
                oc = o[o.coppia == c]
                e = esame(serie[v][c], shp)
                per_coppia.append({"versione": v, "coppia": c, "gruppo": c in GRUPPO, "operazioni": len(oc), "saltate": saltati[v][c],
                                   "lordo_medio": oc.lordo.mean(), "netto_medio": oc.netto.mean(), "rendimento_annuo": e["rendimento_annuo"],
                                   "discesa": e["discesa_max"], "sharpe": e["sharpe"], "t": e["t_robusto"], "probabilita": e["probabilita"], "passa": e["passa"],
                                   **{str(a): x for a, x in e["per_anno"].items()}})
            sg[v].rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv")
            o[["giorno", "coppia", "lato", "entrata", "uscita", "lordo", "netto", "notte"]].to_csv(QUI / f"operazioni_{v}.csv.gz", index=False)
            registra({"versione": v, "soglia": VERSIONI[v][0], "entrata_londra": "%d:%02d" % VERSIONI[v][1], "esito": ris["gruppo"]["scritta"],
                      "rendimento_annuo": ris["gruppo"]["rendimento_annuo"], "sharpe": ris["gruppo"]["sharpe"], "operazioni": ris["gruppo"]["operazioni"], "seme": SEME})
        pd.DataFrame(serie["A"]).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz")
        pd.DataFrame(per_coppia).to_csv(QUI / "per_coppia.csv", index=False)
        (D / "riassunto.json").write_text(json.dumps(riassunto, indent=1, default=str), encoding="utf-8")
    except Exception as e:
        registra({"versione": "A B C", "esito": f"errore: {type(e).__name__}: {e}"[:200], "seme": SEME})
        raise
    for v in VERSIONI:
        g = riassunto[v]["gruppo"]
        print(v, g["scritta"], "annuo %.4f sharpe %.2f mesi %.0f" % (g["rendimento_annuo"], g["sharpe"], g["mesi_in_guadagno"]))


if __name__ == "__main__":
    {"scarica": scarica, "controllo": controllo, "tutto": tutto}[sys.argv[1]]()
