"""Prova 148, passo 3: dai testi dei 13D e dagli N-CEN alla tabella dei primi SC 13D il cui SOGGETTO è un fondo chiuso registrato.
Nessun prezzo qui. Lancio: python3 -B -m stock.ricerca.prova_148.eventi"""
import html
import re
from pathlib import Path

import pandas as pd

from stock.ricerca.prova_148.scarica2 import DATI, candidati

QUI = Path(__file__).resolve().parent


def cifra(c: str) -> bool:
    """Cifra di controllo del CUSIP."""
    tot = 0
    for i, ch in enumerate(c[:8]):
        v = int(ch) if ch.isdigit() else ord(ch) - 55
        if i % 2:
            v *= 2
        tot += v // 10 + v % 10
    return c[8] == str((10 - tot % 10) % 10)


def pulito(t: str) -> str:
    t = re.sub(r"<[^>]*>", " ", t)
    t = html.unescape(t).replace("\xa0", " ")
    return re.sub(r"[ \t\r\n]+", " ", t)


def cusip_nel(t: str) -> list[str]:
    """CUSIP validi (cifra di controllo) scritti entro 200 caratteri da ogni «CUSIP», in ordine di frequenza."""
    conta: dict[str, int] = {}
    T = t.upper()
    for m in re.finditer("CUSIP", T):
        pezzo = T[max(0, m.start() - 160): m.end() + 160]
        for x in re.finditer(r"(?<![A-Z0-9])([0-9][0-9A-Z]{2}[0-9A-Z]{3})[ \-]{0,2}([0-9A-Z]{2})[ \-]{0,2}([0-9])(?![A-Z0-9])", pezzo):
            c = "".join(x.groups())
            if cifra(c):
                conta[c] = conta.get(c, 0) + 1
    primi = []                       # quello scritto in copertina, subito prima di «(CUSIP Number)», viene per primo
    for m in list(re.finditer(r"\(\s*CUSIP\s+(?:NUMBER|NO)", T))[:1]:
        for x in re.finditer(r"(?<![A-Z0-9])([0-9][0-9A-Z]{2}[0-9A-Z]{3})[ \-]{0,2}([0-9A-Z]{2})[ \-]{0,2}([0-9])(?![A-Z0-9])", T[max(0, m.start() - 80): m.start()]):
            if cifra("".join(x.groups())):
                primi.append("".join(x.groups()))
    return list(dict.fromkeys(primi + sorted(conta, key=lambda c: -conta[c])))


def blocco(testo: str, nome: str) -> tuple[str, str]:
    m = re.search(nome + r":\s*(.*?)(?=\n(?:SUBJECT COMPANY|FILED BY|REPORTING-OWNER):|</SEC-HEADER>)", testo, re.S)
    b = m.group(1) if m else ""
    c = re.search(r"CENTRAL INDEX KEY:\s*(\d+)", b)
    n = re.search(r"COMPANY CONFORMED NAME:\s*(.+)", b)
    return (str(int(c.group(1))) if c else ""), (n.group(1).strip() if n else "")


def main():
    d, t = candidati()
    tipo = {}
    for cik, g in d[d.modulo.isin(["N-CEN", "N-CEN/A"]) & d.cik.isin(set(t.cik))].sort_values("data").groupby("cik"):
        for rel in reversed(list(g.file)):
            f = DATI / "ncen" / rel.split("/")[-1]
            if f.exists():
                m = re.search(r"investmentCompanyType>\s*(N-[0-9A-Za-z]+)", f.read_text(errors="replace"))
                if m:
                    tipo[cik] = m.group(1)
                    break
    n2 = set(d[d.modulo.isin(["N-2", "N-2/A", "N-2ASR"])].cik)
    righe = []
    for rel in sorted(set(t.file)):
        s = (DATI / "d13" / rel.split("/")[-1]).read_text(errors="replace")
        testa = s.split("</SEC-HEADER>")[0] + "</SEC-HEADER>"
        sogg, nome = blocco(testa, "SUBJECT COMPANY")
        chi, chi_nome = blocco(testa, "FILED BY")
        acc = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", testa).group(1)
        corpo = pulito(s[len(testa):][:400_000])
        m = re.search(r"\(\s*Title of (?:each )?Class", corpo, re.I)
        titolo = corpo[max(0, m.start() - 160): m.start()].strip() if m else ""
        righe.append(dict(accesso=rel.split("/")[-1][:-4], accettato=acc, cik=int(sogg) if sogg else 0, fondo=nome, chi_cik=chi, chi=chi_nome,
                          titolo=titolo, cusip=" ".join(cusip_nel(corpo)[:4])))
    e = pd.DataFrame(righe)
    fondi = set(t.cik)
    e["soggetto_candidato"] = e.cik.isin(fondi)
    e["tipo_ncen"] = e.cik.map(tipo).fillna("")
    e["ha_n2"] = e.cik.isin(n2)
    e["fondo_chiuso"] = e.soggetto_candidato & ((e.tipo_ncen == "N-2") | ((e.tipo_ncen == "") & e.ha_n2))
    e.sort_values("accettato").to_csv(DATI / "tredici.csv", index=False)
    print("depositi", len(e), "soggetto candidato", e.soggetto_candidato.sum(), "fondo chiuso", e.fondo_chiuso.sum(),
          "fondi", e[e.fondo_chiuso].cik.nunique())
    print("tipi N-CEN dei soggetti:", e[e.soggetto_candidato].tipo_ncen.value_counts().to_dict())
    f = e[e.fondo_chiuso]
    print("senza CUSIP", (f.cusip == "").sum(), "senza titolo", (f.titolo == "").sum())


if __name__ == "__main__":
    main()
