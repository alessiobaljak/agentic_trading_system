"""Il conto giorno per giorno, uguale per il 2016-2024 (prezzi a un minuto) e per il controllo con i cambi europei."""
import numpy as np
import pandas as pd
from forex.ricerca import spese

CONTO = 10000.0


def notti(coppie: list, giorni: pd.DatetimeIndex, tasso=None, doppio_margine: float = 1.0):
    """(differenza fra i tassi per chi ha comprato, margine) per notte, in frazione del valore; matrici giorni x coppie."""
    diff = np.zeros((len(giorni), len(coppie)))
    marg = np.zeros_like(diff)
    for j, c in enumerate(coppie):
        m = max(spese.MARGINE.get(c[:3], spese.MARGINE_BASE), spese.MARGINE.get(c[3:], spese.MARGINE_BASE))
        if tasso is None:
            su, giu = spese.notte(c, giorni, 1), spese.notte(c, giorni, -1)
            diff[:, j] = (su - giu) / 2
            marg[:, j] = -(su + giu) / 2 * doppio_margine
        else:
            t = tasso.reindex(giorni, method="ffill")
            n = np.where(giorni.dayofweek == (3 if c in spese.GIOVEDI else 2), 3, 1) / 360
            diff[:, j] = (t[c[:3]] - t[c[3:]]).to_numpy() * n
            marg[:, j] = m * n * doppio_margine
    return diff, marg


def simula(coppie, giorni, chiusure, usdq, eventi, diff_n, marg_n, lira_in_piu=0.0):
    """chiusure, usdq: giorni x coppie (usdq = dollari per unità della seconda valuta, alla chiusura).
    eventi[(giorno, coppia)] = (peso voluto col segno della coppia, prezzo, differenza, scarto).
    Ritorna guadagni e spese di ogni giorno e coppia in frazione del conto della chiusura prima."""
    nd, nc = len(giorni), len(coppie)
    out = {k: np.zeros((nd, nc)) for k in ("prezzo", "differenza", "scarto", "tassi", "margine", "lira", "esposizione", "scambiato")}
    q = np.zeros(nc)
    qprima, qdopo, costo = np.zeros((nd, nc)), np.zeros((nd, nc)), np.zeros((nd, nc))
    conto = np.zeros(nd + 1)
    conto[0] = E = CONTO
    base_usd = [c[:3] == "USD" for c in coppie]
    quota_usd = [c[3:] == "USD" for c in coppie]
    del_giorno = {}
    for (d, j), e in eventi.items():
        del_giorno.setdefault(d, []).append((j, e))
    for d in range(nd):
        pp = np.nan_to_num(chiusure[max(d - 1, 0)])
        up = np.nan_to_num(usdq[max(d - 1, 0)])
        oggi = np.nan_to_num(chiusure[d])
        ev = sorted(del_giorno.get(d, []))
        fino = {j: q[j] * (e[1] - pp[j]) * up[j] if q[j] else 0.0 for j, e in ev}
        qprima[d] = q
        prezzo = np.where(q != 0, q * (oggi - pp) * up, 0.0)
        Et = E + sum(fino.values())
        sp, sl = np.zeros(nc), np.zeros(nc)
        for j, (w, p, dif, sca) in ev:
            unit = 1.0 if base_usd[j] else (p if quota_usd[j] else p * up[j])
            nuovo = w * Et / unit if w else 0.0
            dq = nuovo - q[j]
            n = abs(dq) * unit if dq else 0.0
            sp[j] = dif * n if dq > 0 else 0.0
            sl[j] = sca * n
            out["scambiato"][d, j] = n / E
            prezzo[j] = fino[j] + (nuovo * (oggi[j] - p) * up[j] if nuovo else 0.0)
            q[j] = nuovo
        qdopo[d] = q
        uq = np.nan_to_num(usdq[d])
        val = np.where(q != 0, np.abs(q) * np.where(base_usd, 1.0, oggi * uq), 0.0)
        lato = np.sign(q)
        tas = lato * diff_n[d] * val
        mar = marg_n[d] * val
        lira = np.zeros(nc)
        if lira_in_piu:
            for j, c in enumerate(coppie):
                if c.endswith("TRY") and lato[j] > 0:
                    notti_t = 3 if giorni[d].dayofweek == (3 if c in spese.GIOVEDI else 2) else 1
                    lira[j] = lira_in_piu / 360 * notti_t * val[j]
        tot = prezzo.sum() - sp.sum() - sl.sum() + tas.sum() - mar.sum() - lira.sum()
        for k, v in (("prezzo", prezzo), ("differenza", sp), ("scarto", sl), ("tassi", tas), ("margine", mar), ("lira", lira)):
            out[k][d] = v / E
        costo[d] = sp + sl
        E += tot
        conto[d + 1] = E
        if E <= 0:
            raise ValueError(f"conto azzerato il {giorni[d].date()}")
        out["esposizione"][d] = lato * val / E
    out["netto"] = out["prezzo"] - out["differenza"] - out["scarto"] + out["tassi"] - out["margine"] - out["lira"]
    out.update(qprima=qprima, qdopo=qdopo, costo=costo, conto=conto)
    return out


def operazioni(coppie, giorni, ris, eventi) -> pd.DataFrame:
    """Una riga per ogni peso voluto, dal giorno dell'ordine al giorno prima dell'ordine dopo: guadagni e spese di quei giorni,
    in frazione del conto di partenza (l'ultima parte della posizione vecchia, la mattina dell'ordine dopo, cade nella riga nuova)."""
    righe = []
    chiavi = ("prezzo", "differenza", "scarto", "tassi", "margine", "lira")
    for j, c in enumerate(coppie):
        date = sorted(d for d, k in eventi if k == j)
        for n, d in enumerate(date):
            fine = date[n + 1] if n + 1 < len(date) else len(giorni)
            base = ris["conto"][d]
            s = {k: float(ris[k][d:fine, j].dot(ris["conto"][d:fine])) / base for k in chiavi}
            w = eventi[(d, j)][0]
            if w == 0 and not any(s.values()):
                continue
            righe.append({"dal": giorni[d].date(), "al": giorni[max(d, fine - 1)].date(), "coppia": c, "peso": round(w, 6), **s})
    return pd.DataFrame(righe)
