"""Le parti nuove della prova 55 (il mese del dividendo): il segnale «nel mese» / «fuori mese» dalle sole date di stacco passate, il minimo
di 20 titoli per parte, e il programma intero su dati finti piccoli (senza le chiavi di Alpaca e senza prezzi veri)."""
import shutil
from datetime import date

import numpy as np
import pandas as pd

from stock.prove import p001, p055


def ogni_anno(mesi, anni=range(2015, 2026), giorno=15):
    return [date(y, m, giorno) for y in anni for m in mesi]


def test_date_di_servizio():
    assert p055.un_anno_prima(date(2024, 2, 29)) == date(2023, 2, 28)
    assert p055.un_anno_prima(date(2018, 1, 31)) == date(2017, 1, 31)
    assert p055.mese_dopo(date(2017, 12, 29)) == (2018, 1)
    assert p055.mese_dopo(date(2018, 1, 31)) == (2018, 2)


def test_chi_paga_ogni_trimestre():
    st = {"Q": ogni_anno((2, 5, 8, 11))}
    assert p055.nel_e_fuori(st, ["Q"], date(2018, 1, 31)) == (["Q"], [])        # febbraio 2017: nel mese
    assert p055.nel_e_fuori(st, ["Q"], date(2018, 2, 28)) == ([], ["Q"])        # marzo 2017 niente: fuori mese
    assert p055.nel_e_fuori(st, ["Q"], date(2018, 4, 30)) == (["Q"], [])        # maggio 2017
    assert p055.nel_e_fuori(st, ["Q"], date(2018, 3, 29)) == ([], ["Q"])


def test_chi_paga_una_volta_l_anno():
    st = {"A": [date(2017, 6, 9), date(2018, 6, 8)]}
    assert p055.nel_e_fuori(st, ["A"], date(2018, 5, 31)) == (["A"], [])        # giugno 2017
    assert p055.nel_e_fuori(st, ["A"], date(2018, 1, 31)) == ([], ["A"])        # paga (giugno 2017), ma non a febbraio
    assert p055.nel_e_fuori(st, ["A"], date(2018, 6, 29)) == ([], ["A"])        # luglio 2017 niente; paga per giugno 2018
    solo = {"A": [date(2017, 6, 9)]}
    assert p055.nel_e_fuori(solo, ["A"], date(2018, 7, 31)) == ([], [])         # più di 12 mesi: non paga più


def test_chi_non_paga_e_chi_non_e_membro():
    st = {"N": [], "X": ogni_anno((2, 5, 8, 11))}
    assert p055.nel_e_fuori(st, ["N", "Z"], date(2018, 1, 31)) == ([], [])      # senza stacchi, o senza archivio: in nessuna parte
    assert p055.nel_e_fuori(st, ["N"], date(2018, 1, 31)) == ([], [])           # X paga ma non è membro quel mese


def test_il_dividendo_dell_anno_prima_nel_mese_giusto():
    assert p055.nel_e_fuori({"V": [date(2017, 2, 10)]}, ["V"], date(2018, 1, 31)) == (["V"], [])
    assert p055.nel_e_fuori({"V": [date(2016, 2, 10)]}, ["V"], date(2018, 1, 31)) == ([], [])     # due anni prima: non paga
    assert p055.nel_e_fuori({"D": [date(2017, 1, 5)]}, ["D"], date(2017, 12, 29)) == (["D"], [])   # dicembre → gennaio dell'anno
    assert p055.nel_e_fuori({"D": [date(2018, 1, 5)]}, ["D"], date(2017, 12, 29)) == ([], [])      # gennaio 2018 è futuro


def test_niente_date_future_e_i_bordi_della_finestra():
    assert p055.nel_e_fuori({"F": [date(2018, 2, 10)]}, ["F"], date(2018, 1, 31)) == ([], [])     # solo uno stacco futuro
    # lo stacco futuro di febbraio 2018 non porta «nel mese» chi un anno prima a febbraio non ha staccato
    assert p055.nel_e_fuori({"F": [date(2017, 3, 1), date(2018, 2, 10)]}, ["F"], date(2018, 1, 31)) == ([], ["F"])
    assert p055.nel_e_fuori({"G": [date(2018, 1, 31)]}, ["G"], date(2018, 1, 31)) == ([], ["G"])  # lo stacco del giorno conta
    assert p055.nel_e_fuori({"H": [date(2017, 1, 31)]}, ["H"], date(2018, 1, 31)) == ([], [])     # un anno prima esatto: fuori
    assert p055.nel_e_fuori({"H": [date(2017, 2, 1)]}, ["H"], date(2018, 1, 31)) == (["H"], [])


def test_meno_di_20_titoli_in_una_parte_niente():
    nel, fuori = [f"N{i:02d}" for i in range(20)], [f"F{i:02d}" for i in range(40)]
    assert p055.scelta(nel, fuori) == (nel, fuori)
    assert p055.scelta(nel[:19], fuori) == ([], [])
    assert p055.scelta(nel, fuori[:19]) == ([], [])
    assert p055.scelta(list(reversed(nel)), fuori)[0] == nel                    # in ordine alfabetico


def test_pesi_e_giro():
    w = p055.pesi_voluti(["a", "b"], ["c"])
    assert w == {"a": 0.25, "b": 0.25, "c": -0.5}
    assert p055.pesi_voluti([], []) == {}
    assert p055.giro({}, w) == 1.0 and p055.giro(w, w) == 0.0
    assert abs(p055.giro(w, p055.pesi_voluti(["a"], ["c", "d"])) - 1.0) < 1e-12   # a +0,25, b −0,25, c +0,25, d −0,25


# --- il programma intero su dati finti -------------------------------------------------------------------------------------------------
CICLI = {"A": ((1, 4, 7, 10), 25), "B": ((2, 5, 8, 11), 22), "C": ((3, 6, 9, 12), 15)}


def _mondo():
    giorni = [d.date() for d in pd.bdate_range("2015-11-02", "2024-12-31")]
    fini = sorted({max(d for d in giorni if (d.year, d.month) == (y, m)) for y in range(2016, 2025) for m in range(1, 13)})
    stacchi = {}
    for nome, (mesi, n) in CICLI.items():
        for i in range(n):
            stacchi[f"{nome}{i:02d}"] = ogni_anno(mesi, range(2015, 2025), 10 + i % 10)
    for i in range(24):
        stacchi[f"Y{i:02d}"] = ogni_anno((1 + i % 12,), range(2015, 2025), 12)
    for i in range(30):
        stacchi[f"N{i:02d}"] = []
    membri = {g: set(stacchi) | {"MANCA"} for g in fini}
    rng = np.random.default_rng(7)
    barre, rett = {}, {}
    mesi_g = np.array([(d.year, d.month) for d in giorni])
    for s, st in stacchi.items():
        mesi_div = {d.month for d in st}
        premio = np.array([0.002 if m in mesi_div else 0.0 for _, m in mesi_g])
        r = rng.normal(0.0003, 0.012, len(giorni)) + premio
        close = 20 + 30 * rng.random() * np.exp(np.cumsum(r)) / np.exp(r[0])
        apertura = close * (1 + rng.normal(0, 0.002, len(giorni)))
        t = pd.DatetimeIndex([pd.Timestamp(d) + pd.Timedelta(hours=5) for d in giorni]).tz_localize("UTC")
        barre[s] = pd.DataFrame({"open": apertura, "high": np.maximum(apertura, close) * 1.003,
                                 "low": np.minimum(apertura, close) * 0.997, "close": close, "dividendo": 0.0,
                                 "frazionamento": 1.0}, index=t)
        rett[s] = pd.Series(close, index=pd.Index(giorni))
    spy = pd.Series(300 * np.exp(np.cumsum(rng.normal(0.0004, 0.01, len(giorni)))), index=pd.Index(giorni))
    return fini, membri, stacchi, barre, rett, spy


def test_il_programma_intero_su_dati_finti(tmp_path, monkeypatch):
    fini, membri, stacchi, barre, rett, spy = _mondo()
    shutil.copytree(p001.QUI / "serie", tmp_path / "serie")

    def prepara(s, fino, tipo_raw, tipo_az):
        if s not in barre:
            raise FileNotFoundError(s)
        return barre[s], rett[s], []

    def spy_tra(simbolo, dal, al):
        x = spy[(spy.index >= dal) & (spy.index <= al)]
        return x.pct_change().dropna()

    monkeypatch.setattr(p055, "fine_mese", lambda: (fini, membri))
    monkeypatch.setattr(p055, "scarica", lambda *a, **k: [])
    monkeypatch.setattr(p055, "prepara_titolo", prepara)
    monkeypatch.setattr(p055, "carica_stacchi", lambda simboli, tipo: {s: stacchi.get(s, []) for s in simboli})
    monkeypatch.setattr(p055, "comprare_e_tenere", spy_tra)
    monkeypatch.setattr(p055, "RISULTATI", tmp_path / "P055_risultati.md")
    monkeypatch.setattr(p001, "QUI", tmp_path)                  # carica_serie e salva_serie: nella cartella finta
    tenuto = {}
    vera = p055.calcola
    monkeypatch.setattr(p055, "calcola", lambda finta=False: tenuto.setdefault("c", vera(finta)))
    p055.main()

    c = tenuto["c"]
    assert c["decisioni"] == 96 and c["senza"] == ["MANCA (FileNotFoundError)"]
    # il ciclo C (15 titoli più 2 annuali «nel mese») resta sotto i 20: i mesi tenuti di marzo, giugno, settembre e dicembre saltano
    assert {d.month for d in c["saltati"]} == {3, 6, 9, 12} and len(c["saltati"]) == 32
    cont = pd.DataFrame(c["conteggi"], columns=["mese", "nel", "fuori"])
    assert set(cont.loc[cont["mese"].map(lambda d: d.month) == 1, "nel"]) == {27}          # 25 del ciclo A + 2 annuali
    assert set(cont["nel"] + cont["fuori"]) == {86}                                          # chi paga: 62 a trimestre + 24 annuali
    ls = np.array([x for _, x in c["mesi"]])
    assert len(ls) == 64 and ls.mean() > 0.02                 # il premio messo nei mesi del dividendo si vede, e con il segno giusto
    assert c["g"]["costi"].index.min() == date(2017, 1, 2)   # il primo giorno con le posizioni: gennaio 2017 (calendario finto)
    testo = (tmp_path / "P055_risultati.md").read_text()
    assert "# Prova 55 — risultati" in testo and "**Esito da sola**" in testo and "Esito: " in testo
    assert "nan" not in testo.split("| | La strategia")[1]
    assert (tmp_path / "serie" / "P055_mese_del_dividendo.csv").exists() and (tmp_path / "serie" / "P055_miscela.csv").exists()
