"""Prova 053, passo 1: da ogni coppia (una alla volta) i prezzi che servono, salvati in dati/p053 (fuori dal repository)."""
import sys
from pathlib import Path
RADICE = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RADICE))
import numpy as np
import pandas as pd
from forex.ricerca import dati
from forex.ricerca.coppie import TUTTE

QUI = Path(__file__).resolve().parent
TMP = RADICE / "forex/ricerca/dati/p053"
NY = "America/New_York"
DURATE = (1, 3, 6, 9, 12)
W = pd.bdate_range("2014-01-01", "2024-12-31")
W = W[~(((W.month == 12) & (W.day == 25)) | ((W.month == 1) & (W.day == 1)))]
CAL = dati.calendario()
MESI_M = pd.period_range("2015-12", "2024-11", freq="M")      # il mese dopo è quello in cui si scambia
H = pd.Timedelta(hours=1)


def ora_ny(idx):
    return idx.tz_localize("UTC").tz_convert(NY).tz_localize(None).as_unit("ns")


def forti(istanti):
    """Vero entro 5 minuti da un orario fisso della scheda o da una riunione di banca centrale. istanti: ora di Greenwich."""
    t = pd.DatetimeIndex(istanti).tz_localize("UTC")
    out = np.zeros(len(t), bool)
    ny, lon, fra = (t.tz_convert(z) for z in (NY, "Europe/London", "Europe/Berlin"))
    vicino = lambda loc, h, m: np.abs(loc.hour * 60 + loc.minute - (h * 60 + m)) <= 5
    for h, m in ((8, 30), (10, 0), (14, 0)):
        out |= vicino(ny, h, m)
    out |= vicino(lon, 12, 0) | np.where(lon.year >= 2020, vicino(lon, 7, 0), vicino(lon, 9, 30))
    nuovo = fra.tz_localize(None) >= pd.Timestamp("2022-07-01")
    out |= np.where(nuovo, vicino(fra, 14, 15), vicino(fra, 13, 45))
    zone = {"FED": NY, "BCE": "Europe/Berlin", "BOE": "Europe/London", "BOJ": "Asia/Tokyo", "RBA": "Australia/Sydney",
            "SNB": "Europe/Zurich", "RIKSBANK": "Europe/Stockholm", "NORGES": "Europe/Oslo"}
    b = pd.read_csv(RADICE / "forex/ricerca/banche_centrali.csv")
    r = pd.DatetimeIndex([pd.Timestamp(f"{d} {o}").tz_localize(zone[k]).tz_convert("UTC") for k, d, o in zip(b.banca, b.data, b.ora_locale)])
    for x in r:
        out |= np.abs((t - x).total_seconds()) <= 300
    return out


def prepara(c):
    m = dati.minuti(c, range(2014, 2025))
    ny = ora_ny(m.index)
    assert ny.is_monotonic_increasing and m.index.max() < pd.Timestamp("2025-01-01")
    o, cl, ns, utc = m["o"].to_numpy(), m["c"].to_numpy(), ny.asi8, m.index.as_unit("ns")
    primo = lambda t: int(np.searchsorted(ns, t.as_unit("ns").value))      # primo minuto che comincia da t in poi
    d = pd.DataFrame(index=W)
    P, c17, c9 = [], [], []
    for g in W:
        a, b = primo(g + 15.5 * H), primo(g + 16 * H)
        P.append(cl[b - 1] if b > a else np.nan)
        k = primo(g + 17 * H); c17.append(cl[k - 1] if k else np.nan)
        k = primo(g + 9 * H); c9.append(cl[k - 1] if k else np.nan)
    d["P"], d["c17"], d["c9"] = P, c17, c9

    # segnale e volatilità alla fine di ogni mese
    r = np.log(d["P"].dropna()).diff().dropna()
    var = r.ewm(com=60, adjust=True, min_periods=120).var(bias=True)
    sigma = np.sqrt(261 * var).clip(lower=0.05)
    giorni_m = {p: (CAL[CAL.to_period("M") == p] if p.year >= 2016 else W[W.to_period("M") == p]) for p in pd.period_range("2014-01", "2024-12", freq="M")}
    fine = {}
    for p, g in giorni_m.items():
        M = g[-1]; i = W.get_loc(M); fine[p] = (np.nan, None, False)
        for indietro in range(6):
            if not np.isnan(d["P"].iloc[i - indietro]):
                fine[p] = (d["P"].iloc[i - indietro], W[i - indietro], indietro > 0); break
    righe = []
    for p in MESI_M:
        PM, giorno_p, rip = fine[p]
        riga = {"mese": p + 1, "P": PM, "ripiego": rip, "sigma": sigma.loc[giorno_p] if giorno_p in sigma.index else np.nan}
        for h in DURATE:
            prima = fine.get(p - h, (np.nan,))[0]
            riga[f"s{h}"] = np.sign(PM / prima - 1)

        # ordine: primo giorno del mese nuovo, dalle 9:00 alle 17:00
        g = CAL[CAL.to_period("M") == p + 1][0]; i = CAL.get_loc(g); spostati = 0
        while True:
            k = primo(CAL[i] + 9 * H)
            if k < len(ns) and ns[k] < (CAL[i] + 17 * H).as_unit("ns").value:
                break
            i += 1; spostati += 1
        riga.update(giorno=CAL[i], istante=utc[k], prezzo=o[k], spostati=spostati, minuti_dopo=(ns[k] - (CAL[i] + 9 * H).as_unit("ns").value) / 6e10)
        righe.append(riga)
    mesi = pd.DataFrame(righe)
    mesi["forti"] = forti(mesi["istante"])

    # chiusura finale del 31 dicembre 2024
    u = CAL[-1]; k = primo(u + 16 * H)
    if k < len(ns) and ns[k] < (u + 17 * H).as_unit("ns").value:
        fin = (utc[k], o[k], False)
    else:
        fin = (utc[k - 1], cl[k - 1], True)
    return {"giorni": d, "mesi": mesi, "finale": fin}


if __name__ == "__main__":
    TMP.mkdir(parents=True, exist_ok=True)
    righe = []
    for c in TUTTE:
        x = prepara(c)
        pd.to_pickle(x, TMP / f"prep_{c}.pkl")
        d, m = x["giorni"], x["mesi"]
        senza_p = {a: int(d.loc[str(a), "P"].isna().sum()) for a in range(2014, 2025)}
        righe.append({"coppia": c, "primo_P": str(d["P"].first_valid_index().date()), "giorni_senza_P_2014_2015": senza_p[2014] + senza_p[2015],
                      "giorni_senza_P_2016_2024": sum(senza_p[a] for a in range(2016, 2025)), "massimo_un_anno": max(senza_p.values()),
                      "fine_mese_ripiegati": int(m["ripiego"].sum()), "mesi_senza_segnale_o_sigma": int(m[["s1", "s3", "s6", "s9", "s12", "sigma"]].isna().any(axis=1).sum()),
                      "ordini_oltre_5_minuti": int((m["minuti_dopo"] > 5).sum()), "ordini_spostati_di_giorno": int((m["spostati"] > 0).sum()),
                      "ordini_in_ora_forte": int(m["forti"].sum()), "finale_senza_prezzo_dopo_le_16": x["finale"][2]})
    t = pd.DataFrame(righe)
    t.to_csv(QUI / "controllo_dati.csv", index=False)
    print(t.drop(columns=["coppia", "primo_P", "finale_senza_prezzo_dopo_le_16"]).agg(["sum", "max"]).T.to_string())
    print("primo P più tardo:", t["primo_P"].max(), "| finali senza prezzo:", int(t["finale_senza_prezzo_dopo_le_16"].sum()))
