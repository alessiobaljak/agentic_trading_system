"""Prova 77: simboli degli eventi per NOME (strada B) accanto al prefisso del documento (strada A, come la 70).
Regole: REGOLE.md (commit 99409d5); letture scelte: VERIFICA.md. Nessun rendimento: solo simboli, prezzi per le finestre di volume e copertura.
Riprende i file di dati/p70_sec e il codice della prova 70 senza modificarli.

Lancio (percorsi assoluti, `python3 -I`):
    simboli.py --candidati   # elenca i simboli candidati per nome e scrive la lista dei prezzi mancanti (nessuna rete)
    simboli.py               # tabella dei simboli (risultati/simboli_eventi.csv), copertura (risultati/copertura.md)
"""
from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

RADICE = Path("/home/user/agentic_trading_system")
if str(RADICE) not in sys.path:
    sys.path.insert(0, str(RADICE))

from stock.ricerca.dati_comuni import DATI  # noqa: E402
from stock.ricerca.prova_070 import prova as P70  # noqa: E402

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati"
PAROLE_TOLTE = set("INC CORP CORPORATION CO COMPANY LTD LIMITED COM COMMON STOCK CLASS A B ORDINARY SHARES SHARE HOLDINGS HOLDING THE PLC DE NEW LLC LP TRUST ADS ADR DEL NV SA GROUP CAPITAL INTERNATIONAL TECHNOLOGIES".split())
PAROLE_SCARTO = ("WARRANT", "RIGHT", "UNIT", "NOTE", "PREFERRED", "DEPOSITARY", "%")
SOGLIA_SOMIGLIANZA = 0.80
MIN_LETTERE_UNA_PAROLA = 6
SOGLIA_COPERTURA, SOGLIA_ACCORDO = 0.60, 0.90
PRIMA_NSE, DOPO_NSE_B, SENZA_MODULO = 5, 60, 400     # giorni di borsa
DOPO_ATTIVO = 180


def pulisci(nome: str) -> list[str]:
    """Maiuscole, ogni carattere non alfanumerico diventa spazio, tolte le parole della lista fissa. Restituisce le parole in ordine."""
    s = re.sub(r"[^A-Z0-9]", " ", str(nome).upper())
    return [w for w in s.split() if w not in PAROLE_TOLTE]


def somiglianza(a: str, b: str) -> float:
    """Parole in comune diviso parole totali (insiemi). Un nome senza parole non somiglia a niente."""
    x, y = set(pulisci(a)), set(pulisci(b))
    if not x or not y:
        return 0.0
    return len(x & y) / len(x | y)


def nome_valido(nome: str) -> bool:
    """Una sola parola: almeno 6 lettere (REGOLE)."""
    p = pulisci(nome)
    if not p:
        return False
    return not (len(p) == 1 and sum(c.isalpha() for c in p[0]) < MIN_LETTERE_UNA_PAROLA)


def elenco_alpaca() -> pd.DataFrame:
    """Unione di titoli_alpaca.csv e p64_elenco.csv (priorita' al primo per lo stesso simbolo), senza OTC e senza le righe con le parole di scarto."""
    a = pd.read_csv(DATI / "titoli_alpaca.csv", dtype={"simbolo": str}, keep_default_na=False)[["simbolo", "borsa", "stato", "nome"]]
    b = pd.read_csv(DATI / "p64_elenco.csv", dtype={"simbolo": str}, keep_default_na=False)[["simbolo", "borsa", "stato", "nome"]]
    d = pd.concat([a, b]).drop_duplicates("simbolo")
    d = d[d["borsa"] != "OTC"]
    bad = np.zeros(len(d), bool)
    mu = d["nome"].astype(str).str.upper().to_numpy()
    for w in PAROLE_SCARTO:
        bad |= np.array([w in x for x in mu])
    d = d[~bad]
    return d.reset_index(drop=True)


def indice_parole(el: pd.DataFrame):
    """Indice parola -> righe per trovare in fretta i candidati."""
    ix = defaultdict(set)
    ins = []
    for i, n in enumerate(el["nome"]):
        s = set(pulisci(n)); ins.append(s)
        for w in s:
            ix[w].add(i)
    return ix, ins


def candidati_nome(nome: str, el: pd.DataFrame, ix, ins) -> list[tuple[str, float]]:
    """(simbolo, somiglianza) di ogni riga dell'elenco con somiglianza >= 0,80; vuoto se il nome ha una sola parola con meno di 6 lettere."""
    if not nome_valido(nome):
        return []
    x = set(pulisci(nome))
    cand = set()
    for w in x:
        cand |= ix.get(w, set())
    out = []
    for i in cand:
        y = ins[i]
        sim = len(x & y) / len(x | y)
        if sim >= SOGLIA_SOMIGLIANZA:
            out.append((el.at[i, "simbolo"], sim))
    return out


# ================================================================== strada B: simbolo per nome, con le finestre di volume
def data_uscita(soc: dict, acc_evento: str) -> str | None:
    """Primo fra 25-NSE, 15-12B e 15-12G depositato dalla societa' dall'evento in poi (data di deposito)."""
    n = sorted(m[1] for m in soc["moduli"] if m[0] in ("25-NSE", "15-12B", "15-12G") and m[2] >= acc_evento)
    return n[0] if n else None


def finestra_ok(sym: dict, stato: str, D: int, uscita, cal: pd.DatetimeIndex) -> bool:
    """Un simbolo «uscito»: l'ultima barra con volume cade fra 5 giorni di borsa prima e 60 dopo la data di uscita (se manca: fra D e D+400).
    Un simbolo «attivo»: c'e' volume dopo D+180 (REGOLE, Strada B)."""
    pos = sym["pos"]
    if not len(pos):
        return False
    U = int(pos[-1])
    if stato == "active":
        return U > D + DOPO_ATTIVO
    if uscita is None:
        return D <= U <= D + SENZA_MODULO
    r = int(cal.searchsorted(pd.Timestamp(uscita)))
    return r - PRIMA_NSE <= U <= r + DOPO_NSE_B


def scegli_b(cands: list[tuple[str, float]], stato: dict, D: int, uscita, cal, prezzi) -> tuple[str | None, str]:
    """(simbolo, motivo). Prima le finestre di volume (candidati senza prezzi cadono), poi il migliore per somiglianza: se due o piu' hanno la stessa somiglianza massima, pari merito = scartato."""
    buoni = []
    for s, sim in cands:
        y = prezzi(s)
        if y is not None and finestra_ok(y, stato[s], D, uscita, cal):
            buoni.append((s, sim))
    if not cands:
        return None, "nessun candidato per nome"
    if not buoni:
        return None, "candidati fuori dalla finestra di volume o senza prezzi"
    top = max(sim for _, sim in buoni)
    primi = [s for s, sim in buoni if abs(sim - top) < 1e-12]
    if len(primi) > 1:
        return None, "pari merito fra " + ",".join(sorted(primi))
    return primi[0], ""


def decidi(a: str | None, b: str | None) -> tuple[str | None, str, str]:
    """(simbolo, via, motivo): A e B coincidono = AB; solo A = A; solo B = B; diversi = scartato."""
    if a and b:
        return (a, "AB", "") if a == b else (None, "", f"A e B diversi ({a} contro {b})")
    if a:
        return a, "A", ""
    if b:
        return b, "B", ""
    return None, "", "nessuna strada da' un simbolo"


def trova_simboli(cal: pd.DatetimeIndex) -> list[dict]:
    """Eventi della prova 70 (stessa regola dei 180 giorni) con simbolo A, simbolo B e simbolo finale. Nessun rendimento."""
    ev, soc, _ = P70.tutti_gli_eventi(cal)
    el = elenco_alpaca(); ix, ins = indice_parole(el)
    stato = dict(zip(el["simbolo"], el["stato"]))
    cache: dict = {}

    def prezzi(s):
        if s not in cache:
            cache[s] = P70.carica(s, cal)
        return cache[s]
    for e in ev:
        e["simA"] = e["simbolo"]
        cands = candidati_nome(e["nome"], el, ix, ins)
        e["simB"], e["motivo_B"] = scegli_b(cands, stato, e["D"], data_uscita(soc[e["cik"]], e["acc"]), cal, prezzi)
        e["simbolo"], e["via"], e["motivo_simbolo"] = decidi(e["simA"], e["simB"])
    return ev, cache


def valida(e: dict, s: str | None, cal, cache) -> tuple[dict | None, str]:
    """Stessi controlli (a)-(e) e frazionamento della prova 70 per il simbolo s dell'evento. Restituisce (prezzi, motivo se scartato)."""
    if not s:
        return None, "senza simbolo"
    sym = cache[s] if s in cache else P70.carica(s, cal)
    cache[s] = sym
    if sym is None:
        return None, "senza prezzi Alpaca"
    mot = P70.validita(sym, e["D"], e["nse"] or None, cal)
    if mot:
        return None, mot
    if P70.frazionato(sym, e["D"]):
        return None, "frazionamento o dividendo straordinario fra D-1 e D+5"
    return sym, ""


def prepara(cal):
    """Per ogni evento: validita' di A da sola, di B da sola, e del simbolo finale (con la regola A/B). Nessun rendimento."""
    ev, cache = trova_simboli(cal)
    for e in ev:
        _, e["scarto_A"] = valida(e, e["simA"], cal, cache)
        _, e["scarto_B"] = valida(e, e["simB"], cal, cache)
        if e["simbolo"]:
            e["sym"], e["scartato"] = valida(e, e["simbolo"], cal, cache)
        else:
            e["sym"], e["scartato"] = None, e["motivo_simbolo"]
    return ev


def tabella(ev, cal) -> pd.DataFrame:
    return pd.DataFrame([{"cik": e["cik"], "societa": e["nome"], "modulo": e["forma"], "deposito": e["deposito"], "D": e["D"], "data_D": cal[e["D"]].date(),
                          "simbolo_A": e["simA"] or "", "simbolo_B": e["simB"] or "", "simbolo": e["simbolo"] or "", "via": e["via"],
                          "valido": e["sym"] is not None, "valido_A": e["scarto_A"] == "" and bool(e["simA"]), "valido_B": e["scarto_B"] == "" and bool(e["simB"]),
                          "scartato": e["scartato"]} for e in ev])


def copertura(ev, cal) -> tuple[bool, dict]:
    tot = len(ev)
    anni = range(2016, 2024)
    vA = sum(e["scarto_A"] == "" and bool(e["simA"]) for e in ev)
    vB = sum(e["scarto_B"] == "" and bool(e["simB"]) for e in ev)
    vAB = sum(e["via"] == "AB" and e["sym"] is not None for e in ev)
    vF = sum(e["sym"] is not None for e in ev)
    ambo = [e for e in ev if e["simA"] and e["simB"]]
    uguali = sum(e["simA"] == e["simB"] for e in ambo)
    accordo = uguali / len(ambo) if ambo else 0.0
    ambo_v = [e for e in ambo if e["scarto_A"] == "" and e["scarto_B"] == ""]
    accordo_v = sum(e["simA"] == e["simB"] for e in ambo_v) / len(ambo_v) if ambo_v else 0.0
    quota = vF / tot if tot else 0.0
    mis = quota >= SOGLIA_COPERTURA and accordo >= SOGLIA_ACCORDO
    mot = pd.Series([("A e B diversi" if e["scartato"].startswith("A e B diversi") else
                      "senza simbolo (nessuna strada)" if e["scartato"].startswith("nessuna strada") else e["scartato"]) for e in ev if e["scartato"]], dtype=str).value_counts()
    per_anno = {a: (sum(cal[e["D"]].year == a for e in ev), sum(cal[e["D"]].year == a and e["sym"] is not None for e in ev)) for a in anni}
    per_forma = {f: (sum(e["forma"] == f for e in ev), sum(e["forma"] == f and e["sym"] is not None for e in ev)) for f in P70.FORME_EVENTO}
    righe = ["# Prova 77: copertura dei simboli (nessun rendimento calcolato)", "",
             f"Eventi trovati 2016-2023 (stessa regola dei 180 giorni di borsa della 70): **{tot}**.",
             f"Con simbolo valido (tutti i controlli a-e e frazionamento): strada A da sola **{vA}** ({vA/tot*100:.1f}%), strada B da sola **{vB}** ({vB/tot*100:.1f}%), "
             f"A e B uguali **{vAB}** ({vAB/tot*100:.1f}%), **regola finale (A, B o tutte e due) {vF} = {quota*100:.1f}%** (soglia {SOGLIA_COPERTURA*100:.0f}%).",
             f"Simbolo ricavato (senza i controlli di prezzo): A {sum(bool(e['simA']) for e in ev)}, B {sum(bool(e['simB']) for e in ev)}, tutti e due {len(ambo)}.",
             f"**Controllo della strada B**: sugli eventi con A e B tutti e due, coincidono {uguali} su {len(ambo)} = {accordo*100:.1f}% (soglia {SOGLIA_ACCORDO*100:.0f}%); "
             f"accanto, solo fra quelli con i due simboli validi: {sum(e['simA']==e['simB'] for e in ambo_v)} su {len(ambo_v)} = {accordo_v*100:.1f}%.",
             "Per anno (trovati / validi / quota): " + ", ".join(f"{a} {t}/{v}/{(v/t*100 if t else 0):.0f}%" + (" (SOTTO 40%)" if t and v / t < 0.40 else "") for a, (t, v) in per_anno.items()),
             "Per modulo (trovati / validi): " + ", ".join(f"{f} {t}/{v}" for f, (t, v) in per_forma.items()), "",
             "Scartati per motivo (finale):"] + [f"* {k}: {v}" for k, v in mot.items()] + ["",
             ("**MISURABILE**: copertura almeno 60% e accordo fra A e B almeno 90%." if mis else
              "**NON MISURABILE**: " + ("la copertura e' sotto il 60%" if quota < SOGLIA_COPERTURA else "") + (" e " if quota < SOGLIA_COPERTURA and accordo < SOGLIA_ACCORDO else "") +
              ("l'accordo fra le due strade e' sotto il 90%" if accordo < SOGLIA_ACCORDO else "") + " (REGOLE): nessun rendimento calcolato.")]
    RIS.mkdir(exist_ok=True)
    (RIS / "copertura.md").write_text("\n".join(righe) + "\n", encoding="utf-8")
    print("\n".join(righe[:14]))
    return mis, {"quota": quota, "accordo": accordo, "per_anno": per_anno}


def main():
    cal = P70.calendario()
    ev = prepara(cal)
    RIS.mkdir(exist_ok=True)
    tabella(ev, cal).to_csv(RIS / "simboli_eventi.csv", index=False)
    copertura(ev, cal)


if __name__ == "__main__":
    main()
