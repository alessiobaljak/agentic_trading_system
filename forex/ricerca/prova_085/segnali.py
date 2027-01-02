"""I ventuno segnali (sezioni 4 e 5). segnali(dati) dà, per ogni giorno di decisione dal 2013, la posizione p_k di ogni segnale sulle 14 valute.
Per la decisione del giorno d si usa solo ciò che ha data precedente a d (le letture stanno in AMBIGUITA.md)."""
from __future__ import annotations
import re
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata

RICERCA = Path(__file__).parents[1]
D = RICERCA / "dati" / "p085"
V9 = "EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()
E5 = "MXN ZAR PLN HUF CZK".split()
VAL = V9 + E5
IX = {c: i for i, c in enumerate(VAL)}
NOMI = "A1 A2 A3 A4 A5 A6 B1 B2 B3 B4 C1 C2 C3 C4 C5 C6 C7 D1 D2 D3 D4".split()
U = np.array([.025] * 6 + [.028] * 4 + [.018] * 7 + [.030] * 4)
M = {"A1": 3, "A2": 3, "A3": 3, "D1": 2, "D2": 3, "D3": 3, "D4": 3}
PAESE = dict(USD="US", EUR="DE", JPY="JP", GBP="GB", CHF="CH", AUD="AU", NZD="NZ", CAD="CA", SEK="SE", NOK="NO", MXN="MX", ZAR="ZA", PLN="PL", HUF="HU", CZK="CZ")
BIS = {c: PAESE[c] for c in PAESE} | {"EUR": "XM"}
EWN = dict(USD="United States", EUR="Euro Area", JPY="Japan", GBP="United Kingdom", CHF="Switzerland", AUD="Australia", NZD="New Zealand", CAD="Canada", SEK="Sweden",
           NOK="Norway", MXN="Mexico", ZAR="South Africa", PLN="Poland", HUF="Hungary", CZK="Czech Republic")
CNY = ["Manufacturing PMI", "Non-Manufacturing PMI", "Caixin Manufacturing PMI", "Caixin Services PMI", "Industrial Production y/y", "Retail Sales y/y",
       "Fixed Asset Investment ytd/y", "GDP q/y", "USD-Denominated Trade Balance", "New Loans", "M2 Money Supply y/y"]


def calendario() -> pd.DatetimeIndex:
    g = pd.bdate_range("2013-01-01", "2024-12-31")
    return g[~(((g.month == 12) & (g.day == 25)) | ((g.month == 1) & (g.day == 1)))]


def numero(s) -> float:
    """L'ultimo numero della casella."""
    v = re.findall(r"-?\d+(?:\.\d+)?", str(s).replace(",", ""))
    return float(v[-1]) if v else np.nan


def carica() -> dict:
    def serie(f, col, indice):
        d = pd.read_csv(D / f, parse_dates=[indice])
        return d.set_index(indice)[col].astype(float)

    d = {}
    e = pd.read_csv(D / "bce.csv.gz", parse_dates=["Date"]).set_index("Date")
    s = pd.DataFrame({c: (e["USD"] if c == "EUR" else e["USD"] / e[c]) for c in VAL})
    d["bce"] = s[s.index >= "1999-01-01"]
    for nome, pre, suf in [("lungo", "IRLTLT01", "M156N"), ("breve", "IR3TIB01", "M156N"), ("disocc", "LRHUTTTT", "M156S")]:
        t = {}
        for c, p in PAESE.items():
            f = D / f"fred_{pre}{p}{suf}.csv"
            if f.exists():
                x = pd.read_csv(f, parse_dates=[0])
                t[c] = pd.Series(x.iloc[:, 1].to_numpy(float), index=x.iloc[:, 0])
        d[nome] = pd.DataFrame(t).sort_index()
    x = pd.read_csv(D / "fred_DFF.csv", parse_dates=[0])
    d["dff"] = pd.Series(x.iloc[:, 1].to_numpy(float), index=x.iloc[:, 0])
    for n in ["ZQF", "HGF", "TIOF", "VIX", "GSPC"]:
        d[n] = serie(f"yahoo_{n}.csv", "c", "giorno")
    for n in ["EWW", "EZA", "EPOL", "SPY"]:
        d[n] = serie(f"yahoo_{n}.csv", "adj", "giorno")
    d["cal"] = pd.read_csv(D / "calendario.csv.gz", parse_dates=["giorno"], dtype={"Actual": str, "Forecast": str, "Previous": str},
                           usecols=["giorno", "Currency", "Event", "Actual", "Forecast", "Previous"])
    d["cleveland"] = pd.read_csv(D / "cleveland.csv.gz", parse_dates=["data"])
    d["giappone"] = pd.read_csv(D / "giappone.csv", parse_dates=["sabato"])
    d["norges"] = pd.read_csv(D / "norges.csv")
    d["iip"] = pd.read_csv(D / "conti_esteri.csv.gz")
    d["bis"] = pd.read_csv(D / "bis_cpi.csv.gz").pivot(index="mese", columns="paese", values="indice")
    d["bis"].index = pd.PeriodIndex(d["bis"].index, freq="M")
    b = pd.read_csv(RICERCA / "banche_centrali.csv")
    d["fomc"] = pd.to_datetime(b[b["banca"].isin(["FED", "Fed", "FOMC", "USD", "Stati Uniti"])]["data"]).sort_values().tolist()
    return d


def taglia_dati(d: dict, T: pd.Timestamp) -> dict:
    """Solo ciò che si sa la mattina di T. Le date e le previsioni del calendario si conoscono in anticipo; i valori usciti dopo T no."""
    out = dict(d)
    for n in ["bce", "dff", "ZQF", "HGF", "TIOF", "VIX", "GSPC", "EWW", "EZA", "EPOL", "SPY"]:
        out[n] = d[n][d[n].index < T]
    inizio_mese = T.to_period("M").start_time
    for n in ["lungo", "breve"]:
        out[n] = d[n][d[n].index < inizio_mese]
    out["disocc"] = d["disocc"][d["disocc"].index <= inizio_mese - pd.DateOffset(months=3)]
    c = d["cal"][d["cal"]["giorno"] <= T + pd.Timedelta(days=10)].copy()
    c.loc[c["giorno"] > T, "Actual"] = np.nan
    out["cal"] = c
    out["cleveland"] = d["cleveland"][d["cleveland"]["data"] < T]
    out["giappone"] = d["giappone"][d["giappone"]["sabato"] + pd.Timedelta(days=9) <= T]
    n = d["norges"]
    out["norges"] = n[(n["anno"] * 12 + n["mese"]) <= T.year * 12 + T.month]
    out["iip"] = d["iip"][d["iip"]["anno"] <= T.year - 2]
    out["bis"] = d["bis"][d["bis"].index <= T.to_period("M") - 3]
    return out


class Mercato:
    """Cambi della banca centrale europea e matrice delle oscillazioni."""

    def __init__(self, s: pd.DataFrame):
        self.date = s.index.values
        self.ls = np.log(s.to_numpy(float))
        self.r = np.vstack([np.full(len(VAL), np.nan), np.diff(self.ls, axis=0)])

    def fino(self, d) -> int:
        return int(np.searchsorted(self.date, np.datetime64(d), "left"))

    def sigma(self, d) -> np.ndarray:
        i = self.fino(d)
        x = self.r[i - 250:i]
        x = np.nan_to_num(x)
        w = 0.5 ** (np.arange(len(x) - 1, -1, -1) / 40)
        w /= w.sum()
        sd = np.sqrt(w @ (x - w @ x) ** 2)
        y = x - x.mean(0)
        cov = y.T @ y
        dg = np.sqrt(np.diag(cov))
        corr = 0.75 * cov / np.outer(dg, dg)
        np.fill_diagonal(corr, 1.0)
        return corr * np.outer(sd, sd) * 260


def classifica(valori: dict, minimo: int = 8):
    """valori: valuta -> numero (alto = migliore), dollaro compreso. Dà b sulle 14, o zero se meno di otto."""
    v = {c: x for c, x in valori.items() if np.isfinite(x)}
    b = np.zeros(len(VAL))
    if len(v) < minimo:
        return b
    posti = rankdata(list(v.values()))
    for c, p in zip(v, posti):
        if c in IX:
            b[IX[c]] = p - (len(v) + 1) / 2
    return b


def mese(t: pd.DataFrame, m: pd.Period) -> dict:
    k = m.start_time
    return {} if k not in t.index else t.loc[k].to_dict()


def segnali(d: dict, fine: pd.Timestamp | None = None, dettagli: bool = False):
    """Ritorna (giorni, P[21, giorni, 14], I[21, giorni], Σ[giorni, 14, 14]) e, se chiesto, i casi contati."""
    gg = calendario()
    if fine is not None:
        gg = gg[gg <= fine]
    tutti = calendario()                      # la data dei giorni di scambio si conosce in anticipo
    pos = {g: i for i, g in enumerate(tutti)}
    merc = Mercato(d["bce"])
    nD, nS = len(gg), len(NOMI)
    P, I = np.zeros((nS, nD, 14)), np.zeros((nS, nD))
    S = np.zeros((nD, 14, 14))
    casi = {}

    def dopo(data):
        """Primo giorno di scambio da data in poi (posizione nel calendario)."""
        return int(tutti.searchsorted(data, "left"))

    anno_mese = tutti.to_period("M")
    ordine = pd.Series(1, index=tutti).groupby(anno_mese).cumsum().to_numpy()            # 1 = primo del mese
    rovescio = pd.Series(1, index=tutti).groupby(anno_mese).cumcount(ascending=False).to_numpy()  # 0 = ultimo

    # ---- A1: riunioni americane
    c = d["cal"]
    usd = c[c["Currency"] == "USD"]
    ffr = usd[usd["Event"] == "Federal Funds Rate"]
    riunioni = [g for g in ffr["giorno"] if pd.Timestamp("2013-01-01") <= g < pd.Timestamp("2016-01-01")] + d["fomc"]
    a1 = {}
    for G in riunioni:
        iG = dopo(G)
        if iG < 3 or iG >= len(tutti):
            continue
        g3 = tutti[iG - 3]
        N, g = G.days_in_month, G.day
        delta, modo = np.nan, None
        if g3.month == G.month and N - g >= 8:
            z = d["ZQF"][d["ZQF"].index <= g3]
            r = d["dff"][d["dff"].index < g3]
            if len(z) and len(r) and z.index[-1] >= g3 - pd.Timedelta(days=7):
                f, r0 = 100 - z.iloc[-1], r.iloc[-1]
                delta, modo = (N * f - g * r0) / (N - g) - r0, "contratto"
        if modo is None:
            ev = ffr[ffr["giorno"] == G]
            if len(ev):
                delta = numero(ev["Forecast"].iloc[0]) - numero(ev["Previous"].iloc[0])
                modo = "previsione"
        val = 0.0 if not np.isfinite(delta) or abs(delta) < 0.05 else float(np.clip(delta / 0.25, -1, 1))
        casi.setdefault("A1", []).append((G, modo, val))
        for i in (iG - 2, iG - 1):
            a1[tutti[i]] = val

    # ---- A2: inflazione americana
    cpi = usd[usd["Event"].isin(["CPI m/m", "Core CPI m/m"])]
    nome_clv = {"CPI m/m": "CPI Inflation", "Core CPI m/m": "Core CPI Inflation"}
    clv = d["cleveland"]
    a2 = {}
    for G, ev in cpi.groupby("giorno"):
        iG = dopo(G)
        if iG < 2 or iG >= len(tutti) or G.year < 2013:
            continue
        limite, mm = tutti[iG - 2], str(G.to_period("M") - 1)
        diff = []
        for _, x in ev.iterrows():
            y = clv[(clv["mese"] == mm) & (clv["serie"] == nome_clv[x["Event"]]) & (clv["data"] <= limite)]
            prev = numero(x["Forecast"])
            if len(y) and np.isfinite(prev):
                diff.append((y.sort_values("data")["valore"].iloc[-1] - prev) / 0.1)
        val = float(np.clip(np.mean(diff), -1, 1)) if diff else 0.0
        if abs(val) < 0.25:
            val = 0.0
        casi.setdefault("A2", []).append((G, len(diff), val))
        a2[tutti[iG - 1]] = val

    # ---- A3: voti a sorpresa in Inghilterra
    voti = c[(c["Currency"] == "GBP") & (c["Event"] == "MPC Official Bank Rate Votes")].sort_values("giorno")

    def netti(s):
        m = re.match(r"\s*(\d+)-(\d+)-(\d+)", str(s))
        return int(m.group(1)) - int(m.group(2)) if m else np.nan

    a3 = {}
    for _, x in voti.iterrows():
        G = x["giorno"]
        if G.year < 2013 or (fine is not None and G > fine):
            continue
        u, p = netti(x["Actual"]), netti(x["Forecast"])
        val = float(np.clip((u - p) / 2, -1, 1)) if np.isfinite(u) and np.isfinite(p) else 0.0
        casi.setdefault("A3", []).append((G, bool(np.isfinite(p)), val))
        iG = dopo(G)
        for i in range(iG, min(iG + 5, len(tutti))):
            a3[tutti[i]] = val

    # ---- A4: dati cinesi
    zeta = {}
    cn = c[(c["Currency"] == "CNY") & c["Event"].isin(CNY)].sort_values("giorno")
    for nome, ev in cn.groupby("Event"):
        passate = []
        for G, a, f in zip(ev["giorno"], ev["Actual"], ev["Forecast"]):
            u, p = numero(a), numero(f)
            if not (np.isfinite(u) and np.isfinite(p)):
                continue
            # le unità dentro lo stesso evento possono cambiare (B e T)
            if "T" in str(a):
                u *= 1000
            if "T" in str(f):
                p *= 1000
            if len(passate) >= 12 and np.std(passate, ddof=1) > 0:
                i = dopo(G)
                if i < len(tutti):
                    zeta.setdefault(tutti[i], []).append(float(np.clip((u - p) / np.std(passate, ddof=1), -2, 2)))
            passate.append(u - p)
    giorno_d = np.array([np.mean(zeta[g]) if g in zeta and (fine is None or g <= fine) else 0.0 for g in tutti])
    casi["A4"] = [g for g in zeta]

    # ---- A5: metalli
    def z5(x: pd.Series):
        lx = np.log(x)
        r5 = lx.diff(5)
        return (r5 / r5.rolling(250).std()).dropna()

    aud = d["bce"]["AUD"]
    zm = {n: z5(d[n]) for n in ["HGF", "TIOF"]} | {"AUD": z5(aud)}

    def ultimo(s: pd.Series, g, giorni_max=7):
        i = s.index.searchsorted(g, "left")
        if i == 0 or (g - s.index[i - 1]).days > giorni_max:
            return np.nan
        return s.iat[i - 1]

    xa = np.array([(ultimo(zm["HGF"], g) + ultimo(zm["TIOF"], g)) / 2 - ultimo(zm["AUD"], g) for g in gg]) / 2

    # ---- A6: borse di casa
    spy = np.log(d["SPY"])
    a6 = {}
    for fondo, val in [("EWW", "MXN"), ("EZA", "ZAR"), ("EPOL", "PLN")]:
        f = np.log(d[fondo].reindex(spy.index, method="ffill"))
        cambio = np.log(d["bce"][val].dropna().reindex(spy.index, method="ffill"))
        diff = f.diff() - cambio.diff() - spy.diff()
        a6[val] = (diff.rolling(20).sum() / (diff.rolling(250).std() * np.sqrt(20)) / 2).dropna()

    # ---- C3: premio per la paura
    gs = d["GSPC"]
    vix = d["VIX"].reindex(gs.index, method="ffill")
    rq = ((100 * np.log(gs).diff()) ** 2).rolling(22).sum()
    prem = (vix ** 2 / 12 - rq).dropna().rolling(5).mean().dropna()
    posto = prem.rolling(500).apply(lambda w: (rankdata(w)[-1] - 1) / (len(w) - 1), raw=True).dropna()
    c3 = 2 * posto - 1

    # ---- C5: strappi
    ls15 = np.column_stack([merc.ls, np.zeros(len(merc.date))])
    r15 = np.vstack([np.full(15, np.nan), np.diff(ls15, axis=0)])
    with np.errstate(invalid="ignore"):
        r15 = r15 - np.nanmean(r15, axis=1, keepdims=True)
    q = pd.DataFrame(r15)
    vol = np.sqrt((q ** 2).ewm(halflife=20, ignore_na=True).mean()).shift(1)
    z15 = (q / vol).clip(-5, 5)
    asim = ((z15 ** 3).rolling(250).mean() / (z15 ** 2).rolling(250).mean() ** 1.5).to_numpy()

    # ---- B4: acquisti giapponesi
    gp = d["giappone"].sort_values("sabato").reset_index(drop=True)
    somme = gp["netto"].rolling(4).sum().to_numpy()

    def noto(S):
        gio = S + pd.Timedelta(days=5)
        festa = (gio.month == 12 and gio.day >= 29) or (gio.month == 1 and gio.day <= 5) or (gio.month == 4 and gio.day >= 29) or (gio.month == 5 and gio.day <= 6)
        return S + pd.Timedelta(days=16 if festa else 9)

    quando = np.array([noto(x).to_datetime64() for x in gp["sabato"]])

    # ---- D1
    nb = d["norges"]
    qn = {(a, m): (v, s) for a, m, v, s in zip(nb["anno"], nb["mese"], nb["q"], nb["asterisco"])}

    stato = {k: (0.0, np.zeros(14), None) for k in NOMI}              # intensità, forma, giorno dell'ultimo dato buono
    a6_stato = {v: (0.0, None) for v in a6}
    iip = d["iip"]

    for t, g in enumerate(gg):
        i = pos[g]
        Sg = merc.sigma(g)
        S[t] = Sg
        sig = np.sqrt(np.diag(Sg))
        dollaro = np.where(np.arange(14) < 9, -1 / sig, 0.0)
        ie = merc.fino(g)
        settimana = i == 0 or g.isocalendar()[:2] != tutti[i - 1].isocalendar()[:2]
        mensile = ordine[i] == 3
        M_ = anno_mese[i]

        def singola(val, segno=1.0):
            b = np.zeros(14)
            b[IX[val]] = segno
            return b

        def metti(nome, esito, limite):
            """esito = (I, b) oppure None se il dato non c'è."""
            vecchio = stato[nome]
            if esito is not None:
                stato[nome] = (esito[0], esito[1], g)
            elif vecchio[2] is None or (g - vecchio[2]).days > limite:
                stato[nome] = (0.0, np.zeros(14), vecchio[2])

        def finestra(nome, val, forma):
            """Segnali a finestra: la forma si fissa all'entrata e quando cambia l'intensità."""
            vecchio = stato[nome]
            if val == 0.0:
                stato[nome] = (0.0, np.zeros(14), g)
            elif vecchio[0] != val:
                stato[nome] = (val, forma, g)

        finestra("A1", a1.get(g, 0.0), dollaro)
        finestra("A2", a2.get(g, 0.0), dollaro)
        finestra("A3", a3.get(g, 0.0), singola("GBP"))
        x4 = float(np.clip(giorno_d[max(0, i - 4):i + 1].sum() / 2, -1, 1))
        stato["A4"] = (x4, singola("AUD") + singola("NZD"), g)
        v = xa[max(0, t - 2):t + 1]
        metti("A5", (float(np.clip(v.mean(), -1, 1)), singola("AUD")) if np.isfinite(v).all() else None, 7)

        if settimana:
            for val, serie in a6.items():
                x = ultimo(serie, g)
                if np.isfinite(x):
                    a6_stato[val] = (float(np.clip(x, -1, 1)), g)
                elif a6_stato[val][1] is None or (g - a6_stato[val][1]).days > 7:
                    a6_stato[val] = (0.0, a6_stato[val][1])
            # B2
            if ie > 251:
                ls = merc.ls
                segni = np.mean([np.sign(ls[ie - 1] - ls[ie - 1 - h]) for h in (21, 63, 126, 250)], axis=0)
                metti("B2", (1.0, np.nan_to_num(segni / sig)), 45)
            # B4
            j = int(np.searchsorted(quando, np.datetime64(g), "right")) - 1
            esito = None
            if j >= 107 and (g - gp["sabato"].iat[j]).days <= 30:
                prima = somme[j - 104:j]
                z = (somme[j] - prima.mean()) / prima.std(ddof=1)
                esito = (float(np.clip(-z / 2, -1, 1)), singola("JPY"))
            metti("B4", esito, 7)
            # C3
            x = ultimo(c3, g)
            b = np.zeros(14)
            for val in ["EUR", "GBP", "SEK", "NOK"]:
                b[IX[val]] = 1 / sig[IX[val]]
            b[IX["JPY"]] = -1 / sig[IX["JPY"]]
            metti("C3", (float(x), b) if np.isfinite(x) else None, 7)

        if mensile:
            lungo, prima_l = mese(d["lungo"], M_ - 1), mese(d["lungo"], M_ - 13)
            breve = mese(d["breve"], M_ - 1)
            # B1
            var = {c_: lungo.get(c_, np.nan) - prima_l.get(c_, np.nan) for c_ in PAESE}
            metti("B1", (1.0, classifica(var)) if np.isfinite(var.get("USD", np.nan)) else None, 45)
            # B3
            x = M_ - 3
            u = d["disocc"]
            val3 = {}
            storia = u[(u.index >= (x - 60).start_time) & (u.index < x.start_time)]
            ora = mese(u, x)
            for c_ in u.columns:
                if c_ in ora and storia[c_].count() == 60:
                    val3[c_] = -(ora[c_] - storia[c_].mean())
            metti("B3", (1.0, classifica(val3)) if np.isfinite(val3.get("USD", np.nan)) else None, 45)
            usa = breve.get("USD", np.nan)
            # C1, C2, C4
            metti("C1", (1.0, classifica(breve)) if np.isfinite(usa) else None, 45)
            diff = [breve[c_] - usa for c_ in V9 if np.isfinite(breve.get(c_, np.nan))] if np.isfinite(usa) else []
            metti("C2", (float(np.clip(-np.mean(diff), -1, 1)), dollaro) if diff else None, 45)
            cc = [c_ for c_ in PAESE if np.isfinite(lungo.get(c_, np.nan)) and np.isfinite(breve.get(c_, np.nan))]
            esito = None
            if "USD" in cc and len(cc) >= 8:
                rs = rankdata([lungo[c_] - breve[c_] for c_ in cc])
                ri = rankdata([breve[c_] for c_ in cc])
                beta, alfa = np.polyfit(ri, rs, 1)
                b = np.zeros(14)
                for c_, res in zip(cc, rs - alfa - beta * ri):
                    if c_ in IX:
                        b[IX[c_]] = -res
                esito = (1.0, b)
            metti("C4", esito, 45)
            # C5
            if ie > 270:
                riga = asim[ie - 1]
                val5 = {c_: -riga[k] for k, c_ in enumerate(VAL + ["USD"]) if np.isfinite(riga[k])}
                metti("C5", (1.0, classifica(val5)), 45)
            # C7
            val7 = {"USD": 0.0}
            us = d["bis"]["US"]
            mu = M_ - 3
            if mu in us.index and mu - 60 in us.index:
                du = np.log(us[mu]) - np.log(us[mu - 60])
                for c_ in VAL:
                    m_ = M_ - (6 if c_ in ("AUD", "NZD") else 3)
                    p = d["bis"][BIS[c_]]
                    if ie - 1 - 1430 < 0 or m_ not in p.index or m_ - 60 not in p.index:
                        continue
                    vecchi = merc.ls[ie - 1 - 1430:ie - 1170, IX[c_]]
                    if not np.isfinite(vecchi).all():
                        continue
                    val7[c_] = -((merc.ls[ie - 1, IX[c_]] - vecchi.mean()) + (np.log(p[m_]) - np.log(p[m_ - 60])) - du)
                metti("C7", (1.0, classifica(val7)), 45)
            else:
                metti("C7", None, 45)

        if i == 0 or g.year != tutti[i - 1].year:
            anno = iip[iip["anno"] == g.year - 2]
            val6 = {}
            for c_, nome in EWN.items():
                x = anno.loc[anno["paese"] == nome, "iip"]
                if len(x) and np.isfinite(x.iloc[0]):
                    val6[c_] = -float(x.iloc[0])
            metti("C6", (1.0, classifica(val6)) if val6 else None, 45)

        # D1
        val = 0.0
        if ordine[i] <= 10:
            chiave, prec = (g.year, g.month), ((g - pd.DateOffset(months=1)).year, (g - pd.DateOffset(months=1)).month)
            if chiave in qn and prec in qn and not qn[chiave][1] and not qn[prec][1]:
                val = float(np.clip(-(qn[chiave][0] - qn[prec][0]) / 500, -1, 1))
        finestra("D1", val, singola("NOK"))
        finestra("D2", 1.0 if g.month in (3, 6, 9, 12) and 1 <= rovescio[i] <= 4 else 0.0, dollaro)
        val = 0.0
        if g.month in (2, 5, 8, 11):
            iG = dopo(pd.Timestamp(g.year, g.month, 15))
            val = 1.0 if iG - 2 <= i <= iG + 2 else 0.0
        finestra("D3", val, singola("JPY"))
        val = 1.0 if g.month == 12 and i < dopo(pd.Timestamp(g.year, 12, 12)) else 0.0
        finestra("D4", val, singola("EUR") - singola("SEK", 1.0))

        for k, nome in enumerate(NOMI):
            um = U[k] * M.get(nome, 1)
            if nome == "A6":
                for val, (x, _) in a6_stato.items():
                    if x != 0.0:
                        j = IX[val]
                        P[k, t, j] += x * um / np.sqrt(3) / sig[j]
                attivi = [x for x, _ in a6_stato.values()]
                I[k, t] = float(np.mean(np.abs(attivi)))
                continue
            x, b, _ = stato[nome]
            I[k, t] = x
            q_ = b @ Sg @ b
            if x != 0.0 and q_ > 0:
                P[k, t] = x * um * b / np.sqrt(q_)
    if dettagli:
        casi["D_giorni"] = giorno_d
        return gg, P, I, S, casi
    return gg, P, I, S
