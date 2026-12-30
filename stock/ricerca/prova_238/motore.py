"""Motore comune delle prove 238-242: segnale alla chiusura di t, ordine all'apertura di t+1, spese, debito, contanti, lettura scritta prima."""
from __future__ import annotations

import csv
import datetime as dt
import hashlib
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.giudizio import giudizio
from stock.ricerca.prova_001.esame import esame, sharpe
from stock.ricerca.vault import controlla_serie, taglia

RIC = Path(__file__).resolve().parents[1]
CAPITALE = 10_000.0
INIZIO, FINE = pd.Timestamp("2016-01-01"), pd.Timestamp("2024-12-31")
SCARTO = 0.0002                 # per lato, SPY e QQQ (stock/README.md)
SEC = 20.60e-6                  # sulle vendite
FINRA, FINRA_MAX = 0.000166, 8.30
ASTA = 0.0043                   # $ per azione per lato
DEBITO = 0.0675                 # l'anno su 360 giorni, sui giorni di calendario
MARGINE = 0.30                  # lunghi su fondi quotati


def dati(nome: str) -> pd.DataFrame:
    d = pd.read_csv(RIC / "dati" / f"{nome}.csv", parse_dates=["Date"]).set_index("Date")
    d = taglia(d)
    d["AO"] = d["Open"] * d["Adj Close"] / d["Close"]
    return d


def stato(entra: pd.Series, esce: pd.Series) -> pd.Series:
    """Stato alla chiusura di t (1 dentro, 0 fuori): da fuori si guarda solo l'entrata, da dentro solo l'uscita."""
    dentro, out = False, []
    for a, b in zip(entra.to_numpy(), esce.to_numpy()):
        dentro = (not b) if dentro else bool(a)
        out.append(float(dentro))
    return pd.Series(out, index=entra.index)


def voluta_da(segnale: pd.Series) -> pd.Series:
    """Quota voluta all'apertura di t = segnale deciso alla chiusura di t-1."""
    return segnale.shift(1).fillna(0.0)


def simula(d: pd.DataFrame, voluta: np.ndarray, iniziale: float, giorno0, contanti: np.ndarray, capitale: float = CAPITALE):
    """d = i giorni da simulare, giorno0 = la riga del giorno prima. Rende (rendimenti, chiusure forzate)."""
    cassa, az = capitale, 0.0

    def ordina(f, p, vero):
        nonlocal cassa, az
        att = az * p
        e = cassa + att
        if f * e > att:
            v = f * (e + SCARTO * att) / (1 + f * SCARTO)
        else:
            v = f * (e - SCARTO * att) / (1 - f * SCARTO)
        delta = v - att
        if delta == 0:
            return
        q = abs(delta) / vero
        spese = SCARTO * abs(delta) + ASTA * q
        if delta < 0:
            spese += SEC * -delta + min(FINRA_MAX, FINRA * q)
        cassa -= delta + spese
        az = v / p

    if iniziale > 0:
        ordina(iniziale, giorno0["Adj Close"], giorno0["Close"])
    prima_eq, prima_f, prima_data = capitale, iniziale, giorno0.name
    r = np.empty(len(d))
    forzate = 0
    ao, ac, o, c = (d[k].to_numpy(float) for k in ("AO", "Adj Close", "Open", "Close"))
    for i, t in enumerate(d.index):
        fermo = az == 0 and voluta[i] == prima_f and cassa > 0
        if cassa > 0:
            cassa *= 1 + contanti[i]
        elif cassa < 0:
            cassa *= 1 + DEBITO * (t - prima_data).days / 360
        if voluta[i] != prima_f:
            ordina(voluta[i], ao[i], o[i])
        eq = cassa + az * ac[i]
        if az > 0 and eq < MARGINE * az * ac[i]:
            forzate += 1
            ordina(max(eq, 0) / MARGINE / eq, ac[i], c[i])
            eq = cassa + az * ac[i]
        r[i] = contanti[i] if fermo else eq / prima_eq - 1
        prima_eq, prima_f, prima_data = eq, voluta[i], t
    return pd.Series(r, index=d.index), forzate


def periodo(d: pd.DataFrame, voluta: pd.Series, da, a):
    """Simula da `da` ad `a`; il conto apre al giorno prima la posizione che la regola tiene in quel momento."""
    i0 = d.index.searchsorted(da) - 1
    w = d.iloc[i0 + 1:d.index.searchsorted(a, side="right")]
    c = contanti_giornalieri(d.index).reindex(w.index).to_numpy()
    x, forzate = simula(w, voluta.reindex(w.index).to_numpy(), float(voluta.iloc[i0]), d.iloc[i0], c)
    return x, forzate, pd.Series(c, index=w.index)


def composto(x: pd.Series) -> float:
    return float(np.prod(1 + x.to_numpy()) ** (252 / len(x)) - 1)


def discesa(x: pd.Series) -> float:
    eq = np.concatenate([[1.0], np.cumprod(1 + x.to_numpy())])
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def anni_composti(x: pd.Series, c: pd.Series) -> list:
    """Anni in cui il guadagno composto del conto non supera quello composto degli interessi."""
    return [int(a) for a, g in x.groupby(x.index.year) if not np.prod(1 + g) - np.prod(1 + c.loc[g.index]) > 1e-12]


def operazioni(d: pd.DataFrame, voluta: pd.Series, base: float = 0.0) -> pd.DataFrame:
    """Periodi con quota sopra la base: rendimento della posizione da apertura ad apertura, al netto delle spese."""
    righe, aperta = [], None
    for t, f, p, vero in zip(d.index, voluta.reindex(d.index).to_numpy(), d["AO"], d["Open"]):
        if f > base and aperta is None:
            aperta = (t, p, vero, f - base)
        elif f <= base and aperta is not None:
            t0, p0, v0, q = aperta
            r = p * (1 - SCARTO - ASTA / vero - SEC - FINRA / vero) / (p0 * (1 + SCARTO + ASTA / v0)) - 1
            righe.append((t0, t, q, r))
            aperta = None
    if aperta is not None:
        righe.append((aperta[0], pd.NaT, aperta[3], np.nan))
    return pd.DataFrame(righe, columns=["entrata", "uscita", "quota", "netto"])


def rimescolato(d, voluta: pd.Series, seme: int, spy: pd.Series, giri: int = 100) -> int:
    i0 = d.index.searchsorted(INIZIO) - 1
    w = d.iloc[i0 + 1:]
    v = voluta.reindex(w.index).to_numpy()
    c = contanti_giornalieri(d.index).reindex(w.index).to_numpy()
    g, dd = composto(spy), discesa(spy)
    rng = np.random.default_rng(seme)
    passa = 0
    for _ in range(giri):
        m = np.roll(v, int(rng.integers(1, len(v))))
        x, _f = simula(w, m, float(m[-1]), d.iloc[i0], c)
        passa += bool(composto(x) > g and discesa(x) >= dd)
    return int(passa)


def _pct(v):
    return f"{100 * v:+.1f}%"


def valuta(prova: int, cartella: Path, versioni: list, info_1993: bool, note: str = "", extra: str = ""):
    """versioni = [dict(nome, titolo, d, voluta, base, parametri)], V1 per prima. Scrive varianti.csv, esito.json, RISULTATI.md."""
    spy_d = dati("SPY")
    spy_tot = spy_d["Adj Close"].pct_change()
    ris = []
    for v in versioni:
        x, forzate, c = periodo(v["d"], v["voluta"], INIZIO, FINE)
        controlla_serie(x, prova)
        ris.append(dict(v, x=x, c=c, forzate=forzate))
    spy, c = spy_tot.reindex(ris[0]["x"].index), ris[0]["c"]
    assert all(r["x"].index.equals(spy.index) for r in ris) and not spy.isna().any()
    S = [sharpe(r["x"] - c) for r in ris]
    D = [sharpe(r["x"] - spy) for r in ris]
    tutti = []
    for r in ris:
        x = r["x"]
        a = esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=3)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            b = esame(x - spy, sharpe_versioni=D, n_versioni=3)
        gj = giudizio(a)
        cs = a["confronto_spy"]
        pa, pb = cs["probabilita_di_battere_lo_spy"], b["esame"]["sconto"]["probabilita"]
        rim = rimescolato(r["d"], r["voluta"], prova, spy)
        g, gs, dd, dds = composto(x), composto(spy), discesa(x), discesa(spy)
        ops = operazioni(r["d"], r["voluta"], r["base"])
        ops = ops[(ops.uscita.isna() | (ops.uscita >= x.index[0])) & (ops.entrata <= FINE)]
        chiuse = ops.dropna(subset=["netto"])
        vinte, perse = chiuse.netto[chiuse.netto > 0], chiuse.netto[chiuse.netto <= 0]
        cond = {"1_criterio": bool(g > gs and dd >= dds),
                "2a_prob_sharpe": bool(cs["sharpe_piu_alto"] and pa >= 0.80), "2b_prob_differenza": bool(pb >= 0.80),
                "3_rimescolato": bool(rim <= 5), "4_esame_intero": bool(gj["passa"])}
        m = dict(versione=r["nome"], titolo=r["titolo"], giorni=len(x), ingressi_2016_2024=int((ops.entrata >= x.index[0]).sum()),
                 operazioni_chiuse=len(chiuse), vinte=float(len(vinte) / len(chiuse)) if len(chiuse) else None,
                 guadagno_medio=float(vinte.mean()) if len(vinte) else None, perdita_media=float(perse.mean()) if len(perse) else None,
                 composto=g, spy_composto=gs, discesa=dd, spy_discesa=dds, finale=float(CAPITALE * np.prod(1 + x)),
                 spy_finale=float(CAPITALE * np.prod(1 + spy)), sharpe_oltre=sharpe(x - c), spy_sharpe_oltre=sharpe(spy - c),
                 anni_perdita=a["esame"]["anni_non_positivi"], anni_perdita_composti=anni_composti(x, c),
                 anni_rendimento={int(k): float(np.prod(1 + s) - 1) for k, s in x.groupby(x.index.year)},
                 p_a=pa, p_b=pb, p_sconto=a["esame"]["sconto"]["probabilita"], t=a["in_vigore"]["t_robusto"],
                 rimescolati_che_passano=rim, forzature=r["forzate"], condizioni=cond, esame=gj["scritta"],
                 lettura="passa" if all(cond.values()) else "non passa")
        if info_1993:
            d = r["d"]
            primo = max(d.index[200], spy_d.index[200])
            x0, _f, c0 = periodo(d, r["voluta"], primo, pd.Timestamp("2015-12-31"))
            s0 = spy_tot.reindex(x0.index)
            m["info_fino_2015"] = dict(da=str(x0.index[0].date()), composto=composto(x0), discesa=discesa(x0),
                                       spy_composto=composto(s0), spy_discesa=discesa(s0))
        ops.to_csv(cartella / f"operazioni_{r['nome']}.csv", index=False)
        tutti.append(m)
        _registra(prova, cartella, r, m)
    (cartella / "esito.json").write_text(json.dumps(tutti, indent=1, ensure_ascii=False), encoding="utf-8")
    _rapporto(prova, cartella, tutti, note, extra)
    for m in tutti:
        print(f"{prova} {m['versione']} {_pct(m['composto'])} (SPY {_pct(m['spy_composto'])}) dd {_pct(m['discesa'])} ({_pct(m['spy_discesa'])}) "
              f"perd {len(m['anni_perdita'])}/{len(m['anni_perdita_composti'])} pa {m['p_a']:.2f} pb {m['p_b']:.2f} t {m['t']:.2f} mix {m['rimescolati_che_passano']} "
              f"ingr {m['ingressi_2016_2024']} {m['lettura']}")


def _registra(prova, cartella, r, m):
    f = cartella / "varianti.csv"
    par = json.dumps(r["parametri"], sort_keys=True, ensure_ascii=False)
    codice = hashlib.sha256(b"".join(p.read_bytes() for p in sorted({Path(__file__), *cartella.glob("*.py")}))).hexdigest()[:12]
    riga = dict(ora_utc=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), prova=prova, variante=r["nome"], parametri=par,
                impronta_parametri=hashlib.sha256(par.encode()).hexdigest()[:12], scala="giorno", impronta_codice=codice, seme=prova,
                giorni=m["giorni"], operazioni=m["operazioni_chiuse"], composto=round(m["composto"], 5), discesa=round(m["discesa"], 5),
                sharpe_oltre=round(m["sharpe_oltre"], 3), t=round(m["t"], 3), p_a=round(m["p_a"], 3), p_b=round(m["p_b"], 3),
                anni_perdita=len(m["anni_perdita"]), rimescolati=m["rimescolati_che_passano"], esito=m["lettura"], note=m["esame"])
    nuovo = not f.exists()
    with f.open("a", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, fieldnames=list(riga))
        if nuovo:
            w.writeheader()
        w.writerow(riga)


def _rapporto(prova, cartella, tutti, note, extra):
    n = lambda v, k=2: "-" if v is None else f"{v:.{k}f}".replace(".", ",")
    p = lambda v: "-" if v is None else _pct(v).replace(".", ",")
    R = [f"# Prova {prova}: risultati (2016-2024, conto da 10.000 $)", ""]
    v1 = tutti[0]
    R += [f"**V1 (quella che decide): lettura scritta prima: {v1['lettura']}; {v1['esame']}.** Il 2025-2026 non è stato aperto né guardato.", "",
          "| versione | l'anno | discesa | SPY l'anno | SPY discesa | finale $ | SPY $ | anni in perdita | anni in perdita (composti) | prob. a | prob. b | t | rimescolati |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for m in tutti:
        R.append(f"| {m['versione']} {m['titolo']} | {p(m['composto'])} | {p(m['discesa'])} | {p(m['spy_composto'])} | {p(m['spy_discesa'])} | {m['finale']:.0f} | {m['spy_finale']:.0f} | "
                 f"{len(m['anni_perdita'])} {m['anni_perdita']} | {len(m['anni_perdita_composti'])} {m['anni_perdita_composti']} | {n(m['p_a'])} | {n(m['p_b'])} | {n(m['t'])} | {m['rimescolati_che_passano']}/100 |")
    R += ["", "## Condizioni", "| versione | 1 criterio | 2a prob. | 2b prob. differenza | 3 rimescolato | 4 esame intero |", "|---|---|---|---|---|---|"]
    for m in tutti:
        R.append(f"| {m['versione']} | " + " | ".join("sì" if v else "no" for v in m["condizioni"].values()) + " |")
    R += [""] + [f"* {m['versione']}: {m['esame']}; probabilità da sola con lo sconto {n(m['p_sconto'])}; Sharpe oltre i contanti {n(m['sharpe_oltre'])} (SPY {n(m['spy_sharpe_oltre'])})." for m in tutti]
    R += ["", "## Operazioni", "| versione | ingressi 2016-2024 | chiuse | vinte | guadagno medio | perdita media | chiusure forzate per margine |", "|---|---|---|---|---|---|---|"]
    for m in tutti:
        R.append(f"| {m['versione']} | {m['ingressi_2016_2024']} | {m['operazioni_chiuse']} | {'-' if m['vinte'] is None else n(100 * m['vinte'], 0) + '%'} | {p(m['guadagno_medio'])} | {p(m['perdita_media'])} | {m['forzature']} |")
    R += ["", "## Anno per anno (guadagno del conto)", "| anno | " + " | ".join(m["versione"] for m in tutti) + " |", "|---|---|---|---|"]
    for a in tutti[0]["anni_rendimento"]:
        R.append(f"| {a} | " + " | ".join(p(m["anni_rendimento"][a]) for m in tutti) + " |")
    if "info_fino_2015" in tutti[0]:
        R += ["", "## Prima del 2016 (solo informazione, fuori dalla lettura; contanti a zero prima del 2006)", "| versione | da | l'anno | discesa | SPY l'anno | SPY discesa |", "|---|---|---|---|---|---|"]
        for m in tutti:
            i = m["info_fino_2015"]
            R.append(f"| {m['versione']} | {i['da']} | {p(i['composto'])} | {p(i['discesa'])} | {p(i['spy_composto'])} | {p(i['spy_discesa'])} |")
    if extra:
        R += ["", extra]
    R += ["", "## Da sapere", note.strip(), "",
          "Non verificato: scarto e prezzo d'apertura veri (ipotesi); tasse SEC e FINRA e tasso del debito di oggi applicati a tutto il periodo; data del salvataggio delle regole (la storia di git non è stata letta). Nessuna revisione indipendente.",
          "", "File: `AMBIGUITA.md`, `varianti.csv`, `esito.json`, `operazioni_V*.csv`, `prova.py`; motore `../prova_238/motore.py`."]
    (cartella / "RISULTATI.md").write_text("\n".join(R) + "\n", encoding="utf-8")
