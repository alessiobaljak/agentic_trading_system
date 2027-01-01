"""Secondo passaggio: una apertura intera con dati FINTI (rete sostituita, cartella temporanea): blocco, prezzi, tassi, differenze, calendario, orologio. Nessun dato vero del 2025-2026.
python3 -m forex.revisioni.repro.secondo_apertura"""
import io, json, re, tempfile, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca import dati, scarica as SC, spese as S, vault as V, prepara_tabelle as PT, esame as E
def prova(nome, f):
    try: r = f(); print(f"PASSA   {nome}: {r}")
    except Exception as e: print(f"FERMATO {nome}: {type(e).__name__} {str(e)[:150]}")
def grezza(utc, regola):            # da Greenwich all'ora scritta dalla fonte
    if regola == "londra": return utc.tz_localize("UTC").tz_convert("Europe/London").tz_localize(None) - pd.Timedelta(hours=5)
    return utc.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
def aperto(i): ny = i.tz_localize("UTC").tz_convert("America/New_York"); g, h = ny.dayofweek, ny.hour; return i[~((g == 5) | ((g == 4) & (h >= 17)) | ((g == 6) & (h < 17)))]
REGOLA = ["londra"]; MANCA = set(); CHIESTE = []
def rete(pagina, campi):
    a, c = int(campi["date"]), campi["fxpair"]; assert a >= 2025; me = str(campi["datemonth"]); m = int(me[4:]) if len(me) == 6 else None; CHIESTE.append((c, a, m, campi["timeframe"]))
    if (c, a, m) in MANCA or (a == 2026 and m is None) or (a, m or 0) > (2026, 12): return None
    i = pd.date_range(f"{a}-{m or 1:02d}-01", periods=(pd.Period(f"{a}-{m:02d}").days_in_month if m else 365) * 1440, freq="min"); i = aperto(i); t = grezza(i, REGOLA[0]); b = io.BytesIO(); z = zipfile.ZipFile(b, "w")
    if campi["timeframe"] == "M1": z.writestr("x.csv", pd.DataFrame({"t": t.strftime("%Y%m%d %H%M%S"), **{k: 1.2 for k in "ohlc"}, "v": 0}).to_csv(sep=";", header=False, index=False))
    else: z.writestr("x.csv", pd.DataFrame({"t": t.strftime("%Y%m%d %H%M%S") + "123", "b": 1.2, "a": 1.2 * (1 + a % 100 * 1e-5 + m * 1e-6), "v": 0}).to_csv(header=False, index=False))
    z.close(); return b.getvalue()
def bis(u, timeout=0):
    u = u.full_url if hasattr(u, "full_url") else u; g = pd.date_range("2024-05-01", "2026-12-18")
    if "ecb" in u: assert "endPeriod=2026-12-31" in u; return io.BytesIO(pd.DataFrame({"TIME_PERIOD": g.strftime("%Y-%m-%d"), "OBS_VALUE": 2.0}).to_csv(index=False).encode())
    b = io.BytesIO(); z = zipfile.ZipFile(b, "w"); r = []
    for k in PT.AREE: fine = "2025-06-30" if k == "NO" else "2026-12-18"; h = g[g <= fine]; r.append(pd.DataFrame({"FREQ:Frequency": "D: Daily", "REF_AREA:Reference area": k + ": x", "TIME_PERIOD:Time period or range": h.strftime("%Y-%m-%d"), "OBS_VALUE:Observation Value": np.where(h < "2025-09-18", 4.375, 3.0)}))
    z.writestr("f.csv", pd.concat(r).to_csv(index=False)); z.close(); return io.BytesIO(b.getvalue())
with tempfile.TemporaryDirectory() as t:
    t = Path(t); q = t / "ric"; (q / "dati/minuti").mkdir(parents=True)
    for f in ("differenze.csv", "tassi.csv"): (q / f).write_bytes((S.QUI / f).read_bytes())
    for c in ("EURUSD", "USDJPY", "USDTRY"):
        for a in (2023, 2024): (q / f"dati/minuti/{c}_{a}.parquet").write_bytes((dati.DATI / f"minuti/{c}_{a}.parquet").read_bytes())
    V.APERTURE = t / "aperture.json"; V.APERTURE.write_text("{}"); SC.DATI = dati.DATI = q / "dati"; S.QUI = PT.QUI = q; S.CHIUSO = q / "dati/chiuso"; SC._prendi = rete; SC.PAUSA = 0; SC.TUTTE = ("EURUSD", "USDJPY", "USDTRY"); SC.MESE_PER_MESE = ("USDTRY",); PT.urllib.request.urlopen = bis
    print("== senza apertura"); [prova(n, f) for n, f in (("minuti 2025", lambda: SC.minuti("EURUSD", 2025)), ("minuti 2026 mese", lambda: SC.minuti("EURUSD", 2026, 3)), ("differenze 2025", lambda: SC.differenze("EURUSD", 2025, 2)), ("chiuso", lambda: SC.chiuso(999)), ("main chiuso", lambda: SC.main(["chiuso", "999"])), ("tassi", lambda: PT.tassi(999)), ("tabella differenze", lambda: PT.differenze(999)), ("lettura minuti", lambda: dati.minuti("EURUSD", [2025], prova=999)))]
    print("   richieste alla rete senza apertura:", len(CHIESTE))
    V.APERTURE.write_text(json.dumps({"999": {}})); print("== aperta la prova 999; un'altra prova resta fuori"); prova("minuti 2025 per la prova 4", lambda: SC.minuti("EURUSD", 2025, prova=4)); prova("lettura per la prova 4", lambda: dati.minuti("EURUSD", [2025], prova=4))
    prova("chiuso(999)", lambda: SC.chiuso(999)); S.tassi.cache_clear(); S._tabella.cache_clear(); dati._giorni.cache_clear()
    print("   file", sorted(p.name for p in (q / "dati/chiuso").glob("*"))[:20], "mancanti", (q / "dati/mancanti.txt").read_text().split("\n")[:6])
    m = dati.minuti("EURUSD", [2025, 2026], prova=999); print("   minuti", m.index[0], m.index[-1]); prova("calendario", lambda: str(dati.calendario(prova=999)[-1].date())); prova("calendario senza prova", lambda: str(dati.calendario()[-1].date())); prova("in_dollari USD e JPY", lambda: (str(dati.in_dollari("USD", 999).index[-1].date()), str(dati.in_dollari("JPY", 999).index[-1].date()), str(dati.in_dollari("USD").index[-1].date())))
    x = S.tassi(); print("   tassi dollaro", {d: round(float(x.loc[d, "USD"]) * 100, 3) for d in ("2024-12-31", "2025-01-02", "2025-09-18", "2025-09-19", "2026-12-18")}, "ultimo", x.index[-1].date(), "| corona norvegese (fonte ferma a giugno 2025)", round(float(x.loc["2026-06-01", "NOK"]) * 100, 3))
    prova("notte 18 dicembre 2026", lambda: S.notte("USDJPY", ["2026-12-18"], 1)[0]); prova("notte 28 dicembre 2026", lambda: S.notte("USDJPY", ["2026-12-28"], 1)[0])
    for c in ("EURUSD", "USDTRY"):
        r = {}
        for d in pd.date_range("2025-01-15", "2026-12-15", freq="MS") + pd.Timedelta(days=13, hours=15):
            try: r[f"{d:%y-%m}"] = round(float(S.differenza(c, [d])[0]) * 1e4, 2)
            except ValueError as e: r[f"{d:%y-%m}"] = "ERRORE"
        print("   differenza", c, r)
    print("   2024 invariato dopo l'apertura", float(S.differenza("EURUSD", ["2024-06-12 15:00"])[0]))
    print("   minuti(prova=999) senza anni arriva al", dati.minuti("EURUSD", [2023, 2024, 2025, 2026], prova=999).index[-1].date(), "ma con anni=None al", dati.minuti("EURUSD", prova=999).index[-1].date(), "; candele", dati.candele("EURUSD", "D", prova=999).index[-1].date(), "; giorni", dati.giorni("EURUSD", 999).index[-1].date())
    print("== un file che manca nel 2025: chi se ne accorge?"); MANCA.add(("USDJPY", 2025, None)); [p.unlink() for p in (q / "dati/chiuso").glob("USDJPY*")]; prova("chiuso(999) senza USDJPY 2025", lambda: SC.chiuso(999)); dati._giorni.cache_clear(); prova("giorni di USDJPY", lambda: dati.giorni("USDJPY", 999).loc["2025"].shape[0])
    print("== serie dell'esame nel periodo chiuso con giorni tolti"); cal = dati.calendario(prova=999); k = cal[cal.year >= 2025]; y = pd.Series(np.random.default_rng(1).normal(1e-3, .004, len(k)), index=k); prova("400 giorni su 520", lambda: E.esame(y.iloc[:400], [1.], periodo_di_sviluppo=False)["scritta"])
    # orologio: se la fonte tornasse alla regola di New York, il controllo la vede?
print("== orologio della fonte")
for a in range(2016, 2025):
    d = pd.read_parquet(f"forex/ricerca/dati/minuti/EURUSD_{a}.parquet")
    try: SC.controlla_ora(d); r = "passa"
    except ValueError as e: r = str(e)
    if a >= 2019:
        u = pd.DatetimeIndex(SC.ora_vera(grezza(d.index, "new york"))); z = d.set_axis(u)[u.notna()]
        try: SC.controlla_ora(z); w = "NON SE NE ACCORGE"
        except ValueError as e: w = "se ne accorge"
        sb = float((u != d.index).mean()); r += f" | con la regola di New York al posto di Londra: {w} (minuti spostati di un'ora {sb:.1%})"
    print("  ", a, r)
