"""Quanto capitale regge F5 prima che i nostri ordini spostino il prezzo (idea 283; il proprietario, 20 dicembre 2026: «lo facciamo dopo»).

Misura di costo, non una prova: nessun rendimento di strategia. Per ogni lunedì, ogni ordine (la variazione di peso di ogni moneta al 300%) si confronta con gli scambi di quella
moneta, e il costo dell'impatto si stima con la legge della radice quadrata: spostamento = Y x volatilità del giorno x radice(ordine / scambi del giorno), con Y = 1, e il costo medio
pagato è 2/3 dello spostamento. La legge vale anche sul Bitcoin (Donier e Bonart 2015, arXiv 1412.4503); Y = 1 è una scelta prudente nostra, accanto c'è 0,5. Le spese che le prove
contano già (commissioni e scarto) restano a parte: questo è il costo IN PIÙ. Due finestre: il 2024 e i lunedì dal 26 ottobre 2026 (gli scambi di oggi).
Uso: python3 -m research.miglioramenti.misure_f5.capitale_massimo"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

QUI = Path(__file__).resolve().parent
CAPITALI = (1_000, 10_000, 25_000, 50_000, 100_000, 150_000, 250_000, 500_000, 1_000_000)
NOMI = {"F5": "F5", "due lati": "F5 con la tendenza e il tetto 50%", "comprate": "F5 con la tendenza solo sulle comprate"}


def libri(pan: dict) -> tuple:
    """I pesi al 300% di ogni lunedì per le tre versioni, con le funzioni delle prove 296 e 302."""
    from research.programma6 import ottava as ot, sesta as se, terza as te, ventiquattresima as vq
    from research.programma7 import duecentosettantacinquesima as d275, duecentosettantottesima as d278, duecentottantaduesima as d282
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    W = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, lun), np.nan), ps["U"], sig)
    T1 = d278.tendenze278(pan, lun)["T1"]
    WT = d275.pesi_sm(W, sig, T1, "s")[0]
    return lun, sig, {"F5": 1.5 * W, "due lati": 1.5 * d282.tetto(WT, 0.5)[0], "comprate": 1.5 * d282.tetto(np.where(W > 0, WT, W), 0.5)[0]}


def ordini(pan: dict, lun, W, righe) -> list:
    """(riga, moneta, |ordine| in frazione del conto): il peso nuovo meno quello di una settimana prima lasciato correre con il prezzo."""
    O = np.asarray(pan["open"], float)
    out = []
    for k in righe:
        a, b = lun[k - 1], lun[k]
        r = np.nan_to_num(O[b] / O[a] - 1)
        vecchio = W[k - 1] * (1 + r) / (1 + float(W[k - 1] @ r))
        d = np.abs(np.nan_to_num(W[k]) - np.nan_to_num(vecchio))
        out += [(k, j, float(d[j])) for j in np.flatnonzero(d > 1e-4)]
    return out


def misura(pan: dict, lun, sig, W, righe) -> dict:
    V = np.asarray(pan["quote_volume"], float)
    oo = ordini(pan, lun, W, righe)
    k, j, q = (np.array(x) for x in zip(*oo))
    vol = np.array([np.nanmean(V[lun[a] - 30:lun[a], b]) for a, b in zip(k, j)])     # USDT al giorno, i 30 giorni prima
    s = sig[k, j]
    ok = np.isfinite(vol) & (vol > 0) & np.isfinite(s)
    k, j, q, vol, s = k[ok], j[ok], q[ok], vol[ok], s[ok]
    anni = len(righe) / 52
    out = {"lunedi": len(righe), "ordini_a_settimana": len(q) / len(righe), "scambi_mediani_milioni": float(np.median(vol) / 1e6), "scambi_5_per_cento_milioni": float(np.quantile(vol, .05) / 1e6), "capitali": {}}
    for C in CAPITALI:
        imp = s * np.sqrt(q * C / vol)
        costo = 100 * float((q * imp * 2 / 3).sum()) / anni
        ora = q * C / (vol / 24)
        out["capitali"][C] = {"costo_anno_Y1": costo, "costo_anno_Y05": costo / 2, "ordine_mediano": float(np.median(q * C)), "ordine_massimo": float((q * C).max()),
                              "quota_dell_ora_mediana": float(np.median(ora)), "quota_dell_ora_95": float(np.quantile(ora, .95)), "ordini_oltre_10_per_cento_dell_ora": float((ora > .1).mean()),
                              "valore_oltre_10_per_cento_dell_ora": float(q[ora > .1].sum() / q.sum())}
    # lo stop sul conto: tutte le posizioni chiuse insieme a mercato, il costo una volta sola in punti di conto
    chiusura = {C: [] for C in CAPITALI}
    for a in righe:
        w = np.abs(np.nan_to_num(W[a]))
        m = np.flatnonzero(w > 0)
        v = np.nanmean(V[lun[a] - 30:lun[a]][:, m], axis=0)
        bene = np.isfinite(v) & (v > 0) & np.isfinite(sig[a, m])
        for C in CAPITALI:
            chiusura[C].append(100 * float((w[m] * sig[a, m] * np.sqrt(w[m] * C / v) * 2 / 3)[bene].sum()))
    for C in CAPITALI:
        out["capitali"][C]["chiudere_tutto"] = float(np.median(chiusura[C]))
    peggio = {}
    for a, b, c in zip(j, q, vol):
        peggio.setdefault(pan["simboli"][a], []).append(b * 100_000 / (c / 24))
    out["monete_piu_strette_a_100000"] = {m: round(float(max(v)), 2) for m, v in sorted(peggio.items(), key=lambda x: -max(x[1]))[:8]}
    return out


def main() -> int:
    from research.programma6 import seconda as sc
    from research.programma6.paper import aggiorna as ag
    pan = sc.pannello()
    ag.applica_stima(pan)
    lun, sig, WW = libri(pan)
    g = lun + pan["t0"]
    finestre = {"2024": np.flatnonzero((g >= sc.giorno(2024, 1, 1)) & (g <= sc.giorno(2024, 12, 29))), "dal 26 ottobre 2026": np.flatnonzero((g >= sc.giorno(2026, 10, 26)))}
    ris = {f: {n: misura(pan, lun, sig, W, r) for n, W in WW.items()} for f, r in finestre.items()}
    (QUI / "capitale_massimo.json").write_text(json.dumps(ris, indent=1, ensure_ascii=False) + "\n")
    L = ["# Quanto capitale regge F5 (idea 283)", "", "Il costo **in più** dei nostri ordini sul prezzo, in punti di conto l'anno, oltre alle spese già contate nelle prove. Legge della radice quadrata con Y = 1 (con 0,5 si dimezza). "
         "«Ora» = quanto dell'intero scambio dell'ora di mezzanotte sarebbe nostro. «Chiudere tutto» = quanto costa, una volta, chiudere ogni posizione insieme a mercato (lo stop sul conto), in punti di conto, in un giorno normale. "
         "Script `capitale_massimo.py`.", ""]
    for f, x in ris.items():
        L += [f"## {f}", "", "| capitale (USDT) | " + " | ".join(f"{NOMI[n]}: costo l'anno" for n in x) + " | F5: ordine mediano | F5: ordini oltre il 10% dell'ora (quota del valore) | F5: chiudere tutto |", "|---" * (len(x) + 4) + "|"]
        for C in CAPITALI:
            c = x["F5"]["capitali"][C]
            L.append(f"| {C:,} | ".replace(",", ".") + " | ".join(f"{m['capitali'][C]['costo_anno_Y1']:.1f}" for m in x.values()) + f" | {c['ordine_mediano']:,.0f} | ".replace(",", ".") + f"{c['valore_oltre_10_per_cento_dell_ora']:.0%} | {c['chiudere_tutto']:.2f} |")
        L += ["", f"{x['F5']['lunedi']} lunedì; scambi al giorno delle monete di F5: mediana {x['F5']['scambi_mediani_milioni']:.0f} milioni di USDT, il 5% più piccolo sotto {x['F5']['scambi_5_per_cento_milioni']:.0f}.", ""]
    (QUI / "capitale_massimo.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
