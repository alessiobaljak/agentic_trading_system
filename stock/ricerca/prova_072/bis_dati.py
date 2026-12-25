"""Prova 72 bis, elenco degli scorpori e copertura (nessun rendimento). Letture: AMBIGUITA_BIS.md.
Uso: python3 -m stock.ricerca.prova_072.bis_dati"""
import json, re, time
from pathlib import Path
import pandas as pd
from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_184.scarica import moduli

QUI = Path(__file__).parent; RIS = QUI / "risultati_bis"
NY = "America/New_York"; PRIMO_DATO = pd.Timestamp("2016-01-04"); PASSO = 0.8   # secondi: al massimo 75 richieste al minuto
NESSUNO = {"", "NONE", "NA", "N.A", "N.A.", "TBD"}


def pulisci(s: str) -> str:
    s = re.sub(r"[()\[\]{}?\"'*]", "", str(s).upper()).strip()
    s = re.sub(r"^(NYSE|NASDAQ|NYSEMKT|NYSEAMERICAN|AMEX)\s*[.:]\s*", "", s)
    t = [x for x in re.split(r"[\s,;]+", s) if x]
    if not t: return ""
    s = re.sub(r"\.WI$", "", t[0].rstrip("."))
    if "." in s and len(s.split(".", 1)[1]) > 1: s = s.split(".", 1)[0]
    return "" if s in NESSUNO else s


def depositi() -> pd.DataFrame:
    d = pd.read_parquet(dc.DATI / "depositi_sec" / "depositi.parquet")
    d["g"] = d.utc.dt.tz_localize("UTC").dt.tz_convert(NY).dt.tz_localize(None).dt.normalize()
    d = d[d.g <= vault.FINE_SVILUPPO].copy(); d["base"] = d.form.str.replace("/A", "", regex=False)
    return d


def barre(sim: str, agg: str) -> pd.DataFrame:
    """Barre giornaliere dal caricatore ufficiale, con pausa solo quando si scarica; indice di giorni."""
    f = dc.DATI / f"alpaca_{sim}_1Day_2015-01-01_2024-12-31_{agg}.csv.gz"
    vuoto = dc.DATI / "p072bis" / f"vuoto_{sim}_{agg}"
    if vuoto.exists(): return pd.DataFrame()
    if not f.exists(): time.sleep(PASSO)
    try:
        d = dc.barre_alpaca(sim, "1Day", "2015-01-01", "2024-12-31", aggiustamento=agg)
    except Exception as e:                                   # simbolo che Alpaca non accetta (400)
        if getattr(getattr(e, "response", None), "status_code", None) not in (400, 404, 422): raise
        d = pd.DataFrame()
    if d.empty:
        vuoto.parent.mkdir(exist_ok=True); vuoto.touch(); return d
    d = d.copy(); d.index = pd.DatetimeIndex(d.index.tz_localize(None)).normalize()
    vault.controlla_serie(d)
    return d[~d.index.duplicated()]


def sedute() -> pd.DatetimeIndex:
    return pd.DatetimeIndex(dc.giornalieri_yahoo(["SPY"])["SPY"].loc["2016-01-01":].index)


def valida(sim, primo, ultimo, data_modulo, nse, cal, raw):
    """Controlli su simbolo e giorno 1. Torna (giorno 1, motivo dello scarto)."""
    if raw.empty: return None, "nessuna barra Alpaca"
    vive = raw[raw.Volume > 0]
    if vive.empty: return None, "nessuna barra con volume"
    g1 = vive.index[0]
    if g1 <= PRIMO_DATO: return g1, "barre dal primo giorno dei dati"
    if raw.index[0] < g1: return g1, "barre prima del giorno 1"
    if not ultimo - pd.Timedelta(days=10) <= g1 <= ultimo + pd.Timedelta(days=120):
        return g1, "giorno 1 lontano dal 10-12B (simbolo di altri o nascita non vista)"
    if data_modulo > g1 + pd.Timedelta(days=30): return g1, "modulo del simbolo oltre 30 giorni dopo il giorno 1"
    i = cal.searchsorted(vive.index)                              # posizione in sedute di ogni barra
    fino = next((n for n, x in enumerate(i) if x - i[0] >= 20), len(i) - 1)
    if any(b - a - 1 > 20 for a, b in zip(i[:fino], i[1:fino + 1])): return g1, "vuoto oltre 20 sedute nei primi 21 giorni"
    if nse is not None and vive.index[-1] > nse + pd.Timedelta(days=30): return g1, "barre oltre 30 giorni dopo il 25-NSE"
    return g1, ""


def filtri(raw, cal, i1, k):
    """Valore scambiato mediano e chiusura non aggiustata noti alla chiusura della seduta k (giorno 1 = seduta i1)."""
    fine = cal[min(i1 + k - 1, len(cal) - 1)]
    x = raw[(raw.index >= cal[i1]) & (raw.index <= fine)]
    med = float((x.Close * x.Volume).median()); px = float(x.Close.iloc[-1])
    return med, px, bool(i1 + k - 1 < len(cal) and med >= 2e6 and px >= 3)


def main():
    RIS.mkdir(exist_ok=True)
    d = depositi(); m = moduli(); m = m.assign(sim=m.sim.map(pulisci)); m = m[m.sim != ""]
    t = d[d.base == "10-12B"]
    soc = set(t[(t.g >= "2015-07-01") & (t.g <= "2023-12-31")].cik)
    nomi = pd.read_parquet(dc.DATI / "depositi_sec" / "societa.parquet").set_index("cik").nome
    cal = sedute(); R = []
    for n, cik in enumerate(sorted(soc)):
        x = d[d.cik == cik]; tt = x[x.base == "10-12B"].g; primo, ultimo = tt.min(), tt.max()
        r = {"cik": cik, "nome": nomi.get(cik, ""), "primo_10_12B": primo, "ultimo_10_12B": ultimo,
             "nata": bool(((x.base.isin(["10-K", "10-Q"])) & (x.g >= primo)).any()), "simbolo": "", "giorno1": None, "scarto": ""}
        md = m[(m.cik == cik) & (m.data >= primo)]
        if md.empty:
            r["scarto"] = "nessun modulo 3/4/5 con simbolo"; R.append(r); continue
        dm = md.data.min(); sim = md[md.data == dm].sim.mode().sort_values().iloc[0]
        r.update(simbolo=sim, data_modulo=dm)
        if not re.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?", sim):
            r["scarto"] = "simbolo non leggibile"; R.append(r); continue
        raw = barre(sim, "raw")
        nse = x[x.base == "25-NSE"].g.max() if (x.base == "25-NSE").any() else None
        g1, motivo = valida(sim, primo, ultimo, dm, nse, cal, raw)
        r.update(giorno1=g1, scarto=motivo)
        if not motivo:
            if barre(sim, "all").empty: r["scarto"] = "nessuna barra rettificata"
            s = x[x.base.isin(["S-1", "424B1", "424B4"])]
            r["con_S1"] = bool((s.g < g1).any())
            i1 = int(cal.searchsorted(g1))
            for k in (21, 63):
                r[f"valore_g{k}"], r[f"prezzo_g{k}"], r[f"filtri_g{k}"] = filtri(raw, cal, i1, k)
            r["ultima_barra"] = raw[raw.Volume > 0].index[-1]
        R.append(r)
        if n % 25 == 0: print(n, "di", len(soc), flush=True)
    e = pd.DataFrame(R)
    ok = e.scarto == ""
    for i in e[ok].sort_values("primo_10_12B").loc[lambda z: z.duplicated(["simbolo", "giorno1"])].index:
        e.loc[i, "scarto"] = "doppione di un'altra società"
    ok = e.scarto == ""
    e["scorporo"] = ok & (e.con_S1 != True)
    e.to_csv(RIS / "scorpori.csv", index=False)
    den = e[e.nata]; anni = pd.to_datetime(e.giorno1[e.scorporo]).dt.year
    c = {"societa_con_10_12B": len(e), "nate": len(den), "nate_valide": int((den.scarto == "").sum()),
         "quota": float((den.scarto == "").mean()), "valide_2016_2023": int((pd.to_datetime(den.giorno1[den.scarto == ""]).dt.year <= 2023).sum()),
         "scorpori_2016_2023": int((anni <= 2023).sum()), "scorpori_2024": int((anni == 2024).sum()),
         "per_anno": {int(a): int(v) for a, v in anni.value_counts().sort_index().items()},
         "motivi_scarto": e.scarto[~ok].value_counts().to_dict(), "motivi_scarto_nate": den.scarto[den.scarto != ""].value_counts().to_dict(),
         "con_S1_prima": int((e.con_S1 == True).sum())}
    c["passa"] = bool(c["quota"] >= 0.60 and c["scorpori_2016_2023"] >= 100)
    (RIS / "copertura.json").write_text(json.dumps(c, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(c, ensure_ascii=False))


if __name__ == "__main__":
    main()
