"""Prova 70 bis: eventi, simboli dai moduli 3/4/5, prezzi e copertura. Nessun rendimento.
Lancio: python3 -m stock.ricerca.prova_070.bis_dati simboli | prezzi | copertura"""
import sys, time
import numpy as np
import pandas as pd
from stock.ricerca import dati_comuni as dc, vault
from stock.ricerca.prova_070 import prova as P
from stock.ricerca.prova_184.scarica import moduli

QUI = P.QUI; RIS = QUI / "risultati_bis"; D70B = dc.DATI / "p70bis"
NON_SIMBOLI = {"NONE", "NA", "N.A", "NULL"}


def scegli_simbolo(f: pd.DataFrame, giorno: pd.Timestamp) -> tuple[str, str]:
    """f = moduli 3/4/5 di una società (colonne data, sim). Ultimo depositato prima di `giorno`, non più vecchio di 540 giorni."""
    x = f[(f.data < giorno) & (f.data >= giorno - pd.Timedelta(days=540))]
    if not len(x):
        return "", "nessun modulo 3/4/5 nei 540 giorni prima"
    u = x[x.data == x.data.max()].sim.value_counts()
    s = sorted(u[u == u.max()].index)[0]
    if s in NON_SIMBOLI or not pd.Series([s]).str.fullmatch(r"[A-Z]{1,5}(\.[A-Z])?").iloc[0]:
        return "", f"simbolo non leggibile ({s[:20]})"
    return s, ""


def eventi() -> pd.DataFrame:
    d = pd.read_csv(P.SEC / "eventi_simboli.csv", usecols=["cik", "nome", "forma", "acc", "deposito", "D", "data_D", "nse"], keep_default_na=False)
    cal = P.calendario()
    assert all(str(cal[i].date()) == g for i, g in zip(d.D, d.data_D))
    return d


def simboli():
    d = eventi(); m = moduli(); m = m[m.cik.isin(set(d.cik))]
    per = {c: g for c, g in m.groupby("cik")}; vuoto = m.iloc[:0]
    r = [scegli_simbolo(per.get(c, vuoto), pd.Timestamp(g)) for c, g in zip(d.cik, d.data_D)]
    d["simbolo"], d["motivo_simbolo"] = [a for a, _ in r], [b for _, b in r]
    d.to_csv(D70B / "eventi_simboli_bis.csv", index=False)
    print("eventi", len(d), "con simbolo", int((d.simbolo != "").sum()), "simboli diversi", d.simbolo[d.simbolo != ""].nunique())


def leggi_eventi() -> pd.DataFrame:
    return pd.read_csv(D70B / "eventi_simboli_bis.csv", keep_default_na=False, dtype={"simbolo": str})


def prezzi():
    d = leggi_eventi(); senza_f = D70B / "senza_barre.csv"
    senza = set(pd.read_csv(senza_f, keep_default_na=False, dtype=str).chiave) if senza_f.exists() else set()
    serve = [(s, t) for s in sorted(set(d.simbolo) - {""}) for t in ("raw", "all") if not P.percorso(s, t).exists() and f"{s}|{t}" not in senza]
    print("richieste da fare", len(serve), flush=True); errori = []; ultimo = 0.0
    for k, (s, t) in enumerate(serve):
        for prova in range(4):
            time.sleep(max(0, 0.65 - (time.time() - ultimo))); ultimo = time.time()       # al massimo 92 richieste al minuto
            try:
                if not len(dc.barre_alpaca(s, "1Day", "2015-01-01", "2024-12-31", t)):
                    senza.add(f"{s}|{t}")
                break
            except Exception as e:  # noqa: BLE001
                codice = getattr(getattr(e, "response", None), "status_code", None)
                if codice == 400:
                    senza.add(f"{s}|{t}"); break
                time.sleep(10)
        else:
            errori.append(f"{s}|{t}")
        if k % 100 == 0:
            print(k, "/", len(serve), flush=True)
    pd.DataFrame({"chiave": sorted(senza)}).to_csv(senza_f, index=False)
    print("FINITO; senza barre", len(senza), "errori", len(errori), errori[:10])


def prepara(cal) -> list[dict]:
    """Eventi con il motivo di scarto e i prezzi. Controlli (a)-(e) della 70; frazionamento solo fino a D+1."""
    d = leggi_eventi(); cache, out = {}, []
    for e in d.to_dict("records"):
        e.update(sym=None, scartato="", vecchia_finestra=False)
        s = e["simbolo"]
        if not s:
            e["scartato"] = "senza simbolo: " + e["motivo_simbolo"].split(" (")[0]; out.append(e); continue
        if s not in cache:
            cache[s] = P.carica(s, cal)
        sym = cache[s]
        if sym is None:
            e["scartato"] = "senza prezzi Alpaca"; out.append(e); continue
        mot = P.validita(sym, e["D"], e["nse"] or None, cal)
        if not mot and frazionato(sym, e["D"]):
            mot = "frazionamento o dividendo straordinario fra D-1 e D+1"
        e["scartato"] = mot
        if not mot:
            e["sym"] = sym; e["vecchia_finestra"] = P.frazionato(sym, e["D"])
        out.append(e)
    return out


def frazionato(sym, D) -> bool:
    return abs(P.rapporto(sym, D + 1) / P.rapporto(sym, D - 1) - 1) > P.SOGLIA_SPLIT


def copertura():
    cal = P.calendario(); ev = prepara(cal); n = sum(e["sym"] is not None for e in ev)
    anni = pd.DataFrame({"anno": [int(e["data_D"][:4]) for e in ev], "trovati": 1, "con_simbolo": [e["simbolo"] != "" for e in ev], "con_prezzi": [e["sym"] is not None for e in ev]}).groupby("anno").sum()
    print(anni.to_string()); print(pd.Series([e["scartato"] for e in ev if e["scartato"]]).value_counts().to_string())
    print(f"COPERTURA {n}/{len(ev)} = {n / len(ev):.1%}; la finestra vecchia D+5 ne toglierebbe altri {sum(e['vecchia_finestra'] for e in ev)}")
    anni.to_csv(RIS / "copertura_per_anno.csv")


if __name__ == "__main__":
    {"simboli": simboli, "prezzi": prezzi, "copertura": copertura}[sys.argv[1]]()
