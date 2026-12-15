"""Prova 67: lettura della tabella dei cambi dell'S&P 500 dalla pagina Wikipedia (testo). Solo testo e date: nessun rendimento.
Una riga = una coppia (entra, esce). Cella «Refs»: ogni <ref>; i rimandi per nome (<ref name="x" />) si risolvono con la definizione trovata
in qualunque punto della pagina. Data dell'annuncio `A` = `|date=` di un riferimento il cui indirizzo contiene spglobal.com, spice-indices.com o spdji
(un `access-date` non vale). Nessuna data viene indovinata dall'indirizzo del PDF."""
from __future__ import annotations

import re
from datetime import date, datetime

import pandas as pd

MESI = {m: i + 1 for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august", "september", "october", "november", "december"])}
SITI = ("spglobal.com", "spice-indices.com", "spdji", "spindices.com")   # spindices.com = vecchio sito di S&P Dow Jones Indices (VERIFICA.md)


def data_testo(s: str) -> date | None:
    """«2026-12-04», «December 1, 2026», «1 December 2026»; altro = None."""
    s = s.strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        try:
            return date(int(m[1]), int(m[2]), int(m[3]))
        except ValueError:
            return None
    m = re.fullmatch(r"([A-Za-z]+)\.?\s+(\d{1,2}),?\s+(\d{4})", s)
    if m and m[1].lower() in MESI:
        return date(int(m[3]), MESI[m[1].lower()], int(m[2]))
    m = re.fullmatch(r"(\d{1,2})\s+([A-Za-z]+)\.?,?\s+(\d{4})", s)
    if m and m[2].lower() in MESI:
        return date(int(m[3]), MESI[m[2].lower()], int(m[1]))
    return None


def _ref_definizioni(t: str) -> dict:
    """nome -> testo della definizione <ref name=...>...</ref> (tutta la pagina)."""
    d = {}
    for m in re.finditer(r"<ref\s+name\s*=\s*\"?([^\">/]+?)\"?\s*(?:group=[^>]*)?>(.*?)</ref>", t, flags=re.S):
        d.setdefault(m[1].strip(), m[2])
    return d


def _pulisci(c: str) -> str:
    c = re.sub(r"<ref[^>]*?/>", "", c)
    c = re.sub(r"<ref[^>]*>.*?</ref>", "", c, flags=re.S)
    c = re.sub(r"<!--.*?-->", "", c, flags=re.S)
    c = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", c)         # [[a|b]] -> b ; [[a]] -> a
    c = re.sub(r"\{\{[^}]*\}\}", "", c)
    c = re.sub(r"'''?", "", c)
    return re.sub(r"\s+", " ", c).strip()


def _riferimenti(cella: str, defs: dict) -> list[dict]:
    """Per ogni riferimento della cella: indirizzo, `date=`, `access-date=`."""
    testi = []
    for m in re.finditer(r"<ref([^>]*?)(/>|>(.*?)</ref>)", cella, flags=re.S):
        att, corpo = m[1], m[3]
        if corpo is None:
            n = re.search(r"name\s*=\s*\"?([^\"/>\s]+)", att)
            corpo = defs.get(n[1].strip()) if n else None
        if corpo:
            testi.append(corpo)
    out = []
    for c in testi:
        u = re.search(r"\|\s*url\s*=\s*(\S+?)(?=\s*\||\s*\}\}|\s*$)", c)
        d = re.search(r"\|\s*date\s*=\s*([^|}]+)", c)
        out.append({"url": u[1] if u else "", "date": d[1].strip() if d else "", "testo": re.sub(r"\s+", " ", c)[:200]})
    return out


def leggi(testo: str) -> pd.DataFrame:
    i = testo.index('id="changes"')
    fine = testo.index("\n|}", i)
    blocco = testo[i:fine]
    defs = _ref_definizioni(testo)
    # i rimandi a capo dentro <ref> diventano spazi, cosi' ogni cella sta in una riga
    blocco = re.sub(r"<ref[^>]*?(?<!/)>.*?</ref>", lambda m: m[0].replace("\n", " "), blocco, flags=re.S)
    righe = blocco.split("\n|-")
    out = []
    for r in righe[1:]:
        celle = []
        for l in r.split("\n"):
            if l.startswith("!"):
                celle = None; break
            if l.startswith("|"):
                l = re.sub(r"^\|\|?", "", l)
                k = l.find("<ref")
                testa, coda = (l, "") if k < 0 else (l[:k], l[k:])
                pezzi = testa.split("||")                       # celle scritte sulla stessa riga: «CXO|| [[Concho]]»
                pezzi[-1] += coda
                celle += pezzi
            elif celle and l.strip():
                celle[-1] += " " + l
        if not celle:
            continue                                   # riga di intestazione o vuota
        if len(celle) == 6:
            celle.append("")                              # riga senza la cella dei riferimenti
        if len(celle) != 7:
            out.append({"effettiva": data_testo(_pulisci(celle[0])), "grezza": r.strip()[:300], "n_celle": len(celle), "riferimenti": []})
            continue
        e = data_testo(_pulisci(celle[0]))
        refs = _riferimenti(celle[6], defs)
        out.append({"effettiva": e, "entra": _pulisci(celle[1]), "nome_entra": _pulisci(celle[2]), "esce": _pulisci(celle[3]), "nome_esce": _pulisci(celle[4]),
                    "motivo": _pulisci(celle[5]), "riferimenti": refs, "n_celle": len(celle)})
    return pd.DataFrame(out)


def annuncio(refs: list[dict], siti: tuple = SITI) -> tuple[date | None, str]:
    """Data dell'annuncio dal primo riferimento con indirizzo di S&P e `date=` leggibile; altrimenti (None, motivo)."""
    if not refs:
        return None, "nessun riferimento"
    ok_sito = [r for r in refs if any(s in r["url"] for s in siti)]
    if not ok_sito:
        return None, "nessun riferimento di S&P (spglobal.com, spice-indices.com, spdji)"
    for r in ok_sito:
        d = data_testo(r["date"]) if r["date"] else None
        if d:
            return d, ""
    return None, "riferimento di S&P senza |date= leggibile"
