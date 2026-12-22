"""Prova 148, passo 5: eventi (classe comune, una posizione per fondo ogni 252 sedute) e legame modulo -> simbolo con i «fails» della
prova 144 (CUSIP, simbolo, nome, prezzo) e gli N-CEN. Nessun rendimento. Lancio: python3 -B -m stock.ricerca.prova_148.lega"""
from __future__ import annotations

import re
import zipfile
from pathlib import Path

import pandas as pd

from stock.ricerca.prova_148.scarica2 import DATI, indice

QUI = Path(__file__).resolve().parent
FTD = QUI.parent / "prova_144" / "dati" / "ftd"
NON_COMUNE = r"prefer|\bpfd\b|vrdp|vmtp|\bmtps?\b|mfp|term shares|auction|\barps\b|\bnotes?\b|puttable|remarketable|variable rate|institutional mun"


def calendario() -> pd.DatetimeIndex:
    d = pd.read_csv(DATI / "yahoo_SPY.csv", index_col=0, parse_dates=True)
    return d.index


def classe(titolo: str) -> str:
    """Il titolo sulla copertina, dopo «(Name of Issuer)»: il nome del fondo può contenere «Preferred»."""
    t = re.split(r"\(\s*Name\s+of\s+(?:the\s+)?Issuer\s*\)", str(titolo), flags=re.I)[-1]
    if not t.strip():
        return "ignota"
    return "non comune" if re.search(NON_COMUNE, t, re.I) else "comune"


def leggi_ftd(cusip: set, simboli: set) -> pd.DataFrame:
    """Solo le righe dei CUSIP o dei simboli che servono (il file intero non sta in memoria)."""
    righe = []
    for z_ in sorted(FTD.glob("cnsfails*.zip")):
        z = zipfile.ZipFile(z_)
        with z.open(z.namelist()[0]) as fh:
            next(fh)
            for riga in fh:
                r = riga.decode("latin1").rstrip("\r\n").split("|")
                if len(r) == 6 and r[0].isdigit() and r[0] <= "20241231" and (r[1] in cusip or r[2] in simboli):
                    righe.append((r[0], r[1], r[2], r[4], r[5]))
    d = pd.DataFrame(righe, columns=["data", "cusip", "simbolo", "nome", "prezzo"])
    d["prezzo"] = pd.to_numeric(d["prezzo"], errors="coerce")
    d["data"] = pd.to_datetime(d["data"], format="%Y%m%d")
    d.to_csv(DATI / "ftd_usati.csv", index=False)
    return d


def borsa_ncen() -> dict:
    """cik -> (quotato: True/False/None, simboli). None = nessun N-CEN con la voce (fondo sparito prima, o senza dati)."""
    d = indice()
    out = {}
    for cik, g in d[d.modulo.isin(["N-CEN", "N-CEN/A"]) & (d.data <= "2024-12-31")].groupby("cik"):
        visto, quotato, simboli = False, False, set()
        for rel in g.file:
            f = DATI / "ncen" / rel.split("/")[-1]
            if not f.exists():
                continue
            for borsa, sim in re.findall(r'<commonStock commonStockExchange="([^"]*)" commonStockTickerSymbol="([^"]*)"', f.read_text(errors="replace")):
                visto = True
                s = sim.strip().upper()
                if borsa not in ("N/A", "") and re.fullmatch(r"[A-Z]{1,5}", s) and s not in ("NONE", "NA") and not (len(s) == 5 and s.endswith("X")):
                    quotato = True
                    simboli.add(s)
        out[cik] = (quotato if visto else None, simboli)
    return out


ABBR = {"FD": "FUND", "FDS": "FUND", "TR": "TRUST", "TRST": "TRUST", "INVT": "INVESTMENT", "INV": "INVESTMENT", "YLD": "YIELD",
        "MUN": "MUNICIPAL", "MUNI": "MUNICIPAL", "INCM": "INCOME", "INC": "", "THE": "", "COM": "", "NEW": "", "SHS": "", "SH": "", "BEN": "",
        "INT": "", "SBI": "", "OF": "", "CO": "", "CORP": "", "HI": "HIGH", "RTRN": "RETURN", "RET": "RETURN"}


def parole(n: str) -> frozenset:
    s = re.sub(r"\(.*?(\)|$)|/[A-Z ]{1,5}/?", " ", str(n).upper())
    s = re.sub(r"[^A-Z0-9]", " ", s)
    return frozenset(w for w in (ABBR.get(w, w) for w in s.split()) if w)


def per_nome(da_cercare: list) -> dict:
    """[(chiave, nome, D)] -> {chiave: (simbolo, cusip)} se nei «fails» dell'anno prima un solo simbolo ha il nome che somiglia (>= 0,80)."""
    cerca = [(k, parole(n), (D - pd.Timedelta(days=365)).strftime("%Y%m%d"), D.strftime("%Y%m%d")) for k, n, D in da_cercare]
    trovati = {k: {} for k, *_ in cerca}
    memo = {}
    for z_ in sorted(FTD.glob("cnsfails*.zip")):
        z = zipfile.ZipFile(z_)
        with z.open(z.namelist()[0]) as fh:
            next(fh)
            for riga in fh:
                r = riga.decode("latin1").rstrip("\r\n").split("|")
                if len(r) != 6 or not re.fullmatch(r"[A-Z]{1,5}", r[2]):
                    continue
                per = [(k, x) for k, x, da, a in cerca if da <= r[0] <= a]
                if not per:
                    continue
                q = memo.get(r[4])
                if q is None:
                    q = memo[r[4]] = parole(r[4])
                for k, x in per:
                    if x and q and len(x & q) / len(x | q) >= 0.80:
                        trovati[k][r[2]] = r[1]
    return {k: next(iter(v.items())) for k, v in trovati.items() if len(v) == 1}


def eventi() -> tuple[pd.DataFrame, pd.DataFrame]:
    e = pd.read_csv(DATI / "tredici.csv", dtype={"cusip": str, "accettato": str}, keep_default_na=False)
    e = e[e.fondo_chiuso].copy()
    e["classe"] = e.titolo.map(classe)
    e["quando"] = pd.to_datetime(e.accettato, format="%Y%m%d%H%M%S")
    return e, e.sort_values("quando")


def una_per_252(e: pd.DataFrame, cal: pd.DatetimeIndex) -> pd.DataFrame:
    tieni = []
    for _, g in e.sort_values("quando").groupby("cik"):
        ultimo = None
        for i, r in g.iterrows():
            p = int(cal.searchsorted(r.quando.normalize(), side="right"))       # seduta d'ingresso
            if ultimo is None or p - ultimo >= 252:
                tieni.append(i)
                ultimo = p
    return e.loc[tieni].sort_values("quando")


def main():
    cal = calendario()
    tutti, _ = eventi()
    nc = borsa_ncen()
    ftd = leggi_ftd({c for x in tutti.cusip for c in x.split()}, {s for _, x in nc.values() for s in x})
    ftd = ftd[ftd.simbolo.str.fullmatch(r"[A-Z]{1,5}")]
    per_cusip = {c: g for c, g in ftd.groupby("cusip", sort=False)}
    per_sim = {c: g for c, g in ftd.groupby("simbolo", sort=False)}
    comuni = tutti[tutti.classe != "non comune"]
    scelti = una_per_252(comuni, cal)

    def vicino(g: pd.DataFrame, D) -> pd.Series:
        return g.loc[(g.data - D).abs().idxmin()]

    cusip_fondo = {}
    for cik, g in comuni.groupby("cik"):
        cusip_fondo[cik] = [c for s in g.cusip for c in s.split()]
    righe = []
    for _, r in scelti.iterrows():
        D = r.quando.normalize()
        sim, via, cus = "", "", ""
        for nome_via, lista in (("cusip del modulo", r.cusip.split()), ("cusip di altro 13D del fondo", cusip_fondo[r.cik])):
            for c in lista:
                g = per_cusip.get(c)
                if g is None or re.search(r"PFD|PREF|\bPF\b|NOTE|%", " ".join(g.nome.unique())[:2000].upper().replace("PREFERRED INCOME", "").replace("PREFERRED SEC", "").replace("PFD INCOME", "").replace("PFD SEC", "").replace("PFD & INC", "").replace("PFD AND INC", "").replace("PFD OPP", "").replace("PFD & EQ", "")) and len(c) and str(c)[6] in "23456789":
                    continue
                sim, via, cus = vicino(g, D).simbolo, nome_via, c
                break
            if sim:
                break
        quot, simboli = nc.get(r.cik, (None, set()))
        if not sim and simboli:
            buoni = []
            for s in sorted(simboli):
                g = per_sim.get(s)
                if g is None:
                    continue
                p = set(re.findall(r"[A-Z]+", r.fondo.upper())) - {"FUND", "INC", "TRUST", "THE", "INCOME"}
                v = vicino(g, D)
                q = set(re.findall(r"[A-Z]+", v.nome.upper()))
                if p & q and abs((v.data - D).days) <= 730:
                    buoni.append((s, v.cusip))
            if len(buoni) == 1:
                sim, cus, via = buoni[0][0], buoni[0][1], "simbolo N-CEN confermato dai fails"
        righe.append(dict(accesso=r.accesso, quando=r.quando, cik=r.cik, fondo=r.fondo, chi=r.chi, classe=r.classe, cusip=cus or r.cusip,
                          simbolo=sim, via=via, ncen_quotato="" if quot is None else ("si" if quot else "no"),
                          ncen_simboli=" ".join(sorted(simboli)), titolo=r.titolo[-80:]))
    t = pd.DataFrame(righe)
    nomi = per_nome([(i, r.fondo, r.quando.normalize()) for i, r in t[(t.simbolo == "") & (t.ncen_quotato != "no")].iterrows()])
    for i, (sim, cus) in nomi.items():
        t.loc[i, ["simbolo", "cusip", "via"]] = [sim, cus, "nome nei fails"]
    t.to_csv(QUI / "eventi_legati.csv", index=False)
    print("13D su fondi chiusi", len(tutti), tutti.classe.value_counts().to_dict())
    print("eventi (comune, uno ogni 252 sedute):", len(t), "con simbolo", int((t.simbolo != "").sum()))
    print(t.via.value_counts().to_dict())
    print(pd.crosstab(t.ncen_quotato, t.simbolo != "").to_dict())


if __name__ == "__main__":
    main()
