"""Prova 068: controllo a mano di tre operazioni a caso, rifatte con un calcolo separato (versione A). Stampa solo a schermo."""
import sys
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.prova_068.motore import GRUPPO, carica, minuti_forti
from forex.ricerca.prova_068.operazioni import cambio, segnali_di, operazioni

NY = "America/New_York"


def a_mano(coppia, giorno):
    """Tutte le operazioni di un giorno, con pandas e cicli semplici."""
    x = dati.minuti(coppia, range(2016, 2025)); ny = x.index.tz_localize("UTC").tz_convert(NY); x = x.set_axis(ny.tz_localize(None))
    g = x.loc[f"{giorno.date()} 00:00":f"{giorno.date()} 23:59"]
    campo = g.between_time("00:00", "03:59"); H, L = campo["h"].max(), campo["l"].min()
    k = g.between_time("04:00", "15:59").resample("5min").agg(dati.AGG).dropna()
    ist = x.index.tz_localize(NY, ambiguous=True, nonexistent="shift_forward")
    forte = pd.Series(np.isin(ist.tz_convert("UTC").tz_localize(None).values.astype("datetime64[m]").astype(np.int64), minuti_forti()), x.index)
    diff = pd.Series(spese.differenza(coppia, ist, forte.to_numpy()), x.index)
    stato, E, fuori, libero, out = 0, None, None, pd.Timestamp(0), []
    for ora, c in k.iterrows():
        fine = ora + pd.Timedelta("5min")
        if stato == 1: E = max(E, c.h)
        if stato == -1: E = min(E, c.l)
        if c.c > H:
            if stato != 1: stato, E, fuori = 1, c.h, fine
        elif c.c < L:
            if stato != -1: stato, E, fuori = -1, c.l, fine
        elif L < c.c < H and stato:
            lato, C = -stato, c.c; stato = 0
            if fine <= libero: continue
            dopo = g.loc[fine:fine + pd.Timedelta("4min")]
            if not len(dopo): continue
            op = dopo.o.iloc[0]; T = C + lato * 2 * abs(E - C)
            if lato * (op - E) <= 0 or lato * (T - op) <= 0: continue
            t0 = dopo.index[0]; sc = lambda t: spese.scarto(coppia) * (3 if forte[t] else 1)
            pe = op * (1 + diff[t0]) * (1 + sc(t0)) if lato > 0 else op * (1 - sc(t0))
            chiusura = giorno + pd.Timedelta("16:50:00"); esito = None
            for t, m in x.loc[t0:].iterrows():
                if t >= chiusura: break
                a = 1 if lato > 0 else 1 + diff[t]
                if lato > 0:
                    if m.o <= E: esito = ("protezione", m.o * (1 - sc(t)))
                    elif m.l <= E: esito = ("protezione", E * (1 - sc(t)))
                    elif t > t0 and m.h >= T * (1 + sc(t)): esito = ("obiettivo", T)
                else:
                    if m.o * a >= E: esito = ("protezione", m.o * a * (1 + sc(t)))
                    elif m.h * a >= E: esito = ("protezione", E * (1 + sc(t)))
                    elif t > t0 and m.l * a <= T * (1 - sc(t)): esito = ("obiettivo", T)
                if esito: break
            if not esito:
                t = x.loc[chiusura:].index[0]; m = x.loc[t]
                esito = ("ora", m.o * (1 - sc(t)) if lato > 0 else m.o * (1 + diff[t]) * (1 + sc(t)))
            libero = t
            out.append(dict(ora_segnale=fine, lato=lato, H=H, L=L, E=E, C=C, obiettivo=T, entrata=t0, apertura=op, prezzo_entrata=pe, uscita=t, prezzo_uscita=esito[1], motivo=esito[0],
                            diff_entrata=diff[t0], diff_uscita=diff[t], frazione=lato * (esito[1] / pe - 1)))
    return out


def dal_motore(coppia, giorno):
    P = carica(coppia); cu = cambio(coppia); S, _ = segnali_di(P, "A")
    S = S[S[:, 1] == giorno.value // 86_400_000_000_000]
    df, pezzi, _ = operazioni(coppia, P, cu, S, "netto")
    return df


def confronta(coppia, giorno, quale):
    m = a_mano(coppia, giorno); df = dal_motore(coppia, giorno)
    assert len(m) == len(df), (len(m), len(df))
    uguali = all(a["lato"] == b.lato and {"protezione": 0, "obiettivo": 1, "ora": 2}[a["motivo"]] == b.motivo and abs(a["prezzo_entrata"] / b.pe - 1) < 1e-9
                 for a, b in zip(m, df.itertuples()))
    conto = [lato_r - (b.r - b.notte_pos - b.notte_neg) for lato_r, b in zip([a["frazione"] for a in m], df.itertuples())]
    i = quale % len(m); a = m[i]
    print(f"--- {coppia} {giorno.date()} operazioni {len(m)}, motore uguale: {uguali}, scarto massimo del guadagno {max(map(abs, conto)):.1e} (cambio in dollari compreso)")
    for k, v in a.items(): print(f"{k}={v:.6g}" if isinstance(v, float) else f"{k}={v}", end="  ")
    print("| notti", df.notte_pos.iloc[i] + df.notte_neg.iloc[i])


if __name__ == "__main__":
    rng = np.random.default_rng(68); cal = dati.calendario()
    for n in range(3):
        coppia = GRUPPO[rng.integers(28)]; giorno = cal[rng.integers(len(cal))]
        while not a_mano(coppia, giorno): giorno = cal[rng.integers(len(cal))]
        confronta(coppia, giorno, int(rng.integers(100)))
