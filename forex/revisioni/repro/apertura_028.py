"""Apertura della 028, prova intera con prezzi, tassi e differenze FINTI (rete sostituita, cartella temporanea). Nessun dato vero del 2025-2026.
Ogni numero di `chiuso_028.principale(True)` viene rifatto a mano da una strada indipendente (i prezzi finti grezzi, zoneinfo, le tabelle finte).
python3 -m forex.revisioni.repro.apertura_028 [intero]      intero: il 2026 arriva dalla fonte in un file solo che va fino al 31 dicembre"""
import contextlib, io, json, sys, zipfile
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
from forex.ricerca import dati, scarica as SC, spese as S, vault as V, prepara_tabelle as PT
from forex.ricerca.prova_028 import calcolo as C, motore as M, chiuso_028 as K
INTERO = sys.argv[1:] == ["intero"]; ORA = "londra"; MANCA = set(); CHIESTE = []
T = dati.DATI / "revisione_028b" / ("finta_intero" if INTERO else "finta"); q = T / "ric"
import shutil; shutil.rmtree(T, ignore_errors=True); (q / "dati/minuti").mkdir(parents=True); (T / "esce").mkdir()
def aperto(i): ny = i.tz_localize("UTC").tz_convert("America/New_York"); g, h = ny.dayofweek, ny.hour; return i[~((g == 5) | ((g == 4) & (h >= 17)) | ((g == 6) & (h < 17)))]
def grezza(u): return u.tz_localize("UTC").tz_convert("Europe/London").tz_localize(None) - pd.Timedelta(hours=5) if ORA == "londra" else u.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
PREZZI = {}
for n, c in enumerate(M.GRUPPO):                                          # cammino a caso, un prezzo al minuto
    i = aperto(pd.date_range("2025-01-01 23:00", "2026-12-31 21:59", freq="min")); r = np.random.default_rng(n)
    PREZZI[c] = pd.Series(((1 + n / 10) * np.exp(np.cumsum(r.normal(0, 2e-4, len(i))))).round(5), index=i)
def diff_vera(c, a, m): return (1 + M.GRUPPO.index(c) / 4 + m / 10 + (a - 2025)) * 2e-4       # larga apposta: sopra la mediana degli anni vecchi
def rete(pagina, campi):
    a, c, me = int(campi["date"]), campi["fxpair"], str(campi["datemonth"]); m = int(me[4:]) if len(me) == 6 else None; CHIESTE.append((c, a, m, campi["timeframe"]))
    if (c, a, m, campi["timeframe"]) in MANCA or (a == 2026 and m is None and not INTERO): return None
    p = PREZZI[c][f"{a}-{m:02d}" if m else f"{a}"]; b = io.BytesIO(); z = zipfile.ZipFile(b, "w"); t = grezza(p.index)
    if campi["timeframe"] == "M1": z.writestr("x.csv", pd.DataFrame({"t": t.strftime("%Y%m%d %H%M%S"), "o": p.values, "h": p.values, "l": p.values, "c": p.values, "v": 0}).to_csv(sep=";", header=False, index=False))
    else: p = p.iloc[::7]; z.writestr("x.csv", pd.DataFrame({"t": t[::7].strftime("%Y%m%d %H%M%S") + "123", "b": p.values, "a": p.values * (1 + diff_vera(c, a, m)), "v": 0}).to_csv(header=False, index=False))
    z.close(); return b.getvalue()
# tassi finti (punti percentuali), con cambi messi il giorno prima dell'entrata (si vede) e il giorno dell'entrata (non si deve ancora vedere)
BASE = dict(AUD=3., CAD=3., CHF=1., GBP=5., JPY=.5, NOK=4.5, NZD=3., SEK=2., USD=4., EUR=2.)
CAMBI = [("2025-03-17", "AUD", 6.), ("2025-05-06", "CAD", 7.), ("2025-09-17", "USD", 2.5), ("2026-03-18", "USD", 9.), ("2026-10-26", "NZD", 9.5), ("2026-10-27", "CHF", 9.9)]
VERI24 = pd.read_csv(S.QUI / "tassi.csv", index_col=0).iloc[-1]                # al 31 dicembre 2024 la tabella nuova ripete i valori di quella vecchia, come fara' quella vera: fino al primo cambio vale la riga vecchia
def tasso(v, g):                                                         # quello in vigore nel giorno g
    if g < pd.Timestamp(CAMBI[0][0]): return float(VERI24[v])
    x = BASE.get(v, 1.)
    for d, w, y in CAMBI: x = y if w == v and g >= pd.Timestamp(d) else x
    return x
def bis(u, timeout=0):
    u = u.full_url if hasattr(u, "full_url") else u; g = pd.date_range("2024-05-01", "2026-12-30")
    if "ecb" in u: return io.BytesIO(pd.DataFrame({"TIME_PERIOD": g.strftime("%Y-%m-%d"), "OBS_VALUE": [tasso("EUR", x) for x in g]}).to_csv(index=False).encode())
    b = io.BytesIO(); z = zipfile.ZipFile(b, "w")
    z.writestr("f.csv", pd.concat([pd.DataFrame({"FREQ:Frequency": "D: Daily", "REF_AREA:Reference area": k + ": x", "TIME_PERIOD:Time period or range": g.strftime("%Y-%m-%d"), "OBS_VALUE:Observation Value": [tasso(v, x) for x in g]}) for k, v in PT.AREE.items()]).to_csv(index=False)); z.close(); return io.BytesIO(b.getvalue())
for f in ("differenze.csv", "tassi.csv"): (q / f).write_bytes((S.QUI / f).read_bytes())
veri = dati.DATI / "minuti"
for c in M.GRUPPO: (q / f"dati/minuti/{c}_2024.parquet").symlink_to(veri / f"{c}_2024.parquet")
(T / "esce/calendario_2025_2026.csv").write_bytes((M.QUI / "calendario_2025_2026.csv").read_bytes())
V.APERTURE = T / "aperture.json"; V.APERTURE.write_text(json.dumps({"28": {}})); SC.DATI = dati.DATI = q / "dati"; S.QUI = PT.QUI = q; S.CHIUSO = q / "dati/chiuso"; SC._prendi = rete; PT.urllib.request.urlopen = bis; M.QUI = T / "esce"
def prova(nome, f):
    try: print("PASSA  ", nome, f() or "")
    except Exception as e: print("FERMATO", nome, type(e).__name__, str(e)[:170])
with contextlib.redirect_stdout(io.StringIO()): SC.chiuso(28, M.GRUPPO)
print("== scaricate", len({x[0] for x in CHIESTE}), "coppie, richieste", len(CHIESTE), "| file", len(list((q / "dati/chiuso").glob("*.parquet"))), "| mancanti", (q / "dati/mancanti.txt").read_text().count("\n") if (q / "dati/mancanti.txt").exists() else 0)
S.tassi.cache_clear(); S._tabella.cache_clear(); dati._giorni.cache_clear()
s = io.StringIO()
with contextlib.redirect_stdout(s): K.principale(True)
print(s.getvalue().splitlines()[-1][:330])
# --- la strada indipendente
NY, UT = ZoneInfo("America/New_York"), ZoneInfo("UTC")
def a_mano(c, du):
    de = du - timedelta(days=1); dd = de - timedelta(days=1)                     # tutte le riunioni sono di mercoledi'
    u = lambda d, h: pd.Timestamp(datetime(d.year, d.month, d.day, h, tzinfo=NY).astimezone(UT).replace(tzinfo=None)); p = PREZZI[c]
    p1, p2 = float(np.float32(p[u(de, 16)])), float(np.float32(p[u(du, 16)])); compra = c[3:] == "USD"; lato = 1 if compra else -1; v = M.valuta(c)
    usd = lambda d: 1. if compra else 1 / float(p[p.index < u(d, 17)].iloc[-1])              # chiusura delle 17:00
    cm = usd(de) / usd(dd); d_ = de if compra else du; camp = next(k for k, r in SC.CAMPIONI_CHIUSI.items() if k[0] == d_.year and d_.month in r)
    w = diff_vera(c, *camp); w = w / (1 + w / 2); k = S.scarto(c); d = w + 0.00007; a, b = (p1 * (1 + d) * (1 + k), p2 * (1 - k)) if compra else (p1 * (1 - k), p2 * (1 + d) * (1 + k))
    ieri = pd.Timestamp(de) - pd.Timedelta(days=1); n = (tasso(v, ieri) - tasso("USD", ieri)) / 100 if True else 0; n = (n - .0075) / 360
    return lato * (b / a - 1) * cm + n, tasso(v, ieri) > tasso("USD", ieri), u(de, 16), u(du, 16)
for v in "BA":
    o = pd.read_csv(T / f"esce/chiuso_operazioni_{v}.csv", parse_dates=["entrata", "uscita"]).set_index(["coppia", "uscita"]); er, ore, x, tot = 0., 0, {}, 0
    for du in [pd.Timestamp(z) for z in pd.read_csv(T / "esce/calendario_2025_2026.csv").data]:
        r = {c: a_mano(c, du) for c in M.GRUPPO}; su = [c for c in M.GRUPPO if v == "A" or r[c][1]]; w = min(3 / len(su), 1.) if su else 0
        for c in su: z = o.loc[(c, r[c][3])]; tot += 1; er = max(er, abs(z.netto - r[c][0]), abs(z.peso - w)); ore += z.entrata == r[c][2]
        x[du] = sum(w * r[c][0] for c in su)
        if v == "B": print("  ", du.date(), "ore di Greenwich", f"{r[c][2]:%H:%M}", f"{r[c][3]:%H:%M}", "valute", [M.valuta(c) for c in su])
    ser = pd.read_csv(T / f"esce/chiuso_serie_{v}.csv", index_col=0, parse_dates=True).netto; anni = (1 + ser).groupby(ser.index.year).prod() - 1; mio = (1 + pd.Series(x)).groupby(lambda d: d.year).prod() - 1
    print(v, "operazioni", len(o), "a mano", tot, "| ore giuste", ore, "| scarto massimo del netto e del peso", f"{er:.1e}", "| anni, scarto", f"{(anni - mio).abs().max():.1e}", "| serie", ser.index[0].date(), ser.index[-1].date(), len(ser), "giorni, attesi", len(dati.calendario(prova=28)[dati.calendario(prova=28).year > 2024]))
tab = S._tabella(); print("differenza della tabella meno quella finta alle 16:00 (tabella mai sotto la mediana degli anni; quattro cifre), massimo per coppia:", {c: float(f"{max(tab[c][(a - 2016) * 12 + k - 1, g, 16] - diff_vera(c, a, m) / (1 + diff_vera(c, a, m) / 2) for (a, m), ks in SC.CAMPIONI_CHIUSI.items() for k in ks for g in (1, 2)):.1e}") for c in M.GRUPPO})
m = dati.minuti("EURUSD", [2024, 2025, 2026], 28); print("ultimo minuto letto", m.index[-1], "| su disco", max(pd.read_parquet(f).index[-1] for f in (q / "dati/chiuso").glob("EURUSD*")), "| ultimo giorno di in_dollari", dati.in_dollari("JPY", 28).index[-1].date())
if INTERO:
    print("== buchi che il controllo di `scarica` lascia passare"); d = q / "dati/chiuso"; f = d / "GBPUSD_2026.parquet"; g = pd.read_parquet(f)
    def corri(nome):
        s = io.StringIO(); dati._giorni.cache_clear()
        try:
            with contextlib.redirect_stdout(s): K.principale(True)
            o = pd.read_csv(T / "esce/chiuso_operazioni_A.csv", parse_dates=["entrata", "uscita"]); r = s.getvalue().splitlines()[-1]; print("ARRIVA IN FONDO", nome, "|", r[:60], "... saltate in tutto", r.count("'A')"), "| tenuta piu' lunga", (o.uscita - o.entrata).max())
        except Exception as e: print("FERMATO", nome, type(e).__name__, str(e)[:150])
    g[(g.index < "2026-09-16 12:00") | (g.index >= "2026-09-25")].to_parquet(f); prova("controlla_completo senza sterlina dal 16 al 24 settembre 2026", lambda: SC.controlla_completo(M.GRUPPO)); corri("sterlina senza il giorno della decisione del 16 settembre 2026"); g.to_parquet(f)
    for x in d.glob("USDNOK_*"): x.unlink()
    corri("nessun file della corona norvegese in chiuso"); sys.exit()
print("== errori messi apposta")
def rifai(via, manca, ora="londra"):
    global ORA
    ORA = ora; MANCA.clear(); MANCA.update(manca); (q / "dati/mancanti.txt").unlink(missing_ok=True); [f.unlink() for g in via for f in (q / "dati/chiuso").glob(g)]
    with contextlib.redirect_stdout(io.StringIO()): SC.chiuso(28, M.GRUPPO)
prova("manca sterlina ottobre 2026", lambda: rifai(["GBPUSD_202610*"], {("GBPUSD", 2026, 10, "M1")}))
prova("manca sterlina 2025", lambda: rifai(["GBPUSD_*"], {("GBPUSD", 2025, None, "M1")}))
prova("il file c'e' di nuovo", lambda: rifai(["GBPUSD_*"], set()))
def senza_scambi(): rifai(["differenze/USDNOK_202610.csv"], {("USDNOK", 2026, 10, "T")}); S._tabella.cache_clear(); return S.differenza("USDNOK", ["2026-10-28 20:00"])[0]
prova("manca il mese a campione della corona norvegese di ottobre 2026: poi il calcolo", senza_scambi); rifai(["differenze/USDNOK_202610.csv"], set())
for a in (2025, 2026):
    g = pd.concat([pd.read_parquet(f) for f in sorted((q / "dati/chiuso").glob(f"EURUSD_{a}*.parquet"))]); prova(f"orologio giusto {a}", lambda: SC.controlla_ora(g)); ORA = "new york"; u = SC.ora_vera(grezza(g.index)); ORA = "londra"; prova(f"orologio della fonte tornato a New York {a}", lambda: SC.controlla_ora(g.set_axis(u)[u.notna()]))
