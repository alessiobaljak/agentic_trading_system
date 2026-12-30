"""Prova 259: il conto in dollari, giorno per giorno. Regole in REGOLE.md, letture e spese in AMBIGUITA.md (punti 8-20)."""
import math

import numpy as np

SEC, FINRA, FINRA_MAX, ASTA, SCARTO = 20.60e-6, 0.000166, 8.30, 0.0043, 0.0002
PRESTITO, DEBITO = 0.03, 0.0675
VERSIONI = {"V1": dict(lunghi=1.0, corti=1.0, spy_dentro=False),
            "V2": dict(lunghi=0.5, corti=0.5, spy_dentro=True),
            "V3": dict(lunghi=1.0, corti=0.0, spy_dentro=False)}


def tasse_vendita(valore, quote):
    return SEC * valore.sum() + np.minimum(FINRA * quote, FINRA_MAX).sum()


class Mercato:
    """ca, cr: chiusure corrette e grezze (sedute x titoli), senza riempimento; asta: prezzo d'asta grezzo (NaN dove manca)."""

    def __init__(self, ca, cr, asta, spy_a, spy_r, date):
        self.ca0, self.cr0, self.asta = ca, cr, asta
        self.presente = np.isfinite(ca) & np.isfinite(cr)
        ult = np.where(self.presente, np.arange(len(ca))[:, None], 0)
        np.maximum.accumulate(ult, axis=0, out=ult)
        col = np.arange(ca.shape[1])[None, :]
        self.ca, self.cr = ca[ult, col], cr[ult, col]          # di chi esce si tiene l'ultimo prezzo vero
        self.spy_a, self.spy_r = spy_a, spy_r
        self.gg = np.r_[0, np.diff(date.values.astype("datetime64[D]").astype("int64"))]

    def prezzo(self, t, j):
        """Prezzo corretto di esecuzione alla chiusura di t, se è d'asta, e il grezzo."""
        cr, ca, a = self.cr[t, j], self.ca[t, j], self.asta[t, j]
        with np.errstate(invalid="ignore"):
            asta = self.presente[t, j] & (np.abs(a / cr - 1) <= 0.05)
        grezzo = np.where(asta, a, cr)
        return grezzo * ca / cr, asta, grezzo


def simula(m, finestre, i0, iN, versione, prestito=PRESTITO, compensato=False, conto=10000.0):
    """finestre: lista di (i_entrata, i_uscita, colonne_lunghi, colonne_corti). Rende la serie del valore del conto e i conteggi."""
    p = VERSIONI[versione]
    eq = np.full(iN + 1, np.nan)
    st = dict(spese=0.0, interessi=0.0, prestito=0.0, forzate=0, margine_min=9.9, sotto_zero=0, non_apribili=0, aperti_corti=0, senza_barra=0,
              asta=0, senza_asta=0, esposizione_corta=[], per_titolo={})
    cassa, spy = 0.0, 0.0                                       # spy = quote sulla serie corretta

    def spy_compra(t, dollari):
        nonlocal cassa, spy
        quote_grezze = dollari / (m.spy_r[t] + ASTA)
        spesa = ASTA * quote_grezze
        spy += (dollari - spesa) / m.spy_a[t]; cassa -= dollari; st["spese"] += spesa

    def spy_vendi(t, valore):
        nonlocal cassa, spy
        quote_grezze = valore / m.spy_r[t]
        spesa = ASTA * quote_grezze + SEC * valore + min(FINRA * quote_grezze, FINRA_MAX)
        spy -= valore / m.spy_a[t]; cassa += valore - spesa; st["spese"] += spesa

    cassa = conto
    spy_compra(i0, conto)
    eq[i0] = cassa + spy * m.spy_a[i0]
    t = i0                                                       # ultima seduta già segnata
    for i_in, i_out, vic, lon in finestre:
        if i_in > t:                                             # fuori finestra: solo SPY e cassa
            eq[t + 1:i_in + 1] = cassa + spy * m.spy_a[t + 1:i_in + 1]
            t = i_in
        E = cassa + spy * m.spy_a[t]
        if not p["spy_dentro"]:
            spy_vendi(t, spy * m.spy_a[t]); spy = 0.0; E = cassa
        # lunghi
        ok = m.presente[t, vic] & m.presente[t - 1, vic]
        st["senza_barra"] += int((~ok).sum())
        jl = vic[ok]
        px, asta, grezzo = m.prezzo(t, jl)
        nozionale = np.full(len(jl), p["lunghi"] * E / len(jl))
        spesa = np.where(asta, ASTA * nozionale / grezzo, SCARTO * nozionale)
        ul = nozionale / px; cl = nozionale.copy() + spesa       # costo per il conto del titolo
        cassa -= nozionale.sum() + spesa.sum(); st["spese"] += spesa.sum()
        st["asta"] += int(asta.sum()); st["senza_asta"] += int((~asta).sum())
        # corti a quote intere
        js, us, inc = lon[:0], np.zeros(0), np.zeros(0)
        if p["corti"] > 0:
            ok = m.presente[t, lon] & m.presente[t - 1, lon]
            st["senza_barra"] += int((~ok).sum())
            js = lon[ok]
            f, f0 = m.ca[t, js] / m.cr[t, js], m.ca[t - 1, js] / m.cr[t - 1, js]
            rif = np.where(np.abs(f / f0 - 1) > 0.2, m.cr[t - 1, js] * f0 / f, m.cr[t - 1, js])
            si = np.ones(len(js), bool)
            while si.any():
                via = si & (rif > p["corti"] * E / si.sum())
                if not via.any():
                    break
                si &= ~via
            st["non_apribili"] += int((~si).sum()); st["aperti_corti"] += int(si.sum())
            js, rif = js[si], rif[si]
            q = np.floor(p["corti"] * E / max(len(js), 1) / rif)
            px, asta, grezzo = m.prezzo(t, js)
            valore = q * grezzo
            spesa = np.where(asta, ASTA * q, SCARTO * valore)
            tasse = tasse_vendita(valore, q)
            us = valore / px; inc = valore - spesa - SEC * valore - np.minimum(FINRA * q, FINRA_MAX)
            cassa += valore.sum() - spesa.sum() - tasse; st["spese"] += spesa.sum() + tasse
            st["asta"] += int(asta.sum()); st["senza_asta"] += int((~asta).sum())
            st["esposizione_corta"].append(valore.sum() / E)

        def chiudi(t, d_asta):
            nonlocal cassa, ul, us
            if d_asta:
                pl, al, gl = m.prezzo(t, jl)
                ps, as_, gs = m.prezzo(t, js)
                st["asta"] += int(al.sum() + as_.sum()); st["senza_asta"] += int((~al).sum() + (~as_).sum())
            else:
                pl, al = m.ca[t, jl], np.zeros(len(jl), bool); gl = m.cr[t, jl]
                ps, as_ = m.ca[t, js], np.zeros(len(js), bool); gs = m.cr[t, js]
            vl, vs = ul * pl, us * ps
            sl = np.where(al, ASTA * vl / gl, SCARTO * vl)
            ss = np.where(as_, ASTA * vs / gs, SCARTO * vs)
            tl = SEC * vl + np.minimum(FINRA * vl / gl, FINRA_MAX)
            cassa += (vl - sl - tl).sum() - (vs + ss).sum()
            st["spese"] += sl.sum() + tl.sum() + ss.sum()
            for j, v in zip(jl, vl - sl - tl - cl):
                st["per_titolo"][(i_in, int(j))] = st["per_titolo"].get((i_in, int(j)), 0.0) + v / E
            for j, v in zip(js, inc - vs - ss):
                st["per_titolo"][(i_in, int(j))] = st["per_titolo"].get((i_in, int(j)), 0.0) + v / E
            ul, us = ul * 0, us * 0

        aperta = True
        while True:
            vl = ul * m.ca[t, jl]; vs = us * m.ca[t, js]
            valore = cassa + spy * m.spy_a[t] + vl.sum() - vs.sum()
            if aperta:                                           # margine a ogni chiusura della finestra
                prezzi = m.cr[t, js]; n = vs / prezzi
                chiesto = 0.25 * vl.sum() + 0.30 * spy * m.spy_a[t] + (n * np.where(prezzi < 5, np.maximum(2.5, prezzi), np.maximum(5.0, 0.3 * prezzi))).sum()
                if chiesto > 0:
                    st["margine_min"] = min(st["margine_min"], valore / chiesto)
                st["sotto_zero"] += int(valore <= 0)
                if valore < chiesto:
                    st["forzate"] += 1; aperta = False
                    chiudi(t, False)
                    if not p["spy_dentro"]:
                        spy_compra(t, cassa)
                    valore = cassa + spy * m.spy_a[t]; vl, vs = vl * 0, vs * 0
            eq[t] = valore
            lunghi = vl.sum() + spy * m.spy_a[t]; corti = vs.sum()
            t += 1
            debito = max(0.0, -cassa) if compensato else max(0.0, lunghi - valore)
            intr, pres = DEBITO * m.gg[t] / 360 * debito, prestito * m.gg[t] / 360 * corti
            cassa -= intr + pres; st["interessi"] += intr; st["prestito"] += pres
            if t == i_out:
                break
        if aperta:
            chiudi(t, True)
            tot = cassa + spy * m.spy_a[t]
            if p["spy_dentro"]:
                diff = tot - spy * m.spy_a[t]
                if diff > 0:
                    spy_compra(t, cassa)
                else:
                    v = spy * m.spy_a[t]
                    spy_vendi(t, min(v, -diff))
            else:
                spy_compra(t, cassa)
        eq[t] = cassa + spy * m.spy_a[t]
    if iN > t:
        eq[t + 1:iN + 1] = cassa + spy * m.spy_a[t + 1:iN + 1]
    assert np.isfinite(eq[i0:]).all()
    return eq[i0:], st


def riassunto(eq):
    r = eq[1:] / eq[:-1] - 1
    cagr = (eq[-1] / eq[0]) ** (252 / len(r)) - 1
    return dict(rendimento=float(eq[-1] / eq[0] - 1), annuo=float(cagr), discesa=float((eq / np.maximum.accumulate(eq) - 1).min()),
                sharpe=float(r.mean() / r.std(ddof=1) * math.sqrt(252)), finale=float(eq[-1]))
