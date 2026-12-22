"""Prova 140: estensione 2025 - 11/12/2026 dell'elenco completo (metodo della prova 134) e barre dei titoli aggiunti.
Scrive solo in prova_140/dati_chiuso/. Uso: PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_140.scarica"""
import gzip
import itertools
import json
import re
import string

import pandas as pd
import requests

from stock.ricerca import chiuso_gruppo1 as cg, vault
from stock.ricerca import dati_comuni as dc
from stock.ricerca.prova_134 import scarica as sc, pulizia
from stock.ricerca.prova_140 import comune as co

D = co.QUI / "dati_chiuso"
D.mkdir(exist_ok=True)
sc.DATI, sc.FINE = D, "2026-12-11"           # solo in memoria: il caricatore della 134 scrive qui
INI_M = "2024-12-01"
ASOF_NOTI = ["", "2024-12-31", "2025-06-30", "2026-06-30"]


def mensili(nome, simboli, asof):
    f = D / f"mensili_{nome}.csv.gz"
    if f.exists():
        return
    n = 100 if nome.startswith("noti") else 200
    g = [simboli[i:i + n] for i in range(0, len(simboli), n)]
    righe = sc.in_parallelo(g, lambda x: sc.barre(x, "1Month", "raw", asof, inizio=INI_M), nome)
    pd.DataFrame(righe, columns=sc.COL).to_csv(f, index=False)
    print(nome, len(righe), flush=True)


def lista_simboli():
    ca = sc.azioni_societarie()
    s = set(pd.read_csv(co.P134 / "simboli.csv", keep_default_na=False).simbolo)
    s |= set(dc.elenco_titoli().simbolo)
    for v in ca.values():
        for x in v:
            s |= {x[k] for k in ("acquiree_symbol", "old_symbol", "new_symbol", "symbol", "source_symbol") if x.get(k)}
    return sorted(x for x in s if sc.SIMBOLO.fullmatch(x) and not re.search(r"\.(U|W|R)$", x))


def serie_ed_entita(nomi):
    """Come scarica.main della 134: serie (simbolo, asof), fuse se hanno almeno 3 mesi identici."""
    serie, chiave = {}, {}
    for f in sorted(D.glob("mensili_*.csv.gz")):
        asof = f.name.split(".")[0].split("_")[1]
        asof = "" if asof in ("noti-oggi", "tutti") else asof.replace("noti-", "")
        d = pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False, na_values={"vw": [""]})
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
        conta = {}
        for d_, c, v in zip(g["data"], g["c"], g["v"]):
            altro = chiave.setdefault((d_, c, v), k)
            if altro != k and v > 0:
                conta[altro] = conta.get(altro, 0) + 1
        for altro, n in conta.items():
            if n >= min(3, len(g), len(serie[altro])):
                padre[radice(k)] = radice(altro)
    gruppi = {}
    for k in serie:
        gruppi.setdefault(radice(k), []).append(k)
    righe = []
    for membri in gruppi.values():
        rap = max(membri, key=lambda k: (len(serie[k]), k[1] == "", k[1]))
        simb = sorted({k[0] for k in membri})
        nn = [n for s in simb for n in nomi.get(s, [])]
        utili = pd.concat([serie[k] for k in membri]).query("data < '2026-12-01'")
        righe.append({"simbolo": rap[0], "asof": rap[1], "alias": " ".join(simb), "max_dol_mese": utili["dol"].max() if len(utili) else 0.0,
                      "fondo": sc.esclusa(simb, nn), "nome": " | ".join(dict.fromkeys(n[2] for n in nn if n[2]))[:200],
                      "mesi_righe": utili.drop_duplicates("data")})
    return righe


def nome_da_alpaca(simbolo):
    r = requests.get(f"{dc.PAGINA_ALPACA}/{simbolo}", timeout=60)
    if r.status_code == 429:
        import time
        time.sleep(5)
        return nome_da_alpaca(simbolo)
    return (r.json().get("name") or "") if r.status_code == 200 else ""


def candidati():
    f = D / "entita.csv"
    if f.exists():
        return pd.read_csv(f, keep_default_na=False)
    nomi = sc.nomi_dei_simboli()
    o = co.mensili_vecchi("chiuso")
    o["m"] = o["ora"].dt.strftime("%Y-%m")
    o["dol"] = o["Volume"] * o["PrezzoMedio"].fillna(o["Close"])
    vecchi = {k: g for k, g in o[o["ora"] >= INI_M].groupby(["simbolo", "m"])[["Volume", "Close", "dol"]]}
    scelte, chiesti = [], {}
    for r in serie_ed_entita(nomi):
        if r["fondo"] or not r["max_dol_mese"] >= sc.SOGLIA_MESE:
            continue
        scoperto = False
        for x in r.pop("mesi_righe").itertuples():
            if x.dol < sc.SOGLIA_MESE:
                continue
            ok = False
            for s in r["alias"].split():
                g = vecchi.get((s, x.data[:7]))
                if g is not None:
                    q = g.iloc[0]
                    ok |= abs(x.dol / q.dol - 1) < 0.03 or abs(x.v / q.Volume - 1) < 0.02 or abs(x.c / q.Close - 1) < 0.005
            scoperto |= not ok
        if not scoperto:
            continue
        if not r["nome"]:
            s = r["simbolo"]
            chiesti[s] = chiesti.get(s) if s in chiesti else nome_da_alpaca(s)
            r["nome"] = chiesti[s]
            if r["nome"] and sc.esclusa([s], [("alpaca", "", r["nome"])]):
                continue
        scelte.append(r)
    e = pd.DataFrame(scelte)
    e["origine"] = "estensione"
    # le societa' aggiunte nello sviluppo che entrano nell'universo: servono per 2025-26 e per dire se sono ancora quotate
    b, s = co.aggiunti("sviluppo")
    u = co.universo("sviluppo", co.righe_mensili(s))
    ids = sorted(b.loc[b["col"].isin(set(u["simbolo"])), "ent"].unique())
    v = pd.read_csv(co.P134 / "entita.csv", keep_default_na=False).set_index("ent").loc[ids]
    dev = pd.DataFrame({"simbolo": v["simbolo"], "asof": v["asof"].where(v["asof"] != "", "2024-12-31"), "alias": v["alias"],
                        "max_dol_mese": v["max_dol_mese"], "fondo": False, "nome": v["nome"], "origine": "sviluppo", "ent134": ids})
    e = pd.concat([dev, e], ignore_index=True)
    e.insert(0, "ent", range(len(e)))
    e["scelta"] = True
    e.to_csv(f, index=False)
    return e


def giornalieri(e):
    for agg in ("raw", "all"):
        f = D / f"giornalieri_{agg}.csv.gz"
        if f.exists():
            continue
        lavori = []
        for asof, g in e.groupby("asof"):
            doppi = g.simbolo.duplicated()
            for gg in (g[~doppi], g[doppi]):
                mappa = dict(zip(gg.simbolo, gg.ent))
                lista = list(mappa)
                lavori += [(asof, lista[i:i + 25], mappa) for i in range(0, len(lista), 25)]

        def uno(l):
            asof, lista, mappa = l
            return [(mappa[r[0]], *r[1:]) for r in sc.barre(lista, "1Day", agg, asof)]

        d = pd.DataFrame(sc.in_parallelo(lavori, uno, f"giornalieri {agg}"), columns=["ent"] + sc.COL[1:])
        assert d["data"].max() <= sc.FINE
        d.to_csv(f, index=False)
        print("giornalieri", agg, len(d), d.ent.nunique(), "ultimo", d["data"].max(), flush=True)


def main():
    assert vault.aperta(13)                  # periodo gia' aperto per la 13: non si segna nulla
    noti = lista_simboli()
    for asof in ASOF_NOTI:
        mensili(f"noti-{asof or 'oggi'}", noti, asof)
    gia = set(noti)
    tutti = ["".join(p) for n in range(1, 5) for p in itertools.product(string.ascii_uppercase, repeat=n)]
    mensili("tutti", [s for s in tutti if s not in gia], "")
    e = candidati()
    print("candidati", len(e), e.origine.value_counts().to_dict(), flush=True)
    giornalieri(e)
    pulizia.QUI = co.QUI                     # la pulizia della 134, scritta solo in prova_140
    pulizia.main("dati_chiuso", "2026-12-11", "chiuso_")


if __name__ == "__main__":
    main()
