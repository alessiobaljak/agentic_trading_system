"""Prova 045: segnale dagli indici di borsa, posizioni mensili, conto giorno per giorno. Solo 2016-2024. Vedi REGOLE.md e AMBIGUITA.md della cartella."""
from __future__ import annotations
import sys
from pathlib import Path

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI.parents[2]))
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE

INDICI = QUI.parent / "dati" / "p045" / "indici"
DIECI = "USD EUR GBP JPY CHF AUD NZD CAD SEK NOK".split()
TREDICI = DIECI + ["MXN", "SGD", "ZAR"]
SEDICI = TREDICI + ["DKK", "HKD", "TRY"]
NY = "America/New_York"
CAL = dati.calendario()
N = len(CAL)
MESI = pd.period_range("2016-01", "2024-12", freq="M")
S = len(MESI) + 1                      # l'ultimo posto è la chiusura del 31 dicembre 2024
INIZIALE = 10000.0
FUSI = {"BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "FED": NY, "NORGES": "Europe/Oslo",
        "RBA": "Australia/Sydney", "RIKSBANK": "Europe/Stockholm", "SNB": "Europe/Zurich"}


# ---------- segnale ----------
def rendimenti() -> pd.DataFrame:
    """Riga = mese dello scambio; il segnale è quello di fine mese precedente."""
    out = {}
    for v in SEDICI:
        s = pd.read_csv(INDICI / f"{v}.csv", parse_dates=["giorno"]).set_index("giorno")["chiusura"]
        assert s.index.max() <= pd.Timestamp("2024-12-31")
        vals = []
        for m in MESI:
            fine = (m - 1).end_time.normalize(); prima = (m - 13).end_time.normalize()
            a, b = s[:fine], s[:prima]
            vals.append(a.iloc[-1] / b.iloc[-1] - 1 if len(a) and len(b) else np.nan)
        out[v] = vals
    return pd.DataFrame(out, index=MESI)


def pesi_valute(r: pd.DataFrame, versione: str) -> pd.DataFrame:
    gruppo = TREDICI if versione == "B" else DIECI
    w = pd.DataFrame(0.0, index=r.index, columns=gruppo)
    for m, riga in r[gruppo].iterrows():
        assert riga.notna().all(), (m, riga)
        ordine = sorted(gruppo, key=lambda v: (-riga[v], v))
        if versione == "C":
            for i, q in enumerate([4.5, 3.5, 2.5, 1.5, .5]):
                w.at[m, ordine[i]] = q / 12.5
                w.at[m, ordine[-1 - i]] = -q / 12.5
        else:
            k = 3 if versione == "A" else 4
            for v in ordine[:k]: w.at[m, v] = 1 / k
            for v in ordine[-k:]: w.at[m, v] = -1 / k
    return w


def coppia_dollaro(v: str):
    return (v + "USD", 1) if v + "USD" in TUTTE else ("USD" + v, -1)


def pesi_coppie(wv: pd.DataFrame) -> dict:
    return {coppia_dollaro(v)[0]: wv[v].to_numpy() * coppia_dollaro(v)[1] for v in wv.columns if v != "USD"}


def pesi_lettura(r: pd.DataFrame) -> dict:
    out = {}
    for c in TUTTE:
        a, b = c[:3], c[3:]
        if a in SEDICI and b in SEDICI:
            out[c] = np.nan_to_num(np.sign((r[a] - r[b]).to_numpy()))
    return out


# ---------- prezzi e spese ----------
def eventi_forti() -> np.ndarray:
    d = pd.read_csv(QUI.parent / "banche_centrali.csv")
    t = [pd.Timestamp(f"{x.data} {x.ora_locale}").tz_localize(FUSI[x.banca]).tz_convert("UTC").tz_localize(None) for x in d.itertuples()]
    return np.sort(np.array(t, dtype="datetime64[ns]"))


def forte(t: pd.Timestamp, ev: np.ndarray) -> bool:
    """t in ora di Greenwich senza fuso."""
    if len(ev) and np.min(np.abs((ev - np.datetime64(t, "ns")) / np.timedelta64(1, "m"))) <= 5: return True
    u = t.tz_localize("UTC")
    ny, ln, ff = u.tz_convert(NY), u.tz_convert("Europe/London"), u.tz_convert("Europe/Berlin")
    ore = [(ny, 8, 30), (ny, 10, 0), (ny, 14, 0), (ln, 12, 0), (ln, 7, 0) if ln.year >= 2020 else (ln, 9, 30),
           (ff, 13, 45) if u < pd.Timestamp("2022-07-01", tz="UTC") else (ff, 14, 15)]
    return any(abs((x.hour * 60 + x.minute) - (h * 60 + m)) <= 5 for x, h, m in ore)


def ora_scambio(giorno: pd.Timestamp) -> pd.Timestamp:
    return (giorno + pd.Timedelta(hours=11)).tz_localize(NY).tz_convert("UTC").tz_localize(None)


def scambi_di(m: pd.DataFrame):
    """Per ogni posto: (giorno di calendario, istante, prezzo, ripiego). giorno = -1 se il mese non ha mai prezzo."""
    giorno = np.full(S, -1); istante = [pd.NaT] * S; prezzo = np.full(S, np.nan); ripiego = []
    for k, mese in enumerate(MESI):
        for i in np.flatnonzero((CAL.year == mese.year) & (CAL.month == mese.month)):
            t = ora_scambio(CAL[i]); a = m.index.searchsorted(t)
            if a < len(m) and m.index[a] < t + pd.Timedelta(minutes=30):
                giorno[k], istante[k], prezzo[k] = i, m.index[a], m["o"].iat[a]; break
    t = ora_scambio(CAL[-1]); a = m.index.searchsorted(t)
    if a < len(m) and m.index[a] < t + pd.Timedelta(minutes=30):
        giorno[-1], istante[-1], prezzo[-1] = N - 1, m.index[a], m["o"].iat[a]
    else:
        a = m.index.searchsorted(t + pd.Timedelta(hours=6)) - 1
        giorno[-1], istante[-1], prezzo[-1] = N - 1, m.index[a], m["c"].iat[a]; ripiego.append("chiusura finale senza prezzo alle 11")
    return giorno, istante, prezzo, ripiego


def prepara(coppia: str, ev: np.ndarray) -> dict:
    """Un solo giro sui minuti di una coppia: gli scambi, poi i prezzi della sera e le spese."""
    m = dati.minuti(coppia)
    giorno, istante, prezzo, ripiego = scambi_di(m)
    del m
    mark = dati.giorni(coppia)["c"].reindex(CAL).ffill().bfill().to_numpy()
    a, b = coppia[:3], coppia[3:]
    if b == "USD": conv = np.ones(N); prima = np.ones(N)
    else:
        conv = 1 / mark if a == "USD" else dati.in_dollari(b).reindex(CAL).ffill().bfill().to_numpy()
        prima = np.r_[conv[0], conv[:-1]]
        if a == "USD": prima[0] = 1 / prezzo[0]
    ok = giorno >= 0
    diff = np.full(S, np.nan); f = np.zeros(S, bool)
    t = pd.DatetimeIndex([istante[k] for k in np.flatnonzero(ok)])
    f[ok] = [forte(x, ev) for x in t]
    diff[ok] = spese.differenza(coppia, t, f[ok])
    notti = np.where(CAL.dayofweek == (3 if coppia in spese.GIOVEDI else 2), 3, 1)
    return dict(coppia=coppia, giorno=giorno, istante=istante, prezzo=prezzo, mark=mark, prima=prima, diff=diff, forti=f,
                scarto=spese.scarto(coppia) * np.where(f, 3.0, 1.0), notte_su=spese.notte(coppia, CAL, 1), notte_giu=spese.notte(coppia, CAL, -1),
                notti=notti, ripiego=ripiego)


# ---------- conto ----------
def simula(info: dict, pesi: dict, doppia: float = 1.0, lira: bool = False) -> dict:
    """pesi[coppia] = peso per ogni mese (108). Il conto parte da 10.000 $ e si compone."""
    nomi = list(pesi); P = len(nomi)
    piano = {c: {int(info[c]["giorno"][k]): k for k in range(S) if info[c]["giorno"][k] >= 0} for c in nomi}
    z = {n: np.zeros((N, P)) for n in ("lordo_vecchio", "lordo_nuovo", "differenza", "scarto", "notte", "q_vecchia", "q")}
    q = np.zeros(P); E = INIZIALE; Eprima = np.zeros(N); netto = np.zeros(N)
    for i in range(N):
        Eprima[i] = E
        for j, c in enumerate(nomi):
            x = info[c]; conv = x["prima"][i]; pm = x["mark"][i]; pp = x["mark"][i - 1] if i else pm
            q0 = q[j]; k = piano[c].get(i)
            z["q_vecchia"][i, j] = q0
            if k is None:
                z["lordo_vecchio"][i, j] = q0 * (pm - pp) * conv
            else:
                pt = x["prezzo"][k]
                w = pesi[c][k] if k < S - 1 else 0.0
                unita = 1.0 if c[:3] == "USD" else pt * conv
                q1 = w * E / unita
                d = q1 - q0
                z["differenza"][i, j] = max(d, 0.0) * pt * x["diff"][k] * doppia * conv
                z["scarto"][i, j] = abs(d) * pt * x["scarto"][k] * conv
                z["lordo_vecchio"][i, j] = q0 * (pt - pp) * conv
                z["lordo_nuovo"][i, j] = q1 * (pm - pt) * conv
                q[j] = q1
            z["q"][i, j] = q[j]
            if q[j] != 0:
                tasso = x["notte_su"][i] if q[j] > 0 else x["notte_giu"][i]
                if lira and q[j] > 0: tasso -= 0.20 / 360 * x["notti"][i]
                z["notte"][i, j] = tasso * abs(q[j]) * pm * conv
        tot = (z["lordo_vecchio"][i] + z["lordo_nuovo"][i] - z["differenza"][i] - z["scarto"][i] + z["notte"][i]).sum()
        netto[i] = tot / E
        E += tot
        assert E > 0
    z.update(nomi=nomi, Eprima=Eprima, netto=netto, finale=E)
    return z


def operazioni(info: dict, z: dict) -> pd.DataFrame:
    """Una riga = coppia e lato da uno scambio mensile al successivo. Guadagni in frazione del valore in dollari all'apertura."""
    righe = []
    for j, c in enumerate(z["nomi"]):
        x = info[c]; piano = {int(x["giorno"][k]): k for k in range(S) if x["giorno"][k] >= 0}
        aperta = None
        for i in range(N):
            k = piano.get(i)
            if aperta is not None:
                aperta["lordo"] += z["lordo_vecchio"][i, j]
            if k is not None:
                q1 = z["q"][i, j]
                spesa = (z["differenza"][i, j], z["scarto"][i, j])
                if aperta is not None:
                    aperta["uscita"] = x["istante"][k]
                    if q1 == 0: aperta["differenza"] += spesa[0]; aperta["scarto"] += spesa[1]
                    righe.append(aperta); aperta = None
                if q1 != 0:
                    unita = 1.0 if c[:3] == "USD" else x["prezzo"][k] * x["prima"][i]
                    aperta = dict(entrata=x["istante"][k], uscita=None, coppia=c, lato=int(np.sign(q1)), nozionale=abs(q1) * unita,
                                  lordo=z["lordo_nuovo"][i, j], differenza=spesa[0], scarto=spesa[1], notte=0.0)
            if aperta is not None:
                aperta["notte"] += z["notte"][i, j]
        assert aperta is None, c
    t = pd.DataFrame(righe)
    for n in ("lordo", "differenza", "scarto", "notte"): t[n] = t[n] / t["nozionale"]
    t["netto"] = t.lordo - t.differenza - t.scarto + t.notte
    return t.drop(columns="nozionale").sort_values(["entrata", "coppia"])
