"""Il conto paper della prova 348 (`bot/portafoglio/paper_crolli.py`) contro il motore della ricerca, operazione per operazione, sul 2025-2026 già aperto.

Uso: `python3 -m scripts.parita_crolli [primo mese] [ultimo mese]` (serve `research/data/p348v`, che sta solo dove si è fatta la prova; tutto il periodo in un paio di minuti). Uscita 1 se qualcosa è diverso.
Il paper si fa girare con l'ordine severo della ricerca quando i riempimenti sono più dei posti (``ritardo=None``): i 5 secondi con gli scambi singoli sono l'unica differenza voluta."""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from bot.portafoglio import paper_crolli as pc
from research.programma6 import seconda as sc
from research.programma7 import trecentoquarantottesima as p
from research.programma7 import trecentoquarantottesima_vault as v

GIORNO = pc.GIORNO


class MercatoArchivio:
    """Le candele e il funding dell'archivio al posto di Binance."""

    def __init__(self, primo: str, ultimo: str) -> None:
        self.da = v.giorno_di(primo + "-01")
        self.a = v.giorno_di(str(pd.Period(ultimo, "M") + 1) + "-01")
        self.universo = {m: x for m, x in json.loads((v.OUT / "universo.json").read_text()).items() if primo <= m <= ultimo}
        self.nomi = {c: sc.simbolo_base(c) for x in self.universo.values() for c in x} | {pc.BTC: (pc.BTC, None, None)}
        self.regolamenti, _ = v.funding_chiuso([])
        with v.motore(self.da - 1, self.a, [v.DATIV], lambda _c: pd.DataFrame(), self.regolamenti, True):
            self.ohlc = {}
            for c, (base, _, al) in self.nomi.items():
                a = p.cinque(base)
                if al is not None:
                    a[:, max(0, (al - self.da + 1) * GIORNO):] = np.nan
                self.ohlc[c] = a

    def candela(self, c: str, k: int):
        x = self.ohlc[c][:, k - (self.da - 1) * GIORNO]
        return tuple(x.tolist()) if x[3] == x[3] else None

    def regole(self) -> dict:
        f = v.filtri()
        return {"symbols": [{"symbol": c, "filters": [{"filterType": "PRICE_FILTER", "tickSize": "0"}, {"filterType": "LOT_SIZE", "stepSize": f.get(c, {}).get("passo", 0), "minQty": 0},
                                                      {"filterType": "MIN_NOTIONAL", "notional": f.get(c, {}).get("valore_minimo", 5.0)}]} for c in self.nomi]}

    def molte(self, lavori: list) -> dict:
        out = {}
        for c, percorso, q in lavori:
            assert percorso == "/fapi/v1/fundingRate"
            r = self.regolamenti(self.nomi[c][0])[0]
            r = r[r.ts >= q["startTime"]].head(q["limit"])
            out[c] = [{"fundingTime": t, "fundingRate": x} for t, x in zip(r.ts, r.tasso)]
        return out


class PaperArchivio(pc.PaperCrolli):
    def _universo(self, st, mese, now):
        return self.mercato.universo[mese]

    def _leggi(self, monete, da, a):
        primo = (self.mercato.da - 1) * GIORNO
        return {c: {k: y for k in range(max(da, primo), a + 1) if (y := self.mercato.candela(c, k))} for c in monete}


def confronta(primo: str = "2025-01", ultimo: str = "2026-12") -> tuple:
    m = MercatoArchivio(primo, ultimo)
    with tempfile.TemporaryDirectory() as d:
        c = PaperArchivio(None, m, Path(d), ritardo=None)
        st = {"dal": m.da * 86400, "ultima": m.da * GIORNO - 1, "realizzato": 0.0, "base": pc.CAPITALE, "aperte": [], "riposo": {}, "chiuse": [], "fatti": 0, "conti": {}, "universo": {}, "minimo": pc.CAPITALE,
              "massimo": pc.CAPITALE, "da_scrivere": {}}
        pc.CHIUSE_TENUTE, c._scrivi = 10**6, lambda *_: True
        for g in range(m.da, m.a):
            ora = (g + 1) * 86400
            c._candele(st, (g + 1) * GIORNO - 1, ora)
            c._funding(st, ora)
    o = pd.read_csv(v.OUT / "vault_operazioni_C.csv.gz")
    zero = v.giorno_di("2025-01-01") * GIORNO
    o = o[(o.t + zero >= m.da * GIORNO) & (o.t + zero < m.a * GIORNO)]
    sua = {(r.s, int(r.t) + zero): (int(r.u) + zero, r.tipo, r.px / r.L - 1, r.netto / r.cap) for r in o.itertuples()}
    mia = {(x["s"], x["t"]): (x["u"], x["tipo"], x["px"] / x["L"] - 1, c._netto(x)) for x in st["chiuse"]} | {(x["s"], x["t"]): (None, "aperta", 0.0, 0.0) for x in st["aperte"]}
    return st, sua, mia


def main() -> int:
    st, sua, mia = confronta(*sys.argv[1:3])
    solo_sue, solo_mie = sorted(set(sua) - set(mia)), sorted(set(mia) - set(sua))
    diverse = [k for k in set(sua) & set(mia) if mia[k][1] != "aperta" and (sua[k][:2] != mia[k][:2] or abs(sua[k][2] - mia[k][2]) > 1e-9)]
    print(f"ricerca {len(sua)} operazioni, paper {len(mia)}; solo ricerca {len(solo_sue)}, solo paper {len(solo_mie)}, uscite diverse {len(diverse)}")
    print(f"conto del paper {pc.CAPITALE + st['realizzato']:.2f} USDT, minimo a fine candela {st['minimo']:.2f}; conti {st['conti']}; liquidato {st.get('liquidato')}")
    for nome, x in (("solo ricerca", solo_sue), ("solo paper", solo_mie), ("diverse", diverse)):
        for k in x[:6]:
            print(nome, k[0], pd.to_datetime(k[1] * 300, unit="s"), sua.get(k), mia.get(k))
    return 1 if solo_sue or solo_mie or diverse else 0


if __name__ == "__main__":
    sys.exit(main())
