"""L'andamento di F5 nel paper ora per ora, sabato 19 e domenica 20 dicembre 2026 (domanda del proprietario del 21 dicembre: «ieri era
positivo e poi ha chiuso al −4»). I valori veri: gli stati della macchina in `docs/state.md` (storia di git). La stima ora per ora: i pesi di
F5 alla chiusura del 19 dicembre (come `f5_20dic.py`) per i prezzi orari di Hyperliquid, sulle monete che Hyperliquid ha (77% dei pesi).
Uso: python3 -m research.miglioramenti.misure_f5.f5_19_20dic_ore   (scrive f5_19_20dic_ore.json e .png)
"""
import json
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[2]
INIZIO = 1797638400000          # 2026-12-19 00:00 UTC
FINE = INIZIO + 48 * 3600 * 1000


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


def candele(coin):
    r = requests.post("https://api.hyperliquid.xyz/info", json={"type": "candleSnapshot", "req": {
        "coin": coin, "interval": "1h", "startTime": INIZIO, "endTime": FINE - 1}}, timeout=20)
    r.raise_for_status()
    return {int((int(c["t"]) - INIZIO) // 3600000): (float(c["o"]), float(c["c"])) for c in r.json() if INIZIO <= int(c["t"]) < FINE}


def main():
    d = json.loads((QUI / "f5_20dic.json").read_text())
    pesi = {r["moneta"]: r["peso"] for r in d["righe"] if "contributo" in r}
    contr = [[0.0] * 48 for _ in pesi]
    nomi = list(pesi)
    for i, s in enumerate(nomi):
        b = s[:-4]
        c = candele("k" + b[4:] if b.startswith("1000") else b)
        if 0 not in c:
            continue
        p0 = c[0][0]
        for h in range(48):
            if h in c:
                contr[i][h] = pesi[s] * (c[h][1] / p0 - 1)          # dalla mezzanotte del 19, a fine ora h
            elif h > 0:
                contr[i][h] = contr[i][h - 1]
        time.sleep(0.15)
    stima = [sum(contr[i][h] for i in range(len(nomi))) for h in range(48)]
    veri = valori_veri()
    base = veri.get("2026-12-19 00:26")
    veri_pct = {k: v / base - 1 for k, v in veri.items()}
    # le mosse più grandi della stima: quali monete
    mosse = []
    for a, b in ((0, 12), (12, 17), (17, 24), (24, 36), (36, 48)):
        x = sorted(((contr[i][b - 1] - (contr[i][a - 1] if a else 0.0), nomi[i]) for i in range(len(nomi))))
        mosse.append({"dalle": a, "alle": b, "stima": stima[b - 1] - (stima[a - 1] if a else 0.0),
                      "peggiori": [(n, round(v * 100, 2)) for v, n in x[:5]], "migliori": [(n, round(v * 100, 2)) for v, n in x[-3:]]})
    out = {"stima_ore": stima, "veri": veri, "veri_pct_dal_19_00_26": veri_pct, "mosse": mosse}
    (QUI / "f5_19_20dic_ore.json").write_text(json.dumps(out, indent=1))
    for m in mosse:
        print(f"ore {m['dalle']:2d}-{m['alle']:2d} UTC (dal 19): stima {m['stima']*100:+.2f}  peggiori {m['peggiori'][:3]}  migliori {m['migliori']}")
    for k, v in veri_pct.items():
        print(k, f"{v*100:+.2f}%")
    grafico(stima, veri)


def grafico(stima, veri):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.dates import DateFormatter
    import matplotlib.dates as mdates
    from zoneinfo import ZoneInfo
    ch = ZoneInfo("Europe/Zurich")
    base = veri["2026-12-19 00:26"]
    xs = [datetime.strptime(k, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc).astimezone(ch) for k in veri]
    ys = [100 * (v / base - 1) for v in veri.values()]
    fig, ax = plt.subplots(figsize=(9, 4.6), dpi=200)
    fig.patch.set_facecolor("#ffffff"); ax.set_facecolor("#ffffff")
    ax.plot(xs, ys, color="#c2410c", lw=2, marker="o", ms=5)
    ax.axhline(0, color="#64748b", lw=0.8)
    ax.set_ylim(min(ys) - 0.8, max(ys) + 0.8)
    ax.annotate(f"{ys[ys.index(max(ys))]:+.1f}%", (xs[ys.index(max(ys))], max(ys)), textcoords="offset points", xytext=(0, 8),
                ha="center", fontsize=9, color="#1f2937")
    ax.annotate(f"{ys[-1]:+.1f}%", (xs[-1], ys[-1]), textcoords="offset points", xytext=(-24, -4), ha="right", fontsize=9, color="#1f2937")
    mezzanotte = datetime(2026, 12, 20, 0, 0, tzinfo=ch)
    ax.axvline(mezzanotte, color="#cbd5e1", lw=1, ls="--")
    ax.text(mezzanotte, ax.get_ylim()[1], " domenica 20", va="top", fontsize=9, color="#475569")
    ax.text(xs[0], ax.get_ylim()[1], "sabato 19", va="top", fontsize=9, color="#475569")
    ax.xaxis.set_major_locator(mdates.HourLocator(byhour=[0, 6, 12, 18], tz=ch))
    ax.xaxis.set_major_formatter(DateFormatter("%H:%M", tz=ch))
    ax.set_ylabel("dalla mezzanotte di sabato (%)")
    ax.set_title("F5 nel paper, sabato 19 e domenica 20 dicembre (ora svizzera)", fontsize=11, loc="left")
    ax.annotate(f"{ys[xs.index(min(xs, key=lambda t: abs((t - datetime(2026, 12, 20, 12, 31, tzinfo=ch)).total_seconds())))]:+.1f}%",
                (datetime(2026, 12, 20, 12, 31, tzinfo=ch), 1.36), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9, color="#1f2937")
    ax.grid(axis="y", color="#e2e8f0", lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.text(0.01, 0.01, "Punti: i valori veri di F5 nel paper letti dallo stato della macchina (ogni 1-4 ore).", fontsize=8, color="#64748b")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(QUI / "f5_19_20dic_ore.png")


if __name__ == "__main__":
    main()
