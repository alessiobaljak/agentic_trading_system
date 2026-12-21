"""Il conto esatto di F5 nel paper sabato 19 e domenica 20 dicembre 2026, moneta per moneta, con le candele orarie di Binance (l'archivio
pubblico data.binance.vision, pubblicato il 21 dicembre). Il proprietario, 21 dicembre: «ieri era positivo e poi ha chiuso al −4, fai un
controllo dell'andamento». F5 non cambia i pesi in settimana: dal lunedì 14 dicembre le quantità restano quelle, quindi il valore ora per ora
è il valore di partenza più la somma, moneta per moneta, di peso × variazione del prezzo (il funding, pagato ogni 8 ore, non è contato: circa
0,1-0,2 punti al giorno). I pesi del 14 dicembre (`research/programma6/paper/paper.json`, uguali al bot: gate2 del 21 dicembre) portati alla
chiusura del 18 dicembre con il pannello, al 300%. I file scaricati vanno in una cartella loro e si leggono solo come dati.
Uso: python3 -m research.miglioramenti.misure_f5.f5_20dic_binance   (scrive f5_20dic_binance.json e .png)
"""
import csv
import io
import json
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import requests

from research.programma6 import seconda as sc
from research.programma6.paper import aggiorna as ag

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]
CARTELLA = RADICE / "research" / "data" / "f5_20dic_orarie"        # fuori da git (research/data)
INIZIO = 1797638400000                                                # 2026-12-19 00:00 UTC
URL = "https://data.binance.vision/data/futures/um/daily/klines/{s}/1h/{s}-1h-{g}.zip"


def candele(s: str) -> dict:
    out = {}
    for g in ("2026-12-19", "2026-12-20"):
        f = CARTELLA / f"{s}-1h-{g}.zip"
        if not f.exists():
            r = requests.get(URL.format(s=s, g=g), timeout=30)
            if r.status_code != 200:
                raise RuntimeError(f"{g}: {r.status_code}")
            f.write_bytes(r.content)
        with zipfile.ZipFile(f) as z:
            testo = z.read(z.namelist()[0]).decode()
        for riga in csv.reader(io.StringIO(testo)):
            if not riga or not riga[0].isdigit():
                continue
            h = (int(riga[0]) - INIZIO) // 3600000
            out[int(h)] = (float(riga[1]), float(riga[4]))           # apertura, chiusura
    return out


def pesi_al_18():
    pan = sc.pannello(); ag.applica_stima(pan); t0 = pan["t0"]
    from research.programma7.revisione_g1n import nucleo as n
    R = n.ritorni_tenuta(pan["open"], pan["close"]); F = pan["funding"]
    pj = json.load(open(RADICE / "research" / "programma6" / "paper" / "paper.json"))["adesso"]["F5"]
    sim = pan["simboli"]; x = np.zeros(len(sim))
    for lato in ("long", "short"):
        for s, v in pj[lato].items():
            x[sim.index(s)] = v
    for g in range(int(sc.giorno(2026, 12, 14) - t0), int(sc.giorno(2026, 12, 19) - t0)):   # dal 14 al 18 dicembre compresi
        net = float(x @ R[g]) - float(x @ F[g])
        x = x * (1 + R[g]) / (1 + net)
    return {sim[j]: 1.5 * float(x[j]) for j in np.flatnonzero(x)}


def valori_veri():
    righe = subprocess.run(["git", "log", "--since=2026-12-18 22:00", "--until=2026-12-21 01:00", "--format=%h", "--", "docs/state.md"],
                           cwd=RADICE, capture_output=True, text=True).stdout.split()
    out = {}
    for h in righe:
        t = subprocess.run(["git", "show", f"{h}:docs/state.md"], cwd=RADICE, capture_output=True, text=True).stdout.splitlines()
        quando = t[1].strip("_").replace("Generato: ", "").replace(" UTC", "")
        blocco = False
        for r in t:
            if r.startswith("## Paper F5"):
                blocco = True
            elif blocco and r.startswith("- equity"):
                out[quando] = float(r.split("**$")[1].split("**")[0].replace(",", ""))
                break
    return dict(sorted(out.items()))


def main():
    CARTELLA.mkdir(parents=True, exist_ok=True)
    w0 = pesi_al_18()
    prezzi, mancanti = {}, []
    for s in w0:
        try:
            c = candele(s)
            if 0 in c and 47 in c:
                prezzi[s] = c
            else:
                mancanti.append((s, f"{len(c)} candele"))
        except Exception as e:  # noqa: BLE001
            mancanti.append((s, str(e)[:60]))
    # contributo di ogni moneta, a fine ora h, in frazione del valore della mezzanotte del 19 (quantità fisse)
    C = {}
    for s, c in prezzi.items():
        p0, ult = c[0][0], None
        v = []
        for h in range(48):
            ult = c[h][1] if h in c else ult
            v.append(w0[s] * (ult / p0 - 1))
        C[s] = v
    V = [1 + sum(C[s][h] for s in C) for h in range(48)]
    # domenica 20: contributo in frazione del valore della chiusura del 19 (fine ora 23)
    v19 = V[23]
    dom = {s: (C[s][47] - C[s][23]) / v19 for s in C}
    mattina = {s: (C[s][35] - C[s][23]) / v19 for s in C}           # 00-12 UTC (01-13 in Svizzera)
    sera = {s: (C[s][47] - C[s][35]) / v19 for s in C}              # 12-24 UTC (13-01 in Svizzera)
    sab = {s: C[s][23] for s in C}
    tot = lambda d: sum(d.values())
    peso = {s: w0[s] for s in C}
    lunghi = lambda d: sum(v for s, v in d.items() if peso[s] > 0)
    out = {"pesi_18dic_300": w0, "mancanti": mancanti, "valore_orario": V, "domenica": dom, "mattina": mattina, "sera": sera, "sabato": sab,
           "veri": valori_veri()}
    (QUI / "f5_20dic_binance.json").write_text(json.dumps(out, indent=1))
    print(f"monete {len(C)} su {len(w0)}, pesi coperti {sum(abs(w0[s]) for s in C):.2f} su {sum(abs(v) for v in w0.values()):.2f}; mancanti {mancanti}")
    print(f"sabato {tot(sab)*100:+.2f} (comprate {lunghi(sab)*100:+.2f}); domenica {tot(dom)*100:+.2f} (comprate {lunghi(dom)*100:+.2f}, "
          f"vendute {(tot(dom)-lunghi(dom))*100:+.2f}); domenica 01-13 {tot(mattina)*100:+.2f}, 13-01 {tot(sera)*100:+.2f}")
    for nome, d in (("domenica", dom), ("13-01", sera)):
        x = sorted(d.items(), key=lambda t: t[1])
        print(nome, "peggiori", [(s, round(peso[s]*100, 1), round(v*100, 2)) for s, v in x[:8]])
        print(nome, "migliori", [(s, round(peso[s]*100, 1), round(v*100, 2)) for s, v in x[-5:]])
    grafico(V, out["veri"])


def grafico(V, veri):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    from matplotlib.dates import DateFormatter
    from zoneinfo import ZoneInfo
    ch = ZoneInfo("Europe/Zurich")
    xs = [datetime.strptime(k, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).astimezone(ch) for k in veri]
    base = veri["2026-12-19 00:26"]
    ys = [100 * (v / base - 1) for v in veri.values()]
    xo = [datetime.fromtimestamp((INIZIO + (h + 1) * 3600000) / 1000, tz=timezone.utc).astimezone(ch) for h in range(48)]
    yo = [100 * (v / V[0] - 1) for v in V]
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=200)
    fig.patch.set_facecolor("#ffffff"); ax.set_facecolor("#ffffff")
    ax.plot(xo, yo, color="#2563eb", lw=1.8, label="ricostruito ora per ora con i prezzi di Binance")
    ax.plot(xs, ys, color="#c2410c", lw=0, marker="o", ms=5, label="F5 nel paper, valori veri letti dalla macchina")
    ax.axhline(0, color="#64748b", lw=0.8)
    lo, hi = min(min(ys), min(yo)), max(max(ys), max(yo))
    ax.set_ylim(lo - 0.8, hi + 0.8)
    mezzanotte = datetime(2026, 12, 20, 0, 0, tzinfo=ch)
    ax.axvline(mezzanotte, color="#cbd5e1", lw=1, ls="--")
    ax.text(mezzanotte, hi + 0.7, " domenica 20", va="top", fontsize=9, color="#475569")
    ax.text(xo[0], hi + 0.7, "sabato 19", va="top", fontsize=9, color="#475569")
    ax.xaxis.set_major_locator(mdates.HourLocator(byhour=[0, 6, 12, 18], tz=ch))
    ax.xaxis.set_major_formatter(DateFormatter("%H:%M", tz=ch))
    ax.set_ylabel("dalla mezzanotte di sabato (%)")
    ax.set_title("F5 nel paper, sabato 19 e domenica 20 dicembre (ora svizzera)", fontsize=11, loc="left")
    ax.grid(axis="y", color="#e2e8f0", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(frameon=False, fontsize=9, loc="lower left")
    fig.tight_layout()
    fig.savefig(QUI / "f5_20dic_binance.png")


if __name__ == "__main__":
    main()
