"""Controllo 2: due giornate del conto A (una con lo SPY venduto, una con lo SPY comprato) rifatte a parte, dai prezzi dei file, e confrontate al centesimo."""
import json, pickle
import mattoni as MT
import numpy as np, pandas as pd, pyarrow.parquet as pq
import conto
from stock.ricerca import rettifiche

QUI = "/home/user/agentic_trading_system/stock/ricerca/prova_369/"


def prezzi(col, giorno):
    d = pq.read_table(MT.D + "p176d_barre.parquet", filters=[("col", "=", col)], columns=["data", "o_a", "c_a", "c_r", "v_a"], use_threads=False).to_pandas()
    d = d[(d.data <= giorno) & (d.v_a > 0)].sort_values("data")
    return d.iloc[-1], d.iloc[-2]


def tasse(v, grezzo):
    az = v / grezzo
    return v * 20.60 / 1e6 + min(az * 0.000166, 8.30) + az * 0.000003


if __name__ == "__main__":
    J = json.load(open(QUI + "regole.json"))["regole"]
    B = pickle.load(open(MT.D + "p369/tmp/blocco_S.pkl", "rb"))
    cand = conto.segnali(B, {a: J[str(a)] for a in range(2016, 2025)})
    T = []
    conto.simula(B, cand, traccia=T)
    giorni, colonne = B["giorni"], B["colonne"]
    top = {(int(g), int(s)) for g, s, r in zip(B["g"], B["serie"], B["rango"]) if r <= 100}
    corretti = set(pd.read_csv(rettifiche.ELENCO, keep_default_na=False).simbolo)
    spy = pd.read_csv(MT.D + "SPY.csv", parse_dates=["Date"]).set_index("Date")
    tb = pd.read_csv(MT.D + "p61_fred_DTB3.csv", parse_dates=["Date"]).set_index("Date").DTB3
    tb = pd.to_numeric(tb, errors="coerce")
    sere = [i for i, x in enumerate(T) if x[0] == "SERA"]
    testo = []
    for venduto, anno in ((True, 2022), (False, 2023)):
        for a, b in zip(sere, sere[1:]):
            mov = T[a + 1:b]
            giorno = T[b][1]
            titoli = [m for m in mov if m[0] != "SPY"]
            comprati = [m for m in titoli if m[1] == "apertura"]; venduti = [m for m in titoli if m[1] == "chiusura"]
            if giorno.year != anno or len(comprati) < 2 or len(venduti) < 2 or (T[a][3] < 0) != venduto or (T[b][3] < 0) != venduto:
                continue
            nomi = set(T[a][9]) | {m[0] for m in titoli}
            if any(colonne[s].split("~")[0] in corretti for s in nomi):
                continue
            break
        _, ieri, cassa, q, val_spy, val_az, eq_prec, _, _, mani = T[a]
        gi = int(giorni.get_loc(giorno))
        P = {s: prezzi(colonne[s], giorno) for s in nomi}
        r = spy.loc[giorno]; k = r["Adj Close"] / r.Close
        So, Sc, Go, Gc = r.Open * k, r["Adj Close"], r.Open, r.Close
        tasso = tb[:giorno - pd.Timedelta(days=1)].dropna().iloc[-1] / 100 / 252
        interessi = max(0.0, cassa + min(0.0, val_spy)) * tasso
        prestito = max(0.0, -val_spy) * 0.03 * (giorno - ieri).days / 360
        cassa += interessi - prestito
        U = {s: v[0] for s, v in mani.items()}
        val = sum(u * P[s][0].o_a for s, u in U.items())
        eq_o = cassa + val + q * So
        righe = [f"--- giornata {giorno.date()} (SPY {'venduto' if venduto else 'comprato'}); sera prima: cassa {cassa - interessi + prestito:.2f}, SPY {val_spy:.2f}, titoli {val_az:.2f}, conto {eq_prec:.2f}",
                 f"interessi {interessi:.4f}, prestito {prestito:.4f}, conto all'apertura {eq_o:.2f}"]
        for m in comprati:
            s = m[0]; oggi, vigilia = P[s]
            sc = 0.0002 if (gi - 1, s) in top else 0.0005
            importo = min(0.05 * eq_prec, (eq_o - val) / (1 + sc + 1e-5))
            cassa -= importo * (1 + sc) + importo / (oggi.c_r * oggi.o_a / oggi.c_a) * 0.000003
            U[s] = importo / oggi.o_a; val += importo
            righe.append(f"compro {colonne[s]} apertura {oggi.o_a:.4f} importo {importo:.2f} quote {U[s]:.5f} scarto {sc}")

        def sistema(cassa, q, prezzo, grezzo, val, dove):
            if venduto:
                n = round(val / grezzo)
                if n == round(-q * prezzo / grezzo):
                    return cassa, q, f"{dove}: SPY invariato ({n} quote)"
                dv = -n * grezzo - q * prezzo
                cassa -= dv + abs(dv) * 0.0002 + (tasse(-dv, grezzo) if dv < 0 else dv / grezzo * 0.000003)
                return cassa, q + dv / prezzo, f"{dove}: SPY venduto portato a {n} quote a {grezzo:.2f} (differenza {dv:.2f})"
            if cassa > 0:
                dv = cassa / (1.0002 + 0.000003 / grezzo)
                return cassa - dv * 1.0002 - dv / grezzo * 0.000003, q + dv / prezzo, f"{dove}: compro SPY per {dv:.2f}"
            dv = cassa / (1 - 0.0002 - 20.60 / 1e6 - 0.000169 / grezzo)
            return cassa - dv - abs(dv) * 0.0002 - tasse(-dv, grezzo), q + dv / prezzo, f"{dove}: vendo SPY per {-dv:.2f}"

        cassa, q, t = sistema(cassa, q, So, Go, val, "apertura"); righe.append(t)
        for m in venduti:
            s = m[0]; oggi = P[s][0]
            sc = m_sc = 0.0002 if (int(giorni.get_loc(giorno)) - 1, s) in top else 0.0005
            entrata = next(x for x in reversed(T[:b]) if x[0] == s and x[1] == "apertura")
            ge = next(T[j][1] for j in sere if j > T.index(entrata))
            sc = 0.0002 if (int(giorni.get_loc(ge)) - 1, s) in top else 0.0005
            v = U.pop(s) * oggi.c_a
            cassa += v * (1 - sc) - tasse(v, oggi.c_r)
            righe.append(f"vendo {colonne[s]} (comprato il {ge.date()}) chiusura {oggi.c_a:.4f} valore {v:.2f} tasse {tasse(v, oggi.c_r):.4f}")
        val_c = sum(u * P[s][0].c_a for s, u in U.items())
        cassa, q, t = sistema(cassa, q, Sc, Gc, val_c, "chiusura"); righe.append(t)
        eq = cassa + val_c + q * Sc
        righe.append(f"rifatto a mano: cassa {cassa:.2f}, SPY {q * Sc:.2f}, titoli {val_c:.2f}, conto {eq:.4f} | motore: {T[b][6]:.4f} | differenza {eq - T[b][6]:.6f} $")
        testo += righe
    open(QUI + "controllo_conto.txt", "w").write("\n".join(testo) + "\n")
    print("\n".join(x for x in testo if not x.startswith(("compro ", "vendo "))))
