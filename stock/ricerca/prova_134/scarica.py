"""Prova 134, scarico dei dati (Alpaca, solo lettura). Passi:
  1) elenco dei simboli: Alpaca (tutte le borse, attivi e no) + elenco Dolt (prova 131) + simboli dei moduli degli interni (prova 128)
     + simboli delle operazioni societarie 2016-2024 (acquisite, cambi di nome). L'elenco di Alpaca da solo NON ha TWTR, FRC, SIVB, ATVI...
  2) barre mensili non rettificate di tutti, con piu' valori di «asof» (simboli riusati);
  3) operazioni societarie (frazionamenti, dividendi, scorpori, fusioni);
  4) barre giornaliere (rettificate e non) dei titoli che in almeno un mese passano i 10 milioni di $ al giorno.
Uso dalla radice:  PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_134.scarica [cartella] [fine]
"""
from __future__ import annotations

import gzip
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

QUI = Path(__file__).resolve().parent
RICERCA = QUI.parent
DATI = QUI / (sys.argv[1] if len(sys.argv) > 1 and __name__ == "__main__" else "dati")
FINE = sys.argv[2] if len(sys.argv) > 2 and __name__ == "__main__" else "2024-12-31"
INIZIO = "2016-01-01"
URL = "https://data.alpaca.markets/v2/stocks/bars"
ASOF = ["", "2016-06-30", "2018-06-30", "2020-06-30", "2022-06-30", "2024-06-30"]
SIMBOLO = re.compile(r"[A-Z]{1,5}(\.[A-Z])?")
SOGLIA_MESE = 200e6            # controvalore del mese (non rettificato): circa 10 milioni di $ al giorno

FONDO = re.compile(
    r"\bETF\b|\bETN\b|\bETFs\b|\bFunds?\b|iShares|\bSPDR\b|ProShares|Direxion|Vanguard|PowerShares|VelocityShares|\biPath\b|ETRACS|"
    r"MicroSectors|GraniteShares|\b[23]X\b|\b-?[123]x\b|Leveraged|UltraShort|UltraPro|\bIndex\b|Select Sector|Exchange[- ]Traded|"
    r"Closed[- ]End|Municipal|Income Trust|Term Trust|Opportunit(y|ies) Trust|Dividend Trust|Gold Trust|Silver Trust|Bitcoin Trust|"
    r"Commodity .*Trust|Invesco .*(Trust|Fund)|Trust Series|QQQ Trust|S&P 500 .*Trust|Currency(Shares)?", re.I)
NON_AZIONE = re.compile(
    r"\bWarrants?\b|\bRights?\b(?! to (receive|purchase))|\bUnits?\b(?!\s*(representing|of limited|Representing))|Preferred|Preference|Notes? [Dd]ue|"
    r"Debentures?|Subordinated|\bSenior Notes\b|\d(\.\d+)?%", re.I)


def chiedi(url, par):
    ultimo = None
    for tentativo in range(60):
        try:
            r = requests.get(url, params=par, timeout=90)
        except requests.RequestException as err:
            ultimo = type(err).__name__
            time.sleep(10)
            continue
        if r.status_code == 429 or r.status_code >= 500:
            ultimo = r.status_code
            time.sleep(min(5 + 3 * tentativo, 20))
            continue
        return r
    raise RuntimeError(f"richiesta fallita: {url} ({ultimo})")


def barre(simboli, intervallo, aggiustamento, asof, inizio=INIZIO, fine=None):
    righe, pagina = [], None
    while True:
        par = {"symbols": ",".join(simboli), "timeframe": intervallo, "start": inizio, "end": fine or FINE, "limit": 10000,
               "adjustment": aggiustamento, "feed": "sip"}
        if asof:
            par["asof"] = asof
        if pagina:
            par["page_token"] = pagina
        r = chiedi(URL, par)
        if r.status_code == 400 and not pagina:
            if len(simboli) == 1:
                return []
            m = len(simboli) // 2
            return (barre(simboli[:m], intervallo, aggiustamento, asof, inizio, fine)
                    + barre(simboli[m:], intervallo, aggiustamento, asof, inizio, fine))
        r.raise_for_status()
        j = r.json()
        for s, bb in (j.get("bars") or {}).items():
            righe += [(s, b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"], b.get("vw")) for b in bb]
        pagina = j.get("next_page_token")
        if not pagina:
            return righe


COL = ["simbolo", "data", "o", "h", "l", "c", "v", "vw"]


def in_parallelo(gruppi, f, nome):
    out, fatti = [], 0
    with ThreadPoolExecutor(4) as ex:
        for r in ex.map(f, gruppi):
            out += r
            fatti += 1
            if fatti % 100 == 0:
                print(nome, fatti, "/", len(gruppi), len(out), flush=True)
    return out


def azioni_societarie() -> dict:
    f = DATI / "azioni_societarie.json.gz"
    if f.exists():
        return json.loads(gzip.open(f, "rt").read())
    tipi = ("forward_split,reverse_split,unit_split,stock_dividend,cash_dividend,spin_off,cash_merger,stock_merger,"
            "stock_and_cash_merger,redemption,name_change,worthless_removal")
    tutto: dict[str, list] = {}
    for anno in range(2016, int(FINE[:4]) + 1):
        pagina = None
        while True:
            par = {"types": tipi, "start": f"{anno}-01-01", "end": min(f"{anno}-12-31", FINE), "limit": 1000}
            if pagina:
                par["page_token"] = pagina
            r = chiedi("https://data.alpaca.markets/v1/corporate-actions", par)
            r.raise_for_status()
            j = r.json()
            for k, v in (j.get("corporate_actions") or {}).items():
                tutto.setdefault(k, []).extend(v)
            pagina = j.get("next_page_token")
            if not pagina:
                break
        print("societarie", anno, {k: len(v) for k, v in tutto.items()}, flush=True)
    with gzip.open(f, "wt") as fh:
        fh.write(json.dumps(tutto))
    return tutto


def nomi_dei_simboli() -> dict[str, list]:
    """simbolo -> [(fonte, borsa, nome)]"""
    nomi: dict[str, list] = {}
    for n in ("assets_active", "assets_inactive"):
        for a in json.loads((RICERCA / "prova_131" / "dati" / f"{n}.json").read_text()):
            nomi.setdefault(a["symbol"], []).append(("alpaca", a["exchange"], a.get("name") or ""))
    d = pd.read_csv(RICERCA / "prova_131" / "dati" / "dolt_symbol.csv", dtype=str, keep_default_na=False)
    for r in d.itertuples():
        nomi.setdefault(r.act_symbol, []).append(("dolt", r.listing_exchange, r.security_name))
    o = pd.read_csv(RICERCA / "prova_128" / "dati" / "openinsider_P_2015_2024.csv.gz", dtype=str, keep_default_na=False,
                    usecols=["Ticker", "Company Name"])
    o["Ticker"] = o["Ticker"].str.strip().str.upper()
    for r in o.drop_duplicates("Ticker").itertuples():
        nomi.setdefault(r.Ticker, []).append(("interni", "", r[2]))
    return nomi


def e_fondo_o_non_azione(nome: str) -> bool:
    return bool(FONDO.search(nome) or NON_AZIONE.search(nome))


AZIENDA = re.compile(r"\b(Inc|Corp|Corporation|Company|Co|Ltd|Limited|plc|Holdings|Bancorp|Bancshares|Group|LLC|LP)\b|N\.V\.|S\.A\.|L\.P\.", re.I)
FUORI_A_MANO = {"BSCG", "DCUB", "DCUC", "EXCU", "MLPN", "APE"}   # senza nome o non azioni (ETF, ETN, unita' privilegiate)


def esclusa(simboli: list[str], nomi: list) -> bool:
    """Fondo, ETF, unita', privilegiata...: fuori. Con nomi misti (simbolo riusato) resta se almeno un nome e' di un'azienda."""
    veri = [n[2] for n in nomi if n[2]]
    if set(simboli) & FUORI_A_MANO:
        return True
    if not veri:
        return False
    if all(e_fondo_o_non_azione(n) for n in veri):
        return True
    if any(FONDO.search(n) for n in veri):
        return not any(AZIENDA.search(n) and not e_fondo_o_non_azione(n) for n in veri)
    return False


def main():
    DATI.mkdir(exist_ok=True)
    ca = azioni_societarie()
    nomi = nomi_dei_simboli()
    da_ca = set()
    for v in ca.values():
        for x in v:
            for k in ("acquiree_symbol", "old_symbol", "new_symbol", "symbol", "source_symbol"):
                if x.get(k):
                    da_ca.add(x[k])
    simboli = sorted(s for s in set(nomi) | da_ca if SIMBOLO.fullmatch(s) and not re.search(r"\.(U|W|R)$", s))
    print("simboli da chiedere", len(simboli), flush=True)
    pd.Series(simboli, name="simbolo").to_csv(DATI / "simboli.csv", index=False)
    for asof in ASOF:
        f = DATI / f"mensili_{asof or 'oggi'}.csv.gz"
        if f.exists():
            continue
        g = [simboli[i:i + 100] for i in range(0, len(simboli), 100)]
        righe = in_parallelo(g, lambda x: barre(x, "1Month", "raw", asof), f"mensili {asof or 'oggi'}")
        pd.DataFrame(righe, columns=COL).to_csv(f, index=False)

    # ---- entita': serie (simbolo, asof) con barre mensili; si fondono quelle con almeno 3 mesi identici (stessa chiusura e volume)
    serie, chiave = {}, {}
    for asof in ASOF:
        d = pd.read_csv(DATI / f"mensili_{asof or 'oggi'}.csv.gz", dtype={"simbolo": str}, keep_default_na=False,
                        na_values={"vw": [""]})
        d["dol"] = d["v"] * d["vw"].fillna(d["c"])
        for s, g in d.groupby("simbolo"):
            serie[(s, asof)] = g[["data", "c", "v", "dol"]]
    padre = {k: k for k in serie}

    def radice(k):
        while padre[k] != k:
            padre[k] = padre[padre[k]]
            k = padre[k]
        return k

    for k, g in serie.items():
        conta: dict = {}
        for d_, c, v in zip(g["data"], g["c"], g["v"]):
            altro = chiave.setdefault((d_, c, v), k)
            if altro != k and v > 0:
                conta[altro] = conta.get(altro, 0) + 1
        for altro, n in conta.items():
            if n >= min(3, len(g), len(serie[altro])):
                padre[radice(k)] = radice(altro)
    gruppi: dict = {}
    for k in serie:
        gruppi.setdefault(radice(k), []).append(k)
    righe = []
    for membri in gruppi.values():
        # rappresentante: piu' mesi; a parita' la serie di oggi, poi l'asof piu' recente
        rap = max(membri, key=lambda k: (len(serie[k]), k[1] == "", k[1]))
        simb = sorted({k[0] for k in membri})
        nn = [n for s in simb for n in nomi.get(s, [])]
        veri = [n for n in nn if n[2]]
        fondo = bool(veri) and all(e_fondo_o_non_azione(n[2]) for n in veri)
        misto = bool(veri) and not fondo and any(e_fondo_o_non_azione(n[2]) for n in veri)
        righe.append({"simbolo": rap[0], "asof": rap[1], "alias": " ".join(simb), "mesi": len(serie[rap]),
                      "primo": serie[rap]["data"].min(), "ultimo": serie[rap]["data"].max(),
                      "max_dol_mese": max(serie[k]["dol"].max() for k in membri), "fondo_o_non_azione": fondo, "misto": misto,
                      "nome": " | ".join(dict.fromkeys(n[2] for n in veri))[:200]})
    e = pd.DataFrame(righe).sort_values(["simbolo", "asof"]).reset_index(drop=True)
    e.insert(0, "ent", range(len(e)))
    e["fondo_o_non_azione"] = [esclusa(a.split(), [n for x in a.split() for n in nomi.get(x, [])]) for a in e["alias"]]
    e["scelta"] = (e["max_dol_mese"] >= SOGLIA_MESE) & ~e["fondo_o_non_azione"]
    e.to_csv(DATI / "entita.csv", index=False)
    print("entita", len(e), "scelte", int(e.scelta.sum()), "senza nome fra le scelte", int((e.scelta & (e.nome == "")).sum()), flush=True)

    s = e[e.scelta]
    for agg in ("raw", "all"):
        f = DATI / f"giornalieri_{agg}.csv.gz"
        gia = set(pd.read_csv(f, usecols=["ent"]).ent.unique()) if f.exists() else set()
        con_barre = DATI / f"chieste_{agg}.csv"
        if con_barre.exists():
            gia |= set(pd.read_csv(con_barre).ent)
        if f.exists() and set(s.ent) <= gia:
            continue
        s_agg = s[~s.ent.isin(gia)]
        lavori = []
        for asof, g in s_agg.groupby("asof"):
            mappa = dict(zip(g.simbolo, g.ent))
            lista = list(mappa)
            lavori += [(asof, lista[i:i + 25], mappa) for i in range(0, len(lista), 25)]

        def uno(l):
            asof, lista, mappa = l
            return [(mappa[r[0]], *r[1:]) for r in barre(lista, "1Day", agg, asof)]

        righe = in_parallelo(lavori, uno, f"giornalieri {agg}")
        d = pd.DataFrame(righe, columns=["ent"] + COL[1:])
        assert d["data"].max() <= FINE
        if f.exists():
            d = pd.concat([pd.read_csv(f), d], ignore_index=True)
        d.to_csv(f, index=False)
        pd.DataFrame({"ent": sorted(gia | set(s.ent))}).to_csv(con_barre, index=False)
        print("giornalieri", agg, len(d), d.ent.nunique(), flush=True)


if __name__ == "__main__":
    main()
