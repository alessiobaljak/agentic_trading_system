"""Prova 177 (CENTOSETTANTASETTESIMA.md, regole 72166eb0): la folla di Polymarket, verso contrario.

Uso:
  python3 -m research.programma7.centosettantasettesima cancello    # segnali e conteggio delle settimane (nessun rendimento)
  python3 -m research.programma7.centosettantasettesima varianti    # solo se il cancello 0 passa: le 2 varianti con l'esame in vigore
Scrive in research/programma7/risultati_centosettantasettesima/ e in research/trials/centosettantasettesima.csv.
Nessuna casualita': seme 177 solo per il registro.
"""
from __future__ import annotations

import bisect
import calendar
import datetime as dt
import gzip
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centosettantasettesima"
P6 = QUI.parent / "programma6"
ID = "centosettantasettesima"
SEME = 177
MONETE = ["BTC", "ETH", "SOL", "XRP"]
SIMBOLI = {m: m + "USDT" for m in MONETE}
SOGLIA_CANCELLO = 60
MIN_VOLUME = 50_000
TOLLERANZA_ORA = 3900            # lettura: «nell'ora del segnale» = ultimo prezzo entro 1 ora e 5 minuti prima delle 00:00
INIZIO_STORIA = dt.date(2024, 10, 7)
ULTIMO_LUNEDI = dt.date(2026, 11, 23)   # tiene fino al 30 novembre
EPOCA = dt.date(1970, 1, 1)


def commit() -> str:
    return subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()


def conv(o):
    if isinstance(o, np.generic):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def giorno(d: dt.date) -> int:
    return (d - EPOCA).days


def ts_utc(d: dt.date) -> int:
    return int(dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc).timestamp())


# ---------------------------------------------------------------- eventi e livelli
def ultimo_giorno_mese(e: dict) -> dt.date:
    f = dt.datetime.fromisoformat(e["fine"].replace("Z", "+00:00"))
    d = f.date()
    if d.day == 1:                                   # «fine 1 luglio» = mese di giugno
        d = d - dt.timedelta(days=1)
    return dt.date(d.year, d.month, calendar.monthrange(d.year, d.month)[1])


def livelli(e: dict, prezzi: dict) -> tuple:
    """(su, giu): liste (livello, serie di tempi, serie di prezzi) senza duplicati (a parita' vince il volume piu' grande)."""
    su, giu, scartati = {}, {}, 0
    for m in e["mercati"]:
        q = m["domanda"] or ""
        k = re.search(r"\$([\d,]+(?:\.\d+)?)\s*([kK])?", q)
        if not k:
            scartati += 1
            continue
        lv = float(k.group(1).replace(",", "")) * (1000 if k.group(2) else 1)
        if re.search(r"\b(dip|fall|drop)\b", q, re.I):
            d = giu
        elif re.search(r"\b(reach|hit)\b", q, re.I):
            d = su
        else:
            scartati += 1
            continue
        p = prezzi.get(m["token"], {}).get("punti", [])
        if not p:
            continue
        vol = float(m.get("volume") or 0)
        if lv not in d or vol > d[lv][0]:
            d[lv] = (vol, [x[0] for x in p], [x[1] for x in p])
    return ({lv: v[1:] for lv, v in su.items()}, {lv: v[1:] for lv, v in giu.items()}, scartati)


def prezzo_a(serie: tuple, T: int):
    ts, pr = serie
    i = bisect.bisect_right(ts, T) - 1
    if i < 0 or T - ts[i] > TOLLERANZA_ORA:
        return None
    return pr[i]


def interpola(punti: dict, T: int, X: float):
    v = [(lv, prezzo_a(s, T)) for lv, s in punti.items()]
    v = sorted((lv, p) for lv, p in v if p is not None)
    if len(v) < 2 or X < v[0][0] or X > v[-1][0]:
        return None
    return float(np.interp(np.log(X), np.log([a for a, _ in v]), [b for _, b in v]))


def carica():
    from research.polymarket import scarica as sc
    ev = sc.carica_elenco()
    out = []
    for e in ev:
        if (e.get("volume") is None) or float(e["volume"]) < MIN_VOLUME:
            continue
        try:
            pr = sc.carica_prezzi(e["id"])
        except FileNotFoundError:
            continue
        out.append((e, pr))
    return out


def spot_binance(ore: dict, d: dt.date):
    """chiusura della candela delle 23:00 di domenica = chiusura dell'ora che finisce alle 00:00 del lunedi"""
    h = giorno(d) * 24 - 1
    s = ore["close"]
    return float(s.loc[h]) if h in s.index else None


def segnali() -> tuple:
    from research.programma6 import esecuzione as es
    ore = {m: es.ore_di(SIMBOLI[m]) for m in MONETE}
    eventi = carica()
    per_moneta = {m: [] for m in MONETE}
    for e, pr in eventi:
        su, giu, sc_ = livelli(e, pr)
        per_moneta[e["moneta"]].append({"id": e["id"], "titolo": e["titolo"], "ultimo": ultimo_giorno_mese(e),
                                        "inizio": dt.datetime.fromisoformat(e["inizio"].replace("Z", "+00:00")) if e.get("inizio") else None,
                                        "volume": float(e["volume"]), "su": su, "giu": giu, "scartati": sc_})
    righe, d = [], INIZIO_STORIA
    while d <= ULTIMO_LUNEDI:
        T = ts_utc(d)
        for m in MONETE:
            r = {"lunedi": giorno(d), "data": str(d), "moneta": m, "evento": None, "motivo": "", "spot": None, "u": None, "d": None, "Lr": None}
            cand = sorted([x for x in per_moneta[m] if x["ultimo"] >= d + dt.timedelta(days=7)], key=lambda x: (x["ultimo"], -x["volume"]))
            if not cand:
                r["motivo"] = "nessun evento mensile"
            else:
                x = cand[0]
                r["evento"] = x["id"]
                S = spot_binance(ore[m]["close"].to_frame("close") if False else {"close": ore[m]["close"]}, d)
                if S is None:
                    r["motivo"] = "manca lo spot"
                else:
                    r["spot"] = S
                    u = interpola(x["su"], T, 1.10 * S)
                    dd = interpola(x["giu"], T, 0.90 * S)
                    r["u"], r["d"] = u, dd
                    if u is None or dd is None:
                        r["motivo"] = "livello fuori dai livelli o senza prezzo" + (" (su)" if u is None else "") + (" (giu)" if dd is None else "")
                    elif u + dd <= 0:
                        r["motivo"] = "u+d nullo"
                    else:
                        r["Lr"] = (u - dd) / (u + dd)
            righe.append(r)
        d += dt.timedelta(days=7)
    return pd.DataFrame(righe), {m: sum(x["scartati"] for x in per_moneta[m]) for m in MONETE}, ore


def conteggi(sig: pd.DataFrame) -> dict:
    w = sig.pivot(index="lunedi", columns="moneta", values="Lr")
    n = w.notna().sum(axis=1)
    ok3 = n[n >= 3]
    inizio = int(ok3.index.min()) if len(ok3) else None
    dentro = w.loc[inizio:] if inizio is not None else w.iloc[0:0]
    return {"primo_lunedi_con_3_monete": None if inizio is None else str(EPOCA + dt.timedelta(days=inizio)),
            "settimane_periodo": int(len(dentro)),
            "settimane_A_almeno_3_monete": int((dentro.notna().sum(axis=1) >= 3).sum()),
            "settimane_B_btc": int(dentro["BTC"].notna().sum()) if len(dentro) else 0,
            "settimane_btc_dal_primo_evento": int(w["BTC"].notna().sum()),
            "per_moneta_nel_periodo": {m: int(dentro[m].notna().sum()) for m in MONETE} if len(dentro) else {},
            "per_moneta_tutta_la_storia": {m: int(w[m].notna().sum()) for m in MONETE},
            "motivi_mancanti": sig[sig["Lr"].isna()].groupby("motivo").size().to_dict()}


def cancello() -> dict:
    from research.src import prove
    RIS.mkdir(exist_ok=True)
    sig, scart, _ = segnali()
    sig.to_csv(RIS / "segnali.csv.gz", index=False)
    c = conteggi(sig)
    c["mercati_senza_livello_o_direzione"] = scart
    passa = c["settimane_A_almeno_3_monete"] >= SOGLIA_CANCELLO and c["settimane_B_btc"] >= SOGLIA_CANCELLO
    c["cancello_0_passa"] = bool(passa)
    (RIS / "cancello0.json").write_text(json.dumps(c, indent=1, default=conv))
    prove.registra(ID, "cancello0", {"soglia_settimane": SOGLIA_CANCELLO, "tolleranza_ora_s": TOLLERANZA_ORA, "volume_minimo": MIN_VOLUME},
                   "settimana", c["settimane_periodo"], {k: c[k] for k in ("settimane_A_almeno_3_monete", "settimane_B_btc", "settimane_btc_dal_primo_evento")},
                   "PASSA" if passa else "FERMA: pochi dati", note="conteggio prima di ogni rendimento", seme=SEME, commit=commit())
    return c


# ---------------------------------------------------------------- le varianti
def pesi(sig: pd.DataFrame, inizio: int) -> dict:
    w = sig.pivot(index="lunedi", columns="moneta", values="Lr")[MONETE]
    A, B = {}, {}
    for L, riga in w.iterrows():
        a = {m: 0.0 for m in MONETE}
        v = riga.dropna()
        if len(v) >= 3:
            o = sorted(v.index, key=lambda m: (v[m], MONETE.index(m)))
            a[o[-1]] = -0.5        # il piu' alto: short (verso contrario alla folla)
            a[o[0]] = +0.5         # il piu' basso: long
        A[L] = a
        b = {m: 0.0 for m in MONETE}
        passato = w["BTC"].loc[:L - 1].dropna()          # solo le settimane prima di questa
        if not np.isnan(riga["BTC"]) and len(passato) >= 13:
            hi, lo = np.quantile(passato, 2 / 3), np.quantile(passato, 1 / 3)
            if riga["BTC"] >= hi:
                b["BTC"] = -1.0
            elif riga["BTC"] <= lo:
                b["BTC"] = +1.0
        B[L] = b
    return {"A_tra_monete_neutra": A, "B_solo_bitcoin": B}


def conto(Wd: dict, ore: dict, pan: dict, inizio: int, fine: int) -> pd.DataFrame:
    from research.programma5.strumenti import motore5 as m5
    from research.programma6 import seconda as sc
    TAKER = sc.TAKER
    j = {m: pan["simboli"].index(SIMBOLI[m]) for m in MONETE}
    prec = {m: 0.0 for m in MONETE}
    righe = []
    for L in range(inizio, fine + 1, 7):
        w = Wd.get(L, {m: 0.0 for m in MONETE})
        lordo = spese = fu = 0.0
        for m in MONETE:
            o = ore[m]["open"]
            h0, h1 = L * 24, (L + 7) * 24
            if h0 not in o.index or h1 not in o.index:
                raise RuntimeError(f"manca la candela delle 00:00 per {m} al lunedi {L}")
            r = float(o.loc[h1] / o.loc[h0] - 1)
            lordo += w[m] * r
            spese += abs(w[m] - prec[m]) * (TAKER + m5.scarto(SIMBOLI[m]))
            fu += w[m] * float(np.nansum(pan["funding"][L - pan["t0"]:L - pan["t0"] + 7, j[m]]))
        prec = dict(w)
        righe.append({"lunedi": L, "lordo": lordo, "spese": spese, "funding": fu, "netto": lordo - spese - fu,
                      "esposizione": sum(abs(x) for x in w.values()), "in_mercato": int(any(abs(x) > 0 for x in w.values())),
                      "monete": "+".join(f"{m}{'+' if w[m] > 0 else '-'}" for m in MONETE if w[m] != 0)})
    return pd.DataFrame(righe).set_index("lunedi")


def varianti() -> int:
    from research.programma6 import asticella as ast, seconda as sc, terza as te
    from research.src import prove
    RIS.mkdir(exist_ok=True)
    cm = commit()
    log = lambda s: print(s, flush=True)
    c0 = json.loads((RIS / "cancello0.json").read_text())
    assert c0["cancello_0_passa"], "il cancello 0 non e' passato: niente rendimenti"
    sig, _, ore = segnali()
    pan = sc.pannello()
    inizio = giorno(dt.date.fromisoformat(c0["primo_lunedi_con_3_monete"]))
    fine = giorno(ULTIMO_LUNEDI)
    P = pesi(sig, inizio)
    # BTC settimanale (apertura-apertura) e F5
    btc = pd.Series({L: float(ore["BTC"]["open"].loc[(L + 7) * 24] / ore["BTC"]["open"].loc[L * 24] - 1) for L in range(inizio, fine + 1, 7)})
    f5 = pd.read_csv(P6 / "risultati_controllo_parita" / "settimane_F5.csv.gz", index_col=0)
    sett, mis, ris = {}, {}, {}
    for nome, Wd in P.items():
        par = {"segnale": "Lr=(u-d)/(u+d), u/d interpolati a +-10% sullo spot", "verso": "contrario alla folla", "tenuta": "lunedi 00:00 -> lunedi 00:00",
               "periodo": f"{c0['primo_lunedi_con_3_monete']}..2026-11-30", "costi": "0,05% mercato + scarto 0,01% (0,02% XRP), funding vero"}
        try:
            d = conto(Wd, ore, pan, inizio, fine)
            x = d["netto"]
            mis_ = te.numeri_settimana(x)
            anni = pd.to_datetime(d.index.to_numpy() * 86400, unit="s").year
            comp = {int(a): float(np.prod(1 + x[anni == a]) - 1) for a in sorted(set(anni)) if (anni == a).sum() >= 8}
            mis[nome] = {**mis_, "annuo": float(np.prod(1 + x) ** (52 / len(x)) - 1), "per_anno": comp}
            sett[nome] = x
            ris[nome] = {"settimane": int(len(d)), "settimane_in_mercato": int(d["in_mercato"].sum()), "annuo_composto": mis[nome]["annuo"],
                         "sharpe": mis_["sharpe"], "discesa_max": mis_["discesa_max"], "per_anno_composto": comp,
                         "spese_medie_sett": float(d["spese"].mean()), "spese_annue": float(d["spese"].mean() * 52),
                         "funding_annuo": float(d["funding"].mean() * 52), "lordo_annuo": float(d["lordo"].mean() * 52)}
            d.to_csv(RIS / f"settimane_{nome}.csv.gz")
            log(f"[{nome}] sett {len(d)} in mercato {ris[nome]['settimane_in_mercato']} sharpe {mis_['sharpe']:.2f} annuo {100 * mis[nome]['annuo']:+.1f}%")
        except Exception as ex:
            prove.registra(ID, nome, par, "settimana", 0, {"errore": repr(ex)}, "ERRORE", note="variante interrotta da un errore", seme=SEME, commit=cm)
            log(f"[{nome}] ERRORE {ex!r}")
    nuove = {f"177 {k}": v for k, v in sett.items()}
    ex = ast.esame(nuove, {f"177 {k}": mis[k] for k in sett})
    desc = {}
    for nome, x in sett.items():
        cidx = x.index.intersection(f5.index)
        y5, x5 = x.loc[cidx].to_numpy(), f5.loc[cidx, "netto"].to_numpy()
        b = np.polyfit(x5, y5, 1)
        res = y5 - (b[0] * x5 + b[1])
        t_int = float(b[1] / (res.std(ddof=2) / np.sqrt(len(cidx))))
        desc[nome] = {"corr_F5": float(np.corrcoef(y5, x5)[0, 1]), "settimane_con_F5": int(len(cidx)), "beta_F5": float(b[0]),
                      "intercetta_settimanale": float(b[1]), "t_intercetta": t_int, "sharpe_dopo_F5": float(b[1] / res.std(ddof=2) * np.sqrt(52)),
                      "corr_BTC": float(np.corrcoef(x.to_numpy(), btc.loc[x.index].to_numpy())[0, 1]),
                      "beta_BTC": float(np.polyfit(btc.loc[x.index].to_numpy(), x.to_numpy(), 1)[0])}
    out = {"commit": cm, "cancello0": c0, "varianti": ris, "esame": {k: v for k, v in ex.items() if k != "gruppi"}, "controlli": desc}
    (RIS / "esame.json").write_text(json.dumps(out, indent=1, default=conv))
    for nome in sett:
        r = ris[nome]
        c = ex["candidate"][f"177 {nome}"]["in_vigore"]
        prove.registra(ID, nome, {"verso": "contrario alla folla", "tenuta": "lunedi 00:00 -> lunedi 00:00", "periodo": f"{c0['primo_lunedi_con_3_monete']}..2026-11-30"},
                       "settimana", r["settimane"],
                       {"annuo": r["annuo_composto"], "sharpe": r["sharpe"], "discesa_max": r["discesa_max"], "spese_annue": r["spese_annue"], "t": c["t"],
                        "probabilita": c["probabilita"], "ogni_anno_positivo": c["ogni_anno_positivo"], "corr_F5": desc[nome]["corr_F5"],
                        "sharpe_dopo_F5": desc[nome]["sharpe_dopo_F5"], "corr_BTC": desc[nome]["corr_BTC"]},
                       c["esito"], note="costi del motore ufficiale, a mercato; settimane senza segnale a zero", seme=SEME, commit=cm)
    for nome in sett:
        c = ex["candidate"][f"177 {nome}"]["in_vigore"]
        log(f"{nome}: {c['esito']} | t {c['t']:.2f} prob {c['probabilita']:.2f} | dopo F5 {desc[nome]['sharpe_dopo_F5']:.2f} | corr F5 {desc[nome]['corr_F5']:.2f} BTC {desc[nome]['corr_BTC']:.2f}")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "cancello":
        c = cancello()
        print(json.dumps({k: c[k] for k in ("primo_lunedi_con_3_monete", "settimane_periodo", "settimane_A_almeno_3_monete", "settimane_B_btc",
                                           "per_moneta_nel_periodo", "cancello_0_passa")}, default=conv))
    elif cmd == "varianti":
        raise SystemExit(varianti())
    else:
        print(__doc__)
