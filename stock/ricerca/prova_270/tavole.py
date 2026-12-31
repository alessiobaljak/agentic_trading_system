"""Prova 270: dalla tavola di impiego della BEA ai pesi clienti e fornitori di ogni fondo. Nessun rendimento."""
import numpy as np
import openpyxl
import pandas as pd

from scarica import DATI, FONDI, XLSX

SETTORI = {
    "MOO": "111CA", "XOP": "211", "XME": "212 331", "OIH": "213", "XLU": "22", "ITB": "23 321", "SMH": "334", "XLI": "332 333 335",
    "CARZ": "3361MV", "ITA": "3364OT", "PBJ": "311FT", "XLB": "322 325 326 327", "XLE": "324", "XRT": "441 445 452 4A0",
    "IYT": "481 482 483 484 485 486 487OS 493", "IGV": "511", "IYZ": "513", "XLK": "514 5415", "KBE": "521CI", "IAI": "523",
    "KIE": "524", "IYR": "HS ORE", "IHF": "621 622 623", "PEJ": "713 721 722"}
SETTORI = {k: v.split() for k, v in SETTORI.items()}
assert list(SETTORI) == FONDI


def tavola(anno):
    """Tavola di impiego dell'anno: righe = prodotti, colonne = settori che li usano (milioni di dollari, '...' = 0)."""
    wb = openpyxl.load_workbook(DATI / XLSX, read_only=True)
    r = list(wb[str(anno)].iter_rows(values_only=True))
    assert str(r[3][0]).strip() == str(anno)
    colonne = [str(c).strip() if c is not None else f"vuota{i}" for i, c in enumerate(r[5])][2:]
    indice, valori = [], []
    for riga in r[7:]:
        if riga[0] is None:
            continue
        indice.append(str(riga[0]).strip())
        valori.append([float(v) if isinstance(v, (int, float)) else 0.0 for v in riga[2:]])
    return pd.DataFrame(valori, index=indice, columns=colonne)


def flussi(anno):
    """M[fornitore, cliente] = dollari dei prodotti del fondo fornitore usati dai settori del fondo cliente; diagonale a zero."""
    t = tavola(anno)
    for k, v in SETTORI.items():
        for c in v:
            assert c in t.index and c in t.columns, (anno, k, c)
    m = pd.DataFrame(0.0, index=FONDI, columns=FONDI)
    for i in FONDI:
        for j in FONDI:
            if i != j:
                m.loc[i, j] = t.loc[SETTORI[i], SETTORI[j]].to_numpy().sum()
    return m


def pesi(anno):
    """(clienti, fornitori): riga = fondo, colonne = pesi sugli altri fondi (somma 1; riga a zero se non ha flussi positivi)."""
    m = flussi(anno).clip(lower=0.0)
    fai = lambda a: a.div(a.sum(axis=1).replace(0.0, np.nan), axis=0).fillna(0.0)
    return fai(m), fai(m.T)


if __name__ == "__main__":
    for anno in range(2013, 2023):
        t = tavola(anno)
        m = flussi(anno)
        neg = int((t.loc[sum(SETTORI.values(), []), sum(SETTORI.values(), [])] < 0).to_numpy().sum())
        v, a = m.sum(axis=1), m.sum(axis=0)
        print(anno, "negativi", neg, "vendite<1000mil:", {k: int(x) for k, x in v.items() if x < 1000},
              "acquisti<1000:", {k: int(x) for k, x in a.items() if x < 1000})
