"""Prova 342: il filtro sul testo e l'universo. Solo testi, prezzi d'ingresso e scambi: nessun rendimento.
Uso: python3 -m stock.ricerca.prova_342.filtro  ->  casi.csv, imbuto.json"""
import gzip, json, re
import numpy as np, pandas as pd
from stock.ricerca.prova_342.comune import D, DATI, QUI, calendario, barre, serie_di
from stock.ricerca.prova_342.scarica import candidati

ESCLUSE = ["retire", "age limit", "stand for re-election", "merger", "consummation", "closing of", "pursuant to the terms of", "cooperation agreement",
           "investor rights", "nomination agreement", "stockholders agreement", "shareholders agreement"]
ESCLUSE_FINANZA = ["retire", "merger", "consummation", "closing of"]
TITOLI = ["chief executive", "president", "chief financial", "chief operating"]
ABBR = r"\b(Mr|Mrs|Ms|Dr|Messrs|Inc|Corp|Co|Ltd|Jr|Sr|No|St|Hon|Prof|Gen|Lt|Col|Capt|Rev|Mses|Drs|L\.P|N\.A|U\.S|U\.K|S\.A|N\.V|[A-Z])\."
FONDO = re.compile(r"\b(ETF|ETN|Fund)\b|iShares|ProShares|Direxion|\bSPDR\b", re.I)


def voce(t):
    """Il pezzo della voce 5.02: il più lungo fra quelli che cominciano con «Item 5.02»."""
    pezzi = []
    for m in re.finditer(r"(?i)\bitem\s*5\s*\.\s*02\b", t):
        resto = t[m.end():]
        fine = len(resto)
        for n in re.finditer(r"\b(?:Item|ITEM)\s*(\d{1,2})\s*\.\s*(\d{2})\b|\bSIGNATURES?\b|\bSignatures?\b", resto):
            if n.group(1) and (int(n.group(1)), n.group(2)) == (5, "02"):
                continue
            fine = n.start(); break
        pezzi.append(t[m.start():m.end() + fine])
    return max(pezzi, key=len) if pezzi else None


def frasi_resign(p):
    q = re.sub(ABBR, lambda m: m.group(1).replace(".", "") + "", p)
    return [f for f in re.split(r"(?<=[.!?])\s+(?=[A-Z\"(])", q) if "resign" in f.lower()]


def leggi(adsh):
    with gzip.open(D / "testi" / f"{adsh}.json.gz", "rt") as h:
        return json.load(h)


def main():
    V = candidati()
    K = calendario(); B = barre()
    R = []
    for x in V.itertuples():
        j = leggi(x.adsh)
        r = dict(adsh=x.adsh, cik=x.cik, gruppo=x.gruppo, ora=j.get("ora"), n_cik=x.n_cik)
        p = voce(j["testo"]) if j.get("testo") else None
        if not j.get("ora") or p is None:
            r["motivo"] = "senza testo o senza titolo della voce"; R.append(r); continue
        b = p.lower(); fr = [f.lower() for f in frasi_resign(p)]
        r["frasi_resign"] = len(fr)
        r["ok_cons"] = "consigliere" in x.gruppo and not any(w in b for w in ESCLUSE) and not any(w in f for f in fr for w in TITOLI)
        r["ok_fin"] = "finanza" in x.gruppo and not any(w in b for w in ESCLUSE_FINANZA) and any("chief financial" in f or re.search(r"\bcfo\b", f) for f in fr)
        R.append(r)
    R = pd.DataFrame(R)
    R["ok_cons"] = R.ok_cons.eq(True); R["ok_fin"] = R.ok_fin.eq(True)
    imbuto = dict(candidati_dopo_la_cernita_larga=len(R), senza_testo_o_voce=int(R.motivo.notna().sum()), passano_consigliere=int(R.ok_cons.sum()),
                  passano_finanza=int(R.ok_fin.sum()), consigliere_senza_frase_resign=int((R.ok_cons & (R.frasi_resign == 0)).sum()))
    P = R[R.ok_cons | R.ok_fin].copy()
    P["accettato"] = pd.to_datetime(P.ora, format="%Y%m%d%H%M%S")
    # prima seduta che apre (9:30) almeno 30 minuti dopo l'accettazione
    g = P.accettato.dt.normalize().astype("datetime64[ns]")
    i = K.searchsorted(g, side="left")
    stesso = (i < len(K)) & (K[i.clip(0, len(K) - 1)] == g) & ((P.accettato - g) <= pd.Timedelta(hours=9)).to_numpy()
    e = np.where(stesso, i, K.searchsorted(g, side="right"))
    P["t"] = e
    P = P[(P.t >= 1) & (P.t < len(K))].copy()
    P["entrata"] = K[P.t]; P["seduta_prima"] = K[P.t - 1]
    m = serie_di(P, B, K)
    P = P.merge(m, on="adsh")
    imbuto["con_serie"] = len(P)
    P = P[(P.c_r >= 5) & (P.med >= 5e6)]
    imbuto["prezzo_e_scambi"] = len(P)
    tit = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo")
    nome = P.simbolo.map(lambda s: tit.nome.get(s, ""))
    P["nome"] = nome
    fondo = nome.map(lambda n: bool(FONDO.search(n)))
    imbuto["fondi_tolti"] = int(fondo.sum()); imbuto["fondi_nomi"] = sorted(set(nome[fondo]))
    P = P[~fondo].copy()
    P["non_facile"] = P.simbolo.map(lambda s: tit.stato.get(s) == "active" and str(tit.facile_prestito.get(s)) != "True")
    P = P.sort_values(["accettato", "adsh"])
    P[["adsh", "cik", "col", "simbolo", "nome", "accettato", "entrata", "t", "c_r", "med", "ok_cons", "ok_fin", "non_facile", "frasi_resign"]].to_csv(QUI / "casi.csv", index=False)
    for k, s in (("consigliere", P.ok_cons), ("solo_finanza", P.ok_fin & ~P.ok_cons)):
        imbuto[k + "_per_anno"] = P[s].entrata.dt.year.value_counts().sort_index().to_dict()
        imbuto[k + "_non_facili"] = int(P[s].non_facile.sum()); imbuto[k + "_totale"] = int(s.sum())
    (QUI / "imbuto.json").write_text(json.dumps(imbuto, indent=1, default=int))
    print(json.dumps({k: v for k, v in imbuto.items() if k != "fondi_nomi"}, default=int))
    print("nomi tolti come fondi", imbuto["fondi_nomi"][:20])


if __name__ == "__main__":
    main()
