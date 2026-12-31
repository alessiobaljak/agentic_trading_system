"""Prova 344 (idea 398): il valore «di prospettiva» su 52 settimane. Regole: TRECENTOQUARANTAQUATTRESIMA.md.

    python3 -m research.programma7.trecentoquarantaquattresima prove       # controlli su dati inventati
    python3 -m research.programma7.trecentoquarantaquattresima cancello    # solo conteggi e correlazione per rango
    python3 -m research.programma7.trecentoquarantaquattresima calcola     # tre varianti (solo se i cancelli passano)
    python3 -m research.programma7.trecentoquarantaquattresima vecchi      # controllo 2018-2020 a pronti (solo A)
    python3 -m research.programma7.trecentoquarantaquattresima chiuso A    # solo con l'apertura scritta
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
from research.programma6.trentesima import STABILI
from research.programma7 import pannello_pieno
from research.programma7 import trecentodiciassettesima as s317
from research.src import prove, vault

ID, PROVA, SEME = "trecentoquarantaquattresima", 344, 344
RIS = sc.RADICE / "research" / "programma7" / f"risultati_{ID}"
FILTRI = json.loads((RIS.parent / "risultati_ottantaseiesima" / "filtri_binance_2026-11-06.json").read_text())["vero"]
CAPITALE, TAKER, MONETE, TETTO, MIN_AMMESSE, BTC = 1000.0, 0.0005, 100, 0.10, 20, "BTCUSDT"
SETTIMANE, MIN_SETTIMANE = 52, 26
G_GUADAGNI, G_PERDITE = 0.61, 0.69
VARIANTI = ("A", "B", "C")
FUORI = set(ESCLUSI) | {b + "USDT" for b in STABILI} | {"USTUSDT", "BTCDOMUSDT", "DEFIUSDT"}
GRIGLIA = sc.giorno(2021, 1, 4)
ULTIMO_LUNEDI = sc.giorno(2024, 12, 23)


def anno(g: int) -> int:
    return int(sc.data(g)[:4])


# ---------------------------------------------------------------- segnale
def peso(p, g):
    return p ** g / (p ** g + (1 - p) ** g) ** (1.0 / g)


def valore_tk(x: np.ndarray) -> float:
    n, tot = len(x), 0.0
    for lato, g, molt in ((np.sort(x[x >= 0])[::-1], G_GUADAGNI, 1.0), (np.sort(x[x < 0]), G_PERDITE, -2.25)):
        if len(lato):
            pi = np.diff(peso(np.arange(len(lato) + 1) / n, g))
            tot += float((pi * molt * np.abs(lato) ** 0.88).sum())
    return tot


class Dati(s317.Dati):
    """Del motore della 317 si riusano lettura delle ore e dei regolamenti; l'universo e il segnale sono di questa prova."""

    def __init__(self, pan, ore, con_funding=True):
        super().__init__(pan, ore)
        self.con_funding = con_funding
        fuori = FUORI | set(pan.get("non_monete") or {})
        self.ammissibile = np.array([b not in fuori for b in self.base])
        self._seg = {}

    def regolamenti(self, j, g):
        return super().regolamenti(j, g) if self.con_funding else []

    def settimanali(self, i: int, J: np.ndarray) -> np.ndarray:
        """Rendimenti settimanali grezzi (52 righe, la più recente per prima); NaN dove manca una delle due chiusure."""
        R = np.full((SETTIMANE, len(J)), np.nan)
        for k in range(SETTIMANE):
            a, b = i - 8 - 7 * k, i - 1 - 7 * k                      # domeniche
            if a < 0:
                break
            with np.errstate(all="ignore"):
                R[k] = self.C[b, J] / self.C[a, J] - 1
        return R

    def segnale(self, i: int):
        """(monete ammesse in ordine di volume, TK, rendimenti grezzi) del lunedì di indice i: solo dati fino a i-1."""
        if i not in self._seg:
            J, R = np.array([], int), np.zeros((SETTIMANE, 0))
            if i >= 30:
                W = self.V[i - 30:i]
                J = np.flatnonzero((np.isfinite(W) & (W > 0)).all(0) & self.ammissibile)
                J = J[np.argsort(-W[:, J].mean(0), kind="stable")][:MONETE]
                R = self.settimanali(i, J)
                ok = np.isfinite(R).sum(0) >= MIN_SETTIMANE
                J, R = J[ok], R[:, ok]
            if len(J):
                righe = np.isfinite(R).any(1)
                m = np.full(SETTIMANE, np.nan)
                m[righe] = np.nanmean(R[righe], axis=1)             # media a pesi uguali fra le ammesse di questo lunedì
                X = R - m[:, None]
                tk = np.array([valore_tk(X[np.isfinite(X[:, n]), n]) for n in range(len(J))])
            else:
                tk = np.array([])
            self._seg[i] = (J, tk, R)
        return self._seg[i]

    def quinti(self, i: int):
        """(quinto con TK più basso, quinto più alto, q); vuoto sotto le 20 ammesse. A parità vince il volume."""
        J, tk, _ = self.segnale(i)
        if len(J) < MIN_AMMESSE:
            return [], [], 0
        q, pos = len(J) // 5, np.arange(len(J))
        return [int(j) for j in J[np.lexsort((pos, tk))[:q]]], [int(j) for j in J[np.lexsort((pos, -tk))[:q]]], q


def pesi(D: Dati, i: int, variante: str) -> dict:
    """Pesi voluti (quota del capitale, col segno) del lunedì i. In C la copertura in Bitcoin si aggiunge dopo gli ordini."""
    def uno(k):
        basso, alto, q = D.quinti(k)
        if not q:
            return {}
        if variante == "C":
            return {j: -0.5 / q for j in alto if D.nomi[j] != BTC}
        return {**{j: 0.5 / q for j in basso}, **{j: -0.5 / q for j in alto}}

    if variante == "B":
        w = Counter()
        for k in range(4):                                          # i 4 gruppi sfalsati, ognuno un quarto
            for j, x in uno(i - 7 * k).items():
                w[j] += x / 4
        w = {j: x for j, x in w.items() if abs(x) > 1e-12}
    else:
        w = uno(i)
    return {j: float(np.clip(x, -TETTO, TETTO)) for j, x in w.items()}


def filtro(nome: str, prezzo: float):
    f = FILTRI.get(nome)
    if not f:
        return 0.0, 5.0, False
    passo = f["passo_a_mercato"] or f["passo"]
    return passo, max(f["valore_minimo"], f["quantita_minima_a_mercato"] * prezzo), True


# ---------------------------------------------------------------- conto
def simula(D: Dati, variante: str, primo_lunedi: int, ultimo_lunedi: int) -> dict:
    """Conto giornaliero da 1.000 USDT, dal primo lunedì alla domenica dell'ultimo (lì si chiude tutto)."""
    E = picco = CAPITALE
    q, mark, aperte = {}, {}, {}
    ops, giorni, conta = [], [], Counter()
    peggiore = 0.0
    oggi = Counter()
    jb = D.nomi.index(BTC)

    def segna(j, voce, x):
        oggi[voce] += x
        oggi["long" if q[j] > 0 else "short"] += x
        aperte[j][voce] += x

    def valuta(j, prezzo):
        if np.isfinite(prezzo):
            segna(j, "lordo", q[j] * (prezzo - mark[j]))
            mark[j] = prezzo

    def costo(j):
        return TAKER + (0.0001 if D.base[j] in s317.GRANDI else 0.0002)

    def spesa(j, valore):
        segna(j, "spese", -valore * costo(j))
        oggi["scambiato"] += valore

    def chiudi(j, prezzo, quando, tipo, giorno):
        spesa(j, abs(q[j]) * prezzo)
        o = aperte.pop(j)
        netto = o["lordo"] + o["spese"] + o["funding"]
        ops.append(dict(sym=D.nomi[j], lato=o["lato"], entrata=o["entrata"], uscita=quando, giorno_uscita=giorno, tipo=tipo,
                        valore=o["valore"], usdt_netto=netto, usdt_lordo=o["lordo"], usdt_spese=-o["spese"],
                        usdt_funding=o["funding"], netto=netto / o["valore"]))
        del q[j], mark[j]

    def ordina(j, valore, prezzo, g):
        """Porta la moneta j al valore voluto (col segno): arrotonda in giù al passo, salta sotto il minimo, chiude sempre."""
        passo, minimo, noto = filtro(D.base[j], prezzo)
        qta = valore / prezzo
        if passo:
            qta = np.sign(qta) * np.floor(abs(qta) / passo + 1e-9) * passo
        ora = q.get(j, 0.0)
        if ora and (qta == 0 or np.sign(qta) != np.sign(ora)):
            chiudi(j, prezzo, g, "cambio di lato" if qta else "rotazione", g)
            ora = 0.0
        if valore == 0:
            return
        if qta == 0 or abs(qta - ora) * prezzo < minimo:
            if qta != ora or qta == 0:
                conta["sotto il minimo: " + ("ritocco" if ora else "apertura")] += 1
                if not ora and D.base[j] == BTC:
                    conta["sotto il minimo: apertura Bitcoin"] += 1
            return
        conta["ordini senza filtri (minimo 5)"] += not noto
        if not ora:
            q[j], mark[j] = qta, prezzo
            aperte[j] = dict(lato="comprato" if qta > 0 else "venduto", entrata=g, valore=abs(qta) * prezzo,
                             lordo=0.0, spese=0.0, funding=0.0)
            spesa(j, abs(qta) * prezzo)
        else:
            spesa(j, abs(qta - ora) * prezzo)
            aperte[j]["valore"] = max(aperte[j]["valore"], abs(qta) * prezzo)
            q[j] = qta

    def funding_del_giorno(j, i):
        g = D.t0 + i
        if not np.nan_to_num(D.V[i, j]) > 0:
            return
        reg = D.regolamenti(j, g)
        if not reg:
            if D.stimato[i, j] and D.F[i, j] != 0:
                conta["funding stimato (giorni-moneta)"] += 1
                segna(j, "funding", -q[j] * D.Cff[i - 1, j] * D.F[i, j])
            return
        for minuto, tasso in reg:
            prezzo = D.ora_apertura(j, minuto // 60)
            if not np.isfinite(prezzo):
                conta["regolamento senza ora (ultima chiusura)"] += 1
                prezzo = D.Cff[i - 1, j]
            segna(j, "funding", -q[j] * prezzo * tasso)
            conta["regolamenti"] += 1

    fine = ultimo_lunedi + 6 - D.t0
    assert fine < D.T
    for i in range(primo_lunedi - D.t0, fine + 1):
        g = D.t0 + i
        oggi = Counter()
        inizio = E
        if (g - primo_lunedi) % 7 == 0:
            w = pesi(D, i, variante)
            ammesse = len(D.segnale(i)[0])
            conta["lunedì"] += 1
            conta["lunedì sotto 20 ammesse"] += ammesse < MIN_AMMESSE
            aperto = {j for j in set(q) | set(w) | ({jb} if variante == "C" else set())
                      if np.isfinite(D.O[i, j]) and np.nan_to_num(D.V[i, j]) > 0}
            conta["lunedì senza apertura o volume (monete)"] += len((set(q) | set(w)) - aperto)
            for j in sorted(q):
                if j in aperto:
                    valuta(j, float(D.O[i, j]))
            capitale = E + oggi["lordo"] + oggi["funding"]
            for j in sorted(aperto):
                if not (variante == "C" and j == jb):
                    ordina(j, w.get(j, 0.0) * capitale, float(D.O[i, j]), g)
            if variante == "C" and jb in aperto:                    # copertura: quanto è davvero venduto
                corto = sum(-x * mark[j] for j, x in q.items() if j != jb and x < 0)
                ordina(jb, float(corto), float(D.O[i, jb]), g)
        giu = 0.0
        for j, x in q.items():
            p = D.L[i, j] if x > 0 else D.H[i, j]
            if np.isfinite(p):
                giu += x * (p - mark[j])
        peggiore = min(peggiore, (E + oggi["lordo"] + oggi["spese"] + oggi["funding"] + giu) / picco - 1)
        lungo = sum(x * mark[j] for j, x in q.items() if x > 0)
        corto = sum(-x * mark[j] for j, x in q.items() if x < 0)
        posizioni = len(q)
        for j in sorted(q):
            funding_del_giorno(j, i)
            valuta(j, D.C[i, j])
            if i == fine or D.ultimo[j] <= i:
                tipo = "chiusura finale" if i == fine else "moneta finita"
                conta[tipo] += 1
                chiudi(j, mark[j], g + 1, tipo, g)
        E = inizio + oggi["lordo"] + oggi["spese"] + oggi["funding"]
        assert E > 0
        picco = max(picco, E)
        peggiore = min(peggiore, E / picco - 1)
        giorni.append(dict(giorno=g, netto=E / inizio - 1, **{c: oggi[c] / inizio for c in ("lordo", "funding", "long", "short")},
                           spese=-oggi["spese"] / inizio, ricambio=oggi["scambiato"] / inizio, posizioni=posizioni,
                           lungo=lungo / inizio, corto=corto / inizio, saldo=E))
    d = pd.DataFrame(giorni).set_index("giorno")
    k = primo_lunedi + (d.index - primo_lunedi) // 7 * 7
    sett = pd.DataFrame({"netto": (1 + d.netto).groupby(k).prod() - 1,
                         **{c: d[c].groupby(k).sum() for c in ("lordo", "spese", "funding", "long", "short", "ricambio")}})
    sett.index.name = "lunedi"
    return dict(d=d, w=sett, ops=pd.DataFrame(ops), conta=conta, discesa_peggiore=peggiore)


def misure(R: dict) -> dict:
    d, w, o = R["d"], R["w"], R["ops"]
    eq = np.r_[1.0, np.cumprod(1 + d.netto.to_numpy())]
    ag = w.index.map(anno)
    anni = {}
    for a in sorted(set(ag)):
        x = w[ag == a]
        oo = o[o.giorno_uscita.map(anno) == a] if len(o) else o
        anni[int(a)] = dict(netto_somma=float(x.netto.sum()), netto_composto=float((1 + x.netto).prod() - 1),
                            netto_esame=ast.per_anno(w.netto).get(int(a)), settimane=int(len(x)),
                            ricambio_medio=float(x.ricambio.mean()),
                            **{c: float(x[c].sum()) for c in ("lordo", "spese", "funding", "long", "short")},
                            **s317.riassunto_ops(oo))
    return dict(totale=s317.riassunto_ops(o), anni=anni, settimane=te.numeri_settimana(w.netto), saldo_finale=float(d.saldo.iloc[-1]),
                netto_composto=float(eq[-1] - 1), discesa=float((eq / np.maximum.accumulate(eq) - 1).min()),
                discesa_prezzi_peggiori=float(R["discesa_peggiore"]), ricambio_medio=float(w.ricambio.mean()),
                lato_lungo_medio=float(d.lungo.mean()), lato_corto_medio=float(d.corto.mean()),
                posizioni_massime=int(d.posizioni.max()),
                operazioni_peggiori=[] if not len(o) else [
                    dict(sym=r.sym, lato=r.lato, entrata=sc.data(int(r.entrata)), uscita=sc.data(int(r.giorno_uscita)),
                         usdt=float(r.usdt_netto)) for r in o.nsmallest(5, "usdt_netto").itertuples()],
                conta={k: int(v) for k, v in R["conta"].items()})


# ---------------------------------------------------------------- cancelli (nessun rendimento della strategia)
def rango(a, b) -> float:
    return float(np.corrcoef(pd.Series(a).rank(), pd.Series(b).rank())[0, 1])


def correlazioni(D: Dati, lunedi) -> pd.DataFrame:
    """Per lunedì: correlazione per rango fra TK e il rendimento delle stesse settimane. Decide «composto» (prodotto di 1+r, meno 1);
    «somma» si scrive accanto, informa soltanto."""
    righe = []
    for g in lunedi:
        J, tk, R = D.segnale(int(g) - D.t0)
        if len(J) >= MIN_AMMESSE:
            righe.append(dict(lunedi=int(g), composto=rango(tk, np.nanprod(1 + R, axis=0) - 1), somma=rango(tk, np.nansum(R, axis=0))))
    return pd.DataFrame(righe).set_index("lunedi")


def cancello(D: Dati) -> dict:
    lun = np.arange(GRIGLIA, ULTIMO_LUNEDI + 1, 7)
    n = pd.Series({int(g): len(D.segnale(int(g) - D.t0)[0]) for g in lun})
    anni = {int(a): dict(lunedi=int(len(x)), con_20=int((x >= MIN_AMMESSE).sum()), minimo=int(x.min()), mediana=float(x.median()),
                         massimo=int(x.max())) for a, x in n.groupby(n.index.map(anno))}
    c = correlazioni(D, lun)
    cor = {k: dict(mediana=float(c[k].median()), mediana_assoluta=float(c[k].abs().median()), minimo=float(c[k].min()),
                   massimo=float(c[k].max()), per_anno={int(a): float(x.median()) for a, x in c[k].groupby(c.index.map(anno))})
           for k in c.columns}
    out = dict(ultimo_giorno=sc.data(D.al), lunedi=int(len(lun)), anni=anni, correlazione=cor,
               cancello_conteggi=bool(all(x["con_20"] >= 45 for x in anni.values()) and D.al <= vault.GIORNO_FINE),
               cancello_correlazione=bool(cor["composto"]["mediana_assoluta"] <= 0.90))
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "cancello.json").write_text(json.dumps(out, indent=1) + "\n")
    return out


# ---------------------------------------------------------------- calcolo
def salva(R: dict, nome: str, prefisso: str = ""):
    R["w"].to_csv(RIS / f"{prefisso}settimane_{nome}.csv.gz")
    R["d"].to_csv(RIS / f"{prefisso}giorni_{nome}.csv.gz")
    if len(R["ops"]):
        R["ops"].set_index("giorno_uscita").to_csv(RIS / f"{prefisso}operazioni_{nome}.csv.gz")


def descrittive(D: Dati, lunedi) -> dict:
    out = []
    for g in lunedi:
        i = int(g) - D.t0
        J, tk, _ = D.segnale(i)
        if len(J) >= MIN_AMMESSE:
            with np.errstate(all="ignore"):
                r = D.C[i - 30:i][:, J] / D.C[i - 31:i - 1][:, J] - 1
            out.append(rango(tk, np.nanmax(r, axis=0)))
    return {"corr_rango_TK_massimo_30_giorni_mediana": float(np.median(out))}


def calcola(D: Dati):
    c = cancello(D)
    if not (c["cancello_conteggi"] and c["cancello_correlazione"]):
        raise SystemExit("un cancello non passa: nessun rendimento")
    tutto = {"cancello": c, "descrittive": descrittive(D, np.arange(GRIGLIA, ULTIMO_LUNEDI + 1, 7))}
    m = RIS / "misure.json"                                         # un giro interrotto riprende dalle varianti già salvate
    tutto |= {k: v for k, v in (json.loads(m.read_text()) if m.exists() else {}).items() if k in VARIANTI}
    f = prove.CARTELLA / f"{ID}.csv"
    gia = set(pd.read_csv(f).id_variante) if f.exists() else set()
    for var in [v for v in VARIANTI if v not in tutto]:
        parametri = dict(variante=var, settimane=SETTIMANE, min_settimane=MIN_SETTIMANE, monete=MONETE, tetto=TETTO,
                         dal="2021-01-04", al="2024-12-29")
        try:
            R = simula(D, var, GRIGLIA, ULTIMO_LUNEDI)
            assert len(R["w"]) == 208
            vault.controlla_serie(R["w"].netto, "settimane")
            vault.controlla_serie(R["d"].netto, "giorni")
            salva(R, var)
            r, n = misure(R), f"p344_{var}"
            r["esame"] = ast.esame({n: R["w"].netto}, [n])["candidate"][n]["in_vigore"]      # solo il verdetto in vigore
        except Exception as e:
            prove.registra(ID, f"{var}_errore", parametri, "1w", 0, {}, "errore", note=repr(e)[:300], seme=SEME)
            raise
        tutto[var] = r
        (RIS / "misure.json").write_text(json.dumps(tutto, indent=1, ensure_ascii=False, default=float) + "\n")
        if var not in gia:
            prove.registra(ID, var, parametri, "1w", r["totale"]["operazioni"],
                           dict(netto_composto=r["netto_composto"], sharpe=r["settimane"]["sharpe"], discesa=r["discesa"], esame=r["esame"]),
                           "PROMETTENTE" if r["esame"].get("esito") == "PROMETTENTE" else "NON PROMETTENTE",
                           note="codice non ancora committato al momento del calcolo", seme=SEME)
        print(var, "netto composto", round(r["netto_composto"], 3), {a: round(x["netto_somma"], 3) for a, x in r["anni"].items()},
              r["esame"].get("esito"), flush=True)


def vecchi():
    """Secondo controllo (informa e non blocca): 2018-2020 a pronti, coppie in Bitcoin, solo A, senza funding, stessi costi."""
    from research.programma7 import trecentotrentaduesima as s332
    pan = s332.pannello()
    pan["funding_stimato"] = np.zeros_like(pan["funding"], dtype=bool)
    D = Dati(pan, lambda s: pd.DataFrame(), con_funding=False)
    D.ammissibile = np.array([b not in FUORI for b in D.base])
    lun = np.arange(s332.giorno(2018, 1, 1), s332.giorno(2020, 12, 21) + 1, 7)
    primo = next(int(g) for g in lun if len(D.segnale(int(g) - D.t0)[0]) >= MIN_AMMESSE)
    R = simula(D, "A", primo, int(lun[-1]))
    RIS.mkdir(parents=True, exist_ok=True)
    salva(R, "A_2018_2020", "controllo_")
    r = misure(R)
    r["primo_lunedi"], r["somma"] = sc.data(primo), float(R["w"].netto.sum())
    (RIS / "controllo_2018_2020.json").write_text(json.dumps(r, indent=1, ensure_ascii=False, default=float) + "\n")
    print("2018-2020 da", r["primo_lunedi"], "somma", round(r["somma"], 3), "composto", round(r["netto_composto"], 3))


def chiuso(var: str):
    """Stesso codice, conto nuovo dal primo lunedì del 2025. `pannello_aperto` rifiuta senza l'apertura scritta."""
    D = Dati(pannello_pieno.riempi(vault.pannello_aperto(PROVA)), lambda s: vault.ore_aperte(PROVA, s))
    primo = sc.giorno(2025, 1, 6)
    R = simula(D, var, primo, primo + (D.al - 6 - primo) // 7 * 7)
    RIS.mkdir(parents=True, exist_ok=True)
    salva(R, var, "vault_")
    (RIS / f"vault_misure_{var}.json").write_text(json.dumps(misure(R), indent=1, ensure_ascii=False, default=float) + "\n")


# ---------------------------------------------------------------- controlli su dati inventati
def finto(S=30, T=500, seme=SEME):
    rng = np.random.default_rng(seme)
    C = 10 * np.exp(np.cumsum(rng.normal(0, 0.05, (T, S)), axis=0))
    O = np.vstack([C[:1], C[:-1]])
    pan = {"t0": GRIGLIA - 420, "simboli": [BTC] + [f"F{n:02d}USDT" for n in range(1, S)], "open": O, "high": np.maximum(O, C) * 1.01,
           "low": np.minimum(O, C) * 0.99, "close": C, "quote_volume": np.tile(np.linspace(2e6, 1e6, S), (T, 1)),
           "funding": np.zeros((T, S)), "funding_stimato": np.zeros((T, S), bool)}
    pan["simboli"][-1] = "USDCUSDT"
    return pan


def prove_finte():
    # TK a mano, due valori: un guadagno di 0,1 e una perdita di 0,2
    atteso = peso(0.5, 0.61) * 0.1 ** 0.88 - 2.25 * peso(0.5, 0.69) * 0.2 ** 0.88
    assert abs(valore_tk(np.array([0.1, -0.2])) - atteso) < 1e-12
    assert abs(peso(1.0, 0.61) - 1) < 1e-12 and valore_tk(np.array([0.0])) == 0.0
    pan = finto()
    D = Dati(pan, lambda s: pd.DataFrame(), con_funding=False)
    i = 420
    J, tk, R = D.segnale(i)
    assert len(J) == 29 and not np.any([D.nomi[j] == "USDCUSDT" for j in J])
    assert abs(R[0, 0] - (pan["close"][i - 1, J[0]] / pan["close"][i - 8, J[0]] - 1)) < 1e-12
    p2 = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in pan.items()}
    for k in ("close", "quote_volume", "open"):
        p2[k][i:] *= 7                                               # il futuro non entra nel segnale
    assert np.array_equal(Dati(p2, D.ore_di, False).segnale(i)[1], tk)
    a, c, b = pesi(D, i, "A"), pesi(D, i, "C"), pesi(D, i, "B")
    assert abs(sum(map(abs, a.values())) - 1) < 1e-12 and abs(sum(a.values())) < 1e-12 and all(x < 0 for x in c.values())
    assert max(map(abs, b.values())) <= TETTO
    assert not D.segnale(150)[0].size and pesi(D, 150, "A") == {}     # meno di 26 settimane: contanti
    for var in VARIANTI:
        R_ = simula(D, var, GRIGLIA, GRIGLIA + 7 * 9)
        o, d = R_["ops"], R_["d"]
        assert abs(CAPITALE + o.usdt_netto.sum() - d.saldo.iloc[-1]) < 1e-6 and len(R_["w"]) == 10
        assert np.allclose(d.netto, d.lordo - d.spese + d.funding)
        if var == "A":
            assert abs(d.lungo.iloc[0] - 0.5) < 0.05 and abs(d.spese.iloc[0] - d.ricambio.iloc[0] * 0.0007) < 1e-5
        if var == "C":
            assert abs(d.lungo.iloc[0] - d.corto.iloc[0]) < 0.06
    assert correlazioni(D, [GRIGLIA]).shape == (1, 2)
    print("controlli su dati inventati: tutti passati")


if __name__ == "__main__":
    modo = sys.argv[1]
    if modo == "prove":
        prove_finte()
    elif modo == "vecchi":
        vecchi()
    elif modo == "chiuso":
        chiuso(sys.argv[2])
    else:
        D = Dati(pannello_pieno.riempi(vault.pannello_sviluppo()), vault.ore_sviluppo)
        if modo == "cancello":
            print(json.dumps(cancello(D)))
        else:
            calcola(D)
