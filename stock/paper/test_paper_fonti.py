"""Fonti del paper (19/12/2026: FRED risponde 403 a questa macchina): una fonte giu' ferma solo le linee che la usano, le altre scrivono
come sempre; la riserva del DFF (New York Fed) si usa solo se da' gli stessi numeri delle copie FRED salvate; nessuna riga gia' scritta
cambia. La 116 usa il DTB3 solo nei giorni con la quota sotto 1: senza il DTB3 non e' ferma, scrive fino al giorno prima del primo
giorno al 50% e poi aspetta. Dati finti, senza rete."""
import pandas as pd
import pytest
import requests

from stock.paper import aggiorna as A
from stock.paper.test_paper_avanti import _dati, _ora

ORA = "2027-01-15"
DTB3_LINEE = {"60-V1", "60-V5", "88-IEF-fine-mese", "96-volatilità"}
N116 = "116-DIX-GEX"


def _csv(cartella):
    f = pd.read_csv(cartella / A.NOME_CSV)
    return f.sort_values(["data", "linea", "tipo"]).reset_index(drop=True)


def _senza(dati, *fonti):
    out = {k: v for k, v in dati.items() if k not in fonti}
    out["errori"] = {k: "HTTPError('403 Client Error: Forbidden')" for k in fonti}
    return out


def _prefisso_116(f, pieno):
    """Senza il DTB3 la 116 scrive le righe di `pieno` fino al giorno prima del primo giorno con la quota sotto 1 (meta' in contanti), poi
    niente: nessuna riga con un tasso che non c'e'."""
    a = f[f["linea"] == N116].reset_index(drop=True)
    p = pieno[pieno["linea"] == N116].reset_index(drop=True)
    g = p[p["tipo"] == "giorno"]
    primo = g[g["quota"].str.split("=").str[1].astype(float) < 1]["data"].min()
    assert isinstance(primo, str) and primo > "2026-12-21"            # nei dati finti il primo giorno al 50% non e' la partenza
    pd.testing.assert_frame_equal(a, p[p["data"] < primo].reset_index(drop=True))


def _confronta(f, pieno, ferme, dtb3_giu=False):
    """Le linee ferme non scrivono; le altre come in `pieno`, con gli stessi numeri; con il DTB3 giu' la 116 (che non e' ferma) come
    `_prefisso_116`."""
    assert not f["linea"].isin(set(ferme)).any()
    escluse = set(ferme) | ({N116} if dtb3_giu else set())
    pd.testing.assert_frame_equal(f[~f["linea"].isin(escluse)].reset_index(drop=True), pieno[~pieno["linea"].isin(escluse)].reset_index(drop=True))
    if dtb3_giu:
        _prefisso_116(f, pieno)


@pytest.fixture(scope="module")
def pieno(tmp_path_factory):
    d = tmp_path_factory.mktemp("pieno")
    A.aggiorna(_dati(), d, _ora(ORA))
    return _csv(d)


def test_fonti_dichiarate():
    assert set(A.FONTI) == set(A.LINEE)
    assert {n for n in A.LINEE if "DTB3" in A.FONTI[n]} == DTB3_LINEE
    assert {n for n in A.LINEE if "DFF" in A.FONTI[n]} == {"60-V1", "60-V5", "61-V1", "61-V2"}
    assert {n for n in A.LINEE if "EPU" in A.FONTI[n]} == {"56-incertezza"}
    assert A.FONTI["SPY"] == A.FONTI["SPY-apertura"] == ("SPY",) and A.FONTI["QQQ"] == ("QQQ",)
    assert set(A.SENZA_RISERVA) == {"DTB3", "EPU"}                # DFF ha la riserva della New York Fed, le altre due no
    assert A.FONTI[N116] == ("SPY_116", "DIX") and A.NOMI_FONTI["SPY_116"] == "Alpaca SPY"   # il DTB3 della 116: solo con la quota sotto 1


@pytest.mark.parametrize("fonte", ["DTB3", "DFF", "EPU", "VIX9D", "VIX_Y", "QQQ", "TLT", "IEF", "SPY_96", "P13", "SPY", "DIX", "SPY_116"])
def test_fonte_giu_ferma_solo_le_sue_linee(tmp_path, pieno, fonte):
    out = A.aggiorna(_senza(_dati(), fonte), tmp_path, _ora(ORA))
    colpite = {n for n in A.LINEE if fonte in A.FONTI[n]}
    assert set(out["ferme"]) == colpite and colpite
    _confronta(_csv(tmp_path), pieno, colpite, fonte == "DTB3")   # la linea ferma non scrive righe quel giorno, le altre come sempre
    assert "**Fonti in questo giro**" in out["stato"] and f"{A.NOMI_FONTI[fonte]} non arrivata" in out["stato"]
    assert len(out["stato"].splitlines()) <= 40
    if fonte == "DTB3":
        assert "ferme finche' FRED non torna" in out["stato"]
    if fonte == "EPU":
        assert "policyuncertainty.com non da' gli stessi numeri" in out["stato"]


def test_due_fonti_giu_insieme(tmp_path, pieno):
    """Il caso del 19/12/2026 senza la riserva: FRED giu' per DFF, DTB3 e l'indice; restano 35, QQQ, SPY, SPY-apertura, 20, 50, 13 e 116
    (questa fino al primo giorno al 50%)."""
    out = A.aggiorna(_senza(_dati(), "DFF", "DTB3", "EPU"), tmp_path, _ora(ORA))
    vive = {"35-IBS-QQQ", "QQQ", "SPY", "SPY-apertura", "20-vigilia", "50-VIX9D", *A.LINEE_13, *A.LINEE_13_LEVA, N116, *A.LINEE_153}
    assert set(out["ferme"]) == set(A.LINEE) - vive
    _confronta(_csv(tmp_path), pieno, set(A.LINEE) - vive, True)
    assert len(out["stato"].splitlines()) <= 40


def test_nessuna_riga_riscritta_e_poi_riparte(tmp_path, pieno):
    """Un giro al giorno: DTB3 giu' dal 24/12 al 31/12. Le righe scritte non cambiano mai (il file cresce solo in coda), le linee del DTB3
    restano ferme e le altre vanno avanti; quando FRED torna, il file e' uguale a un giro solo con tutti i dati."""
    dati = _dati()
    giorni = [d for d in pd.bdate_range("2026-12-17", ORA) if d.date() not in A.FESTIVI]
    prima, ultimo_dtb3 = "", None
    for d in giorni:
        giu = pd.Timestamp("2026-12-24") <= d <= pd.Timestamp("2026-12-31")
        out = A.aggiorna(_senza(dati, "DTB3") if giu else dati, tmp_path, _ora(str(d.date())))
        assert not out["avvisi"], out["avvisi"][:2]
        testo = (tmp_path / A.NOME_CSV).read_text(encoding="utf-8")
        assert testo.startswith(prima)                            # nessuna riga riscritta
        prima = testo
        f = pd.read_csv(tmp_path / A.NOME_CSV)
        if giu:
            assert set(out["ferme"]) == DTB3_LINEE
            fino = f[f["linea"].isin(DTB3_LINEE)].groupby("linea")["data"].max().to_dict()
            ultimo_dtb3 = ultimo_dtb3 or fino
            assert fino == ultimo_dtb3                            # ferme: nessuna riga nuova finche' FRED non torna
            assert f[f["linea"] == "SPY"]["data"].max() == str(d.date())   # lo SPY va avanti
        else:
            assert not out["ferme"]
    assert ultimo_dtb3 and all(v < "2026-12-24" for v in ultimo_dtb3.values())
    pd.testing.assert_frame_equal(_csv(tmp_path), pieno)


# ------------------------------------------------------------------ la riserva del DFF
def _effr(fine="2027-02-26", valore=4.0):
    """Tasso finto della New York Fed: solo giorni lavorativi (niente fine settimana ne' feste della borsa usate come feste della Fed)."""
    g = [d for d in pd.bdate_range(A.INIZIO_NYFED, fine) if d.date() not in A.FESTIVI]
    return pd.Series(valore, index=pd.DatetimeIndex(g))


def _copia(tmp_path, serie, nome="copia_fred_DFF.csv"):
    f = tmp_path / nome
    pd.DataFrame({"observation_date": serie.index.strftime("%Y-%m-%d"), "DFF": serie.to_numpy()}).to_csv(f, index=False)
    return f


def test_dff_da_effr():
    e = pd.Series([4.10, 4.12, 4.15], index=pd.to_datetime(["2026-10-08", "2026-10-09", "2026-10-13"]))   # 12/10 festa della Fed
    d = A.dff_da_effr(e)
    assert d.index[0] == pd.Timestamp("2026-10-08") and d.index[-1] == pd.Timestamp("2026-10-13")         # martedi': niente dopo
    assert d["2026-10-10"] == d["2026-10-11"] == d["2026-10-12"] == 4.12 and (d.index == pd.date_range("2026-10-08", "2026-10-13")).all()
    v = A.dff_da_effr(pd.Series([4.14], index=[pd.Timestamp("2026-12-18")]))                              # venerdi': sabato e domenica
    assert list(v.index) == list(pd.date_range("2026-12-18", "2026-12-20")) and (v == 4.14).all()


def test_riserva_usata_solo_se_coincide(tmp_path):
    e = _effr()
    fred = A.dff_da_effr(e)
    fred = fred[fred.index <= "2026-12-12"]
    dff, testo = A.riserva_dff([_copia(tmp_path, fred)], e)
    assert dff.index[0] == pd.Timestamp(A.DA_SCARICARE) and "stessi numeri di FRED" in testo
    vicina = fred.copy()
    vicina.iloc[-3] += 0.004                                      # entro gli arrotondamenti (due decimali)
    A.riserva_dff([_copia(tmp_path, vicina, "vicina.csv")], e)
    diversa = fred.copy()
    diversa.iloc[-3] += 0.01
    with pytest.raises(RuntimeError, match="non usata: 1 valori diversi"):
        A.riserva_dff([_copia(tmp_path, fred, "a.csv"), _copia(tmp_path, diversa, "b.csv")], e)   # basta una copia diversa
    buco = fred.drop(fred.index[100])
    with pytest.raises(RuntimeError, match="non usata: date diverse"):
        A.riserva_dff([_copia(tmp_path, buco, "buco.csv")], e)
    with pytest.raises(RuntimeError, match="nessuna copia FRED"):
        A.riserva_dff([tmp_path / "non_c_e.csv"], e)
    corta = fred[fred.index >= "2026-12-01"]
    with pytest.raises(RuntimeError, match="solo 12 giorni in comune"):
        A.riserva_dff([_copia(tmp_path, corta, "corta.csv")], e)


def test_dff_con_riserva_solo_se_fred_non_risponde(tmp_path, monkeypatch):
    fred = A.dff_da_effr(_effr())
    monkeypatch.setattr(A, "_fred", lambda s: fred)
    monkeypatch.setattr(A, "_effr_nyfed", lambda *a: pytest.fail("con FRED la riserva non si chiede"))
    d, nota = A.dff_con_riserva([])
    assert d is fred and nota is None

    def giu(s):
        raise requests.HTTPError("403 Client Error: Forbidden")
    monkeypatch.setattr(A, "_fred", giu)
    monkeypatch.setattr(A, "_effr_nyfed", lambda *a: _effr())
    d, nota = A.dff_con_riserva([_copia(tmp_path, fred[fred.index <= "2026-12-12"])])
    assert "New York Fed" in nota and "403" in nota
    with pytest.raises(RuntimeError, match="FRED: .*403.*non usata"):
        A.dff_con_riserva([_copia(tmp_path, fred[fred.index <= "2026-12-12"] + 0.25, "diversa.csv")])


def _rete_finta(monkeypatch, dati, copia):
    """scarica_tutto con le fonti finte: Yahoo, Cboe, Alpaca e SqueezeMetrics rispondono, FRED risponde 403 a tutto, la New York Fed risponde."""
    def yahoo(s, da=A.DA_SCARICARE):
        return dati["SPY_96"] if (s, da) == ("SPY", A.DA_SCARICARE_96) else dati["VIX_Y"] if s == "^VIX" else dati[s]

    def giu(*a, **k):
        raise requests.HTTPError("403 Client Error: Forbidden for url: https://fred.stlouisfed.org/graph/fredgraph.csv")

    def giu_epu():
        raise RuntimeError("FRED USEPUINDXD non scaricato: curl: (22) The requested URL returned error: 403")
    monkeypatch.setattr(A, "_yahoo", yahoo)
    monkeypatch.setattr(A, "_cboe", lambda s: dati[s])
    monkeypatch.setattr(A, "_scarica_13", lambda: dati["P13"])
    monkeypatch.setattr(A, "_dix", lambda: dati["DIX"])
    monkeypatch.setattr(A, "_alpaca_spy_116", lambda: dati["SPY_116"])
    monkeypatch.setattr(A, "_fred", giu)
    monkeypatch.setattr(A, "_fred_epu", giu_epu)
    monkeypatch.setattr(A, "_effr_nyfed", lambda *a: _effr())
    monkeypatch.setitem(A.COPIE_FRED, "DFF", [copia])


def test_giro_con_fred_giu_e_riserva(tmp_path, monkeypatch, pieno):
    """Il caso del 19/12/2026: FRED 403, la New York Fed coincide con la copia FRED -> le 61 scrivono con la riserva (stessi numeri del DFF
    di FRED dei dati finti); 60, 88, 96 (DTB3) e 56 (indice) ferme; le altre come sempre."""
    dati = _dati()
    fred = A.dff_da_effr(_effr())
    _rete_finta(monkeypatch, dati, _copia(tmp_path, fred[fred.index <= "2026-12-12"]))
    scaricati = A.scarica_tutto()
    assert "DFF" in scaricati and "DTB3" not in scaricati and "EPU" not in scaricati
    assert set(scaricati["errori"]) == {"DTB3", "EPU"} and "New York Fed" in scaricati["riserve"]["DFF"]
    cartella = tmp_path / "paper"
    cartella.mkdir()
    out = A.aggiorna(scaricati, cartella, _ora(ORA))
    assert set(out["ferme"]) == DTB3_LINEE | {"56-incertezza"}
    _confronta(_csv(cartella), pieno, out["ferme"], True)
    assert "usata la riserva della New York Fed" in out["stato"] and "FRED DTB3 non arrivata" in out["stato"]


def test_giro_con_fred_giu_e_riserva_diversa(tmp_path, monkeypatch, pieno):
    """Se la New York Fed non coincide con la copia FRED la riserva non si usa: anche le 61 restano ferme, e lo stato lo dice."""
    dati = _dati()
    fred = A.dff_da_effr(_effr())
    _rete_finta(monkeypatch, dati, _copia(tmp_path, fred[fred.index <= "2026-12-12"] + 0.25))
    scaricati = A.scarica_tutto()
    assert "DFF" not in scaricati and "non usata" in scaricati["errori"]["DFF"]
    cartella = tmp_path / "paper"
    cartella.mkdir()
    out = A.aggiorna(scaricati, cartella, _ora(ORA))
    assert set(out["ferme"]) == DTB3_LINEE | {"56-incertezza", "61-V1", "61-V2"}
    _confronta(_csv(cartella), pieno, out["ferme"], True)
    assert "FRED DFF non arrivata" in out["stato"] and "non usata" in out["stato"]
