"""Scrive il registro delle varianti della 187 bis (una volta sola: se il file c'è, non lo tocca). Uso: python3 -m stock.ricerca.prova_187.bis_registro"""
import csv, datetime, hashlib
import pandas as pd
from stock.ricerca.prova_187 import bis_gemelli as B, gemelli as G


def main():
    f = B.RIS / "varianti.csv"; assert not f.exists()
    codice = hashlib.sha1(b"".join((G.QUI / n).read_bytes() for n in ("bis_gemelli.py", "bis_prova.py"))).hexdigest()[:10]
    V = pd.read_csv(B.RIS / "versioni.csv"); R = pd.read_csv(B.RIS / "rimescolati.csv"); ora = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    righe = []
    def riga(v, par, scala, seme, r, esito, note):
        righe.append([ora, "187bis", v, par, hashlib.sha1(par.encode()).hexdigest()[:12], scala, "non letto (storia di git bloccata); codice " + codice, seme, r.get("giorni", ""), r.get("annuo", ""), r.get("sharpe_oltre_contanti", ""), r.get("discesa", ""), esito, note])
    mod = "HistGB 200/0.03/15/2000/l2 1/0.5; 25+25; leva 1; 2018-2024"
    for x in V.itertuples():
        d = x._asdict(); s = x.serie
        if s in ("V0", "V2", "S"):
            par = f"{ {'V0': '176 V2 + 4 colonne dei 20 gemelli di testo', 'V2': '176 V2 senza colonne nuove', 'S': '176 V2 + 4 colonne sul settore'}[s] }; conto {x.conto}; spese {x.spese}; {mod}"
            esito = {"V0": "non passa", "V2": "base", "S": "misura accanto"}[s]; riga(s, par, "notte (decisione 15:45, aste)", "1-5", d, esito, "le spese che decidono sono 0,01% sull'elenco completo")
        elif not s.startswith("SPY") and "2017" not in s:
            note = {"V1": "rendimento dei gemelli, 21 sedute", "V2": "rendimento dei gemelli da 252 a 21 sedute", "V3": "gemelli meno titolo, 21 sedute"}[s[:2]]
            riga(("mensile " + s), f"50% SPY + 50% 100 titoli; {note}; {'settore a due cifre' if s.endswith('base') else '20 gemelli di testo'}", "mensile", "nessuno", d, "base" if s.endswith("base") else "riportata (non supera lo SPY)", "")
    for x in R.itertuples():
        riga(x.serie, f"V0 con il solo seme 1{'' if x.serie == 'V0s1' else ', colonne scambiate fra i titoli dello stesso giorno'}; {mod}", "notte", "modello 1" + ("" if x.serie == "V0s1" else f"; scambio {1000 + int(x.serie[1:])}"), dict(annuo=round(x.annuo, 3), discesa=round(x.discesa, 3), giorni=1761), "non passa 2,3,5", "differenza composta dalla V2 seme 1: %.2f" % x.punti_composto)
    with f.open("w", newline="", encoding="utf-8") as g:
        w = csv.writer(g); w.writerow("ora_utc,prova,variante,parametri,impronta,scala,commit,seme,giorni,annuo,sharpe_oltre_contanti,discesa,esito,note".split(",")); w.writerows(righe)
    print("righe", len(righe))


if __name__ == "__main__": main()
