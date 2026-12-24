"""Barre da 5 minuti fuori orario (e azioni societarie) per le posizioni della 176 V2, solo 2018-2024. Uso: python3 -m stock.ricerca.prova_182.scarica [anni]
Un file per notte e per fonte in dati/p182/<fonte>/<g>.parquet (ripartibile). Scelte: AMBIGUITA.md."""
import re, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.scarica_opzioni import chiedi
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_finale import TAV, prudente
D = Q.DATI / "p182"
CORTE = {"2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24"}
ULTIMO = pd.Timestamp("2024-12-31")


def posizioni():
    """Le posizioni di conto_finale: 10.000 $, leva 1, 25 per lato, azioni intere."""
    G = pd.read_parquet(TAV["sviluppo"]); assert G.g.max() <= ULTIMO
    ch0 = G[["g", "sim", "ch"]].rename(columns={"ch": "ch0"}); Z = prudente(G); fetta = 1e4 / 2 / 25
    z = Z[Z.P1 * 1.01 <= fetta]; f = Q.posizioni(z, z.V2, 25).merge(ch0, on=["g", "sim"], how="left"); f["q"] = np.floor(fetta / (f.P1 * 1.01)); f["s"] = f.sim.str.split("~").str[0]
    cal = pd.DatetimeIndex(np.sort(Z.g.unique())); f["dopo"] = f.g.map(pd.Series(list(cal[1:]) + [pd.Timestamp("2025-01-02")], index=cal)); return Z, f, cal


def finestra(g, dopo):
    a = f"{g:%F}T{'12:55' if f'{g:%F}' in CORTE else '15:55'}:00"; b = f"{g:%F}T20:00:00" if dopo > ULTIMO else f"{dopo:%F}T09:20:00"
    return pd.Timestamp(a, tz="America/New_York").isoformat(), pd.Timestamp(b, tz="America/New_York").isoformat()


def barre(fonte, g, dopo, S, oggi=False):
    """oggi=True: richiesta senza asof, salvata in <fonte>2/."""
    dest = D / (fonte + "2" if oggi else fonte) / f"{g:%F}.parquet"
    if dest.exists(): return
    a, b = finestra(g, dopo); S = sorted(set(S))
    if fonte == "boats": a = pd.Timestamp(f"{g:%F}T20:00:00", tz="America/New_York").isoformat()
    R, tok = [], None
    while pd.Timestamp(a) < pd.Timestamp(b):
        p = dict(symbols=",".join(S), timeframe="5Min", start=a, end=b, limit=10000, adjustment="raw", feed=fonte)
        if not oggi: p["asof"] = f"{g:%F}"
        if tok: p["page_token"] = tok
        try: j = chiedi("v2/stocks/bars", p)
        except RuntimeError as e:
            m = re.search(r"invalid symbol: ([^\"}]+)", str(e))
            if not m or m.group(1) not in S: raise
            S.remove(m.group(1)); R, tok = [], None; print("simbolo rifiutato", m.group(1), f"{g:%F}", flush=True); continue
        for s, L in (j.get("bars") or {}).items(): R += [(s, x["t"], x["o"], x["h"], x["l"], x["c"], x["v"]) for x in L]
        tok = j.get("next_page_token")
        if not tok: break
    d = pd.DataFrame(R, columns=["s", "t", "o", "h", "l", "c", "v"]); d["t"] = pd.to_datetime(d.t, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
    assert not len(d) or d.t.max() < pd.Timestamp("2025-01-01"); dest.with_suffix(".tmp").write_bytes(b""); d.to_parquet(dest.with_suffix(".tmp")); dest.with_suffix(".tmp").rename(dest)


def societarie(f):
    dest = D / "societarie.parquet"
    if dest.exists(): return
    S = sorted(set(f.s)); R = []
    for k in range(0, len(S), 80):
        gruppo = S[k:k + 80]; tok = None
        while True:
            p = dict(symbols=",".join(gruppo), types="cash_dividend,stock_dividend,forward_split,reverse_split,unit_split,spin_off", start="2018-01-01", end="2024-12-31", limit=1000)
            if tok: p["page_token"] = tok
            try: j = chiedi("v1/corporate-actions", p)
            except RuntimeError as e:
                m = re.search(r"invalid symbol: ([^\"}]+)", str(e))
                if not m or m.group(1) not in gruppo: raise
                gruppo = [x for x in gruppo if x != m.group(1)]; tok = None; continue
            for tipo, L in (j.get("corporate_actions") or {}).items():
                for x in L:
                    for campo in ("symbol", "old_symbol", "new_symbol", "source_symbol"):
                        if x.get(campo) and x.get("ex_date"): R.append((x[campo], x["ex_date"], tipo))
            tok = j.get("next_page_token")
            if not tok: break
    pd.DataFrame(R, columns=["s", "ex", "tipo"]).drop_duplicates().to_parquet(dest); print("azioni societarie", len(R), flush=True)


def falliti(g, x, d):
    """Simboli che non superano il controllo del punto 3 con i dati d."""
    pre = d[d.t == g + pd.Timedelta(minutes=775 if f"{g:%F}" in CORTE else 955)].drop_duplicates("s").set_index("s").c
    return [s for s, ch0 in zip(x.s, x.ch0) if not (s in pre.index and abs(pre[s] / ch0 - 1) <= .15)]


def ripassa():
    for k in ("sip2", "boats2"): (D / k).mkdir(parents=True, exist_ok=True)
    _, f, _ = posizioni(); t0 = time.time(); L = []
    for g, x in f.groupby("g"):
        S = falliti(g, x, pd.read_parquet(D / "sip" / f"{g:%F}.parquet"))
        if S: L += [(k, g, x.dopo.iloc[0], S, True) for k in (("sip", "boats") if g.year == 2024 else ("sip",))]
    with ThreadPoolExecutor(4) as ex:
        for i, _ in enumerate(ex.map(lambda x: barre(*x), L)):
            if i % 200 == 0: print(i, len(L), round(time.time() - t0), flush=True)
    print("fatto", len(L), round(time.time() - t0))


def main(anni=None):
    for k in ("sip", "boats"): (D / k).mkdir(parents=True, exist_ok=True)
    _, f, _ = posizioni(); societarie(f); t0 = time.time()
    notti = [(g, x.dopo.iloc[0], list(x.s)) for g, x in f.groupby("g") if anni is None or g.year in anni]
    lavori = [("sip", *n) for n in notti] + [("boats", *n) for n in notti if n[0].year == 2024]
    with ThreadPoolExecutor(4) as ex:
        for i, _ in enumerate(ex.map(lambda x: barre(*x), lavori)):
            if i % 200 == 0: print(i, len(lavori), round(time.time() - t0), flush=True)
    print("fatto", len(lavori), round(time.time() - t0))


if __name__ == "__main__": ripassa() if sys.argv[1:] == ["ripassa"] else main([int(a) for a in sys.argv[1].split(",")] if len(sys.argv) > 1 else None)
