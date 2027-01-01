"""Lo «stato» della macchina mostra il secondo conto demo e le versioni con la tendenza del paper (revisione del 20 dicembre 2026, C416, C424-C427)."""
from scripts import state_snapshot as s


class _Fb:
    def __init__(self, dati):
        self.dati = dati

    def get_rtdb(self, percorso):
        return self.dati.get(percorso)


def test_il_secondo_demo_senza_niente():
    righe = s.sezione_secondo_demo(_Fb({}))
    assert "secondo conto demo" in righe[0] and "niente scritto" in righe[1]


def test_il_secondo_demo_con_stato_avvio_errore_e_allarmi():
    fb = _Fb({"/demo_binance_2/stato": {"stato": "acceso", "aggiornato": 1_800_000_000, "equity": 1012.5, "rendimento": 0.0125, "long": 12, "short": 10},
              "/demo_binance_2/avvio": {"ora": 1_800_000_000, "file_della_decisione": "paper_f5tb.json", "indirizzo": "demo-fapi.binance.com"},
              "/demo_binance_2/errore": {"ora": 1_800_000_000, "testo": "x" * 500},
              "/demo_binance_2/allarmi": {"conto_non_vuoto": {"testo": "x"}, "spento": None}})
    testo = "\n".join(s.sezione_secondo_demo(fb))
    assert "$1,012.50" in testo and "+1.25%" in testo and "paper_f5tb.json" in testo and "demo-fapi.binance.com" in testo
    assert "allarmi accesi: conto_non_vuoto" in testo and "x" * 201 not in testo


def test_chiavi_rifiutate_senza_stato_si_vedono_avvio_errore_e_allarmi():
    fb = _Fb({"/demo_binance_2/avvio": {"ora": 1_800_000_000, "file_della_decisione": "paper_f5tb.json", "indirizzo": "demo-fapi.binance.com"},
              "/demo_binance_2/errore": {"ora": 1_800_000_000, "testo": "APIError(code=-2015): Invalid API-key"},
              "/demo_binance_2/allarmi": {"errori_ripetuti": {"testo": "y"}}})
    testo = "\n".join(s.sezione_secondo_demo(fb))
    assert "stato: **non scritto**" in testo and "-2015" in testo and "errori_ripetuti" in testo


def test_un_campo_strano_non_ferma_lo_stato():
    fb = _Fb({"/demo_binance_2/stato": {"stato": "acceso", "equity": "n/d"}, "/paper_g1t/stato": {"stato": "acceso", "equity": "n/d", "rendimento": None}})
    assert "secondo conto demo" in s.sezione_secondo_demo(fb)[0]
    righe = s.sezione_paper_tendenza(fb)
    assert any("G1 con la tendenza: acceso" in r for r in righe) and any("nessuno stato scritto" in r for r in righe)


def test_lo_stato_ha_le_sezioni_nuove():
    import inspect
    sorgente = inspect.getsource(s.build)
    assert "sezione_paper_tendenza(fb)" in sorgente and "sezione_secondo_demo(fb)" in sorgente
    assert {r for r, _ in s.PAPER_TENDENZA} == {"/paper_g1t", "/paper_g1tm", "/paper_f5t", "/paper_f5tc", "/paper_f5tb", "/paper_f5tl"}


def test_i_conti_paper_come_il_demo_e_le_letture_pubbliche_del_mercato_demo():
    from types import SimpleNamespace
    visti = []

    def http(url, params=None, timeout=None):
        visti.append(url)
        assert url.startswith("https://demo-fapi.binance.com/fapi/v1/") and "signature" not in (params or {})
        d = {"symbols": [1, 2]} if "exchangeInfo" in url else [{"fundingTime": 1}, {"fundingTime": 2}]
        return SimpleNamespace(status_code=200, json=lambda: d)
    fb = _Fb({"/paper_mercato/g1/stato": {"stato": "acceso", "equity": 1001.5}, "/paper_come_demo/g1/stato": {"stato": "acceso", "equity": 1003.2, "rendimento": 0.0032, "long": 3, "short": 2, "aggiornato": 1_800_000_000}})
    t = "\n".join(s.sezione_paper_come_demo(fb, http))
    assert len(visti) == 5 and "regole: 2 voci" in t and "in 2 ore diverse" in t
    assert "- G1: acceso, equity 1,001.50" in t and "- Gemello sui dati del demo, G1: acceso, equity 1,003.20" in t and t.count("non ancora partito") == 14
    t = "\n".join(s.sezione_paper_come_demo(fb, lambda *a, **k: SimpleNamespace(status_code=451, json=lambda: {})))
    assert "regole: NON LETTO (HTTP 451)" in t and "prezzi mark" not in t
