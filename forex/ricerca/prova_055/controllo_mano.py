"""Prova 055, controllo a mano di tre operazioni scelte a caso (seme fisso): punteggio, ora, prezzo, spese, una notte. Scrive in dati/p055."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0, "/home/user/agentic_trading_system")
sys.path.insert(0, "/home/user/agentic_trading_system/forex/ricerca/prova_055")
from forex.ricerca import dati, spese
import motore as m

righe = []


def dico(*x):
    righe.append(" ".join(str(i) for i in x))


def v_mano(bce, data, valuta):
    r = bce[:data].iloc[-1]
    x = {c: (0.0 if c == "EUR" else -np.log(r[c])) for c in m.DIECI}
    media = sum(x.values()) / 10
    return (0.0 if valuta == "EUR" else -np.log(r[valuta])) - media


def punteggio_mano(bce, M, valuta):
    """Solo a mano: fine di ogni mese dal 1999 al mese M-1."""
    var = {}
    for k in range(max(1999 * 12 + 1, M - 240), M):
        fine = pd.Timestamp(year=k // 12, month=k % 12 + 1, day=1) + pd.offsets.MonthEnd(0)
        prima = pd.Timestamp(year=k // 12, month=k % 12 + 1, day=1) - pd.Timedelta(days=1)
        if bce[valuta][:prima].dropna().empty if valuta != "EUR" else False:
            continue
        var[k] = v_mano(bce, fine, valuta) - v_mano(bce, prima, valuta)
    stessi = [y for k, y in var.items() if k % 12 == M % 12]
    return np.mean(stessi) - np.mean(list(var.values())), len(stessi), max(var)


bce = pd.read_csv(m.FUORI / "bce_fino_2024.csv", index_col=0, parse_dates=True)
T, _ = m.bersagli(); d = m.carica(); ris = m.conto(T["A"], d)
rng = np.random.default_rng(55)
comprate = [x for x in ris["log"] if x[3] > 0]; vendute = [x for x in ris["log"] if x[3] < 0]
scelte = [comprate[rng.integers(len(comprate))], vendute[rng.integers(len(vendute))], comprate[rng.integers(len(comprate))]]
pm = m.punteggi_mese()
for e, k, p, delta, frazione, spesa in scelte:
    c = m.COPPIE[p]; g = m.CAL[k]
    M = g.year * 12 + g.month - 1 + (0 if k == 0 else 1)
    dico("--- coppia", c, "decisione", g.date(), "mese scelto", f"{M // 12}-{M % 12 + 1:02d}", "frazione", frazione)
    D = {}
    for val in (c[:3], c[3:]):
        s, quanti, ultimo = punteggio_mano(bce, M, val)
        D[val] = s
        dico("punteggio", val, f"a mano {s:.6f}", f"motore {pm[M][val]:.6f}", "mesi uguali", quanti, "ultimo mese usato", f"{ultimo // 12}-{ultimo % 12 + 1:02d}")
    dico("verso di D a mano:", np.sign(D[c[:3]] - D[c[3:]]))
    mi = dati.minuti(c)
    t = (g + pd.Timedelta(hours=15)).tz_localize("Europe/Berlin").tz_convert("UTC").tz_localize(None)
    dopo = mi[mi.index >= t].iloc[0]
    dico("ora piano (Greenwich)", t, "primo minuto", dopo.name, "a New York", dopo.name.tz_localize("UTC").tz_convert("America/New_York").strftime("%H:%M"))
    dico("apertura del minuto", dopo.o, "motore", d["prezzo"][k, p])
    ora = dopo.name.tz_localize("UTC")
    locali = {z: ora.tz_convert(z).strftime("%H:%M") for z in ("America/New_York", "Europe/London", "Europe/Berlin")}
    forte = bool(m.forti(np.array([dopo.name], dtype="datetime64[ns]"))[0])
    base = float(spese.differenza(c, [dopo.name])[0]) - spese.RICARICO
    diff = base * (3 if forte else 1) + spese.RICARICO
    sca = spese.scarto(c) * (3 if forte else 1)
    valore = abs(delta)
    atteso = valore * ((diff if delta > 0 else 0) + sca)
    dico("ore locali", locali, "notizia forte", forte)
    dico("differenza", f"{diff:.7f}", "scarto", f"{sca:.7f}", "valore scambiato/conto", f"{valore:.6f}", "spesa a mano", f"{atteso:.9f}", "motore", f"{spesa:.9f}")
    # una notte: il giorno dell'esecuzione
    q = ris["q"][e, p]
    if q != 0:
        tassi = pd.read_csv("/home/user/agentic_trading_system/forex/ricerca/tassi.csv", index_col=0, parse_dates=True)
        r = tassi[tassi.index < m.CAL[e]].iloc[-1] / 100
        marg = max(spese.MARGINE.get(c[:3], 0.0075), spese.MARGINE.get(c[3:], 0.0075))
        notti = 3 if m.CAL[e].dayofweek == (3 if c in spese.GIOVEDI else 2) else 1
        quota = (np.sign(q) * (r[c[:3]] - r[c[3:]]) - marg) / 360 * notti
        gg = dati.giorni(c)["c"]
        chiusura = d["chiusura"][e, p]
        fx = d["fx"][e, p]
        a_mano = quota * abs(q) * chiusura * fx / ris["E_prima"][e]
        dico("notte del", m.CAL[e].date(), m.CAL[e].day_name(), "verso", np.sign(q), "tassi", r[c[:3]], r[c[3:]], "margine", marg, "notti", notti)
        dico("interesse a mano", f"{a_mano:.9f}", "motore", f"{ris['incassati'][e, p] + ris['pagati'][e, p]:.9f}", "chiusura a mano", gg.get(m.CAL[e]), "motore", chiusura)
        v = c[3:]
        dico("dollari per 1", v, "del giorno prima:", fx, "data", m.CAL[e - 1].date(), "a mano", float(dati.in_dollari(v)[:m.CAL[e - 1]].iloc[-1]))
(m.FUORI / "controllo_mano.txt").write_text("\n".join(righe) + "\n")
print("\n".join(righe))
