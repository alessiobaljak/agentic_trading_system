"""F5 con la tendenza e il tetto al 50%: i primi cinque giorni e i rialzi (il proprietario, 25 dicembre 2026: «su 5 gg 4 in perdita [...] quando il mercato sale
questa strategia perde»). Solo da mostrare, nessuna scelta.
1. Dal 21 dicembre 2026: i pesi rifatti dalla ricerca con le funzioni del bot, i prezzi di Gate.io (candele a un'ora), moneta per moneta, comprate e vendute, giorno per giorno.
2. Dal 2021 al 13 dicembre 2026 (serie della prova 282 B, sviluppo e periodo chiuso già aperto): le settimane divise secondo Bitcoin, e che cosa è successo dopo
   una partenza come questa. Uso: python3 -m research.miglioramenti.misure_f5.f5tb_natale"""
import json
import subprocess
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from bot.portafoglio import f5
from research.programma6 import seconda as sc

QUI = Path(__file__).resolve().parent
P7 = QUI.parents[1] / "programma7"
M = int(sc.giorno(2026, 12, 21))


def chiedi(percorso):
    """Gate.io: da qui il sito di Binance non risponde (451) e il suo archivio di oggi esce domani; i prezzi delle due borse sono quasi uguali."""
    for k in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(f"https://api.gateio.ws/api/v4{percorso}", headers={"User-Agent": "curl/8"}), timeout=20) as r:
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 400:
                return []
            time.sleep(1 + k)
    return []


def pesi_del_21():
    pj = None
    for c in subprocess.run(["git", "log", "--format=%h", "-8", "--", "research/programma6/paper/paper.json"], capture_output=True, text=True).stdout.split():
        x = json.loads(subprocess.run(["git", "show", f"{c}:research/programma6/paper/paper.json"], capture_output=True, text=True).stdout)["adesso"]["F5"]
        if x["lunedi"] == "2026-12-21":
            pj = x
            break
    pan = sc.pannello()
    t0, sim, C = pan["t0"], pan["simboli"], np.asarray(pan["close"], float)
    pesi = {s: float(v) for lato in ("long", "short") for s, v in pj[lato].items()}
    for segno in (1, -1):
        tot = sum(abs(v) for v in pesi.values() if v * segno > 0)
        pesi = {s: (v / tot if v * segno > 0 else v) for s, v in pesi.items()}
    ch = {s: {t0 + k: float(C[k, sim.index(s)]) for k in range(M - t0 - 60, M - t0) if np.isfinite(C[k, sim.index(s)])} for s in pesi}
    con, _ = f5.filtro_tendenza(pesi, {s: f5.sigma_30(ch[s], M) for s in pesi}, {s: f5.tendenza_20(ch[s], M) for s in pesi}, "s")
    con, _ = f5.tetto_per_moneta(con, f5.PaperF5TB.TETTO, f5.PaperF5TB.ESPOSIZIONE)
    return {s: 1.5 * v for s, v in con.items() if v}, {s: 1.5 * v for s, v in pesi.items()}, pan


def orarie(s):
    base = s[:-4].removeprefix("1000").removeprefix("1000")
    for nome in (s[:-4], base):
        k = chiedi(f"/futures/usdt/candlesticks?contract={nome}_USDT&interval=1h&from={M * 86400}&to={int(time.time())}")
        if k:
            return s, pd.Series({int(x["t"]) // 3600: float(x["o"]) for x in k} | {int(k[-1]["t"]) // 3600 + 1: float(k[-1]["c"])})
    return s, pd.Series(dtype=float)


def settimana():
    con, base, pan = pesi_del_21()
    ult = np.nanmean(np.asarray(pan["quote_volume"], float)[-7:], axis=0)
    top = [pan["simboli"][i] for i in np.argsort(-np.nan_to_num(ult))[:100]]
    nomi = sorted(set(con) | set(base) | {"BTCUSDT", "ETHUSDT"} | set(top))
    with ThreadPoolExecutor(6) as ex:
        P = pd.DataFrame(dict(ex.map(orarie, nomi)))
    persi = [c for c in P if P[c].isna().all() or np.isnan(P[c].iloc[0])]
    print("senza prezzi su Gate:", [c for c in persi if c in con or c in base], "e altre", len([c for c in persi if c not in con and c not in base]))
    P = P.drop(columns=persi).ffill()
    con, base, top = {k: v for k, v in con.items() if k in P}, {k: v for k, v in base.items() if k in P}, [k for k in top if k in P]
    rel = P / P.iloc[0]
    fine = pd.to_datetime(P.index[-1] * 3600, unit="s")
    mov = 100 * (rel.iloc[-1] - 1)
    x, y = pd.Series(con), pd.Series(base)
    utili = (x * (rel[x.index] - 1))
    print("fino a", fine, "| monete", len(x), "| Bitcoin %+.1f%%, Ether %+.1f%%, media delle 100 %+.1f%%, in salita %d su %d" % (
        mov["BTCUSDT"], mov["ETHUSDT"], mov[[s for s in top if s in mov]].mean(), (mov[[s for s in top if s in mov]] > 0).sum(), len([s for s in top if s in mov])))
    L, S = x[x > 0].index, x[x < 0].index
    print("F5TB solo prezzi: totale %+.2f%%, comprate %+.2f%% (salite in media pesata %+.1f%%), vendute %+.2f%% (salite %+.1f%%)" % (
        100 * utili.iloc[-1].sum(), 100 * utili[L].iloc[-1].sum(), (x[L] * mov[L]).sum() / x[L].sum(), 100 * utili[S].iloc[-1].sum(), (x[S] * mov[S]).sum() / x[S].sum()))
    ub = 100 * (y * (rel[y.index] - 1)).iloc[-1]
    print("F5 senza tendenza, solo prezzi: totale %+.2f%%, comprate %+.2f%%, vendute %+.2f%%" % (ub.sum(), ub[y > 0].sum(), ub[y < 0].sum()))
    t = pd.DataFrame({"peso": 100 * x, "mossa": mov[x.index], "conto": 100 * utili.iloc[-1]}).sort_values("conto")
    print(t.round(1).to_string())
    g = (np.asarray(P.index) - 1) // 24
    v = 1 + utili.sum(axis=1)
    fin = v.groupby(g).last(); btc = rel["BTCUSDT"].groupby(g).last(); med = rel[[s for s in top if s in rel]].mean(axis=1).groupby(g).last()
    gg = pd.DataFrame({"F5TB": 100 * (fin / fin.shift(1).fillna(1) - 1), "BTC": 100 * (btc / btc.shift(1).fillna(1) - 1), "media 100": 100 * (med / med.shift(1).fillna(1) - 1)}).iloc[1:]
    gg.index = [pd.to_datetime(int(k) * 86400, unit="s").strftime("%d %b") for k in gg.index]
    print(gg.round(2).to_string())
    return pan


def storia(pan):
    a = pd.read_csv(P7 / "risultati_duecentottantaduesima" / "giorni_F5T_B.csv.gz", index_col=0)["rendimento"]
    b = pd.read_csv(P7 / "risultati_duecentottantaduesima_chiuso" / "giorni_F5T_B_chiuso.csv.gz", index_col=0)["rendimento"]
    r = pd.concat([a, b])
    C = np.asarray(pan["close"], float)[:, pan["simboli"].index("BTCUSDT")]
    btc = pd.Series(C, index=pan["t0"] + np.arange(len(C))).pct_change().reindex(r.index).fillna(0)
    w = (np.asarray(r.index) - 4) // 7                     # il giorno 4 dall'inizio (5 gennaio 1970) è un lunedì
    sett = pd.DataFrame({"s": (1 + r).groupby(w).prod() - 1, "b": (1 + btc).groupby(w).prod() - 1, "n": r.groupby(w).size()})
    sett = sett[sett.n == 7]
    print("\nsettimane", len(sett), "correlazione con Bitcoin %.2f" % sett.s.corr(sett.b))
    for nome, q in (("tutte", sett.b > -9), ("Bitcoin sotto -5%", sett.b < -.05), ("fra -5 e 0", (sett.b >= -.05) & (sett.b < 0)), ("fra 0 e +5", (sett.b >= 0) & (sett.b <= .05)), ("sopra +5%", sett.b > .05)):
        z = sett.s[q]
        print(f"{nome:20s} settimane {len(z):4d}  media {100*z.mean():+5.1f}%  mediana {100*z.median():+5.1f}%  in guadagno {100*(z>0).mean():3.0f}%")
    M5 = {k: x.to_numpy() for k, x in r.groupby(w)}
    c5 = pd.Series({k: np.prod(1 + v[:5]) - 1 for k, v in M5.items() if len(v) == 7})
    n5 = pd.Series({k: int((v[:5] < 0).sum()) for k, v in M5.items() if len(v) == 7})
    q = c5 <= -.056
    print("prime cinque giornate a -5,6%% o peggio: %d su %d (%.0f%%); con almeno 4 giornate su 5 in perdita: %d" % (q.sum(), len(c5), 100 * q.mean(), (n5 >= 4).sum()))
    cum = (1 + r).cumprod()
    for gg in (28, 91):
        d = [cum.get(7 * k + 4 + 4 + gg, np.nan) / cum[7 * k + 4 + 4] - 1 for k in c5[q].index if 7 * k + 8 + gg in cum.index]
        print(f"dopo una partenza così, {gg} giorni: in guadagno {100*np.mean(np.array(d)>0):.0f}% ({len(d)} casi), mediana {100*np.median(d):+.1f}%")
    for gg in (14, 28, 91, 182):
        d = (cum.shift(-gg) / cum - 1).dropna()
        print(f"partendo un giorno qualunque, dopo {gg} giorni in perdita: {100*(d<0).mean():.0f}%, 5° peggiore {100*d.quantile(.05):+.0f}%")
    anni = pd.to_datetime(np.asarray(r.index) * 86400, unit="s").year
    print(((1 + r).groupby(anni).prod() - 1).mul(100).round(0).to_dict())


if __name__ == "__main__":
    t = time.time()
    storia(settimana())
    print("secondi", round(time.time() - t))
