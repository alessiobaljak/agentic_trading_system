"""Prova 14, periodo chiuso 2025-2026 (17 dicembre 2026): solo serie_variante_2 = variante 2 («slot 10:00, 20 giorni, 50/50»), costi (k = 1),
codice di prova.py senza modifiche (carica, serie_variante, netto). I dati nuovi (barre da 30 minuti, slot 15:30, 10:00, 13:00) si scaricano
con scarica.py della prova (scarica_mese), per i mesi da gennaio 2025 a dicembre 2026, piu' un file di complemento (p14_2025-00) con
novembre-dicembre 2024 per i titoli entrati nell'universo solo dal 2025 (la prova scarica da 45 giorni prima della prima entrata).
Uso: python3 -m stock.ricerca.prova_014.chiuso_2025_2026"""
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from stock.ricerca import chiuso_gruppo1 as cg
from stock.ricerca import dati_comuni as dc

cg.apri(14)
cg.attiva()
from stock.ricerca.prova_014 import prova as p14  # noqa: E402
from stock.ricerca.prova_014 import scarica as s14  # noqa: E402

QUI = p14.QUI


def scarica_nuovi():
    cal = s14.calendario()
    g = s14.intervalli()
    mesi = [(m, list(idx), g) for m, idx in cal.to_series().groupby(cal.to_period("M").astype(str)) if m >= "2025-01"]
    print(len(mesi), "mesi nuovi", flush=True)
    with ThreadPoolExecutor(6) as ex:
        for m, k in ex.map(s14.scarica_mese, mesi):
            print("mese", m, k, flush=True)
    # complemento: nov-dic 2024 per i titoli la cui prima entrata nell'universo e' dal 2025
    f = dc.DATI / "p14_2025-00.csv.gz"
    if not f.exists():
        u = dc.universo_mensile(500)
        primo = u.groupby("simbolo")["mese"].min()
        nuovi = set(primo[primo >= pd.Timestamp("2025-01-01")].index)
        gg = g[g.index.isin(nuovi)]
        giorni = [x for x in cal if pd.Timestamp("2024-11-01") <= x <= pd.Timestamp("2024-12-31")]
        righe = []
        for giorno in giorni:
            simboli = sorted(gg.index[(gg["ini"] <= giorno) & (gg["fine"] >= giorno)])
            if not simboli:
                continue
            for s in s14.SLOT:
                ini = pd.Timestamp(giorno.year, giorno.month, giorno.day, 9, 30, tz=s14.NY) + pd.Timedelta(minutes=30 * s)
                fin = ini + pd.Timedelta(minutes=29, seconds=59)
                for i in range(0, len(simboli), s14.GRUPPO):
                    for r in dc._barre_molti(simboli[i:i + s14.GRUPPO], "30Min", ini.isoformat(), fin.isoformat()):
                        righe.append((r["simbolo"], giorno, s, r["Open"], r["Close"], r["Volume"]))
        pd.DataFrame(righe, columns=["simbolo", "giorno", "slot", "Open", "Close", "Volume"]).to_csv(f, index=False, compression="gzip")
        print("complemento", len(righe), "righe", flush=True)


def main():
    scarica_nuovi()
    dat = p14.carica()
    nome, ss, sc, n = "slot 10:00, 20 giorni, 50/50", 1, 1, 50
    d = p14.serie_variante(dat, ss, sc, n)
    ini = d.index[(d["n_pos"] > 0)].min()
    d = d.loc[ini:]
    x = p14.netto(d, 1)
    nuovi = d[d.index >= cg.INIZIO]
    print("ultimo giorno", x.index[-1].date(), "giorni con posizioni 2025-26", int((nuovi["n_pos"] > 0).sum()))
    r = cg.scrivi(QUI, "14", "serie_variante_2 · netto (slot 10:00, 20 giorni, 50/50)", x, "E",
                  note=f"Giorni con posizioni nel 2025-26: {int((nuovi['n_pos'] > 0).sum())}; posizioni medie {float(nuovi.loc[nuovi['n_pos'] > 0, 'n_pos'].mean()):.1f}; "
                       f"costo medio {float((nuovi['costo_c'] + nuovi['costo_sec'] + nuovi['prestito']).mean() * 1e4):.2f} punti base al giorno. "
                       f"Giorni mezza seduta riconosciuti (intero periodo): {len(dat['mezze_giornate'])}.")
    print(r)


if __name__ == "__main__":
    main()
