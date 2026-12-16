"""Prova 78: lettura delle tabelle dei cambi dell'S&P 400 e dell'S&P 600 dalle pagine Wikipedia (testo). Solo testo e date: nessun rendimento.
Nelle due pagine la riga e' su una riga sola: «|data || tick+ || nome+ || tick- || nome- || motivo<ref>...</ref>» (il riferimento sta nella cella del motivo:
la `tabella.leggi` della 67, scritta per un'altra forma, non si puo' usare). Funzioni di data e di riferimento: quelle della 67, non modificate.

Data dell'annuncio A (REGOLE.md: «`date=` nel riferimento o la data di 8 cifre nell'indirizzo `.../announcements/AAAAMMGG-...`»):
1) il primo riferimento con indirizzo di S&P (spglobal.com, spice-indices.com, spdji, spindices.com) e `|date=` leggibile; 2) altrimenti la data di 8 cifre
nell'indirizzo `announcements/AAAAMMGG-` di un riferimento di S&P. Un `access-date` non vale mai. (VERIFICA.md 2)
"""
from __future__ import annotations

import re
from datetime import date

import pandas as pd

from stock.ricerca.prova_067.tabella import SITI, _pulisci, _ref_definizioni, _riferimenti, data_testo


def _ticker(c: str) -> str:
    """«VSCO (now VSXY)» -> «VSCO»: il simbolo di quel giorno e' la prima parola."""
    m = re.match(r"\s*([A-Za-z0-9.\-]+)", c)
    return m[1] if m else ""


SEG = "\u27e6"
SEG2 = "\u27e7"


def leggi(testo: str) -> pd.DataFrame:
    """Una riga per cambio. Riferimenti sostituiti da segnaposto (stanno anche nelle celle dei simboli, della data e del motivo). Celle con `rowspan=N`
    (data o motivo uguali per piu' righe) valgono per le N-1 righe sotto, con i loro riferimenti, come in una tabella HTML. Righe con un numero di celle
    che non torna restano con n_celle diverso da 6 e vengono contate fra le escluse."""
    i = testo.index('id="changes"')
    fine = testo.index("\n|}", i)
    blocco = testo[i:fine]
    defs = _ref_definizioni(testo)
    nomi = []

    def sost(m):
        nomi.append(_riferimenti(m[0], defs))
        return f"{SEG}{len(nomi) - 1}{SEG2}"
    blocco = re.sub(r"<ref[^>]*?/>|<ref[^>]*?>.*?</ref>", sost, blocco, flags=re.S)
    out, carry = [], {}
    pul = lambda c: re.sub(f"{SEG}\\d+{SEG2}", "", c)
    for r in blocco.split("\n|-")[1:]:
        celle = []
        for l in r.split("\n"):
            if l.startswith("!"):
                celle = None; break
            if l.startswith("|"):
                celle += l[1:].split("||")
            elif celle and l.strip():
                celle[-1] += " " + l
        if not celle:
            continue
        fin = [None] * 6
        for col in list(carry):
            resta, val = carry[col]
            fin[col] = val
            if resta - 1 > 0:
                carry[col] = (resta - 1, val)
            else:
                del carry[col]
        liberi = [c for c in range(6) if fin[c] is None]
        if len(celle) != len(liberi):
            out.append({"E": None, "grezza": r.strip()[:300], "n_celle": len(celle), "riferimenti": []})
            continue
        for col, c in zip(liberi, celle):
            m = re.match(r"\s*rowspan\s*=\s*\"?(\d+)\"?\s*\|(.*)", c, flags=re.S)
            if m:
                c = m[2]
                if int(m[1]) > 1:
                    carry[col] = (int(m[1]) - 1, c)
            fin[col] = c
        refs = [x for c in fin for k in re.findall(f"{SEG}(\\d+){SEG2}", c) for x in nomi[int(k)]]
        out.append({"E": data_testo(_pulisci(pul(fin[0]))), "entra": _ticker(pul(fin[1])), "nome_entra": _pulisci(pul(fin[2])), "esce": _ticker(pul(fin[3])),
                    "nome_esce": _pulisci(pul(fin[4])), "motivo": _pulisci(pul(fin[5])), "riferimenti": refs, "n_celle": 6})
    return pd.DataFrame(out)


def annuncio(refs: list[dict]) -> tuple[date | None, str, str]:
    """(A, fonte 'date=' o 'indirizzo', motivo se manca)."""
    if not refs:
        return None, "", "nessun riferimento"
    sp = [r for r in refs if any(s in r["url"] for s in SITI)]
    if not sp:
        return None, "", "nessun riferimento di S&P"
    for r in sp:
        d = data_testo(r["date"]) if r["date"] else None
        if d:
            return d, "date=", ""
    for r in sp:
        m = re.search(r"announcements/(\d{4})(\d{2})(\d{2})-", r["url"])
        if m:
            try:
                return date(int(m[1]), int(m[2]), int(m[3])), "indirizzo", ""
            except ValueError:
                pass
    return None, "", "riferimento di S&P senza date= ne' data nell'indirizzo"
