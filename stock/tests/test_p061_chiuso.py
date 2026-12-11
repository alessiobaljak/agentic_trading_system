"""La prova 61 nel periodo chiuso senza rete (`stock/prove/p061_chiuso.py`): l'apertura scritta prima di ogni dato, l'elenco del mese con
lo stesso procedimento di `costruisci.py` su dati finti, il periodo e l'esame (Sharpe oltre i contanti con i costi contro lo SPY),
il programma intero su dati finti e la prova locale senza rete. Niente prezzi veri."""
import json
import shutil
from datetime import date

import numpy as np
import pandas as pd
import pytest
import requests

from stock import vault
from stock.prove import p001
from stock.prove import p061_chiuso as pc
from stock.prove.p035 import sr
from stock.prove.riesame_contanti import oltre_i_contanti

TASSI = pd.Series(2.0, index=[d.date() for d in pd.bdate_range("1990-01-02", "2026-12-31")])


def senza_rete(monkeypatch):
    for nome in ("dtb3", "spy_barre", "scarica", "prepara_titolo", "composizione_scaricata"):
        if hasattr(pc, nome):
            monkeypatch.setattr(pc, nome, lambda *a, **k: pytest.fail("niente rete"))
    monkeypatch.setattr(requests, "get", lambda *a, **k: pytest.fail("niente rete"))


def test_senza_apertura_scritta_non_si_legge_niente(tmp_path, monkeypatch):
    f = tmp_path / "aperture.json"
    f.write_text(json.dumps({"P015": {"aperto": "x", "motivo": "y"}}))
    monkeypatch.setattr(vault, "APERTURE", f)
    senza_rete(monkeypatch)
    for chiamata in (pc.apri, pc.composizione, pc.elenco_chiuso, pc.universo_chiuso, lambda: pc.tassi_chiuso(True), pc.spy_chiuso,
                     lambda: pc.prezzi_chiusi(["AAPL"]), lambda: pc.main(finta=True)):
        with pytest.raises(vault.PeriodoChiuso):
            chiamata()


def test_l_apertura_vera_e_scritta():
    a = json.loads(vault.APERTURE.read_text())
    assert "P061" in a
    pc.apri()


def test_l_elenco_del_mese_con_lo_stesso_procedimento_su_dati_finti():
    cal = [d.date() for d in pd.bdate_range("2024-08-01", "2026-08-31")]
    nomi = [f"T{i:02d}" for i in range(14)]
    # T00..T13: dollari scambiati crescenti con l'indice; GOOG e GOOGL sono la stessa azienda (resta la più scambiata)
    nomi += ["GOOG", "GOOGL"]
    dollari = {}
    for i, t in enumerate(nomi):
        v = 100.0 + 10 * i if t not in ("GOOG", "GOOGL") else (1000.0 if t == "GOOGL" else 900.0)
        dollari[t] = pd.Series(v, index=pd.Index(cal))
    comp = [(date(2024, 1, 1), frozenset(nomi)), (date(2025, 6, 15), frozenset(nomi) - {"GOOGL"})]
    u = pc.costruisci_elenco_da(dollari, comp, cal)
    assert pc.elenco_valido(u) and list(u.columns) == ["mese", "posizione", "simbolo"] and len(u) == 210
    primo = u[u["mese"] == "2025-01"].sort_values("posizione")["simbolo"].tolist()
    assert primo[0] == "GOOGL" and "GOOG" not in primo and primo[1] == "T13"
    # da giugno 2025 GOOGL esce dall'indice: dal mese dopo resta GOOG
    lug = u[u["mese"] == "2025-07"].sort_values("posizione")["simbolo"].tolist()
    assert lug[0] == "GOOG" and "GOOGL" not in lug
    assert not set(u.columns) & {"prezzo", "volume", "dollari", "close"}


def test_un_elenco_incompleto_non_vale():
    u = pd.DataFrame({"mese": ["2025-01"] * 10, "posizione": range(1, 11), "simbolo": [f"T{i}" for i in range(10)]})
    assert not pc.elenco_valido(u)


def test_una_composizione_vecchia_ferma_il_programma(tmp_path, monkeypatch):
    vecchia = tmp_path / "vecchia.csv"
    vecchia.write_text("date,tickers\n2024-10-01,\"AAPL,MSFT\"\n")
    monkeypatch.setattr(pc, "COMPOSIZIONE_DEV", vecchia)
    monkeypatch.setattr(pc, "COMPOSIZIONE_CHIUSO", tmp_path / "non_c_e.csv")
    monkeypatch.setattr(pc, "composizione_scaricata", lambda: vecchia)
    with pytest.raises(SystemExit, match="composizione"):
        pc.composizione()
    buona = tmp_path / "buona.csv"
    buona.write_text("date,tickers\n2024-10-01,\"AAPL,MSFT\"\n2026-07-01,\"AAPL,NVDA\"\n")
    monkeypatch.setattr(pc, "COMPOSIZIONE_DEV", buona)
    assert pc.composizione()[-1][0] == date(2026, 7, 1)


def test_senza_fred_ci_si_ferma(monkeypatch):
    monkeypatch.setattr(pc, "dtb3", lambda: pd.Series(2.0, index=[date(2020, 1, 2)]))
    with pytest.raises(SystemExit, match="DTB3"):
        pc.tassi_chiuso()
    monkeypatch.setattr(pc, "dtb3", lambda: TASSI)
    t, fonte = pc.tassi_chiuso()
    assert fonte.startswith("DTB3 di FRED")


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(pc, "RISULTATI", tmp_path / "P061_chiuso.md")
    monkeypatch.setattr(pc, "fonti_vere_chiuso", pc.fonti_finte_chiuso)
    monkeypatch.setattr(pc, "dtb3", lambda: TASSI)
    tenuto = {}
    vera = pc.calcola_chiuso
    monkeypatch.setattr(pc, "calcola_chiuso", lambda f, t: tenuto.setdefault("c", vera(f, t)))
    pc.main()
    c = tenuto["c"]
    p = c["p"]
    gc = p["g"]["costi"]
    assert gc.index.min() == date(2025, 1, 2) and gc.index.max() == date(2026, 9, 30) and c["avvio"] == date(2024, 12, 31)
    assert c["primo"] == date(2025, 1, 2) and c["senza"] == ["SENZAPREZZI (FileNotFoundError)"]
    es = p["out"]["costi"].esecuzioni
    assert es["giorno"].min() >= date(2025, 1, 2) and not len(es[es["simbolo"] == "SENZAPREZZI"]) and len(es) > 0
    # la serie salvata: i rendimenti con i costi e con i contanti al tasso (non i contanti a zero)
    salvata = pd.read_csv(tmp_path / "serie" / "P061_M_dieci_chiuso.csv", index_col=0)["rendimento"]
    assert np.allclose(salvata.to_numpy(), gc.to_numpy())
    d = gc - p["zero"]["costi"]
    assert (d >= -1e-15).all() and d.mean() > 0
    # l'esame: lo Sharpe oltre i contanti con i costi contro quello dello SPY sugli stessi giorni
    e = pc.esame(c, TASSI)
    comuni = gc.index.intersection(p["spy"].index)
    assert np.isclose(e["sr"], sr(oltre_i_contanti(gc, TASSI).loc[comuni]))
    assert np.isclose(e["sr_spy"], sr(oltre_i_contanti(p["spy"], TASSI).loc[comuni]))
    assert e["passa"] == (e["sr"] > e["sr_spy"]) and len(e["q"]) == 7
    testo = (tmp_path / "P061_chiuso.md").read_text()
    for pezzo in ("# Prova 61 — il periodo chiuso", "ambiguità chiuse così", "## Esito", "Sharpe annuo oltre i contanti, con i costi",
                  "Contro le stesse 10 tenute sempre", "Jobson e Korkie", "L'alfa contro lo SPY", "Trimestri in guadagno",
                  "Perdita massima", "SENZAPREZZI (FileNotFoundError)", "P061_M_dieci_chiuso", "passa i dati chiusi"
                  if e["passa"] else "bocciata nei dati chiusi"):
        assert pezzo in testo, pezzo
    assert "nan" not in testo.split("## Esito")[1].split("## I dati")[0]
    # nessun prezzo nei risultati: niente colonne di prezzi, solo numeri aggregati
    assert "open" not in testo and "close" not in testo


def test_la_serie_chiusa_non_tocca_i_giorni_di_sviluppo():
    f = pc.fonti_finte_chiuso()
    c = pc.calcola_chiuso(f, TASSI)
    assert c["p"]["g"]["costi"].index.min() >= date(2025, 1, 1)
    assert c["p"]["spy"].index.min() >= date(2025, 1, 1)


def test_la_prova_finta_non_usa_la_rete_e_non_scrive_niente(tmp_path, monkeypatch, capsys):
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")
    monkeypatch.setattr(p001, "QUI", tmp_path)
    monkeypatch.setattr(pc, "RISULTATI", tmp_path / "P061_chiuso.md")
    monkeypatch.setattr(pc, "UNIVERSO_CHIUSO", tmp_path / "elenco.csv")
    monkeypatch.setenv("STOCK_DATI_DIR", str(tmp_path / "dati"))
    senza_rete(monkeypatch)
    for nome in ("fonti_vere_chiuso",):
        monkeypatch.setattr(pc, nome, lambda *a, **k: pytest.fail("nella prova finta niente rete"))
    prima = sorted(x.name for x in (tmp_path / "serie").iterdir())
    pc.main(finta=True)
    out = capsys.readouterr().out
    assert "PROVA LOCALE con dati finti" in out and "nessun file scritto" in out and len(out.strip().split("\n")) <= 20
    assert not (tmp_path / "P061_chiuso.md").exists() and not (tmp_path / "dati").exists() and not (tmp_path / "elenco.csv").exists()
    assert sorted(x.name for x in (tmp_path / "serie").iterdir()) == prima


def test_il_modulo_si_avvia_come_dal_lavoro_di_github():
    import importlib
    import inspect
    m = importlib.import_module("stock.prove.p061_chiuso")
    assert callable(m.main) and 'if __name__ == "__main__"' in inspect.getsource(m)
