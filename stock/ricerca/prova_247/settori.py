"""Il settore SIC delle due societa' di ogni accordo: dal legame serie-societa', altrimenti dalle societa' nominate nei documenti."""
import json
import pandas as pd
from stock.ricerca.prova_247.dati247 import D, DATI, QUI, accordi
from stock.ricerca.prova_247.depositi import ciks_di
def main():
    U, _ = accordi(); T = pd.read_csv(QUI / "accordi.csv", dtype={"acc": str}); K = ciks_di(); L = pd.read_parquet(DATI / "legame.parquet")
    P = {json.loads(l)["cik"]: json.loads(l) for l in (D / "depositi.jsonl").open()}; id_ = {(r.sim, r.acc): r.i for r in T.itertuples()}; out = {}; da = {"legame": 0, "documenti": 0, "nessuno": 0}
    for u in U:
        q = pd.Timestamp(u["acc"][:8]); i = id_[(u["sim"], u["acc"])]
        for s in (u["sim"], u["simc"]):
            x = L[(L.sim == s) & (L.da <= q + pd.Timedelta(400, "D")) & (L.a >= q - pd.Timedelta(400, "D"))]; sic = ""
            if len(x): sic = str(P.get(int(x.cik.iloc[0]), {}).get("sic", "") or ""); 
            if sic: da["legame"] += 1
            else:
                sic = next((str(P[c]["sic"]) for c in K[i] if P.get(c, {}).get("sic")), ""); da["documenti" if sic else "nessuno"] += 1
            out[f"{s}|{u['acc']}"] = sic.zfill(4) if sic else ""
    (D / "settori.json").write_text(json.dumps(out)); print(da)
main()
