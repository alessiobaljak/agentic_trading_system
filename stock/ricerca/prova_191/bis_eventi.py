"""Prova 191 bis: decisioni = società + data annunciata (REGOLE_BIS.md), senza il nome del farmaco. Nessun prezzo.
Uso: python3 -m stock.ricerca.prova_191.bis_eventi decisioni | campioni"""
import gzip, itertools, json, random, re, sys
import pandas as pd
from stock.ricerca.prova_191 import eventi as E
from stock.ricerca.prova_191.scarica import D, T, QUI

RIS = QUI / "risultati_bis"
RINVIO = re.compile(r"extend|extension|revised|new\s+PDUFA|new\s+target\s+action", re.I)     # «extend» copre extended
# documenti letti mettendo a punto l'estrattore della 191 (primo giro, seme 1)
SEME1 = """0001104659-15-001685 0001193125-15-268241 0001564590-16-015751 0001387131-16-007014 0001299933-15-001471 0000835887-15-000077
0001104659-16-089077 0001102624-15-000242 0001193125-15-087382 0001299933-15-001414 0001171843-15-003351 0001193125-15-021824""".split()


def parola_di_rinvio(acc, file, data) -> bool:
    with gzip.open(T / f"{acc}__{file}.txt.gz", "rt", encoding="utf-8") as g:
        t = g.read().replace("\n", " ")
    return any(E.data_di(m) == data and RINVIO.search(t[max(0, m.start() - 400):m.end() + 400]) for m in E.DATA.finditer(t))


def vicina(decisioni, data, giorni=5):
    v = [d for d in decisioni if abs((d["storia"][-1][1] - data).days) <= giorni]
    return min(v, key=lambda d: abs((d["storia"][-1][1] - data).days)) if v else None


def lega(g: pd.DataFrame, rinvio=parola_di_rinvio):
    """Menzioni di una società (noto, data, acc, file, brano) -> decisioni con la storia [(ora, data)] e rinvii uniti."""
    out, rinvii = [], []
    g = g.sort_values(["noto", "acc", "data"])
    for (noto, acc), f in g.groupby(["noto", "acc"], sort=True):
        date = sorted(f.data.unique()); date = [pd.Timestamp(x) for x in date]
        # (d): un documento successivo cita ancora la vecchia (e non la nuova) come futura -> il rinvio si annulla
        for r in rinvii:
            if r["annullato"] or acc == r["acc_nuova"] or not any(abs((x - r["vecchia"]).days) <= 5 for x in date):
                continue
            d = r["dec"]; nuova = d["storia"][-1][1]
            if any(abs((x - nuova).days) <= 5 for x in date):
                continue
            r["annullato"] = True; d["storia"].append((noto, r["vecchia"]))
            out.append({"cik": d["cik"], "nome": d["nome"], "storia": [(noto, nuova)], "doc": [r["doc_nuova"]]})
        resto = []
        for x in date:
            r = f[f.data == x].iloc[0]; doc = (r.acc, r.file, r.brano)
            d = vicina(out, x)
            if d is None:
                resto.append((x, doc, f[f.data == x]))
            elif d["storia"][-1][1] != x:
                d["storia"].append((noto, x)); d["doc"].append(doc)
        for x, doc, righe in resto:
            d = vicina(out, x)
            if d is not None:                                                     # due date nuove vicine nello stesso documento
                if d["storia"][-1][1] != x:
                    d["storia"].append((noto, x)); d["doc"].append(doc)
                continue
            cand = [d for d in out if 75 <= (x - d["storia"][-1][1]).days <= 110 and noto.normalize() < d["storia"][-1][1]]
            if cand and any(rinvio(a, b, x) for a, b in zip(righe.acc, righe.file)):
                d = min(cand, key=lambda d: abs((x - d["storia"][-1][1]).days - 90))
                rinvii.append({"dec": d, "vecchia": d["storia"][-1][1], "nuova": x, "acc_nuova": acc, "doc_vecchia": d["doc"][-1], "doc_nuova": doc, "annullato": False, "noto": noto})
                d["storia"].append((noto, x)); d["doc"].append(doc)
            else:
                out.append({"cik": int(righe.cik.iloc[0]), "nome": righe.nome.iloc[0], "storia": [(noto, x)], "doc": [doc]})
    return out, rinvii


def decisioni():
    RIS.mkdir(exist_ok=True)
    m = pd.read_csv(D / "menzioni.csv.gz", parse_dates=["noto", "data"])
    R, V = [], []
    for cik, g in m.groupby("cik"):
        out, rinvii = lega(g)
        R += out
        V += [{"cik": cik, "nome": g.nome.iloc[0], "vecchia": r["vecchia"].date(), "nuova": r["nuova"].date(), "annunciato": r["noto"], "annullato": r["annullato"],
               "brano_vecchia": " ".join(r["doc_vecchia"][2].split()), "brano_nuova": " ".join(r["doc_nuova"][2].split()), "doc_vecchia": "__".join(r["doc_vecchia"][:2]),
               "doc_nuova": "__".join(r["doc_nuova"][:2])} for r in rinvii]
    t = pd.DataFrame([{"id": i, "cik": d["cik"], "nome": d["nome"], "noto": d["storia"][0][0], "data": d["storia"][-1][1], "data_prima": d["storia"][0][1],
                       "storia": json.dumps([(str(a), str(b.date())) for a, b in d["storia"]]), "acc": d["doc"][-1][0], "file": d["doc"][-1][1],
                       "acc_tutti": " ".join(x[0] for x in d["doc"]), "brano": " ".join(d["doc"][-1][2].split())} for i, d in enumerate(R)])
    t.to_csv(D / "bis_decisioni.csv.gz", index=False); v = pd.DataFrame(V); v.to_csv(RIS / "rinvii.csv", index=False)
    print("decisioni", len(t), "con data cambiata", int((t.data != t.data_prima).sum()), "rinvii uniti", len(v), "di cui annullati dopo", int(v.annullato.sum()))
    print(t.data.dt.year.value_counts().sort_index().to_dict())


def visti() -> set:
    """Depositi letti mettendo a punto l'estrattore della 191: si ricostruiscono i campioni dai semi (la cartella cresceva nell'ordine di scarico)."""
    d = pd.read_csv(D / "trovati.csv").drop_duplicates(["acc", "file"])
    F = [x for x in d.itertuples() if (T / f"{x.acc}__{x.file}.txt.gz").exists()]
    S = set(SEME1)
    for seme, n, primi in ((7, 30, ("IntelGenx", "SEATTLE GENETICS")), (8, 40, ("Flexion", "Karyopharm")), (9, 40, ("Shire", "TREVENA"))):
        trovato = []
        for k in range(n, len(F) + 1):
            random.seed(seme); s = random.sample(F[:k], n)
            nomi = [x.nome.split("  (")[0] for x in s]
            # il primo stampato è il primo estratto; il secondo nome conferma
            if nomi[0].startswith(primi[0]) and nomi[1].startswith(primi[1]):
                trovato.append(k); S |= {x.acc for x in s}
        print("seme", seme, "lunghezze compatibili", len(trovato), trovato[:3], trovato[-3:])
        assert trovato
    return S


def campioni():
    from stock.ricerca.prova_191 import bis_dati as B
    t = B.con_simbolo(); t = t[t.data >= "2017-01-01"]
    S = visti()
    prima = pd.read_csv(D / "campione50.csv", parse_dates=["data"])
    giudicate = {(c, d) for c, d in zip(prima.cik, prima.data)}
    via = t.acc_tutti.str.split().map(lambda a: bool(set(a) & S)) | t.acc.isin(set(prima.acc)) & t.cik.isin(set(prima.cik)) & t.data.isin(set(prima.data))
    via |= pd.Series([(c, d) in giudicate for c, d in zip(t.cik, t.data)], index=t.index)
    c = t[~via].sample(50, random_state=1911)
    c[["id", "cik", "nome", "simbolo", "data", "noto", "acc", "file", "brano"]].to_csv(RIS / "campione50.csv", index=False)
    print("popolazione", len(t), "tolte", int(via.sum()))
    v = pd.read_csv(RIS / "rinvii.csv"); v = v[~v.annullato]
    v = v.sample(min(25, len(v)), random_state=1911); v.to_csv(RIS / "campione_rinvii.csv", index=False)
    coppie = []
    for cik, g in t.sort_values(["cik", "data", "id"]).groupby("cik"):
        coppie += [(a, b) for a, b in itertools.combinations(g.id, 2) if abs((g.set_index("id").data[b] - g.set_index("id").data[a]).days) < 200]
    x = t.set_index("id")
    s = random.Random(1911).sample(coppie, 25)
    pd.DataFrame([{"cik": x.cik[a], "nome": x.nome[a], "data_a": x.data[a].date(), "data_b": x.data[b].date(), "doc_a": x.acc[a] + "__" + x.file[a], "doc_b": x.acc[b] + "__" + x.file[b],
                   "brano_a": x.brano[a], "brano_b": x.brano[b]} for a, b in s]).to_csv(RIS / "campione_coppie.csv", index=False)
    print("rinvii nel campione", len(v), "coppie possibili", len(coppie))


if __name__ == "__main__":
    {"decisioni": decisioni, "campioni": campioni}[sys.argv[1]]()
