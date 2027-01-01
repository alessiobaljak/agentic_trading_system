"""Punto 8: il blocco del 2025-2026, senza scaricare niente (la rete è sostituita). python3 -m forex.revisioni.repro.strumenti_vault"""
import io, tempfile, zipfile
from pathlib import Path
import numpy as np, pandas as pd
from forex.ricerca import dati, scarica, vault, spese, esame
def prova(nome, f):
    try: r = f(); print(f"PASSA   {nome}: {r}")
    except Exception as e: print(f"FERMATO {nome}: {type(e).__name__} {str(e)[:110]}")
print("aperture vere:", vault.APERTURE.read_text().strip()); print("file 2025+ sul disco:", [str(p) for p in Path("forex/ricerca/dati").rglob("*2025*")][:3] + [str(p) for p in Path("forex/ricerca/dati").rglob("*2026*")][:3], "cartella chiuso:", (dati.DATI / "chiuso").exists())
prova("dati.minuti 2025", lambda: len(dati.minuti("EURUSD", [2025]))); prova("dati.minuti 2025 con prova non aperta", lambda: len(dati.minuti("EURUSD", [2025], prova=4))); prova("riga di comando chiuso 4", lambda: scarica.main(["chiuso", "4"]))
# chiamate dirette alle funzioni di scarico, con una rete finta che registra cosa verrebbe chiesto
chieste = []
def rete(pagina, campi):
    chieste.append(pagina[-25:]); b = io.BytesIO(); z = zipfile.ZipFile(b, "w"); a = campi["date"]; z.writestr("x.csv", "\n".join(f"{a}0103 10{m:02d}00;1.1;1.1;1.1;1.1;0" for m in range(60))); z.close(); return b.getvalue()
with tempfile.TemporaryDirectory() as t:
    vp, vd, vm, vdm = scarica._prendi, scarica.DATI, scarica.MESI_CAMPIONE, dati.DATI
    try:
        scarica._prendi, scarica.DATI, dati.DATI = rete, Path(t), Path(t)
        prova("scarica.minuti('EURUSD', 2025) chiamata da un programma", lambda: (scarica.minuti("EURUSD", 2025), sorted(p.name for p in Path(t).rglob("*.parquet")))[1]); print("   la rete avrebbe ricevuto:", chieste)
        prova("scarica.differenze('EURUSD', 2025)", lambda: scarica.differenze("EURUSD", 2025))
        # un file con un nome del 2024 ma con dentro il 2025 viene tagliato?
        d = pd.DataFrame({k: np.float32(1.1) for k in "ohlc"}, index=pd.date_range("2024-12-31 10:00", "2025-01-02 10:00", freq="min").rename("utc")); (Path(t) / "minuti").mkdir(exist_ok=True); d.to_parquet(Path(t) / "minuti/EURUSD_2024.parquet")
        prova("minuti di un file che sconfina", lambda: dati.minuti("EURUSD", [2024]).index.max())
        dati._giorni.cache_clear(); prova("giorni() di un file che sconfina", lambda: [str(x.date()) for x in dati.giorni("EURUSD").index])
        prova("lettura diretta del file del 2025", lambda: pd.read_parquet(next(Path(t).rglob("*EURUSD_2025*"))).shape)
    finally: scarica._prendi, scarica.DATI, dati.DATI = vp, vd, vdm; dati._giorni.cache_clear()
prova("esame con il 2025", lambda: esame.esame(pd.Series(0., index=pd.to_datetime(["2016-01-04", "2025-01-02"])), [1.])["scritta"])
prova("esame con il 2025 e periodo_di_sviluppo=False", lambda: esame.esame(pd.Series([0., .1, .1, .2, .1], index=pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06", "2025-01-07", "2025-01-08"])), [1.], periodo_di_sviluppo=False)["scritta"][:60])
for s in ("Verdetto: PASS", "**Verdetto: PASS**", "Verdetto: FAIL", "Verdetto: PASS tecnico sui prezzi, FAIL sulle spese", "Verdetto: non PASS", "Il verdetto non può essere PASS", "Verdetto: PASS\nVerdetto: INCONCLUSIVE", "nessun verdetto"): print(f"   {vault.revisione_passata(s)!s:5} <- {s!r}")
print("spese e tassi dopo il 2024:", "ultimo tasso", spese.tassi().index[-1].date(), "| differenza nel 2026 usa l'anno 2024:", bool(spese.differenza("EURUSD", ["2026-03-03 15:00"])[0] == spese.differenza("EURUSD", ["2024-03-05 15:00"])[0]))
