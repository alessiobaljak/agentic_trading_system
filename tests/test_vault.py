"""Il periodo chiuso della ricerca (decisione del proprietario dell'11 dicembre 2026, `research/VAULT.md`): le prove dalla 184 in poi non
salvano serie che arrivano oltre il 31 dicembre 2024; il periodo chiuso si apre solo con l'apertura scritta dalla sessione principale."""
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from research.src import vault
from research.src.registro import leggi

RICERCA = Path(__file__).resolve().parents[1] / "research"
PREFISSI = ("settimane", "eventi", "operazioni", "giorni", "picchi", "mesi")


def test_taglio_del_pannello():
    T, t0 = 40, vault.GIORNO_FINE - 29
    pan = {"t0": t0, "close": np.arange(T * 2.0).reshape(T, 2), "funding": np.zeros((T, 2)), "simboli": ["A", "B"]}
    p = vault._taglia(pan, vault.GIORNO_FINE)
    assert p["close"].shape[0] == 30 and p["funding"].shape[0] == 30 and p["simboli"] == ["A", "B"]
    assert p["t0"] + p["close"].shape[0] - 1 == vault.GIORNO_FINE


def test_controllo_delle_serie():
    vault.controlla_serie(pd.Series([1.0], index=[vault.GIORNO_FINE]), "giorni")
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(pd.Series([1.0], index=[vault.GIORNO_FINE + 1]), "giorni")
    with pytest.raises(vault.PeriodoChiuso):                     # la settimana del 30 dicembre 2024 finisce nel 2025
        vault.controlla_serie(pd.Series([1.0], index=[vault.GIORNO_FINE - 1]), "settimane")
    vault.controlla_serie(pd.Series([1.0], index=pd.to_datetime(["2024-12-31"])), "giorni")


def test_apertura_solo_scritta(tmp_path, monkeypatch):
    monkeypatch.setattr(vault, "APERTURE", tmp_path / "aperture.json")
    with pytest.raises(vault.PeriodoChiuso):
        vault._deve_essere_aperto(999)
    vault.segna_apertura(999, "prova del test")
    vault._deve_essere_aperto(999)
    with pytest.raises(vault.PeriodoChiuso):                     # una volta sola
        vault.segna_apertura(999, "di nuovo")


def _cartelle_nuove():
    out = []
    for n, celle in leggi()["prove"].items():
        if n < vault.PRIMA_PROVA:
            continue
        for nome in re.findall(r"programma(\d+)/([A-Z_]+)\.md", celle[0]):
            out.append((n, RICERCA / f"programma{nome[0]}" / f"risultati_{nome[1].lower()}"))
    return out


def test_le_prove_nuove_non_salvano_il_periodo_chiuso():
    """Le serie che l'esame legge (prefissi del mazzo) restano nel periodo di sviluppo anche dopo l'apertura: i conti del periodo chiuso
    vanno in file che cominciano con «vault_»."""
    oltre = []
    for n, cartella in _cartelle_nuove():
        if not cartella.is_dir():
            continue
        for f in sorted(cartella.iterdir()):
            if not (f.is_file() and f.name.startswith(PREFISSI) and f.name.endswith((".csv", ".csv.gz"))):
                continue
            s = pd.read_csv(f, index_col=0)
            try:
                vault.controlla_serie(s, "settimane" if f.name.startswith("settimane") else "giorni")
            except vault.PeriodoChiuso as e:
                oltre.append(f"{n} {f.name}: {e}")
    assert not oltre, oltre
