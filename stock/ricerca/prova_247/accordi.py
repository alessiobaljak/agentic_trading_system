"""Mette insieme la lettura a mano (rapporto, contanti, simboli) con i documenti: accordi.csv. Poi rilegge il documento di ogni accordo e segnala collari, scelte del socio, rapporti legati a un prezzo."""
import json, re, sys
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_247 import documenti as C
QUI = Path(__file__).parent; D = C.D
SEGNI = dict(collare=r"\bcollar", scelta=r"elect(?:ion)? to receive|at the election of|(cash|stock) election|proration", media=r"(if|in the event)[^.]{0,120}(average|VWAP|volume[- ]weighted)[^.]{0,160}exchange ratio|exchange ratio[^.]{0,100}(determined|calculated) (by|based)[^.]{0,100}(price|average|net asset|book value)")
def lettura():
    R = {}
    for l in (QUI / "lettura_a_mano.txt").read_text().splitlines():
        if l.startswith("#") or not l.strip(): continue
        p = l.split()
        if p[1] == "escluso": R.pop(int(p[0]), None); continue
        R[int(p[0])] = (float(p[1]), float(p[2]))
    return R
def base():
    R = lettura(); docs = {}
    for f in ("doc.jsonl", "doc2.jsonl"):
        for l in (D / f).open():
            x = json.loads(l)
            if x["docs"] and x["docs"][-1]["br"]: docs[x["i"]] = x["docs"][-1]
    righe = []
    for l in (QUI / "simboli_a_mano.txt").read_text().splitlines():
        if l.startswith("#") or not l.strip(): continue
        p = l.split()
        if p[1] == "x": continue
        i = int(p[0]); d = docs[i]; righe.append(dict(i=i, sim=p[1], simc=p[2], rapporto=R[i][0], contanti=R[i][1], acc=d["acc"], file=d["file"]))
    for k, x in enumerate(json.loads((D / "definitivi.json").read_text())): righe.append(dict(i=9000 + k, **{n: x[n] for n in ("sim", "simc", "rapporto", "contanti", "acc", "file")}))
    return pd.DataFrame(righe)
FUORI = {243: "collare", 1718: "collare", 270: "rapporto legato al patrimonio", 833: "scelta del socio (contanti o azioni)", 1371: "scelta del socio", 1381: "scelta del socio", 980: "rapporto dichiarato approssimativo", 1173: "rapporto da formula con rettifiche", 1915: "rapporto rifatto alla chiusura"}
def finale():
    """La lista per i calcoli: esclusioni lette nei documenti, data del primo modulo col rapporto, un accordo per coppia."""
    T = base(); T = T[~T.i.isin(FUORI)].copy()
    ant = {json.loads(l)["i"]: json.loads(l)["trovato"] for l in (D / "anticipo.jsonl").open()}
    for k, v in ant.items():
        if v: T.loc[T.i == k, ["acc", "file"]] = v["acc"], v["file"]
    T.loc[T.i == 276, "rapporto"] = 2.47221                     # documento CB&I-McDermott, prima del raggruppamento 1 a 3
    T.loc[T.sim == "MIXT", "rapporto"] = 0.12762 * 25           # il documento da' il rapporto per azione ordinaria; il titolo quotato (ADS) ne vale 25
    T.loc[T.sim == "SUBK", "sim"] = "SCNB"                      # simbolo di Suffolk Bancorp alla firma
    T.loc[T.i == 1512, "rapporto"] = 0.5233   # documento: unita' pubbliche (0,4639 e' il rapporto «effettivo»)
    T["acc"] = T.acc.astype(str); T = T.sort_values("acc").drop_duplicates(["sim", "simc"], keep="first")
    return T[T.acc.str[:8] <= "20241231"].reset_index(drop=True)
def main():
    T = base(); F = D / "segni.jsonl"; fatti = {json.loads(l)["i"] for l in F.open()} if F.exists() else set()
    with F.open("a") as o:
        for r in T.itertuples():
            if r.i in fatti: continue
            t = C.prendi(r.file); z = C.netto(t[t.find("</SEC-HEADER>"):])[:900_000]; s = {}
            for k, p in SEGNI.items():
                m = re.search(p, z, re.I)
                if m: s[k] = z[max(0, m.start() - 150): m.end() + 150]
            v = f"{r.rapporto:g}"; m = re.search(r"(?<![\d.])0?" + re.escape(v.lstrip("0") if v.startswith("0.") else v), z)
            h = t[: t.find("</SEC-HEADER>")]; o.write(json.dumps(dict(i=int(r.i), segni=s, rapporto_nel_testo=bool(m), soggetto=C.blocco(h, "SUBJECT COMPANY"), da_chi=C.blocco(h, "FILED BY"), filer=C.blocco(h, "FILER"))) + "\n"); o.flush()
    T.to_csv(D / "accordi_grezzi.csv", index=False); print("accordi", len(T), "fatto")
if __name__ == "__main__": main()
