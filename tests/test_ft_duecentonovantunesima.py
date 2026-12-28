"""Prova 291 (FT, `research/programma7/duecentonovantunesima.py`), con dati finti e senza rete: la decisione non usa dati di dopo,
non si riscrive, ha il tetto del 30%, con meno di 20 contratti sta in contanti; il conto e' quello di `terza.conto`."""
import datetime as dt
import json

import numpy as np
import pandas as pd

from research.programma6 import terza as te
from research.programma7 import duecentonovantunesima as ft

LUN = dt.date(2026, 12, 28)
ORA = dt.datetime(2026, 12, 28, 13, tzinfo=ft.UTC)


class Finta:
    """``n`` azioni finte; ``futuro`` = i valori di tutto quello che viene dopo lunedi' 00:00 (non devono contare)."""

    def __init__(self, n=25, futuro=1.0, fino=dt.date(2027, 1, 31)):
        self.nomi = [f"S{i:02d}USDT" for i in range(n)]
        self.futuro, self.fino = futuro, fino

    def contratti(self):
        base = {"contractType": "TRADIFI_PERPETUAL", "underlyingType": "EQUITY", "underlyingSubType": ["TradFi"],
                "status": "TRADING", "onboardDate": ft.ms(dt.date(2026, 6, 1)), "quoteAsset": "USDT", "interestRate": 0.0,
                "intervallo": 8}
        return {s: dict(base) for s in self.nomi}

    def candele(self, simbolo, tf, giorno):
        if giorno > self.fino:
            return None
        i = int(simbolo[1:3]) if simbolo.startswith("S") else 0
        ore = [0] if tf == "1d" else range(24)
        righe = []
        for h in ore:
            t = ft.ms(giorno, h)
            v = 100 * (1 + 0.001 * (i + 1) * ((giorno.toordinal() + h) % 3))
            if t >= ft.ms(LUN) and tf == "1d":
                v *= self.futuro
            righe.append((t, v, v, 1e7))
        return pd.DataFrame(righe, columns=["ts", "open", "close", "quote_volume"])

    def funding(self, simbolo, da_ms, a_ms):
        i = int(simbolo[1:3])
        t = np.arange(da_ms - da_ms % (8 * 3_600_000), ft.ms(dt.date(2027, 1, 31)), 8 * 3_600_000)
        tasso = np.where(t <= ft.ms(LUN), (i - 10) * 1e-5, self.futuro * (10 - i) * 1e-3)
        d = pd.DataFrame({"ts": t + 3, "tasso": tasso})          # apposta anche oltre a_ms: lo deve tagliare il programma
        return d[d["ts"] >= da_ms]


def senza_commit(d):
    return {k: v for k, v in d.items() if k != "commit"}


def test_nessun_dato_dopo_lunedi_nella_decisione():
    a = ft.costruisci(LUN, [], Finta(futuro=1.0), ORA)
    b = ft.costruisci(LUN, [], Finta(futuro=7.0), ORA)
    assert senza_commit(a) == senza_commit(b)
    assert a["ammessi"]["S00USDT"]["pagamenti"] == 21                   # sette giorni a tre pagamenti, le 00:00 di lunedi' comprese
    assert a["pesi"]["S00USDT"] > 0 > a["pesi"]["S24USDT"]             # si compra il funding piu' basso, si vende il piu' alto


def test_decisione_non_riscritta(tmp_path):
    ft.decidi(Finta(), ORA, ris=tmp_path, log=lambda x: None)
    f = tmp_path / "decisioni" / "2026-12-28.json"
    prima = f.read_bytes()
    ft.decidi(Finta(n=30), ORA + dt.timedelta(hours=5), ris=tmp_path, log=lambda x: None)
    assert f.read_bytes() == prima
    try:
        ft.salva_nuovo(f, {})
    except FileExistsError:
        pass
    else:
        raise AssertionError("la decisione si e' potuta riscrivere")


def test_tetto_del_30_per_cento():
    d = ft.costruisci(LUN, [], Finta(n=20), ORA)
    w = np.array(list(d["pesi"].values()))
    assert len(w) and np.abs(w).max() <= ft.TETTO + 1e-9
    for lato, nome in ((w > 0, "comprato"), (w < 0, "venduto")):
        assert abs(np.abs(w[lato]).sum() + d["contanti"][nome] - ft.ESPOSIZIONE) < 1e-9
    assert d["contanti"]["comprato"] > 0                               # 4 per lato: 4 x 30% = 120%, il resto in contanti


def test_meno_di_20_contratti_in_contanti():
    d = ft.costruisci(LUN, [], Finta(n=19), ORA)
    assert d["in_contanti"] and d["pesi"] == {}


def test_conto_come_terza():
    R = np.array([[0.05, -0.02], [-0.01, 0.03]])
    F = np.array([[0.001, -0.002], [0.0, 0.001]])
    W = np.array([[1.2, -1.2], [-0.5, 0.5]])
    ds = [{"lunedi": str(i), "pesi": {"A": W[i, 0], "B": W[i, 1]}} for i in range(2)]
    qs = [{"R": {"A": R[i, 0], "B": R[i, 1]}, "F": {"A": F[i, 0], "B": F[i, 1]}, "chiusi": []} for i in range(2)]
    mio, _ = ft.conto(ds, qs, ft.SCARTO)
    loro = te.conto(W, R, F, np.full(2, ft.COMMISSIONE + ft.SCARTO))
    assert np.allclose(mio[["lordo", "spese", "funding", "netto"]], loro[["lordo", "spese", "funding", "netto"]])


def test_risultati_solo_con_una_settimana_chiusa(tmp_path):
    ft.decidi(Finta(), ORA, ris=tmp_path, log=lambda x: None)
    rap, trials = tmp_path / "R.md", tmp_path / "trials"
    kw = dict(ris=tmp_path, rapporto=rap, cartella_prove=trials, log=lambda x: None)
    assert ft.risultati(Finta(), dt.datetime(2027, 1, 4, 13, tzinfo=ft.UTC), **kw) is None
    assert not rap.exists() and not trials.exists()
    dopo = dt.datetime(2027, 1, 5, 13, tzinfo=ft.UTC)
    assert ft.risultati(Finta(), dopo, **kw)["settimane"] == 1
    ft.risultati(Finta(), dopo, **kw)
    assert rap.exists() and len((trials / "duecentonovantunesima.csv").read_text().splitlines()) == 2
    assert json.loads((tmp_path / "dati_settimane" / "2026-12-28.json").read_text())["chiusi"] == []


def test_i_dividendi_restano_fuori_dal_segnale():
    """28 dicembre 2026: Binance paga il dividendo come un secondo funding nella stessa ora di uno normale."""
    import pandas as pd

    from research.programma7 import duecentonovantunesima as d
    f = pd.DataFrame({"ts": [0, 3_600_000, 3_600_005, 28_800_000], "tasso": [0.0, -0.0017, 0.0001, 0.0002]})
    assert d.senza_dividendi(f)["tasso"].tolist() == [0.0, 0.0001, 0.0002]
    solo = pd.DataFrame({"ts": [0, 28_800_000], "tasso": [-0.01, 0.0]})          # un pagamento grande ma da solo e' premio vero: resta
    assert len(d.senza_dividendi(solo)) == 2
