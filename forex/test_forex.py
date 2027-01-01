"""I controlli dell'area forex: periodo chiuso, regola di pietra, esame, spese, dati (python3 -m pytest forex -q). Non servono i prezzi scaricati."""
import json, re, subprocess
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from forex.ricerca import coppie, dati, esame as E, spese as S, vault as V

F = Path(__file__).resolve().parent
GIORNI = dati.calendario()


# --- la regola di pietra
@pytest.mark.parametrize("f", ["README.md", "VAULT.md", "INCARICHI.md"])
def test_la_regola_e_scritta(f):
    t = (F / f).read_text(encoding="utf-8"); assert re.search("ogni strategia è indipendente", t, re.I) and "REGOLE_COMUNI.md" in t and "2025-2026" in t


def test_gli_incarichi_non_portano_risultati():
    assert not re.search(r"[+−-]\d+(?:[.,]\d+)?\s*(?:%|punti)|Sharpe \d", (F / "INCARICHI.md").read_text(encoding="utf-8"))


def test_periodo_chiuso(tmp_path, monkeypatch):
    reg, ap, rev = tmp_path / "R.md", tmp_path / "a.json", tmp_path / "rev.md"
    monkeypatch.setattr(V, "REGISTRO", reg); monkeypatch.setattr(V, "APERTURE", ap)
    st = tmp_path / "strumenti.md"; monkeypatch.setattr(V, "STRUMENTI", st); st.write_text("Verdetto: PASS")
    s = pd.Series(0.0, index=pd.to_datetime(["2024-12-31", "2025-01-02"])); assert len(V.taglia(s)) == 1
    with pytest.raises(V.PeriodoChiuso): V.controlla_serie(s, 1)
    with pytest.raises(V.PeriodoChiuso): dati.minuti("EURUSD", [2025], prova=1)
    rev.write_text("Verdetto: PASS"); reg.write_text("| 1 | x | esame intero: no (anni) |\n| 11 | x | esame intero: passa |\n")
    with pytest.raises(V.PeriodoChiuso): V.segna_apertura(1, "m", str(rev))                  # esame non passato, e la 11 non vale per la 1
    reg.write_text("| 1 | x | esame intero: passa |\n"); rev.write_text("Verdetto: INCONCLUSIVE, non PASS")
    with pytest.raises(V.PeriodoChiuso): V.segna_apertura(1, "m", str(rev))
    rev.write_text("**Verdetto: PASS**"); st.write_text("Verdetto: FAIL")
    with pytest.raises(V.PeriodoChiuso): V.segna_apertura(1, "m", str(rev))                  # strumenti comuni non approvati
    st.write_text("Verdetto: PASS"); V.segna_apertura(1, "m", str(rev)); V.controlla_serie(s, 1)
    with pytest.raises(V.PeriodoChiuso): V.segna_apertura(1, "m", str(rev))                  # una volta sola
    assert not V.puo_entrare_nel_paper(1); reg.write_text("| 1 | x | esame intero: passa; 2025-2026: passa |\n"); assert V.puo_entrare_nel_paper(1)


def test_le_aperture_vere_hanno_le_carte():
    for n, a in json.loads((F / "ricerca/aperture.json").read_text()).items():
        assert "esame intero: passa" in V.riga_registro(int(n)) and V.revisione_passata((F.parent / a["revisione"]).read_text(encoding="utf-8"))


def test_ogni_prova_del_registro_ha_le_regole_e_le_varianti_restano():
    for r in (F / "REGISTRO.md").read_text(encoding="utf-8").splitlines():
        if m := re.match(r"\|\s*(\d+)\s*\|", r): assert (F / f"ricerca/prova_{int(m[1]):03d}/REGOLE.md").is_file(), r[:80]


def test_i_programmi_delle_prove_non_raccontano_i_risultati():
    """I file .py li possono leggere chi scrive e chi calcola altre prove (1° gennaio 2027: un programma della prova 2 conteneva l'esito)."""
    for f in (F / "ricerca").glob("prova_*/*.py"):
        assert not re.search(r"\bnon passa\b|\| no \||\bbocciata\b", f.read_text(encoding="utf-8")), f


# --- l'esame
def _serie(media, seme=0, vol=0.004):
    v = np.random.default_rng(seme).normal(0, vol, len(GIORNI)); return pd.Series(v - v.mean() + media, index=GIORNI)


def test_esame_passa_e_boccia():
    buona = _serie(0.001); assert E.esame(buona, [E.sharpe(buona)])["passa"]
    zero = _serie(0.0); r = E.esame(zero, [0.0]); assert not r["passa"] and r["anni_in_perdita"] and abs(r["t_robusto"]) < 0.01 and abs(r["probabilita"] - .5) < .02
    brutto = buona.copy(); brutto[brutto.index.year == 2019] = -0.0001
    r = E.esame(brutto, [E.sharpe(brutto)]); assert r["anni_in_perdita"] == [2019] and not r["passa"]
    corta = buona[buona.index.year >= 2018]; assert not E.esame(corta, [1.0])["passa"]
    with pytest.raises(V.PeriodoChiuso): E.esame(pd.concat([buona, pd.Series({pd.Timestamp("2025-01-02"): 0.1})]), [1.0])
    with pytest.raises(ValueError): E.esame(buona.where(buona.index.month != 5), [1.0])


def test_giorni_efficaci_e_sconto():
    v = np.random.default_rng(1).normal(0, 1, 2000); assert E.giorni_efficaci(v) <= 2000
    lenta = np.convolve(v, np.ones(10) / 10, "valid"); assert E.giorni_efficaci(lenta) < 500          # una serie che si trascina vale meno giorni
    assert E.soglia_versioni([1.0]) == 0 and E.soglia_versioni([0.5, 0.7, 0.9]) > 0
    tante = [0.1, -0.1, 0.2] + [-5.0, -9.0, -20.0] * 15; piatte = [0.1, -0.1, 0.2] + [0.0] * 45            # le perdite sicure non gonfiano lo sconto, ma contano nel numero
    assert 0 < E.soglia_versioni(tante) < 1 and E.soglia_versioni(tante) > E.soglia_versioni([0.1, -0.1, 0.2])
    assert E.soglia_versioni([-5.0] * 48) == pytest.approx(E.soglia_versioni([-9.0] * 48)) and E.soglia_versioni([-5.0] * 48) > 0.5


def test_mesi_in_guadagno():
    x = pd.Series(0.0, index=GIORNI); x[x.index.month <= 6] = 0.001; x[x.index.month > 6] = -0.001
    assert E.mesi_in_guadagno(x) == pytest.approx(50) and E.esame(x, [0.0])["mesi_in_guadagno"] == pytest.approx(50)


# --- le spese
def test_differenza_di_notte_costa_di_piu():
    giorno, notte = pd.Timestamp("2023-06-14 14:00"), pd.Timestamp("2023-06-14 21:10")                # 10:00 e 17:10 di New York
    for c in ("EURUSD", "GBPJPY"): a, b = S.differenza(c, [giorno, notte]); assert S.RICARICO < a < 0.0005 and b - S.RICARICO > 2 * (a - S.RICARICO)      # il ricarico è uguale a ogni ora
    assert S.differenza("USDTRY", [giorno])[0] > S.differenza("EURUSD", [giorno])[0]


def test_interessi_della_notte():
    mar, mer, gio = pd.to_datetime(["2024-06-11", "2024-06-12", "2024-06-13"])
    compra, vende = S.notte("USDJPY", [mar], 1)[0], S.notte("USDJPY", [mar], -1)[0]
    assert compra > 0 > vende and abs(compra + vende + 2 * S.MARGINE_BASE / 360) < 1e-12              # il margine si paga nei due versi
    assert S.notte("USDJPY", [mer], 1)[0] == pytest.approx(3 * compra, rel=.01) and S.notte("USDCAD", [gio], 1)[0] == pytest.approx(3 * S.notte("USDCAD", [mar], 1)[0], rel=.01)
    assert S.notte("USDJPY", ["2024-06-15"], 1)[0] == 0                                               # sabato


def test_tasso_noto_il_giorno_prima():
    t = S.tassi(); assert t.loc["2022-06-16", "USD"] == pytest.approx(0.00875) and not t.isna().any().any()     # alzato il 15 giugno 2022, in vigore dal 16: si vede dal 17


def test_tutte_le_coppie_hanno_tasso_e_differenza():
    assert len(coppie.TUTTE) == 48 and set(S._tabella()) == set(coppie.TUTTE)
    assert {x for c in coppie.TUTTE for x in (c[:3], c[3:])} <= set(S.tassi().columns)


# --- i dati
def test_pulizia():
    i = pd.date_range("2023-06-14 10:00", periods=60, freq="min"); d = pd.DataFrame({k: 1.1 for k in "ohlc"}, index=i); d.iloc[30] = 1.3
    fine = pd.DataFrame({k: 1.1 for k in "ohlc"}, index=pd.to_datetime(["2023-06-17 12:00", "2023-06-16 21:30"])); p = dati.pulisci(pd.concat([d, d.iloc[:3], fine]))
    assert len(p) == 59 and p["c"].max() == 1.1
    passo = d.copy(); passo.iloc[30:] = 1.3; assert len(dati.pulisci(passo)) == 60                     # un salto vero (franco 2015) resta


def test_guadagno():
    assert dati.guadagno("EURUSD", 1.0, 1.01, 1) == pytest.approx(.01) and dati.guadagno("USDJPY", 100., 101., -1, 1 / 100, 1 / 101) == pytest.approx(-.0099, rel=.01)


def test_niente_prezzi_nel_repository():
    t = subprocess.run(["git", "ls-files", "forex"], cwd=F.parent, capture_output=True, text=True).stdout
    assert "/dati/" not in t and ".parquet" not in t
