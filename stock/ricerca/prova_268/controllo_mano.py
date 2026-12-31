"""Prova 268: controllo di 5 elenchi contro il documento originale. Stampa, per ogni elenco, le righe lette e il testo del documento vicino ai nomi (senza etichette HTML).
Uso: python3 -m stock.ricerca.prova_268.controllo_mano. Scarica di nuovo il documento e non lo conserva."""
import re
import pandas as pd
from stock.ricerca.prova_268 import abbina as a, depositi as d, elenchi as el

SCELTI = [("KRE", "2016-05-26"), ("XRT", "2017-09-05"), ("XBI", "2018-11-27"), ("XME", "2019-09-04"), ("XOP", "2022-02")]


def main():
    t = pd.read_parquet(a.P / "titoli.parquet"); E = pd.read_csv(a.Q / "elenchi.csv", dtype=str); dep = pd.read_csv(a.Q / "depositi.csv", dtype=str); fuori = []
    for fondo, quando in SCELTI:
        e = E[(E.fondo == fondo) & E.deposito.str.startswith(quando)].iloc[0]; x = t[(t.fondo == fondo) & (t.periodo == e.periodo) & (t.deposito == e.deposito)]
        campione = [x.iloc[0], x.iloc[len(x) // 2], x.iloc[-1]]
        if e.modulo == "NPORT-P":
            acc = e.documento.zfill(18);grezzo = d.chiedi(f"https://www.sec.gov/Archives/edgar/data/1064642/{acc}/primary_doc.xml")
        else:
            r = dep[dep.accessionNumber == e.documento].iloc[0]
            s = d.chiedi(f"https://www.sec.gov/Archives/edgar/data/1064642/{e.documento.replace('-', '')}/{r.primaryDocument}", True)
            s = s.decode("utf-8") if b"charset=utf-8" in s[:3000].lower() else s.decode("cp1252", "replace")
            chiave = el.FONDI[fondo][1]
            grezzo = "".join(s[i:j] for n, i, j in el.sezioni(s) if re.fullmatch(rf"SPDR S ?& ?P {re.escape(chiave)}(?: & PRODUCTION)? ?ETF", n))
        piatto = el.testo(grezzo)
        fuori.append(f"## {fondo} {e.modulo} periodo {e.periodo} depositato {e.deposito}: letti {len(x)} titoli, somma {x.valore.sum():,.0f}, patrimonio {float(e.patrimonio):,.0f}")
        for r in campione:
            nome = r["nome"]; i = piatto.upper().find(nome.upper()[:14])
            fuori.append(f"  letto: {nome} | {r.azioni:,.0f} | {r.valore:,.0f}")
            fuori.append("  documento: " + (piatto[i:i + (420 if e.modulo == 'NPORT-P' else 90)] if i >= 0 else "NOME NON TROVATO"))
        for chiave in ("TOTAL COMMON STOCK", "NET ASSETS -", "Net Assets"):
            i = piatto.find(chiave) if chiave == "Net Assets" else piatto.upper().find(chiave)
            if i >= 0: fuori.append("  documento: " + piatto[i:i + 100])
    (a.Q / "controllo_mano.txt").write_text("\n".join(fuori) + "\n", encoding="utf-8")


if __name__ == "__main__": main()
