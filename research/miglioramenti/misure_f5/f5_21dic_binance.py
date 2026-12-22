"""Il conto moneta per moneta di lunedì 21 dicembre 2026, per F5 nel paper e per F5 con la tendenza (quella del secondo demo). Il proprietario, 21 dicembre:
«oggi giorata veramente brutta come mai?», «Sì domani».

* I pesi: quelli decisi il lunedì 21 (`research/programma6/paper/paper.json`, «adesso» F5, pannello fino al 20 dicembre), al 300%; per F5 con la tendenza
  gli stessi pesi con le funzioni del bot (`f5.tendenza_20`, `f5.filtro_tendenza` nel modo «s»); il tetto non tocca questa settimana.
* I prezzi: le candele orarie di Binance del 21 dicembre (archivio pubblico), dall'apertura delle 00:00 UTC. Il bot ha comprato alle 00:09-00:16: i primi minuti,
  le spese e il funding non sono contati (scritti a parte).
Uso: python3 -m research.miglioramenti.misure_f5.f5_21dic_binance [--solo-pesi]   (scrive f5_21dic_binance.json e .png)
"""
import csv
import io
import json
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import requests

from bot.portafoglio import f5
from research.programma6 import seconda as sc
from research.programma6.paper import aggiorna as ag

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]
CARTELLA = RADICE / "research" / "data" / "f5_20dic_orarie"        # fuori da git; i file si leggono solo come dati
GIORNO = "2026-12-21"
INIZIO = int(datetime(2026, 12, 21, tzinfo=timezone.utc).timestamp() * 1000)
URL = "https://data.binance.vision/data/futures/um/daily/klines/{s}/1h/{s}-1h-{g}.zip"


def pesi():
    """(F5, F5 con la tendenza): {simbolo: peso con segno, al 300%}."""
    pj = json.load(open(RADICE / "research" / "programma6" / "paper" / "paper.json"))["adesso"]["F5"]
    if pj["lunedi"] != GIORNO:
        raise SystemExit(f"paper.json ha i pesi del {pj['lunedi']}, non del {GIORNO}")
    base = {**pj["long"], **pj["short"]}
    pan = sc.pannello(); ag.applica_stima(pan)
    t0, C, sim = pan["t0"], np.asarray(pan["close"], float), pan["simboli"]
    m = int(sc.giorno(2026, 12, 21))
    chius = {s: {int(t0 + i): C[i, sim.index(s)] for i in range(C.shape[0])} for s in base}
    tend = {s: f5.tendenza_20(chius[s], m) for s in base}
    sigma = {s: f5.sigma_30(chius[s], m) for s in base}
    con, info = f5.filtro_tendenza(base, sigma, tend, "s")
    return {s: 1.5 * w for s, w in base.items()}, {s: 1.5 * w for s, w in con.items()}, info


def candele(s: str) -> dict:
    f = CARTELLA / f"{s}-1h-{GIORNO}.zip"
    if not f.exists():
        r = requests.get(URL.format(s=s, g=GIORNO), timeout=30)
        if r.status_code != 200:
            raise RuntimeError(str(r.status_code))
        f.write_bytes(r.content)
    with zipfile.ZipFile(f) as z:
        testo = z.read(z.namelist()[0]).decode()
    out = {}
    for riga in csv.reader(io.StringIO(testo)):
        if riga and riga[0].isdigit():
            out[int((int(riga[0]) - INIZIO) // 3600000)] = (float(riga[1]), float(riga[4]))
    return out


def valori_veri():
    """{ora UTC: (F5, F5 con la tendenza)} dagli stati della macchina, solo i giri con il lunedì già comprato."""
    righe = subprocess.run(["git", "log", "--since=2026-12-21 00:20", "--until=2026-12-22 01:30", "--format=%h", "--", "docs/state.md"],
                           cwd=RADICE, capture_output=True, text=True).stdout.split()
    out = {}
    for h in righe:
        t = subprocess.run(["git", "show", f"{h}:docs/state.md"], cwd=RADICE, capture_output=True, text=True).stdout.splitlines()
        quando = t[1].strip("_").replace("Generato: ", "").replace(" UTC", "")
        a = b = None
        for i, r in enumerate(t):
            if r.startswith("## Paper F5"):
                a = next((float(x.split("**$")[1].split("**")[0].replace(",", "")) for x in t[i:i + 5] if x.startswith("- equity")), None)
            if r.startswith("- F5 con la tendenza:"):
                b = float(r.split("equity $")[1].split(" ")[0].replace(",", ""))
        if a and b:
            out[quando] = (a, b)
    return dict(sorted(out.items()))


def main(solo_pesi=False):
    w, wt, info = pesi()
    print("F5", len(w), "monete, somma", round(sum(map(abs, w.values())), 2), "| tendenza", len(wt), "monete, somma", round(sum(map(abs, wt.values())), 2), info)
    for nome, x in (("F5", w), ("F5 tendenza", wt)):
        print(nome, [(s, round(100 * v, 1)) for s, v in sorted(x.items(), key=lambda t: -abs(t[1]))[:10]])
    if solo_pesi:
        return
    CARTELLA.mkdir(parents=True, exist_ok=True)
    P, manc = {}, []
    for s in sorted(set(w) | set(wt)):
        try:
            c = candele(s)
            if 0 not in c or 23 not in c:
                raise RuntimeError(f"{len(c)} candele")
            P[s] = [c[h][1] / c[0][0] - 1 if h in c else None for h in range(24)]
            for h in range(1, 24):
                if P[s][h] is None:
                    P[s][h] = P[s][h - 1]
        except Exception as e:  # noqa: BLE001
            manc.append((s, str(e)[:60]))
    veri = valori_veri()
    out = {"mancanti": manc, "veri": veri, "info_filtro": info}
    for nome, x in (("F5", w), ("F5T", wt)):
        contr = {s: v * P[s][23] for s, v in x.items() if s in P}
        ore = [sum(v * P[s][h] for s, v in x.items() if s in P) for h in range(24)]
        su = sum(v for s, v in contr.items() if x[s] > 0)
        media = {"comprate": float(np.mean([P[s][23] for s in contr if x[s] > 0])), "vendute": float(np.mean([P[s][23] for s in contr if x[s] < 0]))}
        out[nome] = {"pesi": x, "contributi": contr, "ore": ore, "comprate": su, "vendute": sum(contr.values()) - su, "prezzo_medio": media,
                     "prezzi": {s: P[s][23] for s in contr}}
        print(f"{nome}: giornata {100*sum(contr.values()):+.2f} (comprate {100*su:+.2f}, vendute {100*(sum(contr.values())-su):+.2f}); prezzo medio comprate "
              f"{100*media['comprate']:+.1f}%, vendute {100*media['vendute']:+.1f}%")
        o = sorted(contr.items(), key=lambda t: t[1])
        print("  peggiori", [(s, round(100 * x[s], 1), round(100 * P[s][23], 1), round(100 * v, 2)) for s, v in o[:8]])
        print("  migliori", [(s, round(100 * x[s], 1), round(100 * P[s][23], 1), round(100 * v, 2)) for s, v in o[-6:]])
    print("mancanti", manc)
    try:
        b = candele("BTCUSDT"); out["BTC"] = b[23][1] / b[0][0] - 1; print("Bitcoin", round(100 * out["BTC"], 2))
    except Exception as e:  # noqa: BLE001
        print("Bitcoin non letto", e)
    (QUI / "f5_21dic_binance.json").write_text(json.dumps(out, indent=1))
    grafico(out)


def grafico(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    from zoneinfo import ZoneInfo
    ch = ZoneInfo("Europe/Zurich")
    t = lambda ms: datetime.fromtimestamp(ms / 1000, tz=timezone.utc).astimezone(ch)
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=200)
    xo = [t(INIZIO)] + [t(INIZIO + (h + 1) * 3600000) for h in range(24)]
    for nome, chiave, col, k in (("F5", "F5", "#2563eb", 0), ("F5 con la tendenza", "F5T", "#c2410c", 1)):
        ax.plot(xo, [0] + [100 * v for v in out[chiave]["ore"]], color=col, lw=1.9, label=f"{nome} (linea: ricostruito; punti: valori veri)")
        if out["veri"]:
            base = 10000 if k else None
            xs = [datetime.strptime(q, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).astimezone(ch) for q in out["veri"]]
            vs = [v[k] for v in out["veri"].values()]
            base = base or vs[0]
            ax.plot(xs, [100 * (v / base - 1) for v in vs], color=col, lw=0, marker="o", ms=5)
    ax.axhline(0, color="#64748b", lw=0.8)
    ax.xaxis.set_major_locator(mdates.HourLocator(byhour=range(1, 24, 3), tz=ch))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M", tz=ch))
    ax.set_ylabel("dall'apertura di lunedì (%)")
    ax.set_title("Lunedì 21 dicembre, ora svizzera", fontsize=11, loc="left")
    ax.grid(axis="y", color="#e2e8f0", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    fig.tight_layout()
    fig.savefig(QUI / "f5_21dic_binance.png")


if __name__ == "__main__":
    main("--solo-pesi" in sys.argv)
