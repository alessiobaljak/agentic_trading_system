"""Prova 38: controlli contro il codice delle skill (importato come libreria: nessuna rete): schemi dello scanner, entrata a livello.
Lancio dalla radice:  python3 -m pytest stock/ricerca/prova_038/test_prova038_schemi.py -q"""
from __future__ import annotations

import datetime
import importlib.util
import random
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from stock.ricerca.prova_038 import motore as mt, schemi as sc

SKILLS = Path(__file__).resolve().parents[3] / ".claude" / "skills"


def _carica(nome, rel):
    spec = importlib.util.spec_from_file_location(nome, SKILLS / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def skill():
    return {"scan": _carica("sk_scan", "trader-scanner/scan.py"), "entry": _carica("sk_entry", "trader-entry/entry.py")}


def _serie(rnd, n):
    p, out = rnd.uniform(10, 100), []
    drift = rnd.choice([-0.01, -0.003, 0.0, 0.004, 0.01])
    for _ in range(n):
        p *= 1 + rnd.gauss(drift, 0.02)
        out.append(round(max(p, 1.0), 2))
    return out


def test_schemi_come_lo_scanner(skill):
    sk = skill["scan"]
    rnd = random.Random(38)
    visti = {k: 0 for k in sc.SCHEMI}
    for caso in range(150):
        n = rnd.randint(300, 400)
        close = np.array(_serie(rnd, n))
        if caso % 3 == 0:                                 # una corsa e una bandiera
            k = rnd.randint(120, n - 10)
            close[k - 16:k - 5] *= np.linspace(1.0, 1.25, 11)
            close[k - 5:k + 1] = close[k - 6] * (1 + np.array([0.0, 0.01, -0.005, 0.008, 0.0, 0.006]))
        date = pd.bdate_range("2020-01-01", periods=n).values.astype("datetime64[ns]")
        vol = np.full(n, 2_000_000.0)
        giorni = pd.DatetimeIndex(date[150:n])
        prec = pd.DatetimeIndex(date[149:n - 1])
        r = sc.schemi_simbolo(date, close, vol, giorni, prec)
        assert r is not None
        for _, riga in r.iterrows():
            g = pd.Timestamp(riga["g"])
            k = int(np.searchsorted(date, (g - pd.offsets.BDay(1)).to_datetime64()))
            # barre dello scanner: da g - 3 mesi fino a t
            ini = np.searchsorted(date, (g - pd.DateOffset(months=3)).to_datetime64(), side="left")
            c = list(close[ini:k + 1])
            tags, nums = sk.find_setups(c)
            for s in sc.SCHEMI:
                assert bool(riga[s]) == (s in tags), (caso, g, s)
                visti[s] += bool(riga[s])
            assert riga["rsi"] == pytest.approx(nums["rsi"]) if nums["rsi"] is not None else True
            assert riga["ma20"] == pytest.approx(nums["ma20"])
            assert riga["livello_20d"] == pytest.approx(max(c[-20:]))
    assert all(v > 20 for v in visti.values()), visti


def _chart(giorno, barre5):
    base = datetime.datetime(giorno.year, giorno.month, giorno.day, 9, 30)
    bars = []
    for i, (o, h, l, c, v) in enumerate(barre5):
        utc = base + datetime.timedelta(minutes=5 * i) + datetime.timedelta(hours=4)
        bars.append({"t": int((utc - datetime.datetime(1970, 1, 1)).total_seconds()), "o": o, "h": h, "l": l, "c": c, "v": int(v)})
    return {"symbol": "TEST", "meta": {}, "bars": bars, "prev_close": None, "data_time": None}


def _seduta(rnd, n=78, p0=100.0, vol=0.002):
    p, righe = p0, []
    for _ in range(n):
        o = p
        c = o * (1 + rnd.gauss(0.0, vol))
        h = max(o, c) * (1 + abs(rnd.gauss(0, vol / 2)))
        l = min(o, c) * (1 - abs(rnd.gauss(0, vol / 2)))
        righe.append([round(o, 2), round(h, 2), round(l, 2), round(c, 2), rnd.randint(1000, 90000)])
        p = c
    return np.array(righe, float)


def test_entrata_a_livello_come_trader_entry(skill):
    en = skill["entry"]
    rnd = random.Random(7)
    giorno = datetime.date(2026, 10, 19)
    now = en.eastern_to_utc(datetime.datetime(2026, 10, 19, 16, 30))
    visti = presto = 0
    for _ in range(500):
        b = _seduta(rnd, vol=rnd.choice([0.0008, 0.002, 0.004]))
        livello = round(100 * rnd.uniform(0.985, 1.02), 2)
        res = en.evaluate(_chart(giorno, b), now, setup="level", level=livello, cfg=en.DEFAULTS)
        slot, oh, ol, cl = mt.segnali_livello(b[None, :, :], np.array([livello]))
        if res["status"] == "triggered":
            visti += 1
            presto += res["trigger"]["bar_index"] == 2
            assert slot[0] == res["trigger"]["bar_index"], (livello, slot[0], res["trigger"])
            assert abs(cl[0] - res["trigger"]["price"]) < 0.006
            assert abs(oh[0] - res["opening_range"]["high"]) < 0.006 and abs(ol[0] - res["opening_range"]["low"]) < 0.006
        else:
            assert slot[0] == -1, (livello, slot[0])
    assert visti > 150 and presto > 20          # anche la barra 09:40-09:45 puo' dare il segnale
