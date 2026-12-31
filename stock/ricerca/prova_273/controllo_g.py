"""Prova 273, primo passo: i G più alti, una riga per società e data di bilancio, con tutte le voci dei due depositi. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_273.controllo_g [quanti] [salta] [file d'uscita]"""
import os, sys
import pandas as pd
from stock.ricerca.prova_273.dati import C, D, QUI, ANT, RICAVI, leggi

ALTRE = ["DeferredRevenueCurrentAndNoncurrent", "DeferredRevenueAndCreditsCurrent", "DeferredRevenueAndCreditsNoncurrent", "CustomerDepositsCurrent", "CustomerAdvancesCurrent",
         "Liabilities", "LiabilitiesCurrent", "Goodwill", "CashAndCashEquivalentsAtCarryingValue"]


def main():
    quanti = int(sys.argv[1]); salta = int(sys.argv[2]); fuori = sys.argv[3]
    S = pd.read_parquet(C / "segnale.parquet")
    a = S[S.motivo == "ammessa"].drop_duplicates(["cik", "data_bil"]).sort_values(["G", "cik"], ascending=[False, True]).iloc[salta:salta + quanti]
    cik = sorted(int(x) for x in a.cik)
    V = pd.concat([leggi("conti_voci", ANT + ALTRE, cik), leggi("conti", RICAVI + ["Assets"], cik)])
    righe = []
    for k, r in enumerate(a.itertuples()):
        righe.append(f"\n## {salta + k + 1}. {r.sim} {r.nome_sec} (cik {r.cik}, sic {r.sic}) bilancio {r.data_bil.date()} G={r.G:.3f} | anticipi {r.A1/1e6:.1f} ({r.m1}) prima {r.A0/1e6:.1f} ({r.m0}) | attivo {r.T1/1e6:.1f} prima {r.T0/1e6:.1f} (milioni)")
        for ad, d in ((r.adsh, r.data_bil), (r.adsh0, r.data0)):
            x = V[(V.adsh == ad) & (V.data == d)].drop_duplicates(["tag", "qtrs"])
            righe.append(f"  dep {ad} {x.form.iloc[0] if len(x) else ''} a {d.date()}: " + "; ".join(f"{t}={v/1e6:.1f}" for t, v, q in zip(x.tag, x.value, x.qtrs) if q == 0))
            y = V[(V.adsh == ad) & (V.data == d) & V.tag.isin(RICAVI)].drop_duplicates(["tag", "qtrs"])
            righe.append("     ricavi: " + "; ".join(f"{int(q)}tr={v/1e6:.1f}" for v, q in zip(y.value, y.qtrs)))
    (QUI / fuori).write_text("\n".join(righe) + "\n")
    print("scritti", len(a), "casi in", fuori)


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
