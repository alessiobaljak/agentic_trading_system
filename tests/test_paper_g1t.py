"""G1 con la tendenza dei 20 giorni di ogni moneta nel paper (prova 275, decisione del proprietario del 19 dicembre 2026).

Parità del filtro del bot (`bot/portafoglio/f5.py`, `tendenza_20`, `filtro_tendenza`) con la ricerca
(`research/programma7/duecentosettantacinquesima.py`, `tendenze` T1 e `pesi_sm`), e separazione da G1: file, rami e interruttori suoi.
"""
import numpy as np
import pandas as pd
import pytest

from bot.portafoglio import f5
from bot.portafoglio.f5 import PaperF5, PaperF5T, PaperF5TB, PaperF5TC, PaperF5TL, PaperG1, PaperG1T, PaperG1TM, filtro_tendenza, tendenza_20, tetto_per_moneta
from research.programma7 import duecentosettantacinquesima as p275


def test_la_tendenza_usa_solo_i_giorni_prima():
    m = 100
    chiusure = {d: 1.0 for d in range(m - 20, m)}
    chiusure[m - 1] = 2.0                                   # sopra la media
    chiusure[m] = 0.001                                     # la candela del giorno, ancora aperta: non conta
    assert tendenza_20(chiusure, m) == 1
    chiusure[m - 1] = 0.5
    assert tendenza_20(chiusure, m) == -1
    del chiusure[m - 7]                                     # una chiusura mancante: «d'accordo»
    assert tendenza_20(chiusure, m) == 0
    piatte = {d: 3.0 for d in range(m - 20, m)}
    assert tendenza_20(piatte, m) == 0                      # segno zero: «d'accordo»


def test_la_tendenza_e_quella_della_ricerca():
    rng = np.random.default_rng(275)
    T, S = 60, 6
    C = np.exp(np.cumsum(rng.normal(0, 0.03, (T, S)), axis=0))
    C[30, 2] = np.nan                                       # un buco: la ricerca dà 0 per i 20 giorni dopo
    idx = np.arange(25, T)
    ricerca = p275.tendenze({"close": C}, idx)["T1"]
    for k, i in enumerate(idx):
        for j in range(S):
            chiusure = {d: C[d, j] for d in range(T) if np.isfinite(C[d, j])}
            assert tendenza_20(chiusure, int(i)) == int(ricerca[k, j]), (i, j)


@pytest.mark.parametrize("modo", ["s", "m"])
def test_il_filtro_e_quello_della_ricerca(modo):
    rng = np.random.default_rng(19 if modo == "s" else 20)
    for prova in range(200):
        S = 40
        nl, nc = rng.integers(3, 15), rng.integers(3, 15)
        scelte = rng.permutation(S)
        lunghi, corti = scelte[:nl], scelte[nl:nl + nc]
        sig = rng.uniform(0.02, 0.1, S)
        W1 = np.zeros((1, S))
        W1[0, lunghi] = (1 / sig[lunghi]) / (1 / sig[lunghi]).sum()
        W1[0, corti] = -(1 / sig[corti]) / (1 / sig[corti]).sum()
        tend = rng.integers(-1, 2, (1, S)).astype(np.int8)
        attesi, _ = p275.pesi_sm(W1, sig[None, :], tend, modo)
        nomi = [f"M{j:02d}USDT" for j in range(S)]
        pesi = {nomi[j]: float(W1[0, j]) for j in range(S) if W1[0, j] != 0}
        nuovi, info = filtro_tendenza(pesi, {nomi[j]: float(sig[j]) for j in range(S)}, {nomi[j]: int(tend[0, j]) for j in range(S)}, modo)
        for j in range(S):
            assert nuovi.get(nomi[j], 0.0) == pytest.approx(float(attesi[0, j]), abs=1e-12), (prova, j)
        for nome, segno in (("comprato", 1.0), ("venduto", -1.0)):
            somma = sum(w for w in nuovi.values() if w * segno > 0)
            assert somma == pytest.approx(segno, abs=1e-12)
            assert info[nome]["monete"] == sum(1 for w in pesi.values() if w * segno > 0)


def test_meno_di_5_d_accordo_il_lato_resta_com_e():
    pesi = {f"A{i}": 0.25 for i in range(4)} | {f"B{i}": -0.2 for i in range(5)}
    sigma = {s: 0.05 for s in pesi}
    tend = {s: -1 for s in pesi}                            # tutte giù: 0 comprate d'accordo, 5 vendute d'accordo
    tend["A0"] = 1
    nuovi, info = filtro_tendenza(pesi, sigma, tend, "s")
    assert {s: nuovi[s] for s in pesi if s.startswith("A")} == {s: pesi[s] for s in pesi if s.startswith("A")}
    assert not info["comprato"]["applicato"] and info["comprato"]["contro"] == 3
    assert not info["venduto"]["applicato"] and info["venduto"]["contro"] == 0


def test_g1t_e_g1tm_hanno_file_rami_e_interruttori_loro():
    classi = (PaperG1, PaperG1T, PaperG1TM)
    for attributo in ("RAMO", "ETICHETTA", "INTERRUTTORE_DI_SERIE", "FILE_DI_SERIE"):
        valori = [getattr(c, attributo) for c in classi]
        assert len(set(valori)) == 3, attributo
    assert PaperG1T.MODO_TENDENZA == "s" and PaperG1TM.MODO_TENDENZA == "m"
    for c in (PaperG1T, PaperG1TM):
        assert not (c.MISURA_SCARTI or c.PUBBLICA_FUNDING or c.LETTURA_ORARIA)
        assert c.ESPOSIZIONE == PaperG1.ESPOSIZIONE == 1.5


def test_g1t_filtra_i_pesi_di_g1_senza_toccare_la_banda(monkeypatch, tmp_path):
    m = 20_000
    pesi = {f"L{i}": 0.1 for i in range(10)} | {f"C{i}": -0.1 for i in range(10)}
    lunghi, corti = {s for s in pesi if s[0] == "L"}, {s for s in pesi if s[0] == "C"}
    monkeypatch.setattr(PaperG1, "pesi_del_lunedi", lambda self, m, st: (dict(pesi), set(lunghi), set(corti), 100))
    b = PaperG1T(None, file_stato=tmp_path / "g1t.json", interruttore=tmp_path / "acceso")
    rng = np.random.default_rng(1)
    giornaliere = {}
    for s in pesi:
        su = s in ("L0", "L1", "C0")                         # L0, L1 su (d'accordo); C0 su (contro); le altre giù
        base = np.linspace(1.0, 1.5 if su else 0.6, 40) * (1 + rng.normal(0, 0.001, 40))
        giornaliere[s] = {m - 39 + i: (base[i], base[i], 1e9) for i in range(40)}
    b._ultime_giornaliere = giornaliere
    nuovi, nl, nc, n_uni = b.pesi_del_lunedi(m, {})
    assert nl == lunghi and nc == corti and n_uni == 100     # la banda di G1 non cambia
    assert set(s for s, w in nuovi.items() if w > 0) == set(f"L{i}" for i in range(10))   # comprato: solo 2 d'accordo, resta com'è
    assert "C0" not in nuovi and all(nuovi[f"C{i}"] < 0 for i in range(1, 10))        # venduto: 9 d'accordo, esce C0
    assert sum(w for w in nuovi.values() if w < 0) == pytest.approx(-1.0)
    assert b._filtro_tendenza["venduto"] == {"monete": 10, "contro": 1, "applicato": True}
    assert b._filtro_tendenza["comprato"]["applicato"] is False


def test_il_bot_le_fa_girare_subito_dopo_g1_e_il_demo():
    from pathlib import Path
    testo = (Path(__file__).resolve().parents[1] / "bot" / "main.py").read_text(encoding="utf-8")
    i = testo[testo.index("    def run(self"):].index          # il giro (il conto vero rigira anche fra un paper lungo e l'altro)
    assert i("self.paper_g1.tick(") < i("self.demo_g1.tick(") < i("self.paper_g1t.tick(") < i("self.paper_g1tm.tick(") < i("self.paper_g11.tick(")
    # 23 dicembre 2026: le tre F5 con la tendenza subito dopo F5, poi il conto vero e il secondo demo che ne può eseguire una, prima di G1
    assert i("self.paper_f5.tick(") < i("self.paper_f5t.tick(") < i("self.paper_f5tc.tick(") < i("self.paper_f5tb.tick(") \
        < i("self.conto_vero.tick(") < i("self.demo_f5tc.tick(") < i("self.paper_g1.tick(")
    assert "PaperG1T(self.fb)" in testo and "PaperG1TM(self.fb)" in testo
    import re
    for nome, fonte in (("paper_g1t", "paper_g1"), ("paper_g1tm", "paper_g1"), ("paper_f5t", "paper_f5"), ("paper_f5tc", "paper_f5"), ("paper_f5tb", "paper_f5")):   # C410: la fonte giusta, non un prefisso
        assert re.search(rf"^\s*self\.{nome}\.fonte = self\.{fonte}\s*$", testo, re.M), nome


class _G1Finta:
    """Il paper di G1 visto da G1T: acceso, con la decisione del giorno in memoria (o no) e il suo stato su file."""

    def __init__(self, risultato=None, giornaliere=None, ultimo=0, acceso=True):
        self._ultimo_risultato = risultato
        self._ultime_giornaliere = giornaliere
        self._ultimo = ultimo
        self._acceso = acceso

    def acceso(self):
        return self._acceso

    def carica(self):
        return {"ultimo_lunedi": self._ultimo} if self._ultimo else {}


def _giornaliere(m, su):
    out = {}
    for s, sale in su.items():
        base = np.linspace(1.0, 1.5 if sale else 0.6, 40)
        out[s] = {m - 39 + i: (base[i], base[i], 1e9) for i in range(40)}
    return out


def _non_chiamare(*a, **k):
    raise AssertionError("G1T non deve scaricare niente quando G1 ha appena deciso")


def test_g1t_parte_dalla_decisione_di_g1_senza_scaricare(tmp_path):
    m = 20_000
    pesi = {f"L{i}": 0.1 for i in range(10)} | {f"C{i}": -0.1 for i in range(10)}
    su = {s: (s in ("L0", "L1", "C0") or s.startswith("L")) for s in pesi}      # tutte le comprate su, C0 su (contro)
    fonte = _G1Finta((m, dict(pesi), {s for s in pesi if s[0] == "L"}, {s for s in pesi if s[0] == "C"}, 100), _giornaliere(m, su))
    for classe, modo in ((PaperG1T, "s"), (PaperG1TM, "m")):
        b = classe(None, chiedi=_non_chiamare, file_stato=tmp_path / f"{modo}.json", interruttore=tmp_path / "acceso")
        b.fonte = fonte
        nuovi, nl, nc, n_uni = b.pesi_del_lunedi(m, {})
        assert n_uni == 100 and nl == fonte._ultimo_risultato[2] and nc == fonte._ultimo_risultato[3]
        assert b._filtro_tendenza["dati"] == "fonte" and b._filtro_tendenza["venduto"]["contro"] == 1
        if modo == "s":
            assert "C0" not in nuovi
        else:
            assert nuovi["C0"] < 0 and abs(nuovi["C0"]) < abs(nuovi["C1"])
        assert fonte._ultimo_risultato[1] == pesi                                     # i pesi di G1 non si toccano


def test_g1t_aspetta_g1_che_non_ha_ancora_deciso(tmp_path):
    m = 20_000
    vecchio = (m - 1, {"L0": 1.0}, {"L0"}, set(), 100)
    b = PaperG1T(None, chiedi=_non_chiamare, file_stato=tmp_path / "g1t.json", interruttore=tmp_path / "acceso")
    b.fonte = _G1Finta(vecchio, {"L0": {}}, ultimo=m - 1)
    assert b.pesi_del_lunedi(m, {}) is None                                        # si riprova fra 30 minuti, senza scaricare


def test_g1t_scarica_da_sola_se_g1_e_spento_o_ha_deciso_prima_di_un_riavvio(monkeypatch, tmp_path):
    m = 20_000
    pesi = {f"L{i}": 0.2 for i in range(5)} | {f"C{i}": -0.2 for i in range(5)}
    chiamate = []

    def propria(self, m, st):
        chiamate.append(m)
        self._ultime_giornaliere = _giornaliere(m, {s: s[0] == "L" for s in pesi})
        return dict(pesi), {s for s in pesi if s[0] == "L"}, {s for s in pesi if s[0] == "C"}, 50

    monkeypatch.setattr(PaperG1, "pesi_del_lunedi", propria)
    for fonte in (None, _G1Finta(acceso=False), _G1Finta(None, None, ultimo=m)):
        b = PaperG1T(None, file_stato=tmp_path / "g1t.json", interruttore=tmp_path / "acceso")
        b.fonte = fonte
        r = b.pesi_del_lunedi(m, {})
        assert r is not None and r[3] == 50 and b._filtro_tendenza["dati"] == "propri"
    assert chiamate == [m, m, m]


def test_g1_tiene_in_memoria_la_decisione_del_giorno():
    import inspect
    sorgente = inspect.getsource(f5.PaperF5.pesi_del_lunedi)
    assert "self._ultimo_risultato = (m, dict(pesi), set(lunghi), set(corti), len(uni))" in sorgente


def test_f5t_parte_dalla_decisione_del_lunedi_di_f5_con_le_chiusure_fino_alla_domenica(tmp_path):
    lunedi = 20_000 - ((20_000 + 3) % 7)                     # un lunedi' (giorno dall'epoca)
    assert (lunedi + 3) % 7 == 0
    pesi = {f"L{i}": 0.1 for i in range(10)} | {f"C{i}": -0.1 for i in range(10)}
    su = {s: s.startswith("L") or s == "C0" for s in pesi}
    giornaliere = _giornaliere(lunedi, su)
    giornaliere["C1"][lunedi] = (1.0, 999.0, 1e9)            # la candela del lunedi', ancora aperta: non deve contare
    fonte = _G1Finta((lunedi, dict(pesi), {s for s in pesi if s[0] == "L"}, {s for s in pesi if s[0] == "C"}, 100), giornaliere)
    b = PaperF5T(None, chiedi=_non_chiamare, file_stato=tmp_path / "f5t.json", interruttore=tmp_path / "acceso")
    b.fonte = fonte
    nuovi, nl, nc, n_uni = b.pesi_del_lunedi(lunedi, {})
    assert "C0" not in nuovi and nuovi["C1"] < 0                 # C0 sale (contro), C1 scende fino alla domenica
    assert b._filtro_tendenza["dati"] == "fonte" and b._filtro_tendenza["venduto"]["contro"] == 1
    assert b.giorno_di_decisione(lunedi + 4) == lunedi           # decide il lunedi', come F5
    assert PaperF5T.ESPOSIZIONE == PaperF5.ESPOSIZIONE == 1.5


def test_f5t_ha_file_rami_e_interruttore_suoi():
    for attributo in ("RAMO", "ETICHETTA", "INTERRUTTORE_DI_SERIE", "FILE_DI_SERIE"):
        assert getattr(PaperF5T, attributo) != getattr(PaperF5, attributo)
    assert PaperF5T.MODO_TENDENZA == "s" and not (PaperF5T.MISURA_SCARTI or PaperF5T.PUBBLICA_FUNDING or PaperF5T.LETTURA_ORARIA)


def test_il_tetto_e_quello_della_ricerca():
    from research.programma7 import duecentottantaduesima as p282
    rng = np.random.default_rng(282)
    for _ in range(200):
        S = 30
        W = np.zeros((1, S))
        nl, nc = rng.integers(5, 15), rng.integers(5, 15)
        sc = rng.permutation(S)
        w = rng.pareto(1.2, S) + 0.01
        W[0, sc[:nl]] = w[sc[:nl]] / w[sc[:nl]].sum()
        W[0, sc[nl:nl + nc]] = -w[sc[nl:nl + nc]] / w[sc[nl:nl + nc]].sum()
        attesi, cont = p282.tetto(W, 0.30)
        nuovi, contanti = tetto_per_moneta({f"M{j}": float(W[0, j]) for j in range(S) if W[0, j]}, 0.30, 1.5)
        for j in range(S):
            assert nuovi.get(f"M{j}", 0.0) == pytest.approx(float(attesi[0, j]), abs=1e-12)
        assert contanti["comprato"] == pytest.approx(cont[0, 0], abs=1e-12) and contanti["venduto"] == pytest.approx(cont[0, 1], abs=1e-12)
        assert max(abs(v) * 1.5 for v in nuovi.values()) <= 0.30 + 1e-9


def test_f5tc_e_f5t_con_il_tetto_al_lunedi(tmp_path):
    lunedi = 20_000 - ((20_000 + 3) % 7)
    pesi = {"L0": 0.6} | {f"L{i}": 0.4 / 9 for i in range(1, 10)} | {f"C{i}": -0.1 for i in range(10)}
    giornaliere = _giornaliere(lunedi, {s: s.startswith("L") for s in pesi})
    fonte = _G1Finta((lunedi, dict(pesi), {s for s in pesi if s[0] == "L"}, {s for s in pesi if s[0] == "C"}, 100), giornaliere)
    b = PaperF5TC(None, chiedi=_non_chiamare, file_stato=tmp_path / "f5tc.json", interruttore=tmp_path / "acceso")
    b.fonte = fonte
    nuovi, nl, nc, n_uni = b.pesi_del_lunedi(lunedi, {})
    assert nuovi["L0"] * 1.5 == pytest.approx(0.30)                                 # 90% del capitale prima, 30% dopo il tetto
    assert sum(w for w in nuovi.values() if w > 0) == pytest.approx(1.0)
    assert b._filtro_tendenza["tetto"] == 0.30 and b._filtro_tendenza["contanti"]["comprato"] == pytest.approx(0.0)
    for attributo in ("RAMO", "ETICHETTA", "INTERRUTTORE_DI_SERIE", "FILE_DI_SERIE"):
        assert getattr(PaperF5TC, attributo) != getattr(PaperF5T, attributo)


def test_f5tb_ha_il_tetto_al_50_e_file_suoi():
    assert PaperF5TB.TETTO == 0.50 and PaperF5TC.TETTO == 0.30
    for attributo in ("RAMO", "ETICHETTA", "INTERRUTTORE_DI_SERIE", "FILE_DI_SERIE"):
        assert len({getattr(c, attributo) for c in (PaperF5T, PaperF5TC, PaperF5TB)}) == 3


def test_f5tl_filtra_solo_le_comprate_come_la_prova_302(tmp_path):
    """La variante SQ-C (prova 302): lato comprato del filtro, lato venduto di F5, poi il tetto del 50%; stesse formule della ricerca."""
    from research.programma7 import duecentottantaduesima as p282
    rng = np.random.default_rng(302)
    lunedi = 20_000 - ((20_000 + 3) % 7)
    for prova in range(20):
        su = {f"L{i}": bool(rng.integers(0, 2)) for i in range(12)} | {f"C{i}": bool(rng.integers(0, 2)) for i in range(12)}
        w = rng.uniform(0.2, 1.0, 24)
        pesi = {f"L{i}": float(w[i] / w[:12].sum()) for i in range(12)} | {f"C{i}": -float(w[12 + i] / w[12:].sum()) for i in range(12)}
        giornaliere = _giornaliere(lunedi, su)
        fonte = _G1Finta((lunedi, dict(pesi), {s for s in pesi if s[0] == "L"}, {s for s in pesi if s[0] == "C"}, 100), giornaliere)
        b = PaperF5TL(None, chiedi=_non_chiamare, file_stato=tmp_path / "f5tl.json", interruttore=tmp_path / "acceso")
        b.fonte = fonte
        nuovi, *_ = b.pesi_del_lunedi(lunedi, {})
        nomi = sorted(pesi)
        chiusure = {s: {d: v[1] for d, v in giornaliere[s].items()} for s in nomi}
        W = np.array([[pesi[s] for s in nomi]])
        sig = np.array([[f5.sigma_30(chiusure[s], lunedi) for s in nomi]])
        T1 = np.array([[tendenza_20(chiusure[s], lunedi) for s in nomi]], dtype=np.int8)
        WT = p275.pesi_sm(W, sig, T1, "s")[0]
        attesi, _ = p282.tetto(np.where(W > 0, WT, W), 0.50)
        assert [nuovi.get(s, 0.0) for s in nomi] == pytest.approx(list(attesi[0]), abs=1e-12), prova
