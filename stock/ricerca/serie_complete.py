"""PER LE PROVE NUOVE usare `dati/barre_tutte.parquet` e `dati/legame_tutte.parquet` (`serie_piccole.py`): qui mancano molte società piccole. Resta per le prove già partite.
Le serie di prezzi complete e di chi sono (31 dicembre 2026). Un file solo di barre e un legame solo, con lo stesso nome di serie (`col`), per le prove nuove.
Nasce da due buchi: `p176d_barre.parquet` non ha 31 società (prova 272) e `legame.py` cerca le impronte solo in 3.161 serie, quindi non lega società come SCS, AXL o CTRA prima del 2021 (prova 273).
Non cambia `legame.py` né i file che usano le prove già fatte.

  python3 -m stock.ricerca.serie_complete barre    ->  dati/barre_complete.parquet  (col, simbolo, data, o_a, c_a, c_r, dollari; solo fino al 31/12/2024)
  python3 -m stock.ricerca.serie_complete legame   ->  dati/legame_serie.parquet    (col, simbolo, cik, da, a, tipo, n, quota)
  python3 -m stock.ricerca.serie_complete controllo

Nelle prove: barre() e attacca_serie(d) che aggiunge `cik` a una tabella con `data` e `col`. ATTENZIONE: `o_a` e `c_a` sono i prezzi corretti da Alpaca SENZA le rettifiche degli
scorpori sbagliati: vanno passati a `correggi()` di `rettifiche.py`, come fa la prova 272. Tipo del legame: «forte» o «confermato» = i prezzi scritti dagli amministratori combaciano con
la serie; «simbolo» = nessuna operazione con cui controllare, vale il simbolo scritto nei moduli di quei giorni;
«oggi» = nessun modulo (quasi tutte estere), vale l'elenco dei simboli di oggi della SEC se il nome torna."""
import re, sys, glob, json
from pathlib import Path
import numpy as np, pandas as pd, requests
from stock.ricerca import legame as G

DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
BARRE, LEGAME = DATI / "barre_complete.parquet", DATI / "legame_serie.parquet"
FINE, VALE = pd.Timestamp("2024-12-31"), pd.Timedelta(540, "D")


def barre(colonne=None):
    return pd.read_parquet(BARRE, columns=colonne)


def pulito(s):
    """«NYSE: SCS», «(MOG.A)», «BRK-B» -> SCS, MOGA, BRKB. Si tiene il pezzo dopo i due punti e si tolgono i segni."""
    s = str(s).upper().split(":")[-1]
    s = re.sub(r"\b(NYSE|NASDAQ|AMEX|OTC|NONE|N/A)\b", " ", s)
    s = re.split(r"[,;/ ]+", re.sub(r"[()\"']", " ", s).strip())[0]
    return re.sub(r"[^A-Z0-9]", "", s)


def fai_barre():
    from stock.ricerca.prova_272.dati import lungo
    p = lungo()[["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"]].sort_values(["col", "data"])
    assert p.data.max() <= FINE and not p.duplicated(["col", "data"]).any()
    p.to_parquet(BARRE, index=False, compression="zstd")
    print("barre", len(p), "serie", p.col.nunique(), round(BARRE.stat().st_size / 1e6), "MB")


def fai_legame():
    from stock.ricerca.prova_184.scarica import moduli
    p = barre(["col", "simbolo", "data", "c_r"]); vita = p.groupby("col").data.agg(["min", "max"]); nome = p.groupby("col").simbolo.first()
    C = p.pivot(index="data", columns="col", values="c_r").astype("float32"); del p
    op = pd.concat([pd.read_parquet(f, columns=["cik", "giorno", "prezzo"]) for f in sorted(glob.glob(str(DATI / "p196" / "ins" / "*.parquet")))])
    op = op.groupby(["cik", "giorno"], as_index=False).prezzo.median(); op = op[op.giorno <= FINE]
    I = G.impronte(op, C).rename(columns={"sim": "col"}); del C
    m = moduli(); m["sim"] = m.sim.map({s: pulito(s) for s in m.sim.unique()}); m = m[m.sim != ""]
    nomi = nome.map(pulito); detti = set(zip(m.cik, m.sim)); vm = m.groupby("cik").data.agg(["min", "max"]); I = I[I.cik.isin(vm.index)].copy()
    I["detto"] = [(c, nomi[k]) in detti for c, k in zip(I.cik, I.col)]
    lunga = (I.a - I.da).dt.days >= 180
    I["forte"] = (I.n >= 15) & (I.quota >= .8) & lunga
    # senza il simbolo che torna, un prezzo simile per caso è più facile fra 6.000 serie: se la società ha già una serie col suo simbolo serve un'impronta quasi perfetta
    con = set(I.cik[I.detto]); severa = (I.n >= 30) & (I.quota >= .95) & lunga
    # e deve muoversi: le società veicolo e i fondi fermi vicino a 10 $ combaciano fra loro per caso; e l'elenco di oggi della SEC non deve dire un'altra società
    q = op.groupby("cik").prezzo.quantile([.1, .9]).unstack(); mossa = (q[.9] / q[.1] >= 1.2).reindex(I.cik).fillna(False).to_numpy()
    fondo = set(m.cik[(m.sim.str.len() == 5) & m.sim.str.endswith("X")]); viva = vita["max"] >= pd.Timestamp("2024-12-20")
    altra = np.array([bool(viva[k]) and (oggi(nome[k]) or c) != c for c, k in zip(I.cik, I.col)])
    netta = ((I.quota >= .9) | ((I.quota >= .85) & (I.n >= 40))) & mossa & ~altra & ~I.cik.isin(fondo)
    I = I[I.detto | (I.forte & netta & (~I.cik.isin(con) | severa))].copy()
    I["tipo"] = np.where(I.forte, "forte", "confermato"); I["peso"] = I.n * I.quota + 1000 * I.detto * I.forte + 500 * I.detto
    I["da"], I["a"] = vm["min"].reindex(I.cik).to_numpy(), (vm["max"].reindex(I.cik) + VALE).to_numpy()
    # nessuna impronta: vale il simbolo scritto nei moduli, nei giorni in cui lo scrivevano, sulle serie che portano quel simbolo
    q = m.groupby(["cik", "sim"]).data.agg(["min", "max", "size"]).reset_index().merge(nomi.rename("sim").reset_index(), on="sim")
    fatte = set(zip(I.cik, I.col)); q = q[[(c, k) not in fatte for c, k in zip(q.cik, q.col)]]
    q = pd.DataFrame(dict(cik=q.cik, col=q.col, n=0, quota=0.0, da=q["min"], a=q["max"] + VALE, tipo="simbolo", peso=q["size"].clip(upper=400) / 1000))      # chi lo ha scritto più volte viene prima: un simbolo sbagliato in un modulo solo non deve prendere giorni a nessuno (AMC, prova 280)
    T = pd.concat([I[q.columns], q], ignore_index=True)
    T["da"] = np.maximum(T.da, vita["min"].reindex(T.col).to_numpy()); T["a"] = np.minimum(T.a, vita["max"].reindex(T.col).to_numpy()); T = T[T.da <= T.a].sort_values("peso", ascending=False)
    # chi ha cambiato simbolo compare prima col simbolo vecchio: se la serie è di una società sola, il legame copre tutta la vita della società in quella serie
    sola = T.groupby("col").cik.nunique(); T["da"] = np.where((T.tipo == "simbolo") & (T.col.map(sola) == 1), np.maximum(vm["min"].reindex(T.cik).to_numpy(), vita["min"].reindex(T.col).to_numpy()), T.da); T["da"] = pd.to_datetime(T.da)
    un = pd.Timedelta(1, "D"); R = []
    for col, x in T.groupby("col", sort=False):
        presi = []
        for r in x.itertuples():                                   # la più forte prende i suoi giorni, le altre quello che resta
            pezzi = [(r.da, r.a)]
            for u, v in presi:
                pezzi = [z for a, b in pezzi for z in ((a, min(b, u - un)), (max(a, v + un), b)) if z[0] <= z[1]]
            for a, b in pezzi:
                R.append((col, nome[col], r.cik, a, b, r.tipo, r.n, r.quota)); presi.append((a, b))
    # serie vive a fine 2024 che nessun modulo nomina (quasi tutte estere): elenco dei simboli di oggi della SEC, solo se anche il nome torna con quello di Alpaca
    # e simboli riusati: una serie viva legata solo per simbolo a chi quel simbolo non lo scrive più dal 2023, o ha già un'altra serie riconosciuta dai prezzi, è della società di oggi (SE era Spectra, ora Sea)
    solo = {r[0] for r in R} - {r[0] for r in R if r[5] != "simbolo"}; ferma = m.groupby(["cik", "sim"]).data.max(); sicuri = {(r[2], r[0]) for r in R if r[5] != "simbolo"}; altrove = {c for c, k in sicuri}
    via = {r[0] for r in R if r[0] in solo and viva[r[0]] and oggi(r[1]) not in (None, r[2]) and (r[2] in altrove or ferma[(r[2], nomi[r[0]])] < pd.Timestamp("2024-01-01"))}
    R = [r for r in R if r[0] not in via]; fatte = {r[0] for r in R}
    for col in vita.index[vita["max"] >= pd.Timestamp("2024-12-20")]:
        if col not in fatte and (c := oggi(nome[col])):
            R.append((col, nome[col], c, vita.loc[col, "min"], vita.loc[col, "max"], "oggi", 0, 0.0))
    L = pd.DataFrame(R, columns=["col", "simbolo", "cik", "da", "a", "tipo", "n", "quota"]).sort_values(["col", "da"]).reset_index(drop=True)
    L.to_parquet(LEGAME, index=False); print(len(L), "righe", L.col.nunique(), "serie su", len(nome), L.tipo.value_counts().to_dict())


def parole(x):
    comuni = "inc corp the co ltd plc common stock class a of and company corporation group holdings limited sa nv ordinary shares american depositary".split()
    return set(re.sub(r"[^a-z0-9 ]", " ", str(x).lower()).split()) - set(comuni)


def oggi(simbolo, _m={}):
    """Il numero SEC dal simbolo di oggi, vuoto se il nome della SEC e quello di Alpaca non hanno una parola in comune."""
    if not _m:
        f = DATI / "sec_company_tickers.json"
        if not f.exists():
            r = requests.get("https://www.sec.gov/files/company_tickers.json", headers={"User-Agent": "ricerca-azioni contatto@example.com"}, timeout=60); r.raise_for_status(); f.write_bytes(r.content)
        _m["sec"] = {}
        for x in json.loads(f.read_text()).values():
            _m["sec"].setdefault(pulito(x["ticker"]), (int(x["cik_str"]), x["title"]))
        _m["nomi"] = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    c, titolo = _m["sec"].get(pulito(simbolo), (None, ""))
    return c if c and parole(titolo) & parole(_m["nomi"].get(simbolo, "")) else None


def attacca_serie(d, L=None, g="data"):
    """Aggiunge `cik` (Int64, vuoto se non si sa) a una tabella con il giorno e `col`."""
    L = pd.read_parquet(LEGAME) if L is None else L
    x = d[[g, "col"]].assign(_r=np.arange(len(d))).sort_values(g); y = L.rename(columns={"da": g})[[g, "col", "cik", "a"]].sort_values(g)
    x[g] = x[g].astype("datetime64[ns]"); y[g] = y[g].astype("datetime64[ns]")
    z = pd.merge_asof(x, y, on=g, by="col"); z["cik"] = z.cik.where(z[g] <= z.a).astype("Int64")
    return d.assign(cik=z.sort_values("_r").cik.to_numpy())


def controllo():
    """Quanta parte delle 1.500 più scambiate di ogni mese ha una società, col legame nuovo e con quello di prima; e quali grandi restano senza."""
    p = barre(["col", "simbolo", "data", "dollari"]); p["mese"] = p.data.dt.to_period("M")
    u = p.groupby(["mese", "col", "simbolo"], as_index=False).agg(dol=("dollari", "sum"), data=("data", "max")); del p
    u = u.sort_values(["mese", "dol"], ascending=[True, False]).groupby("mese").head(1500).reset_index(drop=True)
    u = attacca_serie(u); v = G.attacca(u[["data", "simbolo"]], g="data", sim="simbolo"); u["prima"] = v.cik.to_numpy()
    a = u.assign(nuovo=u.cik.notna(), vecchio=u.prima.notna(), diverso=(u.cik.notna() & u.prima.notna() & (u.cik != u.prima)).fillna(False))
    print(a.groupby(a.data.dt.year)[["nuovo", "vecchio", "diverso"]].mean().round(3).to_string()); print("in tutto", a[["nuovo", "vecchio", "diverso"]].mean().round(4).to_dict())
    doppie = u[u.cik.notna()].groupby(["mese", "cik"]).col.nunique(); print("società con due serie nello stesso mese (classi di azioni o doppioni):", round(float((doppie > 1).mean()), 4))
    s = a[~a.nuovo].groupby("simbolo").dol.agg(["size", "median"]).sort_values("median", ascending=False); print("senza società, le più scambiate:", s.head(60).index.tolist())
    k = a[a.diverso].groupby(["simbolo", "prima", "cik"]).size().sort_values(ascending=False); print("diverse da prima:", len(k)); print(k.head(25).to_string())
    a[~a.nuovo].groupby(["col", "simbolo"]).size().rename("mesi").reset_index().to_csv(DATI / "legame_serie_mancanti.csv", index=False)


if __name__ == "__main__":
    {"barre": fai_barre, "legame": fai_legame, "controllo": controllo}[sys.argv[1]]()
