"""Prova 268, primo passo: da CUSIP o nome al simbolo (file «fails to deliver» della SEC, confermato col prezzo: valore/azioni = chiusura grezza alla data dell'elenco).
Nessun rendimento. Uso: python3 -m stock.ricerca.prova_268.abbina  ->  dati/p268/abbinati.parquet, non_abbinati.csv"""
import json, re, zipfile
from collections import defaultdict
from pathlib import Path
import numpy as np, pandas as pd

Q = Path(__file__).parent; D = Q.parent / "dati"; P = D / "p268"; FINE = pd.Timestamp("2024-12-31")
ABBR = {"PPTY": "PROPERTIES", "PPT": "PROPERTIES", "PHARMA": "PHARMACEUTICALS", "PHARMACEUTICAL": "PHARMACEUTICALS", "PHARMACEUTCLS": "PHARMACEUTICALS", "PHARMACEUTIC": "PHARMACEUTICALS",
        "THERAPEUTIC": "THERAPEUTICS", "THERAPEUTI": "THERAPEUTICS", "THERA": "THERAPEUTICS", "FINL": "FINANCIAL", "FIN": "FINANCIAL", "SVCS": "SERVICES", "MED": "MEDICAL", "INDS": "INDUSTRIES",
        "BANC": "BANCORP", "BANCORPORATION": "BANCORP", "TECH": "TECHNOLOGIES", "TECHNOLOGY": "TECHNOLOGIES", "INTL": "INTERNATIONAL", "RES": "RESOURCES", "MGMT": "MANAGEMENT", "PETE": "PETROLEUM",
        "NATL": "NATIONAL", "BK": "BANK", "BKS": "BANKS", "BANCSHS": "BANCSHARES", "BSHRS": "BANCSHARES", "HLDG": "HOLDINGS", "HLDGS": "HOLDINGS", "GRP": "GROUP", "PHARM": "PHARMACEUTICALS",
        "REP": "REPUBLIC", "BIOSCI": "BIOSCIENCES","SCIENCE": "SCIENCES", "SCI": "SCIENCES", "ENTMT": "ENTERTAINMENT"}
VIA = {"INC", "CORP", "CORPORATION", "CO", "COS", "COMPANY", "COMPANIES","PLC", "LTD", "LIMITED", "THE", "CLASS", "CL", "A", "B", "C", "COM", "COMMON", "STK", "STOCK", "SHS", "SHARES", "ORD", "NEW", "DE", "INCORPORATED",
       "GROUP", "HOLDINGS", "HOLDING", "N", "V", "NV", "SA", "AG", "AND", "MD", "DEL", "PAR", "ADR", "ADS", "SPONSORED", "REIT"}


def parole(s):
    s = re.sub(r"\(.*?(\)|$)|/[A-Z ]{1,5}/?", " ", str(s).upper()).replace("'", "").replace("’", "")
    s = re.sub(r"[^A-Z0-9]", " ", s)
    s = re.sub(r"\b[A-Z](?: +[A-Z]\b)+", lambda m: m.group(0).replace(" ", ""), s)      # «A O Smith» = «AO Smith»
    return frozenset(ABBR.get(w, w) for w in s.split() if w not in VIA)


def ftd():
    f = P / "ftd.parquet"
    if f.exists(): return pd.read_parquet(f)
    R = set()
    for z in sorted((D.parent / "prova_144" / "dati" / "ftd").glob("cnsfails*.zip")):
        x = zipfile.ZipFile(z); ultimi = {}
        for r in x.read(x.namelist()[0]).decode("latin1").splitlines()[1:]:
            r = r.split("|")
            if len(r) == 6 and r[0].isdigit() and r[0] <= "20241231": ultimi[(r[1], r[2], r[4])] = r[0]
        R |= {(*k, v[:4]) for k, v in ultimi.items()}
    d = pd.DataFrame(sorted(R), columns=["cusip", "simbolo", "nome", "anno"]); d = d[d.simbolo.str.fullmatch(r"[A-Z]{1,5}(\.[A-Z]{1,2})?")]
    d.to_parquet(f); return d


ALIAS = defaultdict(set)


def barre():
    """barre_complete (già senza le barre a volume zero) più le serie scaricate qui che non sono un doppione di un'altra."""
    d = pd.read_parquet(D / "barre_complete.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    d = d[(d.c_a > 0) & (d.c_r > 0) & (d.data <= FINE)]
    f = P / "barre_extra.parquet"
    if not f.exists(): return d
    e = pd.read_parquet(f).drop(columns="v_a"); e = e[e.data <= FINE]
    chiave = lambda x: x.assign(p=x.c_r.round(2), q=(x.dollari / 1e3).round())[["col", "data", "p", "q"]]
    conta = e.groupby("col").size().sort_values(ascending=False); ke = chiave(e)
    m = ke.merge(chiave(d), on=["data", "p", "q"], suffixes=("", "_c")); n = m.groupby(["col", "col_c"]).size()
    via = {c for (c, _), k in n.items() if k >= 0.9 * conta[c]}
    nomi = e.drop_duplicates("col").set_index("col").simbolo; ALIAS.clear()
    for (c, o), k in n.items():                                    # la serie in casa porta il simbolo nuovo (HFC -> DINO): il vecchio resta un altro nome della stessa serie
        if k >= 0.9 * conta[c]: ALIAS[nomi[c]].add(o)
    n = ke.merge(ke, on=["data", "p", "q"], suffixes=("", "_c")).groupby(["col", "col_c"]).size()      # doppioni fra le scaricate: resta la più lunga
    ordine = {c: i for i, c in enumerate(conta.index)}
    for c in conta.index:
        if c not in via and any(k >= 0.9 * conta[c] and o not in via and ordine[o] < ordine[c] for o, k in n.loc[c].items()): via.add(c)
    return pd.concat([d, e[~e.col.isin(via)]], ignore_index=True)


class Indice:
    def __init__(self):
        F = ftd(); self.per_cusip = defaultdict(set); self.nome_cusip = defaultdict(set); self.nome_sim = defaultdict(set)
        for c, s, n, _ in F.itertuples(index=False):
            self.per_cusip[c].add(s); k = parole(n)
            if k: self.nome_cusip[k].add(c); self.nome_sim[k].add(s)
        J = json.load(open(D / "sec_company_tickers.json"))
        for v in J.values(): self.nome_sim[parole(v["title"])].add(v["ticker"].replace("-", "."))
        T = pd.read_csv(D / "titoli_alpaca.csv", dtype=str, keep_default_na=False)
        for s, n in zip(T.simbolo, T.nome):
            k = parole(re.sub(r"(?i)(common stock|class [a-c] .*|ordinary shares?|american depositary.*)$", "", n))
            if k: self.nome_sim[k].add(s)
        self.parola = defaultdict(set)
        for k in self.nome_sim:
            for w in k: self.parola[w].add(k)

    def candidati(self, nome, cusip):
        """{simbolo: somiglianza del nome}; 2 = stesso CUSIP."""
        x = parole(nome); out = {}
        for w in x:
            for k in self.parola.get(w, ()):
                sim = len(x & k) / len(x | k)
                if sim >= 0.34:
                    for s in self.nome_sim[k]: out[s] = max(out.get(s, 0), sim)
                    if sim >= 0.75:                                        # stesso CUSIP sotto un altro simbolo (cambio di nome)
                        for c in self.nome_cusip.get(k, ()):
                            for s in self.per_cusip[c]: out[s] = max(out.get(s, 0), sim - 0.01)
        if cusip:
            for s in self.per_cusip.get(cusip, ()): out[s] = 2.0
        return out


def scegli(cand, vivi, serie_di, prezzo, largo=False):
    """vivi: chiusure grezze per serie alla data. Rende (serie, somiglianza, scarto) o None."""
    scelte = []
    for s, sim in cand.items():
        for col in serie_di.get(s, ()):
            c = vivi.get(col)
            if c is None: continue
            sc = abs(c / prezzo - 1)
            if (largo and sim >= 0.6 and sc <= 0.12) or (sim >= 2 and sc <= 0.03) or (sim >= 0.6 and sc <= 0.012) or (sim >= 0.34 and sc <= 0.0006):
                scelte.append((sc > 0.0006, -sim, sc, -vivi.peso[col], col))
    if not scelte: return None
    x = min(scelte); return x[4], -x[1], x[2]


class Vivi(dict):
    peso = None


def main():
    t = pd.read_parquet(P / "titoli.parquet"); t = t[t.azioni > 0].copy(); b = barre(); I = Indice()
    conta = b.groupby("col").size(); serie_di = b.drop_duplicates("col").groupby("simbolo").col.apply(list).to_dict()
    for s, C in ALIAS.items(): serie_di[s] = sorted(set(serie_di.get(s, [])) | C)
    giorni = np.sort(b.data.unique()); R = []
    for periodo, x in t.groupby("periodo"):
        largo = not (giorni <= np.datetime64(periodo)).any(); g = giorni[0] if largo else giorni[giorni <= np.datetime64(periodo)][-1]; y = b[b.data == g]; vivi = Vivi(zip(y.col, y.c_r)); vivi.peso = conta
        fatti = {}
        for r in x.itertuples():
            chiave = (r.nome, r.cusip, round(r.valore / r.azioni, 4))
            if chiave not in fatti: fatti[chiave] = scegli(I.candidati(r.nome, r.cusip), vivi, serie_di, r.valore / r.azioni, largo) if r.valore > 0 else None      # valore 0: diritti e depositi a garanzia, nessun prezzo
            v = fatti[chiave]
            R.append((r.Index, v[0] if v else None, v[1] if v else np.nan, v[2] if v else np.nan))
    a = pd.DataFrame(R, columns=["i", "col", "somiglianza", "scarto"]).set_index("i"); t = t.join(a)
    t.to_parquet(P / "abbinati.parquet")
    n = t[t.col.isna()]; n[["fondo", "periodo", "nome", "cusip", "azioni", "valore"]].to_csv(Q / "non_abbinati.csv", index=False)
    q = t.assign(ok=t.col.notna() * t.valore).groupby(["fondo", "periodo"])[["ok", "valore"]].sum(); q = q.ok / q.valore
    print("righe", len(t), "senza simbolo", len(n), "nomi diversi", n.nome.nunique(), "| quota per elenco: minima", round(q.min(), 3), "mediana", round(q.median(), 3), "sotto 0,90:", int((q < .9).sum()), "di", len(q))


if __name__ == "__main__": main()
