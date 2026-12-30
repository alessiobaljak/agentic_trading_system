"""Ogni strategia, di oggi e di domani, parte da 10.000 $ (il proprietario, 30 dicembre 2026: «fai un check che tutte le strategie attuali e future
abbiamo la stessa base di partenza 10k»). Una linea nuova con un'altra base fa fallire questi controlli."""
import csv
import importlib.util
import json
from pathlib import Path

S = Path(__file__).resolve().parent
BASE = 10_000.0


def _righe(f):
    with open(f, encoding="utf-8") as h:
        return list(csv.DictReader(h))


def _dashboard():
    s = importlib.util.spec_from_file_location("azioni_dati", S.parent / "dashboard" / "strumenti" / "azioni_dati.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def test_ogni_linea_del_paper_parte_dalla_stessa_base():
    """In ogni file del paper con partenze: una sola partenza per linea, tutte con lo stesso indice (100 = 10.000 $), e nessuna linea senza partenza."""
    visti = 0
    for f in sorted((S / "paper").glob("*.csv")):
        rr = _righe(f)
        if not rr or not {"linea", "tipo", "valore"} <= set(rr[0]):
            continue
        partenze = [r for r in rr if r["tipo"] == "partenza"]
        assert {r["linea"] for r in rr} == {r["linea"] for r in partenze} and len(partenze) == len({r["linea"] for r in partenze}), f.name
        assert all(float(r["valore"]) == 100.0 for r in partenze), f.name
        visti += len(partenze)
    assert visti >= 19


def test_paper_in_dollari_da_diecimila():
    from stock.paper import aggiorna as A
    from stock.paper import confronto_spy as C
    assert A.BASE_DOLLARI == C.BASE == _dashboard().CAPITALE == BASE
    D = _dashboard()
    linee = D.paper(_righe(S / "paper" / "paper_60_61.csv") + _righe(S / "paper" / "paper_176.csv"))["linee"]
    for r in (r for f in ("paper_60_61.csv", "paper_176.csv") for r in _righe(S / "paper" / f)):
        k = D.chiave(r["linea"])
        if r["tipo"] == "giorno" and k in linee:
            assert abs(linee[k]["giorni"][r["data"]] - BASE * float(r["valore"]) / 100) < 0.01


def test_ogni_linea_del_paper_e_in_dashboard():
    """Una strategia nuova nel paper compare in dashboard con i suoi 10.000 $ (fuori solo i confronti e i due costi in più della 13)."""
    nel_paper = {r["linea"] for f in ("paper_60_61.csv", "paper_176.csv") for r in _righe(S / "paper" / f)}
    assert nel_paper - {"SPY", "SPY-apertura", "QQQ", "13-notte+1pb", "13-notte+2pb"} <= set(_dashboard().LINEE)


def test_i_due_demo_danno_diecimila_a_ogni_strategia():
    from stock.demo2 import esegui as E
    from stock.servizio import strategia_vix as V
    assert E.CAPITALE_PARTE == V.CASSA_INIZIALE == BASE
    parti = json.loads((S / "demo2" / "stato.json").read_text(encoding="utf-8"))["parti"]
    assert parti and all(p["capitale_iniziale"] == BASE for p in parti.values())


def test_la_pagina_delle_prove_e_gli_incarichi():
    from stock import strategie_dashboard as P
    assert P.CAPITALE == BASE and all(p["capitale"] is None or p["capitale"] == BASE * p["parti"] for p in P.DOVE_SONO_I_SOLDI)
    assert (S / "INCARICHI.md").read_text(encoding="utf-8").count("Il conto di partenza è 10.000 $") == 2      # scout e ricercatore: vale per le strategie future
