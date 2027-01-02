"""Prova 067. Regole: forex/ricerca/prova_067/REGOLE.md; letture: forex/ricerca/prova_067/AMBIGUITA.md. Nessuna casualità.

  python3 -m forex.ricerca.prova_067.calcola conti     solo conteggi (controllo dei dati)
  python3 -m forex.ricerca.prova_067.calcola tutto     le tre versioni
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

from forex.ricerca import dati, esame, spese
from forex.ricerca.coppie import TUTTE

QUI = Path("/home/user/agentic_trading_system/forex/ricerca/prova_067")
TMP = Path("/home/user/agentic_trading_system/forex/ricerca/dati/p067/tmp")
BANCHE = Path("/home/user/agentic_trading_system/forex/ricerca/banche_centrali.csv")
YEN = "USDJPY EURJPY GBPJPY AUDJPY NZDJPY CADJPY CHFJPY".split()
ALTRE = "SGDJPY ZARJPY".split()
VALUTE = "EUR GBP CHF USD AUD NZD CAD".split()
CONTROLLO = [c for c in TUTTE if c[:3] in VALUTE and c[3:] in VALUTE]
FINE = pd.Timestamp("2024-12-31")
M = pd.Timedelta(minutes=1)
H = pd.Timedelta(hours=1)
ZONE = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": "America/New_York", "NORGES": "Europe/Oslo",
        "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}


def blocchi() -> list:
    """(rientro, giorni di festa feriali, ultimo giorno lavorativo prima del blocco)."""
    c = pd.read_csv(TMP / "syukujitsu.csv", encoding="cp932")
    feste = set(pd.to_datetime(c.iloc[:, 0], format="%Y/%m/%d"))
    for a in range(2015, 2026):
        feste |= {pd.Timestamp(a, 1, 1), pd.Timestamp(a, 1, 2), pd.Timestamp(a, 1, 3), pd.Timestamp(a, 12, 31)}
    aperti = pd.bdate_range("2015-12-01", "2025-01-31")
    aperti = aperti[~aperti.isin(list(feste))]
    g = pd.bdate_range("2016-01-01", FINE)
    chiusi = g[g.isin(list(feste)) & ~((g.month == 1) & (g.day == 1))]
    out = {}
    for d in chiusi:
        r, prima = aperti[aperti > d][0], aperti[aperti < d][-1]
        if r <= FINE:
            out.setdefault((r, prima), []).append(d)
    return [(r, f, p) for (r, p), f in sorted(out.items())]


def banche() -> np.ndarray:
    b = pd.read_csv(BANCHE)
    t = [pd.Timestamp(f"{r.data} {r.ora_locale}").tz_localize(ZONE[r.banca]).tz_convert("UTC").tz_localize(None) for r in b.itertuples()]
    return np.sort(np.array(t, dtype="datetime64[ns]"))


_BANCHE = None


def forte(t: pd.Timestamp) -> bool:
    global _BANCHE
    if _BANCHE is None:
        _BANCHE = banche()
    u = t.tz_localize("UTC")
    def dentro(zona, ora, minuto):
        x = u.tz_convert(zona)
        return x.hour == ora and minuto <= x.minute < minuto + 5
    ny = any(dentro("America/New_York", h, m) for h, m in ((8, 30), (10, 0), (14, 0)))
    londra = dentro("Europe/London", 12, 0) or (dentro("Europe/London", 7, 0) if t.year >= 2020 else dentro("Europe/London", 9, 30))
    bce = dentro("Europe/Berlin", 13, 45) if t < pd.Timestamp("2022-07-01") else dentro("Europe/Berlin", 14, 15)
    vicino = bool(np.any(np.abs(_BANCHE - np.datetime64(t.to_datetime64(), "ns")) <= np.timedelta64(5, "m")))
    return ny or londra or bce or vicino


class Serie:
    """I minuti di una coppia, per cercare prezzi a un istante (ora di Greenwich)."""

    def __init__(self, coppia: str):
        d = dati.minuti(coppia)
        self.t = d.index.values.astype("datetime64[ns]")
        self.o, self.c = d["o"].to_numpy(), d["c"].to_numpy()

    def primo(self, da, a=None):
        i = int(np.searchsorted(self.t, np.datetime64(da.to_datetime64(), "ns")))
        if i >= len(self.t) or (a is not None and self.t[i] >= np.datetime64(a.to_datetime64(), "ns")):
            return None
        return pd.Timestamp(self.t[i]), float(self.o[i])

    def ultimo(self, da, a):
        i = int(np.searchsorted(self.t, np.datetime64(a.to_datetime64(), "ns"))) - 1
        if i < 0 or self.t[i] < np.datetime64(da.to_datetime64(), "ns"):
            return None
        return pd.Timestamp(self.t[i]), float(self.c[i])

    def intorno(self, t):
        """Ultimo prezzo noto all'istante t (apertura del minuto se comincia lì)."""
        i = int(np.searchsorted(self.t, np.datetime64(t.to_datetime64(), "ns"), side="right")) - 1
        return float(self.o[i])


_CAMBI: dict = {}


def cambio(valuta: str, t: pd.Timestamp) -> float:
    """Dollari per un'unità della valuta all'istante t."""
    if valuta == "USD":
        return 1.0
    coppia, rovescio = (valuta + "USD", False) if valuta + "USD" in TUTTE else ("USD" + valuta, True)
    if coppia not in _CAMBI:
        _CAMBI[coppia] = Serie(coppia)
    p = _CAMBI[coppia].intorno(t)
    return 1 / p if rovescio else p


def segnale(s: Serie, blocco, versione: str):
    r, feste, prima = blocco
    if versione in ("A", "C"):
        somma, n = 0.0, 0
        for d in feste:
            a, b = s.primo(d, d + 30 * M), s.ultimo(d + 5.5 * H, d + 6 * H)
            if a and b:
                somma, n = somma + b[1] / a[1] - 1, n + 1
        return (somma if n else None), len(feste) - n
    a = s.ultimo(prima + 5.5 * H, prima + 6 * H)
    b = s.ultimo(r - 35 * M, r - 5 * M)
    return (b[1] / a[1] - 1 if a and b else None), 0


def bersaglio(r: pd.Timestamp, versione: str) -> pd.Timestamp:
    if versione == "C":
        return (r + 16 * H + 50 * M).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    return r + 5 * H + 50 * M


def giorno_scambio(t: pd.Timestamp) -> pd.Timestamp:
    return (t.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + 7 * H).normalize()


def ordine(coppia: str, t: pd.Timestamp):
    f = forte(t)
    return float(spese.differenza(coppia, [t], [f])[0]), spese.scarto(coppia) * (3 if f else 1), f


def operazione(coppia: str, s: Serie, r, lato: int, versione: str, cal: pd.DatetimeIndex):
    """Una operazione; restituisce (riga, {giorno di calendario: netto}, minuti per la perdita nel giorno) o None se manca l'entrata."""
    e = s.primo(r, r + 5 * M)
    if e is None:
        return None
    meta = bersaglio(r, versione)
    u = s.primo(meta)
    if u is None:
        return None
    (te, pe), (tu, pu) = e, u
    de, se, fe = ordine(coppia, te)
    du, su, fu = ordine(coppia, tu)
    val = coppia[3:]
    fx = cambio(val, tu) / cambio(val, te)
    lordo = lato * (pu / pe - 1) * fx
    con = (pu / (pe * (1 + de)) - 1) * fx if lato > 0 else (1 - pu * (1 + du) / pe) * fx
    doppia = (pu / (pe * (1 + 2 * de)) - 1) * fx if lato > 0 else (1 - pu * (1 + 2 * du) / pe) * fx
    diff, sc = lordo - con, se + su
    fine = giorno_scambio(tu)
    notti = cal[(cal >= r) & (cal < fine)]
    interessi = spese.notte(coppia, notti, lato) if len(notti) else np.zeros(0)
    netto = con - sc + float(interessi.sum())
    riga = dict(entrata=te, uscita=tu, rientro=r, coppia=coppia, lato=lato, lordo=lordo, differenza=diff, scarto=sc,
                notte_pagata=float(-interessi[interessi < 0].sum()), notte_incassata=float(interessi[interessi > 0].sum()), netto=netto,
                netto_doppia=doppia - sc + float(interessi.sum()), slittata=bool(tu > meta + 5 * M), notti=len(notti),
                forti=int(fe) + int(fu))
    # contributi per giorno: una posizione aperta si valuta alle 17:00 di New York
    giorni = {}
    fatto = 0.0
    primo_giorno = cal[cal >= r][0]
    for k, d in enumerate(notti):
        chiusura = (d + 17 * H).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
        q = s.ultimo(te, chiusura)
        pm, tm = (q[1], q[0]) if q else (pe, te)
        f2 = cambio(val, tm) / cambio(val, te)
        v = ((pm / (pe * (1 + de)) - 1) if lato > 0 else (1 - pm * (1 + de) / pe)) * f2 - se + float(interessi[:k + 1].sum())
        giorni[d] = v - fatto
        fatto = v
    ultimo_giorno = cal[cal >= max(fine, primo_giorno)][0]
    giorni[ultimo_giorno] = giorni.get(ultimo_giorno, 0.0) + netto - fatto
    # valore minuto per minuto (chiusure), per la perdita peggiore dentro il giorno
    i, j = np.searchsorted(s.t, [np.datetime64(te.to_datetime64(), "ns"), np.datetime64(tu.to_datetime64(), "ns")])
    p = s.c[i:j]
    f2 = cambio(val, te)
    v = (p / (pe * (1 + de)) - 1) if lato > 0 else (1 - p * (1 + de) / pe)
    if val != "USD":
        coppia_c = val + "USD" if val + "USD" in TUTTE else "USD" + val
        cs = _CAMBI[coppia_c]
        k = np.searchsorted(cs.t, s.t[i:j], side="right") - 1
        x = cs.c[k] if val + "USD" in TUTTE else 1 / cs.c[k]
        v = v * x / f2
    minuti = pd.Series(v - se, index=pd.DatetimeIndex(s.t[i:j]))
    return riga, giorni, minuti


def giro(coppie, versioni=("A", "B", "C")):
    """Una coppia alla volta in memoria."""
    cal = dati.calendario()
    bl = blocchi()
    righe = {v: [] for v in versioni}
    serie = {v: {} for v in versioni}
    minuti = {v: {} for v in versioni}
    saltati = []
    for c in coppie:
        s = Serie(c)
        for v in versioni:
            x = pd.Series(0.0, index=cal)
            nz = ns = ne = ng = 0
            for b in bl:
                sig, mancanti = segnale(s, b, v)
                ng += mancanti
                if sig is None:
                    ns += 1
                    continue
                if abs(sig) < 1e-12:
                    nz += 1
                    continue
                o = operazione(c, s, b[0], -1 if sig > 0 else 1, v, cal)
                if o is None:
                    ne += 1
                    continue
                riga, giorni, m = o
                righe[v].append(riga)
                for d, val in giorni.items():
                    x[d] += val
                if c in YEN:
                    for t, val in m.items():
                        minuti[v].setdefault(t, {})[c] = val
            serie[v][c] = x
            saltati.append(dict(versione=v, coppia=c, senza_segnale=ns, segnale_zero=nz, senza_entrata=ne, giorni_di_festa_senza_prezzo=ng))
        print("fatta", c, flush=True)
        del s
    return righe, serie, minuti, saltati


def conti():
    bl = blocchi()
    r = pd.DatetimeIndex([b[0] for b in bl])
    print("feste feriali", sum(len(b[1]) for b in bl), "rientri", len(bl), "di lunedì", int((r.dayofweek == 0).sum()))
    print("per anno", r.year.value_counts().sort_index().to_dict())
    for c in YEN + ALTRE:
        s = Serie(c)
        print(c, "entrate", sum(s.primo(d, d + 5 * M) is not None for d in r), end="; ")
        del s
    print()


if __name__ == "__main__" and sys.argv[1] == "conti":
    conti()


COLONNE = ["entrata", "uscita", "coppia", "gruppo", "lato", "lordo", "differenza", "scarto", "notte_pagata", "notte_incassata", "netto"]


def gruppo_di(c):
    return "yen" if c in YEN else "a_parte" if c in ALTRE else "controllo"


def perdita_nel_giorno(minuti_v: dict, ops: pd.DataFrame, quota: float):
    """Il punto più basso del gruppo dentro un'operazione, minuto per minuto, in frazione del conto all'apertura."""
    m = pd.DataFrame.from_dict(minuti_v, orient="index").sort_index()
    inizi = np.sort(ops["rientro"].unique())
    blocco = np.searchsorted(inizi, m.index.values, side="right")
    peggio = (m.groupby(blocco).ffill().fillna(0.0).sum(axis=1) * quota)
    return float(peggio.min()), peggio.idxmin()


def misure(x: pd.Series, sharpe_versioni: list) -> dict:
    return esame.esame(x, sharpe_versioni)


def registra(righe: list):
    f = QUI / "varianti.csv"
    d = pd.DataFrame(righe)
    d.to_csv(f, mode="a", header=not f.exists(), index=False)


def tutto():
    import json
    ora = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%d %H:%M")
    try:
        righe, serie, minuti, saltati = giro(YEN)
        r2, s2, _, salt2 = giro(ALTRE + CONTROLLO, versioni=("A",))
    except Exception as errore:
        registra([dict(ora=ora, versione="A,B,C", insieme="tutte", esito="interrotta: " + type(errore).__name__)])
        raise
    saltati += salt2
    quota = {"yen": 0.5, "controllo": 3.5 / len(CONTROLLO)}
    ops = {v: pd.DataFrame(righe[v] + (r2["A"] if v == "A" else [])) for v in righe}
    for v, o in ops.items():
        o["gruppo"] = o["coppia"].map(gruppo_di)
        o.sort_values(["entrata", "coppia"])[COLONNE].to_csv(QUI / f"operazioni_{v}.csv.gz", index=False)
    serie["A"].update(s2["A"])
    gruppo = {v: 0.5 * sum(serie[v][c] for c in YEN) for v in serie}
    for v, x in gruppo.items():
        x.rename("netto").rename_axis("giorno").to_csv(QUI / f"serie_{v}.csv")
    pd.DataFrame(serie["A"]).rename_axis("giorno").to_csv(QUI / "serie_coppie_A.csv.gz")
    sh = [esame.sharpe(gruppo[v]) for v in ("A", "B", "C")]
    sh_sole = [esame.sharpe(serie["A"][c]) for c in YEN + ALTRE + CONTROLLO]
    fuori = {"saltati": saltati, "versioni": {}}
    registro = []
    for v in ("A", "B", "C"):
        o = ops[v][ops[v]["gruppo"] == "yen"]
        x = gruppo[v]
        e = misure(x, sh)
        nd = o.assign(netto=o["netto_doppia"])
        giorni_doppia = x.copy()
        # differenza doppia: la parte in più si toglie dal giorno di uscita
        extra = (o["netto_doppia"] - o["netto"]) * 0.5
        cal = dati.calendario()
        for d, val in zip(o["uscita"].map(giorno_scambio), extra):
            giorni_doppia[cal[cal >= d][0]] += val
        ed = misure(giorni_doppia, sh)
        b = o.groupby("rientro")[["lordo", "netto"]].mean()
        mesi = (1 + x).groupby([x.index.year, x.index.month]).prod() - 1
        attivi = sorted({(d.year, d.month) for d in x.index[x != 0]})
        peggio, quando = perdita_nel_giorno(minuti[v], o, 0.5)
        per_anno_ops = o.groupby(o["rientro"].dt.year).agg(operazioni=("netto", "size"), lordo=("lordo", "mean"), netto=("netto", "mean"))
        cont = (o.groupby("rientro")["netto"].sum() * 0.5).sort_values()
        fuori["versioni"][v] = dict(
            esame={k_: val for k_, val in e.items()}, operazioni=len(o), blocchi=len(b),
            lordo=o["lordo"].mean(), differenza=o["differenza"].mean(), scarto=o["scarto"].mean(), netto=o["netto"].mean(),
            notte_pagata=o["notte_pagata"].sum(), notte_incassata=o["notte_incassata"].sum(), somma_differenza=0.5 * o["differenza"].sum(), somma_scarto=0.5 * o["scarto"].sum(),
            vinte=(o["netto"] > 0).mean(), blocchi_vinti=(b["netto"] > 0).mean(), blocco_media=b["netto"].mean(), blocco_dev=b["netto"].std(), blocco_lordo=b["lordo"].mean(),
            mesi_attivi=len(attivi), mesi_attivi_vinti=100 * float(np.mean([mesi[m] > 0 for m in attivi])), mesi_totali=len(mesi),
            peggio_nel_giorno=peggio, quando=str(quando), slittate=int(o["slittata"].sum()), slittate_netto=0.5 * o.loc[o["slittata"], "netto"].sum(),
            con_notte=int((o["notti"] > 0).sum()), forti=int(o["forti"].sum()),
            netto_non_slittate=0.5 * o.loc[~o["slittata"], "netto"].sum(), somma_netto=0.5 * o["netto"].sum(),
            doppia=dict(rendimento=ed["rendimento_annuo"], scritta=ed["scritta"], netto=o["netto_doppia"].mean()),
            per_anno_ops=per_anno_ops.to_dict("index"),
            migliori=[(str(d.date()), float(val)) for d, val in cont.tail(3).items()], peggiori=[(str(d.date()), float(val)) for d, val in cont.head(3).items()],
            giorni_speciali={d: (float(0.5 * o.loc[o["rientro"] == pd.Timestamp(d), "netto"].sum()), int((o["rientro"] == pd.Timestamp(d)).sum()))
                             for d in ("2016-10-07", "2019-01-04", "2024-04-30", "2024-08-05")},
            lati=o.groupby("lato")[["lordo", "netto"]].mean().to_dict("index"))
        registro.append(dict(ora=ora, versione=v, insieme="gruppo yen 7", operazioni=len(o), rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], t=e["t_robusto"],
                             probabilita=e["probabilita"], discesa=e["discesa_max"], esito=e["scritta"]))
    oc = ops["A"]
    sole = []
    for c in YEN + ALTRE + CONTROLLO:
        o = oc[oc["coppia"] == c]
        e = misure(serie["A"][c], sh_sole)
        sole.append(dict(versione="A", coppia=c, gruppo=gruppo_di(c), operazioni=len(o), lordo=o["lordo"].mean(), differenza=o["differenza"].mean(),
                         scarto=o["scarto"].mean(), notte_pagata=o["notte_pagata"].sum(), notte_incassata=o["notte_incassata"].sum(), netto=o["netto"].mean(),
                         rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"], t=e["t_robusto"], probabilita=e["probabilita"],
                         discesa=e["discesa_max"], anni_in_perdita=len(e["anni_in_perdita"]), passa=e["passa"]))
    for v in ("B", "C"):
        for c in YEN:
            o = ops[v][ops[v]["coppia"] == c]
            m = esame.sharpe(serie[v][c])
            x = serie[v][c]
            sole.append(dict(versione=v, coppia=c, gruppo="yen", operazioni=len(o), lordo=o["lordo"].mean(), differenza=o["differenza"].mean(),
                             scarto=o["scarto"].mean(), notte_pagata=o["notte_pagata"].sum(), notte_incassata=o["notte_incassata"].sum(), netto=o["netto"].mean(),
                             rendimento_annuo=float((1 + x).prod() ** (260 / len(x)) - 1), sharpe=m))
    pd.DataFrame(sole).to_csv(QUI / "per_coppia.csv", index=False)
    xc = quota["controllo"] * sum(serie["A"][c] for c in CONTROLLO)
    e = misure(xc, sh)
    o = oc[oc["gruppo"] == "controllo"]
    b = o.groupby("rientro")["netto"].mean()
    fuori["controllo"] = dict(esame=e, operazioni=len(o), blocchi=len(b), lordo=o["lordo"].mean(), differenza=o["differenza"].mean(), scarto=o["scarto"].mean(), netto=o["netto"].mean(),
                              vinte=(o["netto"] > 0).mean(), blocco_media=b.mean(), blocco_dev=b.std(), lordo_anno=o.groupby(o["rientro"].dt.year)["lordo"].mean().to_dict())
    registro.append(dict(ora=ora, versione="A", insieme="controllo 21 senza yen (non decide)", operazioni=len(o), rendimento_annuo=e["rendimento_annuo"], sharpe=e["sharpe"],
                         t=e["t_robusto"], probabilita=e["probabilita"], discesa=e["discesa_max"], esito=e["scritta"]))
    for s in sole:
        if s["versione"] == "A":
            registro.append(dict(ora=ora, versione="A", insieme="sola " + s["coppia"], operazioni=s["operazioni"], rendimento_annuo=s["rendimento_annuo"], sharpe=s["sharpe"],
                                 t=s["t"], probabilita=s["probabilita"], discesa=s["discesa"], esito="passa" if s["passa"] else "no"))
    registra(registro)
    (TMP / "riassunto.json").write_text(json.dumps(fuori, indent=1, default=float))
    print("fatto")


if __name__ == "__main__" and sys.argv[1] == "tutto":
    tutto()
