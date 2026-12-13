"""Test della regola sul VIX: python -m pytest stock/servizio -q"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import strategia_vix as sv  # noqa: E402


def test_premio_come_pandas():
    import numpy as np
    import pandas as pd
    c = [100, 101, 99, 102, 103, 101, 104, 105, 103, 106, 107]
    vol = pd.Series(c).pct_change().dropna().std() * np.sqrt(252) * 100
    assert sv.premio(20.0, c) == pytest.approx(400 - vol ** 2)


def test_premio_servono_undici_chiusure():
    with pytest.raises(sv.Fermo):
        sv.premio(20.0, [100] * 10)


def test_quote_mai_oltre_il_conto():
    assert sv.quote_obiettivo(100000, 600.0, True) == 166
    assert sv.quote_obiettivo(100000, 600.0, False) == 0
    assert sv.quote_obiettivo(-5, 600.0, True) == 0


def test_finestra():
    from zoneinfo import ZoneInfo
    ny = ZoneInfo("America/New_York")
    ch = datetime(2026, 12, 14, 16, 0, tzinfo=ny)
    assert sv.in_finestra(datetime(2026, 12, 14, 15, 42, tzinfo=ny), ch)
    assert not sv.in_finestra(datetime(2026, 12, 14, 15, 50, tzinfo=ny), ch)
    assert not sv.in_finestra(datetime(2026, 12, 14, 15, 30, tzinfo=ny), ch)


def test_decidi_rifiuta_dati_vecchi():
    spy = [("2026-12-10", 100.0)] * 11
    with pytest.raises(sv.Fermo):
        sv.decidi({"2026-12-11": 15.0}, spy, "2026-12-11")


def test_vix_cboe():
    t = "DATE,OPEN,HIGH,LOW,CLOSE\n12/11/2026,15,16,14,15.5\n"
    assert sv.vix_cboe(t) == {"2026-12-11": 15.5}


class _Alpaca:
    def __init__(self, posizioni, aperta=True):
        self.ordini, self._pos, self._aperta = [], posizioni, aperta

    def leggi(self, p, par=None):
        return {"/v2/clock": {"is_open": self._aperta, "next_close": "2026-12-14T16:00:00-05:00"},
                "/v2/calendar": [{"date": "2026-12-10"}, {"date": "2026-12-11"}, {"date": "2026-12-14"}],
                "/v2/account": {"equity": "100000"},
                "/v2/positions": self._pos}[p]

    def ordina_alla_chiusura(self, s, q, lato, idc):
        self.ordini.append((s, q, lato, idc))
        return {"side": lato, "status": "accepted", "id": "x"}


def _dati(simbolo, inizio, fine):
    giorni = ["2026-11-%02d" % d for d in (25, 26, 28)] + ["2026-12-%02d" % d for d in (1, 2, 3, 4, 7, 8, 9, 10, 11)]
    return {"bars": [{"t": g + "T05:00:00Z", "c": 600.0 + i * 0.1} for i, g in enumerate(giorni)]}


class _Http:
    def get(self, url, **k):
        class R:
            status_code = 200
            text = "DATE,OPEN,HIGH,LOW,CLOSE\n12/11/2026,15,16,14,15.0\n"
        return R()


def test_giro_compra_una_volta_sola(monkeypatch, tmp_path):
    monkeypatch.setattr(sv, "INTERRUTTORE", tmp_path / "FERMA")
    a = _Alpaca([])
    adesso = datetime(2026, 12, 14, 20, 42, tzinfo=timezone.utc)   # 15:42 a New York
    fatti = set()
    st = sv.giro_strategia(a, _dati, _Http(), adesso, fatti)
    assert st["acceso"] and a.ordini == [("SPY", 166, "buy", "vix-premio-2026-12-14")]
    st2 = sv.giro_strategia(a, _dati, _Http(), adesso, fatti)
    assert len(a.ordini) == 1 and st2["nota"] == "ordine di oggi già deciso"


def test_interruttore_e_posizioni_estranee(monkeypatch, tmp_path):
    f = tmp_path / "FERMA"
    f.write_text("")
    monkeypatch.setattr(sv, "INTERRUTTORE", f)
    adesso = datetime(2026, 12, 14, 20, 42, tzinfo=timezone.utc)
    with pytest.raises(sv.Fermo):
        sv.giro_strategia(_Alpaca([]), _dati, _Http(), adesso, set())
    f.unlink()
    with pytest.raises(sv.Fermo):
        sv.giro_strategia(_Alpaca([{"symbol": "AAPL", "qty": "1"}]), _dati, _Http(), adesso, set())
