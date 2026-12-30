"""Prova 317, la «salienza» fra le monete. Regole: TRECENTODICIASSETTESIMA.md (con «Chiuso prima del calcolo»).

    python3 -m research.programma7.trecentodiciassettesima cancello    # solo conteggi
    python3 -m research.programma7.trecentodiciassettesima calcola     # tre varianti, ritardo di un'ora, riferimento
    python3 -m research.programma7.trecentodiciassettesima chiuso A    # solo con l'apertura scritta (punto 13)
"""
from __future__ import annotations

import json
import sys
from collections import Counter

import numpy as np
import pandas as pd

from research.programma6 import asticella as ast
from research.programma6 import seconda as sc
from research.programma6 import terza as te
from research.programma6.esclusi import ESCLUSI
from research.src import prove, vault

ID, PROVA = "trecentodiciassettesima", 317
RIS = sc.RADICE / "research" / "programma7" / f"risultati_{ID}"
VARIANTI = {"A": (7, 1), "B": (30, 1), "C": (30, 4)}            # giorni della finestra, ogni quanti lunedì
CAPITALE, TAKER, MONETE, THETA, DELTA = 1000.0, 0.0005, 100, 0.1, 0.7
GRANDI = {"BTCUSDT", "ETHUSDT", "SOLUSDT"}
MINIMI = {"BTCUSDT": 100.0, "ETHUSDT": 20.0}
FUORI = set(ESCLUSI) | {b + "USDT" for b in ("USDC", "BUSD", "TUSD", "FDUSD", "USDP")} | {"BTCDOMUSDT", "DEFIUSDT"}
GRIGLIA = sc.giorno(2021, 1, 4)
# tabella «Casi contati» delle regole: lunedì, mediana e minimo dell'universo
ATTESI = {2021: (52, 100, 76), 2022: (52, 100, 87), 2023: (52, 100, 100), 2024: (53, 100, 100)}


def anno(g: int) -> int:
    return int(sc.data(g)[:4])


class Dati:
    def __init__(self, pan, ore):
        self.ore_di = ore
        self.t0, self.nomi = int(pan["t0"]), list(pan["simboli"])
        self.O, self.H, self.L, self.C, self.V = (pan[k] for k in ("open", "high", "low", "close", "quote_volume"))
        self.F, self.stimato = pan["funding"], pan["funding_stimato"]
        self.T = len(self.C)
        self.al = self.t0 + self.T - 1                              # ultimo giorno (dall'epoca)
        self.Cff = pd.DataFrame(self.C).ffill().to_numpy()        # ultima chiusura nota
        self.base = [sc.simbolo_base(n, pan.get("rilanci"))[0] for n in self.nomi]
        vivo = np.nan_to_num(self.V) > 0
        self.ultimo = np.where(vivo.any(0), self.T - 1 - vivo[::-1].argmax(0), -1)
        self._ore, self._reg, self._uni = {}, {}, {}

    def universo(self, i: int) -> np.ndarray:
        """Le 100 monete per volume mediano dei 30 giorni fino a i-1, in ordine di volume."""
        if i not in self._uni:
            W = self.V[i - 30:i]
            J = np.array([j for j in np.flatnonzero((np.isfinite(W) & (W > 0)).all(0)) if self.base[j] not in FUORI], int)
            self._uni[i] = J[np.argsort(-np.median(W[:, J], 0), kind="stable")][:MONETE]
        return self._uni[i]

    def ora_apertura(self, j: int, ora: int) -> float:
        if j not in self._ore:
            o = self.ore_di(self.nomi[j])
            self._ore[j] = dict(zip(o.index.to_numpy(), o["open"].to_numpy(float))) if len(o) else {}
        return self._ore[j].get(ora, np.nan)

    def regolamenti(self, j: int, g: int) -> list:
        """(minuto, tasso) dei regolamenti del giorno di tenuta g; niente oltre l'ultimo giorno del pannello."""
        if j not in self._reg:
            a = sc._regolamenti(self.base[j], api=False)[0]
            m = a["ts"].to_numpy(np.int64) // 60_000
            tengo = m < (self.al + 1) * 1440
            d = {}
            for mm, x in sorted(zip(m[tengo].tolist(), a["tasso"].to_numpy(float)[tengo].tolist())):
                d.setdefault((mm - 1) // 1440, []).append((mm, x))
            self._reg[j] = d
        return self._reg[j].get(g, [])


def salienza(D: Dati, i: int, S: int, riferimento: bool):
    """Le monete valide dell'universo del lunedì i e il loro valore (ST, o il rendimento semplice per il riferimento)."""
    J = D.universo(i)
    P = D.C[i - S - 1:i][:, J]
    with np.errstate(all="ignore"):
        r = P[1:] / P[:-1] - 1                                      # S righe (giorni i-S .. i-1)
        m = np.nanmean(r, axis=1)                                   # punto 1: tutte le monete dell'universo con il rendimento
    valide = np.flatnonzero(np.isfinite(P).all(0))                  # l'ordine resta quello del volume
    if riferimento:
        return J[valide], P[-1, valide] / P[0, valide] - 1
    out = np.empty(len(valide))
    giorno = np.arange(S)
    for n, k in enumerate(valide):
        x = r[:, k]
        sig = np.abs(x - m) / (np.abs(x) + np.abs(m) + THETA)
        ordine = np.lexsort((-giorno, -sig))                        # più saliente per primo; a parità il più recente
        posto = np.empty(S)
        posto[ordine] = np.arange(1, S + 1)
        w = DELTA ** posto
        w /= w.mean()
        out[n] = (w * x).mean() - x.mean()
    return J[valide], out


def scegli(D: Dati, i: int, S: int, riferimento: bool) -> dict:
    J, v = salienza(D, i, S, riferimento)
    q = len(J) // 5
    pos = np.arange(len(J))                                         # posizione nel volume: rompe le parità
    basso, alto = np.lexsort((pos, v))[:q], np.lexsort((pos, -v))[:q]
    assert not set(basso) & set(alto)
    return {"q": q, "validi": len(J), "lati": {**{int(J[k]): 1 for k in basso}, **{int(J[k]): -1 for k in alto}}}


def simula(D: Dati, variante: str, dal: int, ritardo: bool = False, riferimento: bool = False) -> dict:
    S, ogni = VARIANTI[variante]
    E = picco = CAPITALE
    q, mark, aperte = {}, {}, {}                                    # quantità, ultimo prezzo di valutazione, operazione in corso
    ops, giorni, conta = [], [], Counter()
    discesa_peggiore = 0.0
    oggi = Counter()

    def segna(j, voce, x):
        oggi[voce] += x
        oggi["long" if q[j] > 0 else "short"] += x
        aperte[j][voce] += x

    def valuta(j, prezzo):
        if np.isfinite(prezzo):
            segna(j, "lordo", q[j] * (prezzo - mark[j]))
            mark[j] = prezzo

    def paga(j, prezzo, tasso):
        segna(j, "funding", -q[j] * prezzo * tasso)

    def chiudi(j, prezzo, quando, tipo, giorno):
        spesa = abs(q[j]) * prezzo * costo(j)
        segna(j, "spese", -spesa)
        o = aperte.pop(j)
        netto = o["lordo"] + o["spese"] + o["funding"]
        ops.append(dict(sym=D.nomi[j], lato=o["lato"], entrata=o["entrata"], uscita=quando, giorno_uscita=giorno, tipo=tipo, valore=o["valore"],
                        usdt_netto=netto, usdt_lordo=o["lordo"], usdt_spese=-o["spese"], usdt_funding=o["funding"],
                        netto=netto / o["valore"]))
        del q[j], mark[j]

    def costo(j):
        return TAKER + (0.0001 if D.base[j] in GRANDI else 0.0002)

    def apri(j, qta, prezzo, quando):
        q[j], mark[j] = qta, prezzo
        aperte[j] = dict(lato="comprato" if qta > 0 else "venduto", entrata=quando, valore=abs(qta) * prezzo,
                         lordo=0.0, spese=0.0, funding=0.0)
        segna(j, "spese", -abs(qta) * prezzo * costo(j))

    def funding_del_giorno(j, i, dopo=None, fino=None):
        """I regolamenti del giorno di tenuta i per la posizione che c'è adesso (dopo/fino: minuti esclusi e compresi)."""
        g = D.t0 + i
        if not np.nan_to_num(D.V[i, j]) > 0:                        # sospesa: niente funding
            return
        reg = D.regolamenti(j, g)
        if not reg:
            if D.stimato[i, j] and fino is None and D.F[i, j] != 0:
                conta["funding stimato (giorni-moneta)"] += 1
                paga(j, D.Cff[i - 1, j], D.F[i, j])
            return
        for minuto, tasso in reg:
            if (dopo is not None and minuto <= dopo) or (fino is not None and minuto > fino):
                continue
            prezzo = D.ora_apertura(j, minuto // 60)
            if not np.isfinite(prezzo):
                conta["regolamento senza ora (ultima chiusura)"] += 1
                prezzo = D.Cff[i - 1, j]
            paga(j, prezzo, tasso)
            conta["regolamenti"] += 1

    i0 = dal - D.t0
    for i in range(i0, D.T):
        g = D.t0 + i
        oggi = Counter()
        inizio = E
        ribilancio = (g - GRIGLIA) % 7 == 0 and ((g - GRIGLIA) // 7) % ogni == 0
        tardi = set()                                               # monete che hanno già pagato i regolamenti di oggi fino alle 01
        if ribilancio:
            scelta = scegli(D, i, S, riferimento)
            conta["ribilanci"] += 1
            conta["ribilanci con meno di 100 valide"] += scelta["validi"] < 100
            conta["posti previsti"] += 2 * scelta["q"]
            lati = scelta["lati"]
            prezzi = {}
            for j in sorted(set(q) | set(lati)):
                if not (np.isfinite(D.O[i, j]) and np.nan_to_num(D.V[i, j]) > 0):
                    conta["lunedì senza apertura o volume"] += 1
                    continue
                prezzo = D.O[i, j]
                if ritardo:
                    p1 = D.ora_apertura(j, g * 24 + 1)
                    if np.isfinite(p1):
                        prezzo = p1
                    else:
                        conta["ora 01 mancante (apertura del giorno)"] += 1
                prezzi[j] = float(prezzo)
            for j in list(q):
                if j in prezzi:
                    if ritardo:                                     # il funding fino alle 01 resta alla posizione vecchia
                        funding_del_giorno(j, i, fino=g * 1440 + 60)
                        tardi.add(j)
                    valuta(j, prezzi[j])
            capitale = E + oggi["lordo"] + oggi["funding"]          # prima delle spese del giorno
            quando = g + (1 / 24 if ritardo else 0)
            # prima riduzioni e chiusure, poi aperture (a parità di prezzo l'ordine non cambia il risultato)
            for j, prezzo in prezzi.items():
                obiettivo = lati.get(j, 0) * 0.5 * capitale / scelta["q"] / prezzo
                minimo = MINIMI.get(D.base[j], 5.0)
                ora = q.get(j, 0.0)
                if ora and (obiettivo == 0 or np.sign(obiettivo) != np.sign(ora)):
                    chiudi(j, prezzo, quando, "cambio di lato" if obiettivo else "rotazione", g)
                    ora = 0.0
                if obiettivo == 0:
                    continue
                if abs(obiettivo - ora) * prezzo < minimo:
                    conta[f"sotto il minimo: {'apertura' if not ora else 'ritocco'}"] += 1
                    if not ora:
                        conta[f"apertura non fatta {D.nomi[j]}" if D.base[j] in MINIMI else "apertura non fatta altre"] += 1
                    continue
                if not ora:
                    apri(j, obiettivo, prezzo, quando)
                else:
                    segna(j, "spese", -abs(obiettivo - ora) * prezzo * costo(j))
                    aperte[j]["valore"] = max(aperte[j]["valore"], abs(obiettivo) * prezzo)
                    q[j] = obiettivo
            conta["posti vuoti"] += 2 * scelta["q"] - sum(1 for j, lato in lati.items() if q.get(j, 0) * lato > 0)
        # conto ai prezzi peggiori del giorno
        ora_E = E + oggi["lordo"] + oggi["spese"] + oggi["funding"]
        giu = 0.0
        for j, x in q.items():
            p = D.L[i, j] if x > 0 else D.H[i, j]
            if np.isfinite(p):
                giu += x * (p - mark[j])
        discesa_peggiore = min(discesa_peggiore, (ora_E + giu) / picco - 1)
        lungo = sum(abs(x) * mark[j] for j, x in q.items() if x > 0)
        corto = sum(abs(x) * mark[j] for j, x in q.items() if x < 0)
        conta_pos = len(q)
        # funding del giorno (compreso quello della mezzanotte che lo chiude), chiusura e valutazione
        for j in list(q):
            entrata_tardi = ritardo and aperte[j]["entrata"] > g    # aperta oggi alle 01: paga solo dopo
            funding_del_giorno(j, i, dopo=g * 1440 + 60 if (j in tardi or entrata_tardi) else None)
            valuta(j, D.C[i, j])
            if i == D.T - 1 or D.ultimo[j] <= i:
                conta["moneta finita" if i < D.T - 1 else "chiusura finale"] += 1
                chiudi(j, mark[j], g + 1, "moneta finita" if i < D.T - 1 else "chiusura finale", g)
        E = inizio + oggi["lordo"] + oggi["spese"] + oggi["funding"]
        assert E > 0
        picco = max(picco, E)
        discesa_peggiore = min(discesa_peggiore, E / picco - 1)
        giorni.append(dict(giorno=g, netto=E / inizio - 1, lordo=oggi["lordo"] / inizio, spese=-oggi["spese"] / inizio,
                           funding=oggi["funding"] / inizio, long=oggi["long"] / inizio, short=oggi["short"] / inizio,
                           posizioni=conta_pos, lungo=lungo / inizio, corto=corto / inizio, saldo=E))
    d = pd.DataFrame(giorni).set_index("giorno")
    ultima = GRIGLIA + (D.al - 6 - GRIGLIA) // 7 * 7                 # ultimo lunedì di una settimana intera
    primo = GRIGLIA + (dal - GRIGLIA + 6) // 7 * 7
    w = d[(d.index >= primo) & (d.index < ultima + 7)]
    k = primo + (w.index - primo) // 7 * 7
    sett = pd.DataFrame({"netto": (1 + w.netto).groupby(k).prod() - 1, **{c: w[c].groupby(k).sum() for c in ("lordo", "spese", "funding")}})
    sett.index.name = "lunedi"
    return dict(d=d, w=sett, ops=pd.DataFrame(ops), conta=conta, discesa_peggiore=discesa_peggiore)


def riassunto_ops(o: pd.DataFrame) -> dict:
    if not len(o):
        return {"operazioni": 0}
    v, p = o[o.netto > 0], o[o.netto <= 0]
    return dict(operazioni=int(len(o)), durata_media_giorni=float((o.uscita - o.entrata).mean()), quota_vinte=float(len(v) / len(o)),
                vincita_media=float(v.netto.mean()) if len(v) else 0.0, perdita_media=float(p.netto.mean()) if len(p) else 0.0,
                uscite={k: int(n) for k, n in o.tipo.value_counts().items()})


def misure(R: dict) -> dict:
    d, w, o = R["d"], R["w"], R["ops"]
    eq = np.r_[1.0, np.cumprod(1 + d.netto.to_numpy())]
    ag = d.index.map(anno)
    anno_o = o.giorno_uscita.map(anno)
    per_anno = {}
    for a in sorted(set(ag)):
        g = d[ag == a]
        per_anno[int(a)] = dict(netto_composto=float((1 + g.netto).prod() - 1), netto_esame=ast.per_anno(w.netto).get(int(a)),
                                **{c: float(g[c].sum()) for c in ("netto", "lordo", "spese", "funding", "long", "short")},
                                **riassunto_ops(o[anno_o == a]))
    peggiori = o.nsmallest(5, "usdt_netto")
    fine = d[d.index > int(w.index[-1]) + 6]
    return dict(totale=riassunto_ops(o), anni=per_anno, settimane=te.numeri_settimana(w.netto), saldo_finale=float(d.saldo.iloc[-1]),
                netto_composto=float(eq[-1] - 1), discesa=float((eq / np.maximum.accumulate(eq) - 1).min()),
                discesa_prezzi_peggiori=float(R["discesa_peggiore"]),
                giorni_dopo_la_serie={sc.data(int(g)): float(x) for g, x in fine.netto.items()},
                giornate_peggiori={sc.data(int(g)): float(x) for g, x in d.netto.nsmallest(10).items()},
                operazioni_peggiori=[dict(sym=r.sym, lato=r.lato, entrata=sc.data(int(r.entrata)), uscita=sc.data(int(r.giorno_uscita)),
                                          usdt=float(r.usdt_netto), sulla_posizione=float(r.netto)) for r in peggiori.itertuples()],
                posizioni_massime=int(d.posizioni.max()), lato_lungo_medio=float(d.lungo[d.posizioni > 0].mean()),
                lato_corto_medio=float(d.corto[d.posizioni > 0].mean()), conta={k: int(v) for k, v in R["conta"].items()})


def cancello(D: Dati) -> dict:
    lun = list(range(GRIGLIA, D.al + 1, 7))
    n = {}
    for g in lun:
        n.setdefault(anno(g), []).append(len(D.universo(g - D.t0)))
    out = dict(lunedi=len(lun), anni={a: (len(v), int(np.median(v)), int(min(v))) for a, v in n.items()})
    out["passa"] = len(lun) == 209 and all(abs(x / y - 1) <= 0.01 for a, att in ATTESI.items() for x, y in zip(out["anni"][a], att))
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "cancello.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


def calcola(D: Dati):
    if not cancello(D)["passa"]:
        raise SystemExit("il cancello non passa")
    dal = sc.giorno(2021, 1, 1)
    f = RIS / "misure.json"                                         # un giro interrotto riprende dalle varianti già salvate
    tutto = json.loads(f.read_text()) if f.exists() else {}
    for var in [v for v in VARIANTI if v not in tutto]:
        r = {}
        for nome, kw in (("base", {}), ("ritardo", {"ritardo": True}), ("riferimento", {"riferimento": True})):
            R = simula(D, var, dal, **kw)
            r[nome] = misure(R)
            vault.controlla_serie(R["w"].netto, "settimane")
            vault.controlla_serie(R["d"].netto, "giorni")
            coda = "" if nome == "base" else f"_{nome}"
            R["w"].to_csv(RIS / f"settimane_{var}{coda}.csv.gz")
            R["d"].to_csv(RIS / f"giorni_{var}{coda}.csv.gz")
            if nome == "base":
                R["ops"].set_index("giorno_uscita").to_csv(RIS / f"operazioni_{var}.csv.gz")    # prima colonna: giorno (lo legge test_vault)
                n = f"p317_{var}"                                   # si legge SOLO il verdetto in vigore
                r["esame"] = ast.esame({n: R["w"].netto}, [n])["candidate"][n]["in_vigore"]
            print(var, nome, "fatto", flush=True)
        tutto[var] = r
        (RIS / "misure.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=float) + "\n")
    registra(tutto)


def registra(tutto: dict):
    f = prove.CARTELLA / f"{ID}.csv"
    gia = set(pd.read_csv(f).id_variante) if f.exists() else set()
    for var, r in tutto.items():
        if var in gia:
            continue
        b, es = r["base"], r["esame"]
        S, ogni = VARIANTI[var]
        prove.registra(ID, var, dict(finestra_giorni=S, ogni_lunedi=ogni, theta=THETA, delta=DELTA, monete=MONETE, quota_per_lato=0.5,
                                     dal="2021-01-01", al="2024-12-31"),
                       "1d", b["totale"]["operazioni"],
                       dict(netto_composto=b["netto_composto"], netto_annuo=b["settimane"]["annuo"], sharpe=b["settimane"]["sharpe"],
                            discesa=b["discesa"], esame=es),
                       "PROMETTENTE" if es.get("esito") == "PROMETTENTE" else "NON PROMETTENTE",
                       note="prova 317; codice non ancora committato al momento del calcolo", seme=0)


def chiuso(var: str):
    """Punto 13: stesso codice, conto nuovo dal primo lunedì del 2025. `pannello_aperto` rifiuta senza l'apertura scritta."""
    D = Dati(vault.pannello_aperto(PROVA), lambda s: vault.ore_aperte(PROVA, s))
    R = simula(D, var, sc.giorno(2025, 1, 6))
    RIS.mkdir(parents=True, exist_ok=True)
    R["w"].to_csv(RIS / f"vault_settimane_{var}.csv.gz")
    R["d"].to_csv(RIS / f"vault_giorni_{var}.csv.gz")
    (RIS / f"vault_misure_{var}.json").write_text(json.dumps(misure(R), indent=1, ensure_ascii=False, default=float) + "\n")


if __name__ == "__main__":
    if sys.argv[1] == "chiuso":
        chiuso(sys.argv[2])
    else:
        D = Dati(vault.pannello_sviluppo(), vault.ore_sviluppo)
        if sys.argv[1] == "cancello":
            print(cancello(D))
        else:
            calcola(D)
