"""Prova 37: controlli del motore contro il codice delle skill (importato come libreria: nessuna rete, nessun ordine) e su barre inventate.
Lancio dalla radice:  python3 -m pytest stock/ricerca/prova_037/test_prova037_motore.py -q"""
from __future__ import annotations

import datetime
import importlib.util
import json
import random
from decimal import Decimal
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_037 import motore as mt

SKILLS = Path(__file__).resolve().parents[3] / ".claude" / "skills"


def _carica(nome, rel):
    spec = importlib.util.spec_from_file_location(nome, SKILLS / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def skill():
    return {"exit": _carica("sk_exit", "trader-exit/exit.py"), "size": _carica("sk_size", "trader-budget/size.py"),
            "entry": _carica("sk_entry", "trader-entry/entry.py"), "tm": _carica("sk_tm", "trader-timemachine/timemachine.py"),
            "cfg": json.loads((SKILLS / "trader-budget" / "config.example.json").read_text())}


def test_piano_e_misura_come_la_skill(skill):
    ex, sz, cfg = skill["exit"], skill["size"], skill["cfg"]
    rnd = random.Random(37)
    n_ok = n_no = 0
    for _ in range(3000):
        prezzo = rnd.choice([rnd.uniform(5, 30), rnd.uniform(30, 300), rnd.uniform(300, 2000)])
        oh = round(prezzo * rnd.uniform(0.98, 1.02), 2)
        ol = round(oh * rnd.uniform(0.9, 0.9999), 2)
        close = round(oh * rnd.uniform(1.0, 1.03), 2)
        R = rnd.choice([1, 2])
        cash = rnd.choice([None, rnd.uniform(500, 6000)])
        try:
            c = ex.compute(close, "or_mid", None, "r", Decimal(R), or_high=oh, or_low=ol)
        except ex.PlanError:
            c = None
        mio, _ = mt.piano(close, oh, ol, R)
        if c is None:
            assert mio is None, (close, oh, ol, R)
            n_no += 1
            continue
        assert mio == (int(c["entry"] * 100), int(c["stop"] * 100), int(c["target"] * 100)), (close, oh, ol, R)
        n_ok += 1
        piano = {"symbol": "X", "side": "buy", "entry": float(c["entry"]), "stop": float(c["stop"]), "target": float(c["target"])}
        try:
            s = sz.size_trade(piano, cfg, cash=cash)
            q_skill = 0 if s["refusal"] else s["qty"]
        except sz.SizeError:
            q_skill = 0
        q, _ = mt.dimensiona(*mio, cash)
        assert q == q_skill, (piano, cash, q, q_skill)
    assert n_ok > 500 and n_no > 0


def _chart(giorno, barre5):
    """barre5: (78,5) o,h,l,c,v -> grafico nel formato di trader-entry (orari UTC reali di New York)."""
    base = datetime.datetime(giorno.year, giorno.month, giorno.day, 9, 30)
    bars = []
    for i, (o, h, l, c, v) in enumerate(barre5):
        utc = base + datetime.timedelta(minutes=5 * i) + datetime.timedelta(hours=4)      # ottobre: ora legale
        bars.append({"t": int((utc - datetime.datetime(1970, 1, 1)).total_seconds()), "o": o, "h": h, "l": l, "c": c, "v": int(v)})
    return {"symbol": "TEST", "meta": {}, "bars": bars, "prev_close": None, "data_time": None}


def _seduta(rnd, n=78, p0=100.0, vol=0.002):
    p = p0
    righe = []
    for _ in range(n):
        o = p
        c = o * (1 + rnd.gauss(0.0, vol))
        h = max(o, c) * (1 + abs(rnd.gauss(0, vol / 2)))
        l = min(o, c) * (1 - abs(rnd.gauss(0, vol / 2)))
        righe.append([round(o, 2), round(h, 2), round(l, 2), round(c, 2), rnd.randint(1000, 90000)])
        p = c
    return np.array(righe, float)


@pytest.mark.parametrize("vol_x", [None, 1.5])
def test_segnale_come_trader_entry(skill, vol_x):
    en = skill["entry"]
    rnd = random.Random(5)
    giorno = datetime.date(2026, 10, 19)
    now = en.eastern_to_utc(datetime.datetime(2026, 10, 19, 16, 30))
    visti = 0
    for _ in range(400):
        b = _seduta(rnd, vol=rnd.choice([0.0008, 0.002, 0.004]))
        res = en.evaluate(_chart(giorno, b), now, setup="orb", min_volume_x=vol_x, cfg=en.DEFAULTS)
        slot, oh, ol, cl = mt.segnali(b[None, :, :], vol_x)
        if res["status"] == "triggered":
            visti += 1
            assert slot[0] == res["trigger"]["bar_index"]
            assert abs(oh[0] - res["opening_range"]["high"]) < 0.006 and abs(ol[0] - res["opening_range"]["low"]) < 0.006
            assert abs(cl[0] - res["trigger"]["price"]) < 0.006
        else:
            assert slot[0] == -1
    assert visti > 100


def test_storia_come_timemachine(skill):
    tm = skill["tm"]
    rnd = random.Random(9)
    for ultimo in (76, 40):
        quanti = {"T": 0, "S": 0, "C": 0, None: 0}
        for _ in range(500):
            b = _seduta(rnd, vol=rnd.choice([0.001, 0.003]))
            D = [{"o": r[0], "h": r[1], "l": r[2], "c": r[3]} for r in b]
            h = tm.history_replay([("2026-01-01", D)], {"or_minutes": 15, "stop_rule": "or_mid", "target_r": 2}, ultimo)
            atteso = {"target": "T", "stop": "S", "close": "C"}[h["trades"][0]["outcome"]] if h["trades"] else None
            assert mt.storia_seduta(b[:, :4], ultimo=ultimo) == atteso
            quanti[atteso] += 1
        assert quanti["T"] > 5 and quanti["S"] > 5 and quanti[None] > 5 and quanti["C"] > 5, quanti


def test_verdetto_soglie():
    # pareggio 1/3: serve almeno 38,33%
    assert mt.verdetto(["T"] * 5 + ["S"] * 8 + [None] * 10, 2)[0] is True        # 5/13 = 38,46%
    assert mt.verdetto(["T"] * 4 + ["S"] * 7 + [None] * 10, 2)[0] is False       # 4/11 = 36,4%
    assert mt.verdetto(["T"] * 3 + ["S"] * 5 + [None] * 14, 2)[0] is False       # 3/8 = 37,5%
    assert mt.verdetto(["T"] * 3 + ["S"] * 4 + [None] * 14, 2)[0] is True        # 3/7 = 42,9%
    assert mt.verdetto(["C"] * 30, 2)[0] is None                                  # nessuna seduta tocca un lato
    assert mt.verdetto(["T"] * 5 + ["S"] * 5, 2)[0] is None                       # meno di 20 sedute: la skill rifiuta


def _minuti(n=390, p=100.0):
    O = np.full(n, p); H = np.full(n, p + 0.05); L = np.full(n, p - 0.05); C = np.full(n, p)
    return O, H, L, C


def test_operazione_obiettivo_stop_e_stessa_barra():
    O, H, L, C = _minuti()
    H[50] = 101.0                                      # obiettivo 101,00 toccato al minuto 50
    r = mt.operazione(O, H, L, C, 20, stop=9900, target=10100)
    assert (r["esito"], r["minuto_out"], r["prezzo_out"], r["prezzo_in"], r["minuto_in"]) == ("obiettivo", 50, 101.0, 100.0, 20)
    O, H, L, C = _minuti()
    H[50] = 101.0; L[50] = 98.9                        # stessa barra: vale lo stop
    r = mt.operazione(O, H, L, C, 20, stop=9900, target=10100)
    assert (r["esito"], r["minuto_out"], r["prezzo_out"]) == ("stop", 50, 99.0)
    O, H, L, C = _minuti()
    O[60] = 98.0; H[60] = 98.5; L[60] = 97.0           # apertura sotto lo stop: esce all'apertura
    r = mt.operazione(O, H, L, C, 20, stop=9900, target=10100)
    assert (r["esito"], r["minuto_out"], r["prezzo_out"]) == ("stop", 60, 98.0)
    O, H, L, C = _minuti()
    O[70] = 102.0; H[70] = 102.5; L[70] = 101.9        # salto sopra l'obiettivo: esce all'apertura
    r = mt.operazione(O, H, L, C, 20, stop=9900, target=10100)
    assert (r["esito"], r["prezzo_out"]) == ("obiettivo", 102.0)


def test_operazione_fine_giornata_e_minuti_mancanti():
    O, H, L, C = _minuti()
    O[385] = 100.3
    r = mt.operazione(O, H, L, C, 20, stop=9900, target=10100)
    assert (r["esito"], r["minuto_out"], r["prezzo_out"]) == ("nessuno", 385, 100.3)
    O, H, L, C = _minuti()
    for a in (O, H, L, C):
        a[20:23] = np.nan                              # il minuto d'entrata non ha scambi: si entra al primo minuto con scambi
    O[23] = 100.2
    r = mt.operazione(O, H, L, C, 20, stop=9900, target=10100)
    assert (r["minuto_in"], r["prezzo_in"]) == (23, 100.2)
    O, H, L, C = _minuti()
    for a in (O, H, L, C):
        a[385:] = np.nan
    r = mt.operazione(O, H, L, C, 20, stop=9900, target=10100)       # nessun minuto dopo le 15:55: ultima chiusura
    assert r["minuto_out"] == 384 and r["esito"] == "nessuno"
    # la barra d'entrata stessa conta per lo stop
    O, H, L, C = _minuti()
    L[20] = 98.0
    r = mt.operazione(O, H, L, C, 20, stop=9900, target=10100)
    assert (r["esito"], r["minuto_out"]) == ("stop", 20)


def test_costi():
    spese, tassa = mt.costi(100, 50.0, 51.0)
    assert spese == pytest.approx(0.0002 * 100 * 50 + 0.0002 * 100 * 51)
    assert tassa == pytest.approx(0.0000206 * 100 * 51 + 0.000166 * 100)


def test_aggregazione_cinque_minuti():
    rnd = np.random.default_rng(3)
    n = 4
    b = np.cumsum(rnd.normal(0, 0.05, (n, 390, 6)), axis=1).astype(np.float32) + 100
    b[:, :, 4] = rnd.integers(100, 5000, (n, 390))
    b[0, 5:10, :] = np.nan                              # una barra da 5 minuti senza scambi
    b[1, 12, :] = np.nan                                # un minuto solo mancante
    a = mt.agg5(b)
    assert np.isnan(a[0, 1]).all()
    for i in range(n):
        for k in (0, 2, 40):
            x = b[i, k * 5:(k + 1) * 5, :5].astype(float)
            ok = np.isfinite(x[:, 3])
            if not ok.any():
                continue
            x = x[ok]
            assert a[i, k, 0] == pytest.approx(x[0, 0]) and a[i, k, 1] == pytest.approx(x[:, 1].max())
            assert a[i, k, 2] == pytest.approx(x[:, 2].min()) and a[i, k, 3] == pytest.approx(x[-1, 3])
            assert a[i, k, 4] == pytest.approx(x[:, 4].sum())
    assert np.isfinite(a[1, 2]).all()


def test_contanti_limitano_la_seconda_posizione():
    e, stop, target = 10000, 9950, 10100               # 100 $, rischio 0,50 $: il rischio permette 100 azioni
    q_pieno, _ = mt.dimensiona(e, stop, target, None)
    assert q_pieno == 37                                # limite di posizione 3.750 $ = 37 azioni
    q, _ = mt.dimensiona(e, stop, target, 1500.0)       # restano 1.500 $, meno la riserva di 500 $: 10 azioni
    assert q == 10
    q, motivo = mt.dimensiona(e, stop, target, 400.0)
    assert q == 0 and "contanti" in motivo
    q, motivo = mt.dimensiona(10000, 9000, 12000, None)  # stop a 10 $: 5 azioni per 50 $
    assert q == 5
    q, motivo = mt.dimensiona(50000, 40000, 70000, None)  # un'azione rischia 100 $: rifiutato
    assert q == 0 and "rischio" in motivo
