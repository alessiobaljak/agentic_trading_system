"""Prova 285, passo 4: conteggi prima di ogni rendimento (filtro di prezzo e scambi, uscite dalla borsa) e le 20 schede a caso."""
import gzip, json, random, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.prova_285.passo2_prezzi import D, FINE, calendario

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_285")


def vita(b, K, g0):
    """Indici di seduta della serie dal deposito: si ferma al primo buco di oltre 20 sedute."""
    i = np.unique(K.get_indexer(b.g)); i = i[i >= g0]
    if not len(i):
        return i
    buco = np.where(np.diff(i) > 20)[0]
    return i[: buco[0] + 1] if len(buco) else i


def filtro():
    K = calendario()
    e = pd.read_csv(D / "eventi_simboli.csv", parse_dates=["data"], keep_default_na=False, na_values=[""])
    B = pd.read_parquet(D / "barre_eventi.parquet")
    per = {c: x.set_index("g").sort_index() for c, x in B.groupby("cik")}
    righe = []
    for x in e.itertuples():
        r = dict(cik=x.cik, data=x.data, nome=x.nome, sim=x.sim, fonte=x.fonte, asof=x.asof, i0=x.i0, candidati=x.candidati, con_prezzi=isinstance(x.sim, str))
        r.update(passa=False, motivo="senza prezzi" if not isinstance(x.sim, str) else "")
        if isinstance(x.sim, str):
            b = per[x.cik]
            if x.i0 + 5 >= len(K):
                r["motivo"] = "finisce dopo il 2024"
            else:
                cinque = K[x.i0:x.i0 + 5]
                dol = float(np.median((b.v_raw * b.vw_raw).reindex(cinque).fillna(0)))
                p = float(b.c_raw.reindex(cinque).iloc[-1])
                r.update(prezzo=p, dollari=dol, entrata=K[x.i0 + 5])
                if not p >= 5:
                    r["motivo"] = "prezzo sotto 5"
                elif not dol >= 1e6:
                    r["motivo"] = "scambi sotto 1 milione"
                elif K[x.i0 + 5] not in b.index:
                    r["motivo"] = "senza barra all'entrata"
                else:
                    r["passa"] = True
        righe.append(r)
    f = pd.DataFrame(righe)
    # due società sulla stessa serie negli stessi giorni: una volta sola
    f = f.sort_values(["data", "cik"]).reset_index(drop=True)
    viste = {}
    for i, x in f[f.passa].iterrows():
        k = (x.sim, x.prezzo, x.dollari)
        if k in viste:
            f.loc[i, ["passa", "motivo"]] = [False, "doppione di serie"]
        viste[k] = i
    f.to_csv(D / "filtro.csv", index=False)
    f["anno"] = f.data.dt.year
    tutti = pd.read_csv(QUI / "eventi_506.csv", parse_dates=["data"]).data.dt.year.value_counts().sort_index()
    t = pd.DataFrame({"5.06": tutti, "trust": f.groupby("anno").size(), "senza_prezzi": f[~f.con_prezzi].groupby("anno").size(), "passano": f[f.passa].groupby("anno").size()}).fillna(0).astype(int)
    print(t.T.to_string())
    print("totali", t.sum().to_dict())
    print(f.motivo.value_counts().to_dict())


def schede(seme, escludi=()):
    K = calendario()
    f = pd.read_csv(D / "filtro.csv", parse_dates=["data", "entrata"], keep_default_na=False, na_values=[""])
    B = pd.read_parquet(D / "barre_eventi.parquet")
    nomi = pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/dati/titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    pool = sorted(f[f.passa].cik.astype(int).tolist())
    scelti = random.Random(seme).sample([c for c in pool if c not in set(escludi)], 20)
    out = []
    for n, c in enumerate(scelti):
        x = f[f.cik == c].iloc[0]
        e = pd.read_csv(D / "eventi_trust.csv", keep_default_na=False).set_index("cik").loc[c]
        b = B[B.cik == c].set_index("g").sort_index()
        t = gzip.decompress((D / "doc" / f"{c}.txt.gz").read_bytes()).decode("utf-8", "ignore")
        brani = []
        for m in list(re.finditer(r"(?i)(under the (new )?(ticker |trading )?symbols?|business combination (was )?(consummated|closed|completed)|consummated the|reverse stock split|trading symbol)", t))[:5]:
            brani.append(t[max(0, m.start() - 90): m.end() + 130])
        i = K.get_loc(x.entrata)
        p = b[["c_raw", "c_all"]].reindex(K[max(0, i - 8): i + 4])
        salti = np.log(b.c_raw / b.c_raw.shift()).abs()
        out.append(f"=== {n + 1} cik {c} | SEC: {e['nome']} | Alpaca {x.sim}: {nomi.get(x.sim, '?')} | deposito {x.data.date()} accettato {e.accettato} modulo {e['form']} voci {e['items']} | entrata {x.entrata.date()} | fonte {x.fonte} | candidati {x.candidati}\n"
                   f"prima barra {b.index[0].date()} ultima {b.index[-1].date()} | prezzo g4 {x.prezzo} dollari {x.dollari/1e6:.1f}M\n"
                   + "intorno all'entrata (grezzo/corretto): " + " ".join(f"{d.strftime('%d/%m')}:{a.c_raw:.2f}/{a.c_all:.2f}" for d, a in p.iterrows()) + "\n"
                   + "salti grezzi oltre 60%: " + str([(d.strftime('%Y-%m-%d'), round(float(b.c_raw.pct_change()[d]), 2), round(float(b.c_all.pct_change()[d]), 2)) for d in salti.index[salti > 0.47]][:8]) + "\n"
                   + "\n".join("  > " + s for s in brani))
    (D / f"schede_{seme}.txt").write_text("\n\n".join(out))
    (D / f"schede_{seme}_cik.json").write_text(json.dumps(scelti))


if __name__ == "__main__":
    if sys.argv[1] == "filtro":
        filtro()
    else:
        schede(int(sys.argv[2]), [c for f in sys.argv[3:] for c in json.loads((D / f).read_text())])
