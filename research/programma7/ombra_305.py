"""L'ombra in avanti della prova 305 (regole in OMBRA_305.md): ordini d'acquisto in attesa molto sotto il prezzo, a tavolino, dal 28 dicembre 2026.
Uso: python3 -m research.programma7.ombra_305            (misura i giorni nuovi e riscrive OMBRA_305_NUMERI.md)
     python3 -m research.programma7.ombra_305 --parita AAAA-MM-GG   (solo giorni fino al 2024: eseguiti contro l'elenco della prova)"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "ombra_305"
CACHE = QUI.parents[1] / "research" / "data" / "ombra305"
URL = "https://data.binance.vision/data/futures/um/daily/klines/{s}/{tf}/{s}-{tf}-{g}.zip"
INIZIO = dt.date(2026, 12, 28)
VARIANTI = {"OA-B": (8, 4), "OA-C": (5, 24)}
MAKER, TAKER, QUOTA, PASSA, CONTO0 = 0.0002, 0.0005, 0.02, 0.999, 10_000.0
EPOCA = dt.date(1970, 1, 1)


def scarica(s: str, tf: str, g: dt.date) -> Path | None:
    f = CACHE / tf / f"{s}-{g}.zip"
    if f.exists():
        return f
    f.parent.mkdir(parents=True, exist_ok=True)
    for k in range(4):
        try:
            with urllib.request.urlopen(URL.format(s=s, tf=tf, g=g), timeout=60) as r:
                b = r.read()
            f.write_bytes(b)
            return f
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
        except Exception:  # noqa: BLE001
            pass
        time.sleep(1 + k)
    raise RuntimeError(f"{s} {tf} {g}: non scaricato")


def leggi(f: Path) -> pd.DataFrame:
    from research.programma5.strumenti import motore5 as m5
    d = m5._csv_da_zip(f, m5.KLINE)
    d["m"] = m5._ms(d["open_time"]) // 60_000
    return d.drop_duplicates("m").set_index("m")[["open", "low", "close"]].astype(float)


def giorno_di_moneta(minuti: pd.DataFrame, chiusure: np.ndarray, m0: int, k: float, H: int, scarto: float, libera: int, funding: np.ndarray, passa: float = PASSA) -> list:
    """Gli acquisti di una moneta nel giorno che comincia al minuto m0. ``minuti`` = due giorni (D e D+1); ``chiusure`` = chiusure orarie delle 721 ore prima di m0;
    ``libera`` = prima ora (dall'epoca) in cui si può ordinare; ``funding`` = tasso del giorno D e di D+1. L'uscita sta sempre entro D+1."""
    M = minuti.reindex(np.arange(m0, m0 + 2880))
    op, lo, cl = (M[c].to_numpy(float) for c in ("open", "low", "close"))
    cf = pd.Series(cl).ffill().to_numpy()
    ore = np.concatenate([chiusure, cl[59::60][:24]])            # ore[721 + h] = chiusura dell'ora h del giorno
    r = np.diff(np.log(ore))
    out, n0 = [], len(chiusure)
    for h in range(24):
        ora = m0 // 60 + h
        w = r[max(0, n0 + h - 1 - 720):n0 + h - 1]               # rendimenti orari fino alla chiusura di t-1
        w = w[np.isfinite(w)]
        P = ore[n0 + h - 1]
        if ora < libera or len(w) < 500 or not np.isfinite(P):
            continue
        L = P * np.exp(-k * w.std(ddof=1))
        a, b = 60 * h + 1, 60 * h + 60                            # dal minuto 1
        subito = np.isfinite(op[a]) and op[a] <= L
        sotto = np.flatnonzero(lo[a:b] <= L * passa)
        if subito:
            i, p, c_in = a, float(op[a]), TAKER + scarto
        elif len(sotto):
            i, p, c_in = a + int(sotto[0]), float(L), MAKER
        else:
            continue
        u = i + 60 * H                                            # minuto dell'uscita
        fuori = float(cf[u])
        f = sum(float(funding[x // 1440]) / 3 * float(cf[x - 1]) / p for x in range(480 * (i // 480 + 1), u + 1, 480))
        lordo = fuori / p - 1
        out.append({"ora": ora, "minuto": m0 + i, "uscita": m0 + u, "L": float(L), "prezzo": p, "a_mercato": bool(subito), "fuori": fuori, "lordo": lordo, "funding": f,
                    "netto": lordo - c_in - (TAKER + scarto) * (1 + lordo) - f, "sotto_pct": 100 * float(1 - np.nanmin(lo[a:b]) / L), "costo_entrata": c_in})
        libera = ora + H + 1
    return out


def monete_del_giorno(pan, U, lunedi, g: dt.date) -> list:
    n = (g - EPOCA).days
    q = np.flatnonzero(lunedi == n - g.weekday())
    if not len(q):
        return []
    return [pan["simboli"][j] for j in np.flatnonzero(U[q[0]])]


def ambiente():
    from research.programma6 import seconda as sc, terza as te
    from research.programma6.paper import aggiorna as ag
    pan = sc.pannello()
    ag.applica_stima(pan)
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    return pan, ps["U"].astype(bool), ps["lunedi"]


def dati_del_giorno(nomi: list, g: dt.date) -> dict | None:
    """{moneta: (minuti di D e D+1, 721 chiusure orarie prima di D)}; None se manca il file del Bitcoin (il giorno non c'è ancora)."""
    from research.programma6 import seconda as sc
    if scarica("BTCUSDT", "1m", g + dt.timedelta(1)) is None:
        return None
    base = {s: sc.simbolo_base(s)[0] for s in nomi}
    lavori = [(s, "1m", g + dt.timedelta(q)) for s in nomi for q in (0, 1)] + [(s, "1h", g - dt.timedelta(q)) for s in nomi for q in range(1, 32)]
    with ThreadPoolExecutor(24) as ex:
        f = dict(zip(lavori, ex.map(lambda x: scarica(base[x[0]], x[1], x[2]), lavori)))
    mancano = [s for s in nomi if f[(s, "1m", g + dt.timedelta(1))] is None]
    if len(mancano) > 3 and (dt.datetime.now(dt.timezone.utc).date() - g).days <= 5:      # l'archivio sta ancora pubblicando: si aspetta domani
        print(f"[ombra 305] {g}: mancano ancora {len(mancano)} monete, si riprova al prossimo giro")
        return None
    m0 = (g - EPOCA).days * 1440
    out = {}
    for s in nomi:
        mm = [leggi(f[(s, "1m", g + dt.timedelta(q))]) for q in (0, 1) if f[(s, "1m", g + dt.timedelta(q))]]
        hh = [leggi(f[(s, "1h", g - dt.timedelta(q))]) for q in range(31, 0, -1) if f[(s, "1h", g - dt.timedelta(q))]]
        if mm and hh:
            c = pd.concat(hh)["close"]
            c.index = c.index // 60
            out[s] = (pd.concat(mm), c.reindex(np.arange(m0 // 60 - 721, m0 // 60)).to_numpy(float))
    return out


def misura_giorno(nome: str, dati: dict, g: dt.date, pan: dict, libere: dict) -> list:
    k, H = VARIANTI[nome]
    m0, i0 = (g - EPOCA).days * 1440, (g - EPOCA).days - pan["t0"]
    from research.programma6 import seconda as sc
    F = np.nan_to_num(np.asarray(pan["funding"], float))
    righe = []
    for s, (mm, c) in dati.items():
        j = pan["simboli"].index(s)
        f = np.array([F[i, j] if i < len(F) else 0.0 for i in (i0, i0 + 1)])
        for o in giorno_di_moneta(mm, c, m0, k, H, float(sc.m5.scarto(s)), libere.get(s, 0), f):
            righe.append({"variante": nome, "giorno": str(g), "moneta": s, **o})
            libere[s] = o["ora"] + H + 1
    return righe


def conto(op: pd.DataFrame, dati: dict, g: dt.date, stato: dict) -> dict:
    """Aggiorna il conto di una variante con gli acquisti del giorno: 2% del conto già incassato all'inizio dell'ora; minimo al minuto con le posizioni aperte del giorno e di quello prima."""
    aperte = [dict(o) for o in stato.get("aperte", [])] + op.to_dict("records")
    m0 = (g - EPOCA).days * 1440
    eventi = sorted([(o["uscita"], 0, i) for i, o in enumerate(aperte)] + [(o["minuto"], 1, i) for i, o in enumerate(aperte) if "valore" not in o])
    E, serie = stato["conto"], np.zeros(1440)
    for m, tipo, i in eventi:
        o = aperte[i]
        if tipo == 1:
            o["valore"] = QUOTA * E
        elif m < m0 + 1440:
            E += o["valore"] * o["netto"]
            o["chiusa"] = True
            serie[max(0, m - m0):] += o["valore"] * o["netto"]
    for o in aperte:
        mm = dati.get(o["moneta"])
        if mm is None:
            continue
        a, b = max(o["minuto"], m0), min(o["uscita"], m0 + 1440)
        if b > a:
            basso = mm[0]["low"].reindex(np.arange(a, b)).ffill().to_numpy(float)
            serie[a - m0:b - m0] += o["valore"] * (np.nan_to_num(basso / o["prezzo"] - 1) - o["costo_entrata"])
    minuti = stato["conto"] + serie
    picco = max(stato["massimo"], stato["conto"])
    disc = float((minuti / np.maximum.accumulate(np.concatenate([[picco], minuti]))[1:] - 1).min())
    return {"conto": E, "massimo": max(picco, E), "discesa_al_minuto": min(stato["discesa_al_minuto"], disc), "aperte": [o for o in aperte if not o.get("chiusa")], "fatti": [o for o in aperte if o.get("chiusa")]}


def scrivi(st: dict, op: pd.DataFrame) -> str:
    L = ["# Ombra della prova 305, i numeri (ordini d'acquisto in attesa sotto il prezzo)", "", f"Dal 28 dicembre 2026, {'misurato fino al ' + st['ultimo'] if st['ultimo'] else 'nessun giorno ancora misurato'}. Regole in `OMBRA_305.md`, programma `ombra_305.py`. Nessun ordine vero.", "",
         "| variante | conto (da 10.000) | acquisti | netto medio | in guadagno | discesa al minuto | acquisti con passaggio 0,5% / 1% | ore con più di 20 | sul Bitcoin |", "|---|---|---|---|---|---|---|---|---|"]
    for n in VARIANTI:
        v, x = st["varianti"][n], op[op["variante"] == n] if len(op) else op
        if not len(x):
            L.append(f"| {n} | {v['conto']:,.0f} | 0 | – | – | {100 * v['discesa_al_minuto']:.1f}% | – | 0 | 0 |")
            continue
        folle = x.groupby("ora").size()
        L.append(f"| {n} | {v['conto']:,.0f} ({100 * (v['conto'] / CONTO0 - 1):+.2f}%) | {len(x)} | {100 * x['netto'].mean():+.2f}% | {(x['netto'] > 0).mean():.0%} | {100 * v['discesa_al_minuto']:.1f}% | "
                 f"{int((x['sotto_pct'] >= .5).sum())} / {int((x['sotto_pct'] >= 1).sum())} | {int((folle > 20).sum())} | {int((x['moneta'] == 'BTCUSDT').sum())} |")
    t = "\n".join(L) + "\n"
    (QUI / "OMBRA_305_NUMERI.md").write_text(t)
    return t


def parita(giorno: str) -> int:
    from research.src import vault  # noqa: F401  (la data la controlla la riga sotto)
    g = dt.date.fromisoformat(giorno)
    assert g <= dt.date(2024, 12, 29), "parità solo nel periodo di sviluppo"
    pan, U, lunedi = ambiente()
    dati = dati_del_giorno(monete_del_giorno(pan, U, lunedi, g), g)
    for n in VARIANTI:
        e = pd.read_csv(QUI / "risultati_trecentocinquesima" / f"elenco_eseguiti_{n}.csv.gz")
        o = pd.to_datetime(e["ora"])
        e = e.assign(h=o.dt.hour)[o.dt.date == g]
        veri = {(m, h) for m, h in zip(e["moneta"], e["h"])}
        r = misura_giorno(n, dati, g, pan, {})
        miei = {(x["moneta"], x["ora"] % 24) for x in r}
        print(n, "prova", len(veri), "ombra", len(miei), "comuni", len(veri & miei), "| netto medio prova", round(100 * float(e["netto"].mean()), 2) if "netto" in e else "-", "ombra", round(100 * float(np.mean([x["netto"] for x in r])), 2) if r else "-")
    return 0


def main() -> int:
    if "--parita" in sys.argv:
        return parita(sys.argv[sys.argv.index("--parita") + 1])
    RIS.mkdir(exist_ok=True)
    f_st, f_op = RIS / "stato.json", RIS / "acquisti.csv"
    st = json.loads(f_st.read_text()) if f_st.exists() else {"ultimo": None, "varianti": {n: {"conto": CONTO0, "massimo": CONTO0, "discesa_al_minuto": 0.0, "aperte": [], "libere": {}} for n in VARIANTI}}
    op = pd.read_csv(f_op) if f_op.exists() else pd.DataFrame()
    pan, U, lunedi = ambiente()
    g = dt.date.fromisoformat(st["ultimo"]) + dt.timedelta(1) if st["ultimo"] else INIZIO
    while g + dt.timedelta(1) < dt.datetime.now(dt.timezone.utc).date():
        nomi = monete_del_giorno(pan, U, lunedi, g)
        dati = dati_del_giorno(nomi, g) if nomi else None
        if dati is None:
            break
        for n in VARIANTI:
            v = st["varianti"][n]
            r = pd.DataFrame(misura_giorno(n, dati, g, pan, v["libere"]))
            nuovo = conto(r, dati, g, v)
            nuovo.pop("fatti")
            st["varianti"][n] = nuovo | {"libere": {s: x for s, x in v["libere"].items() if x > (g - EPOCA).days * 24}}
            op = pd.concat([op, r], ignore_index=True)
        st["ultimo"] = str(g)
        op.to_csv(f_op, index=False)
        f_st.write_text(json.dumps(st, indent=1) + "\n")
        print(f"[ombra 305] {g}: {len(dati)} monete, acquisti {int((op['giorno'] == str(g)).sum()) if len(op) else 0}")
        g += dt.timedelta(1)
    print(scrivi(st, op))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
