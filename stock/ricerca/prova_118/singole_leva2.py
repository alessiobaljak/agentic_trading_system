"""Prova 118, SOLO RIPORTATO (23/12/2026, controllo dell'intento chiesto dal proprietario): ogni strategia del secondo demo da sola, alla leva a
cui gira davvero (2) e a leva 1, contro lo SPY degli stessi giorni, nei due periodi. Criterio del proprietario (21/12/2026): rende piu' dello SPY
con una discesa non peggiore (tolleranza 1e-9). Stesse serie e stessa contabilita' di `demo_cinque_leva2.py`; non apre dati nuovi, non entra
nell'esame; il 2025-2026 non e' pulito. Scrive solo risultati/singole_leva2.csv, letto dalla pagina del secondo demo.
Lancio: PYTHONDONTWRITEBYTECODE=1 python3 -W ignore -m stock.ricerca.prova_118.singole_leva2"""
import pandas as pd

from stock.ricerca.prova_118 import demo_cinque_leva2 as D
from stock.ricerca.prova_118 import prova as P

TOLL = 1e-9
CINQUE = [20, 50, 56, 88, 96]
SENZA_56 = [20, 50, 88, 96]                    # dal 23/12/2026: la 56 e' stata tolta dal proprietario dopo il FAIL del revisore
SENZA_88 = [20, 50, 96]                        # dal 31/12/2026: il proprietario toglie anche la 88 («quelle che non battono SPY»)


def main():
    righe = []
    for periodo in ("2016-2024", "2025-2026"):
        if periodo == "2016-2024":
            inizio = pd.Timestamp("2016-01-04"); P.INIZIO_BASE = inizio
            _, cal, c, spy, conto, lunga, lorda, cassa, inside = P.carica()
        else:
            _, cal, c, spy, conto, lunga, lorda, cassa, inside = D.dati_2025_2026(); inizio = cal[0]
        lunga = dict(lunga); lunga[88] = lorda[88].copy()           # come il demo: anche la 88 paga il debito
        idx = spy.dropna().index.intersection(cal); idx = idx[idx >= inizio]
        s = P.conto_misure(spy.reindex(idx))
        for nomi in [[k] for k in CINQUE] + [CINQUE, SENZA_56, SENZA_88]:
            for leva in (1.0, 2.0):
                D.NOMI = nomi
                v = P.valuta(D.come_il_demo(conto, lunga, lorda, cassa, inside, leva, idx), c, spy); a = v["per_anno_conto"]
                piu, giu = v["annuo_conto"] > s["annuo_conto"], v["discesa_max"] >= s["discesa_max"] - TOLL
                righe.append({"periodo": periodo, "strategia": "+".join(map(str, nomi)), "leva": leva, "giorni": len(idx),
                              "annuo": round(v["annuo_conto"], 4), "discesa": round(v["discesa_max"], 4), "spy_annuo": round(s["annuo_conto"], 4),
                              "spy_discesa": round(s["discesa_max"], 4), "rende_piu": piu, "discesa_non_peggiore": giu, "criterio": piu and giu,
                              **{f"anno_{y}": round(r, 4) for y, r in a.items()}})
    out = pd.DataFrame(righe); out.to_csv(P.RIS / "singole_leva2.csv", index=False)
    print(out[["periodo", "strategia", "leva", "annuo", "spy_annuo", "discesa", "spy_discesa", "criterio"]].to_string(index=False))


if __name__ == "__main__":
    main()
