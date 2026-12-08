"""Test della taratura del banco con la prova 15 (`stock/prove/banco_lotto0_taratura.py`, attese in `stock/prove/banco/TARATURA_T15.md`):
su dati finti il segnale di T15 è quello della prova 15 (`strategia_calma`: stessi giorni, stesse quote), cambiare i dati dopo la decisione
non cambia niente, il banco fa gli stessi ordini del codice della prova 15 (fuori dal bordo della soglia), e la taratura con dati finti non
scrive niente e non salva serie. Il modulo si importa dentro i test e non alla raccolta: importato registra T15 in `banco.SEGNALI`, e
`test_banco.py` (che gira prima) vuole lì solo le idee della coda e i segnali finti."""
from __future__ import annotations

import inspect
import math
import subprocess
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.prove import banco
from stock.prove.p001 import QUI
from stock.prove.p035 import sr, tot
from stock.simulatore.portafoglio import StatoConto
from stock.strategie.tendenza import strategia_calma

RADICE = Path(__file__).resolve().parents[2]
SPY = "SPY"


@pytest.fixture(scope="module")
def t():
    from stock.prove import banco_lotto0_taratura as modulo
    return modulo


def giorni(a: str = "2015-11-02", b: str = "2017-12-29") -> list[date]:
    return [d.date() for d in pd.bdate_range(a, b) if (d.month, d.day) not in {(1, 1), (7, 4), (12, 25)}]


def storia_di(barre: pd.DataFrame):
    """La storia del simulatore per un giorno: le barre dello SPY fino a quel giorno compreso, con l'indice dei giorni."""
    per_giorno = barre.set_axis(pd.Index([x.date() for x in barre.index], dtype=object))
    return lambda giorno: (lambda s: per_giorno.loc[:giorno] if s == SPY else None)


def tassi_finti() -> pd.Series:
    tassi, _ = banco.tassi_dei_buoni(True)
    return tassi[[d < banco.CHIUSO_DAL for d in tassi.index]]


# --- la registrazione -------------------------------------------------------------------------------------------------------------------
def test_t15_registrata_come_taratura_con_i_numeri_della_prova_15(t):
    idea = banco.SEGNALI["T15"]
    p = idea.parametri
    assert idea.forma == "B" and idea.funzione is t.calma and idea.carica is None and t.REGISTRATE == ("T15",)
    assert (p["passo"], p["fondo"], p["quota"], p["soglia"]) == ("settimana", SPY, banco.VARIABILE, 0.10)
    firma = inspect.signature(strategia_calma).parameters                 # gli stessi numeri del codice della prova 15
    assert (p["obiettivo"], p["massimo"], p["sedute"], p["soglia"]) == tuple(
        firma[k].default for k in ("obiettivo", "massimo", "sedute", "soglia")) == (0.16, 1.5, 21, 0.10)
    assert "taratura" in p["famiglia"] and "non entra nel conto" in p["famiglia"]
    assert (RADICE / "stock" / "prove" / p["scheda"]).exists()
    assert "T15" in banco.carica_lotti()
    # il banco vero non la calcola con `--idea` (non è un codice della coda): le sue serie non finiscono in `serie/` per sbaglio
    assert not banco.CODICE_VERO.fullmatch("T15")
    with pytest.raises(SystemExit, match="non è il codice di un'idea della coda"):
        banco.esegui("T15", finta=False)
    assert t.ambiguita_di("T15") == list(t.AMBIGUITA) and t.ambiguita_di("I104") == [] and t.righe_esito("I104", {}, {}) == []


# --- il segnale -------------------------------------------------------------------------------------------------------------------------
def test_il_segnale_di_t15_e_quello_della_prova_15(t):
    """Su uno SPY finto con l'agitazione che cambia: nei giorni in cui la prova 15 decide (da un conto vuoto compra sempre, la quota minima
    è sopra il 10%) il banco ha una decisione con il segnale, e le azioni della prova 15 sono quelle della quota di T15, al centesimo di
    azione su un conto di mille miliardi (lo stesso prodotto: floor(quota × 0,98 × valore / prezzo))."""
    cal = giorni()
    b, r = t.spy_agitato(cal, seme=3)
    dati = banco.Dati(cal, {SPY: b}, {SPY: r})
    p = banco.SEGNALI["T15"].parametri
    decide, storia = strategia_calma(SPY, cal, r), storia_di(b)
    decisioni = {g for g, _ in banco.giorni_della_decisione(cal, "settimana", dal=cal[0])}
    valore = 1e12
    prova15, t15 = {}, {}
    for g in cal:
        ordini = decide(g, storia(g), StatoConto(contanti=valore))
        if ordini:
            (simbolo, o), = ordini
            assert simbolo == SPY and o.tipo == "mercato"
            prova15[g] = o.quantita
        x = t.calma(dati.vista(g), g, p) if g in decisioni else None
        if x is not None:
            t15[g] = x
    assert set(prova15) == set(t15) and len(t15) > 90                    # gli stessi giorni (ultimo giorno di borsa della settimana)
    assert min(t15) >= cal[21] and min(t15) - cal[21] < pd.Timedelta(days=7)    # servono 22 chiusure: la prima settimana con 22
    for g, x in t15.items():
        assert prova15[g] == math.floor(x * valore / float(r[g])), g      # le stesse quote
    q = np.array(list(t15.values()))
    assert q.min() < 0.5 and (q == 1.5 * 0.98).sum() > 5 and ((q > 0.6) & (q < 1.4)).sum() > 10   # quote basse, tagliate e in mezzo
    # e sulla serie della prova 15 la formula è proprio quella: 16% / la deviazione annua delle ultime 21 sedute, al massimo 1,5
    g = max(t15)
    a = r.loc[:g].iloc[-22:].pct_change().dropna().std(ddof=1) * np.sqrt(252)
    assert t15[g] == min(1.5, 0.16 / a) * 0.98


def test_cambiare_i_dati_dopo_la_decisione_non_cambia_niente(t):
    cal = giorni()
    b, r = t.spy_agitato(cal, seme=5)
    idea = banco.SEGNALI["T15"]
    decisioni = banco.giorni_della_decisione(cal, "settimana", dal=cal[0])
    prima = banco.piano_b(idea, banco.Dati(cal, {SPY: b}, {SPY: r}), decisioni)["quote"]
    rng = np.random.default_rng(1)
    for k in (10, 40, 80):
        g = decisioni[k][0]
        dopo = np.array([d > g for d in cal])
        fattori = np.where(dopo, rng.uniform(0.3, 3.0, len(cal)), 1.0)
        r2 = r * fattori
        b2 = b.copy()
        for col in ("open", "high", "low", "close"):
            b2[col] = b2[col].to_numpy() * fattori
        quote = banco.piano_b(idea, banco.Dati(cal, {SPY: b2}, {SPY: r2}), decisioni)["quote"]
        assert all(quote[d] == prima[d] for d, _ in decisioni if d <= g)           # fino alla decisione: identiche
        assert any(quote[d] != prima[d] for d, _ in decisioni if d > g)            # dopo cambiano (i dati cambiati si vedono)


# --- il banco e il codice della prova 15 -------------------------------------------------------------------------------------------------
def test_il_banco_fa_gli_ordini_del_codice_della_prova_15(t):
    """Con lo stesso segnale, gli stessi prezzi e gli stessi costi, il banco (T15, quota tagliata al 98%) e il codice della prova 15 senza
    leva (B) fanno gli stessi ordini quando un'azione vale pochissimo (2 dollari: il bordo della soglia sparisce) e lo stesso conto; con lo
    SPY a 200 dollari si separano, e la prima volta è al bordo della soglia (entro il valore di un'azione dal 10%)."""
    tassi = tassi_finti()
    for prezzo in (2.0, 200.0):
        f = t.fonti_agitate(prezzo=prezzo)
        c = banco.calcola_con(banco.SEGNALI["T15"], f, tassi, finta=True)
        cal = sorted(d for d in f.giorni() if d <= banco.FINO)
        pt = t.ponti(f, cal)
        a, b = pt["B"]["esecuzioni"], c["out"]["costi"].esecuzioni
        uguali, na, nb, primo = t.ordini_uguali(a, b)
        assert max(c["piano"]["quote"].values()) <= banco.QUOTA_INVESTITA and c["piano"]["ridotte"] > 0
        assert c["piano"]["senza_segnale"] == 0 and c["decisioni"][0][0] == date(2016, 1, 8)
        if prezzo == 2.0:
            assert (uguali, na, nb, primo) == (na, na, na, None) and na > 50
            assert pt["B"]["sr"] == pytest.approx(sr(c["zero"]["costi"]), abs=1e-12)
            assert pt["B"]["tot"] == pytest.approx(tot(c["zero"]["costi"]), abs=1e-12)
        else:
            assert primo is not None                                       # con questo seme si separano (dati fissi)
            distanza, azione = t.al_bordo(c, pt["chiusure"], primo)
            assert abs(distanza - t.SOGLIA) <= azione
            assert abs(pt["B"]["sr"] - sr(c["zero"]["costi"])) < 0.05
        # il ponte A è il codice della prova 15 com'era: con la leva oltre il 98% del conto, e parte dopo 22 chiusure del 2016
        assert pt["A"]["dal"] > date(2016, 2, 1) and pt["B"]["dal"] == c["inizio"] == date(2016, 1, 11)


def test_al_bordo_e_ordini_uguali_a_mano(t):
    g = [date(2020, 1, d) for d in (6, 7, 8, 9)]
    a = pd.DataFrame({"giorno": [g[0], g[2]], "quantita": [10.0, -3.0]})
    b = pd.DataFrame({"giorno": [g[0], g[3]], "quantita": [10.0, -3.0]})
    assert t.ordini_uguali(a, a) == (2, 2, 2, None)
    assert t.ordini_uguali(a, b) == (1, 2, 2, g[2])
    assert t.ordini_uguali(a, a.iloc[:1]) == (1, 2, 1, g[2])

    class Conto:
        valore = pd.Series([1000.0, 1000.0, 1000.0, 1000.0], index=pd.Index(g, dtype=object))
        esecuzioni = pd.DataFrame({"giorno": [g[0]], "quantita": [9.0]})
    c = {"decisioni": [(g[1], g[2])], "out": {"costi": Conto()}, "piano": {"quote": {g[1]: 0.98}}}
    chiusure = pd.Series(100.0, index=pd.Index(g, dtype=object))
    distanza, azione = t.al_bordo(c, chiusure, g[2])                       # in mano 9 × 100 / 1000 = 0,90; voluta 0,98
    assert distanza == pytest.approx(0.08) and azione == pytest.approx(0.1)
    assert t.al_bordo(c, chiusure, g[3]) is None                           # nessuna decisione il giorno prima


# --- la taratura intera con dati finti ---------------------------------------------------------------------------------------------------
def test_la_taratura_con_dati_finti_non_scrive_e_non_salva_serie(t, monkeypatch, capsys):
    def vietato(*a, **k):
        raise AssertionError("la taratura non salva serie")
    monkeypatch.setattr(banco, "salva_serie", vietato)
    file = banco.CARTELLA / "T15_risultati.md"
    prima = file.stat().st_mtime if file.exists() else None
    out = t.taratura(finta=True)
    assert (file.stat().st_mtime if file.exists() else None) == prima
    assert not (QUI / "serie" / "BANCO_T15.csv").exists() and not (QUI / "serie" / "BANCO_T15_miscela.csv").exists()
    testo = "\n".join(out["testo"])
    parte = testo[testo.index("## La taratura: la prova 15 rifatta"):]
    for riga in ("TARATURA, non un'idea", "La taratura con la prova 15", "T15 è una taratura", "## Esito"):
        assert riga in testo
    for riga in ("| Prova 15 pubblicata", "| A. Il codice della prova 15", "| C. Come A senza leva", "| B. Il codice della prova 15",
                 "| T15 nel banco, contanti a zero", "| T15 nel banco, contanti al tasso", "| T15 nel banco, oltre i contanti",
                 "al bordo della soglia"):
        assert riga in parte
    assert "nan" not in parte and "NON al bordo" not in parte
    for x in t.AMBIGUITA:
        assert x in out["testo"]
    assert set(out["ponti"]) == {"A", "B", "C", "chiusure"} and out["ponti"]["A"]["ordini"] > out["ponti"]["C"]["ordini"]
    assert "TARATURA T15 (dati finti, niente scritto" in capsys.readouterr().out


def test_le_righe_di_comando_con_dati_finti():
    for comando, atteso in ((["stock.prove.banco", "--idea", "T15", "--finta"], "PROVA LOCALE del banco (idea T15, forma B)"),
                            (["stock.prove.p015t", "--finta"], "TARATURA T15 (dati finti, niente scritto")):
        r = subprocess.run([sys.executable, "-m", *comando], cwd=RADICE, capture_output=True, text=True, timeout=600)
        assert r.returncode == 0, r.stderr[-2000:]
        assert atteso in r.stdout and "nessuna posizione" not in r.stdout
