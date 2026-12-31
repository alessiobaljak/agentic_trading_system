"""Prova 269: i 500 titoli di ogni mese (azioni ordinarie americane, nome vecchio e nuovo una volta, una classe per società). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_269.finale"""
import collections
import json
import re

import pandas as pd

from stock.ricerca.prova_269.cik2 import schede
from stock.ricerca.prova_269.nomi_a_mano import NON_AZIONI
from stock.ricerca.prova_269.universo import P, nomi


def stesse_serie(g):
    """Coppie di simboli con chiusura e volume grezzi uguali in almeno il 90% dei giorni in comune (almeno 20)."""
    g = g.copy()
    g["c"] = g.c.round(4)
    uguali = collections.Counter()
    for _, x in g[g.duplicated(["g", "c", "v"], keep=False)].groupby(["g", "c", "v"]):
        s = sorted(x.sim)
        for i, a in enumerate(s):
            for b in s[i + 1:]:
                uguali[a, b] += 1
    date = {s: set(x.g) for s, x in g.groupby("sim")}
    return [(a, b) for (a, b), n in uguali.items() if n >= 20 and n >= 0.9 * len(date[a] & date[b])], date


def gruppi(coppie):
    padre = {}

    def radice(x):
        while padre.setdefault(x, x) != x:
            padre[x] = padre[padre[x]]
            x = padre[x]
        return x
    for a, b in coppie:
        padre[radice(a)] = radice(b)
    return {x: radice(x) for x in list(padre)}


def main():
    c = pd.read_parquet(P / "candidati_cik.parquet")
    c = c[c.posto <= 800].copy()
    g = pd.read_parquet(P / "grezze_candidati.parquet")
    g = g[g.sim.isin(set(c.sim))]
    S = schede()
    n = nomi()

    estere, ignote = set(), set()
    for k, x in S.items():
        m = x["moduli"]
        usa = sum(m.get(f, 0) for f in ("10-K", "10-K405", "10-KT"))
        fuori = m.get("20-F", 0) + m.get("40-F", 0)
        if fuori > usa:
            estere.add(k)
    lp = set(n.index[n.nome.str.contains(r"\bL\.\s?P\.|\bLP\b", regex=True)])
    coppie, date = stesse_serie(g)
    G = gruppi(coppie)
    # il simbolo che resta: la serie più lunga, poi quella che arriva più avanti, poi quella con nome nell'elenco
    principale = {}
    membri = collections.defaultdict(list)
    for s, r in G.items():
        membri[r].append(s)
    for r, v in membri.items():
        p = max(v, key=lambda s: (len(date[s]), max(date[s]), s in n.index))
        for s in v:
            principale[s] = p
    cik_di = c.dropna(subset=["cik"]).groupby("sim").cik.agg(lambda x: int(x.mode().iloc[0])).to_dict()

    def nome_base(s):
        if s not in n.index or not n.nome[s]:
            return None
        return re.sub(r"\s+(Class [A-Z]\b.*|Series [A-Z]\b.*|Common Stock.*|Common Shares.*)$", "", n.nome[s], flags=re.I).strip(" ,.").lower() or None

    scelti, scartati = [], collections.Counter()
    for mese, x in c.groupby("mese"):
        visti_cik, visti_serie, visti_nome, k = set(), set(), set(), 0
        for r in x.sort_values("dol3", ascending=False).itertuples():
            cik = None if pd.isna(r.cik) else int(r.cik)
            p = principale.get(r.sim, r.sim)
            if r.sim in NON_AZIONI:
                scartati["non azione"] += 1
                continue
            if r.sim in lp:
                scartati["accomandita"] += 1
                continue
            # grandi depositanti: la scheda «recente» non arriva ai bilanci di prima del 2025, si decidono a mano (banche canadesi ed europee)
            if cik in estere or r.sim in {"DB", "BN", "CM", "RY", "TD", "HSBC", "GG"}:
                scartati["estera"] += 1
                continue
            nb = nome_base(r.sim)
            if p in visti_serie:
                scartati["doppio nome"] += 1
                continue
            if (cik is not None and cik in visti_cik) or (nb and nb in visti_nome):
                scartati["seconda classe"] += 1
                continue
            visti_serie.add(p)
            visti_cik.add(cik)
            visti_nome.add(nb)
            scelti.append({"mese": mese, "sim": r.sim, "cik": cik, "posto": k + 1})
            k += 1
            if k == 500:
                break
    u = pd.DataFrame(scelti)
    u["cik"] = u.cik.astype("Int64")
    u.to_parquet(P / "universo.parquet")
    # i simboli da cui vengono i giudizi di ogni titolo scelto: sé stesso, i nomi uguali di serie, le altre classi della stessa società
    per_cik = collections.defaultdict(set)
    for s, k in cik_di.items():
        per_cik[k].add(s)
    alias = {}
    for s in u.sim.unique():
        a = {s}
        p = principale.get(s, s)
        a |= {t for t, q in principale.items() if q == p}
        if s in cik_di:
            a |= per_cik[cik_di[s]]
        alias[s] = sorted(a)
    (P / "alias.json").write_text(json.dumps(alias))
    usati = {int(k) for k in u.cik.dropna().unique()}
    senza_scheda = sorted(u[u.cik.isin([k for k in usati if k not in S])].sim.unique())
    senza_moduli = sorted(u[u.cik.isin([k for k in usati if k in S and not S[k]["moduli"]])].sim.unique())
    fine = g.groupby("sim").g.max()
    print("righe", len(u), "per mese min/max", u.groupby("mese").size().min(), u.groupby("mese").size().max(), "titoli diversi", u.sim.nunique(),
          "usciti", int((fine.reindex(u.sim.unique()) < "2024-12-01").sum()))
    print("scartati (righe-mese)", dict(scartati))
    print("senza numero SEC", u.cik.isna().sum(), sorted(u[u.cik.isna()].sim.unique())[:30])
    print("senza scheda", len(senza_scheda), " ".join(senza_scheda[:60]))
    print("scheda senza bilanci entro il 2024", len(senza_moduli), " ".join(senza_moduli[:80]))


if __name__ == "__main__":
    main()
