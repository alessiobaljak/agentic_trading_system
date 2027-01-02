"""Prova 354: legge le copertine, trova la serie di prezzi di ogni debutto e conta i casi (nessun rendimento della regola).
Serie: 1) file dei prezzi, simbolo di copertina; 2) file dei prezzi, società (legame, per chi ha cambiato simbolo); 3) Alpaca con asof.
Uso: python3 debutti.py [leggi|serie|conta]"""
import gzip, json, re, sys, time
from pathlib import Path
import pandas as pd, requests
import scarica_sec as SEC

RIC, CASA = SEC.RIC, SEC.CASA
ALP = CASA / "alpaca"; ALP.mkdir(exist_ok=True)
A_MANO = Path(__file__).with_name("prezzi_a_mano.csv")        # file,prezzo,simbolo,nota: letture a mano della copertina
FINE = pd.Timestamp("2024-12-31")


def leggi_testo(t):
    """Le stesse espressioni di conta_scout.py; in più il simbolo di copertina e il controllo sulle società veicolo."""
    cima = t[:40000]
    ipo = bool(re.search(r"initial public offering", cima, re.I))
    veicolo_scout = bool(re.search(r"blank check", cima, re.I))
    # «blank check preferred stock» è una clausola degli statuti, non una società veicolo
    veicolo = bool(re.search(r"blank check(?!\W{0,3}preferred)", cima, re.I))
    fondo = bool(re.search(r"closed-end|business development company", cima[:15000], re.I))
    cand = re.findall(r"(?:initial public offering price|public offering price|offering price)[^.$]{0,80}\$\s?(\d{1,3}\.\d\d)", cima, re.I)
    cand += re.findall(r"\$\s?(\d{1,3}\.\d\d)\s+per\s+(?:share|ADS|American [Dd]epositary [Ss]hare|unit|ordinary share)", cima[:8000], re.I)
    s = re.search(r"(?i:under the (?:(?:trading|ticker|stock) )?symbols?)(?i:\s+of)?[^A-Za-z0-9]{0,8}([A-Z]{1,5}(?:[.\-][A-Z])?)(?![a-z])", cima)
    s = s or re.search(r"(?i:symbol)[\s\"'\u2018\u201c`,]{1,6}([A-Z]{2,5}(?:[.\-][A-Z])?)(?![A-Za-z])", cima)
    return dict(ipo=ipo, veicolo=veicolo, veicolo_scout=veicolo_scout, fondo=fondo, prezzo=float(cand[0]) if cand else None,
                simbolo=s[1].replace("-", ".") if s else None)


def leggi():
    d = SEC.tutte(); R = []
    for r in d.itertuples():
        f = SEC.nome_file(r.file)
        if not f.exists():
            continue
        with gzip.open(f, "rt", encoding="utf-8") as g:
            x = leggi_testo(g.read())
        R.append(dict(cik=r.cik, anno=r.anno, nome=r.nome, data=r.data, file=r.file, **x))
    u = pd.DataFrame(R)
    u.to_csv(CASA / "letti.csv", index=False)
    print("424B4 nell'indice", len(d), "copertine lette", len(u), "con IPO", int(u.ipo.sum()))


_ult = [0.0]


def chiedi(par, percorso="v2/stocks/bars"):
    """Alpaca, sola lettura, al massimo 30 richieste al minuto."""
    for k in range(30):
        time.sleep(max(0, _ult[0] + 2.1 - time.time())); _ult[0] = time.time()
        try:
            r = requests.get("https://data.alpaca.markets/" + percorso, params=par, timeout=60)
        except requests.RequestException:
            time.sleep(10); continue
        if r.status_code == 200:
            return r.json()
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(10 + 5 * k); continue
        if r.status_code in (400, 422):
            return {"errore": r.text[:200]}
        raise RuntimeError(f"{r.status_code} {r.text[:150]}")
    raise RuntimeError("Alpaca non risponde")


def alpaca_serie(sim, data):
    """Barre giornaliere grezze e corrette attorno al debutto, col simbolo di allora (asof = deposito + 15 giorni)."""
    f = ALP / f"{sim}_{data}.csv"
    if not f.exists():
        d0 = pd.Timestamp(data)
        par = dict(symbols=sim, timeframe="1Day", start=str((d0 - pd.Timedelta(45, "D")).date()), end=str(min(d0 + pd.Timedelta(80, "D"), FINE).date()),
                   limit=1000, feed="sip", asof=str(min(d0 + pd.Timedelta(15, "D"), FINE).date()))
        T = {}
        for adj in ("raw", "all"):
            j = chiedi(dict(par, adjustment=adj))
            T[adj] = pd.DataFrame((j.get("bars") or {}).get(sim, []), columns=["t", "o", "c", "v", "vw"])
        x = T["raw"].merge(T["all"][["t", "o", "c"]], on="t", suffixes=("", "_a"))
        x = x[x.v > 0]
        pd.DataFrame(dict(data=x.t.str[:10], o_a=x.o_a, c_a=x.c_a, c_r=x.c, o_r=x.o, dollari=x.v * x.vw)).to_csv(f, index=False)
    return pd.read_csv(f, parse_dates=["data"])


def prezzi_file():
    b = pd.read_parquet(RIC / "dati" / "barre_tutte.parquet")
    b = b[(b.dollari > 0) & ~b.col.str.match(r"^(CBX|IGZ|ZBZX)~")]
    return b.sort_values(["col", "data"])


def candidati():
    """La prima 424B4 di ogni società nell'anno con «initial public offering» in copertina."""
    u = pd.read_csv(CASA / "letti.csv", keep_default_na=False, na_values=[""]).sort_values(["data", "file"])
    return u[u.ipo].drop_duplicates(["cik", "anno"]).reset_index(drop=True)


def a_mano():
    return pd.read_csv(A_MANO).set_index("file") if A_MANO.exists() else pd.DataFrame(columns=["prezzo", "simbolo", "nota"])


def serie():
    u = candidati()
    u = u[~u.veicolo.astype(bool) & ~u.fondo.astype(bool)].reset_index(drop=True)
    M = a_mano()
    b = prezzi_file()
    primo = b.groupby("col").data.min()
    inizio_file = b.data.min()
    per_sim = b.drop_duplicates("col").groupby("simbolo").col.apply(list).to_dict()
    L = pd.read_parquet(RIC / "dati" / "legame_tutte.parquet")
    per_cik = L.groupby("cik").col.apply(lambda x: sorted(set(x))).to_dict()
    R = []
    for r in u.itertuples():
        d0 = pd.Timestamp(r.data)
        sim = r.simbolo if isinstance(r.simbolo, str) else None
        if r.file in M.index and isinstance(M.simbolo.get(r.file), str):
            sim = M.simbolo[r.file]

        def debutta(cols):
            ok = [c for c in cols if c in primo.index and -4 <= (primo[c] - d0).days <= 7 and primo[c] > inizio_file]
            return sorted(ok)[0] if ok else None
        col, fonte = debutta(per_sim.get(sim, [])), "file_simbolo"
        if col is None:
            col, fonte = debutta(per_cik.get(r.cik, [])), "file_societa"
        if col is None:
            fonte = "nessuna"
            if sim and d0 >= pd.Timestamp("2016-01-04"):
                x = alpaca_serie(sim, r.data)
                if len(x) and -4 <= (x.data.iloc[0] - d0).days <= 7 and x.data.iloc[0] > inizio_file:
                    col, fonte = f"{sim}~alp{r.data}", "alpaca"
                elif len(x):
                    fonte = "gia_quotata"
            # la società o il simbolo avevano già prezzi prima del deposito: non è un debutto
            if fonte == "nessuna" and any(c in primo.index and (primo[c] - d0).days < -4 for c in per_cik.get(r.cik, []) + per_sim.get(sim, [])):
                fonte = "gia_quotata"
        R.append(dict(file=r.file, col=col, fonte=fonte, sim=sim))
    s = u.merge(pd.DataFrame(R), on="file")
    s.to_csv(CASA / "serie.csv", index=False)
    print(s.fonte.value_counts().to_dict())


def barre_di(r, b_idx):
    if r.fonte == "alpaca":
        return alpaca_serie(r.sim, r.data)
    return b_idx.get_group(r.col)


def conta():
    s = pd.read_csv(CASA / "serie.csv", keep_default_na=False, na_values=[""])
    s = s[s.col.notna()].sort_values(["data", "file"]).drop_duplicates("col")
    M = a_mano()
    g = prezzi_file().groupby("col")
    R = []
    for r in s.itertuples():
        x = barre_di(r, g).reset_index(drop=True)
        # serie del file con giorni mancanti (KALA, TBIO): se le prime 30 sedute non sono quelle di Alpaca, vale Alpaca
        f = CASA / "casi" / (r.file.split("/")[-1] + ".csv")
        if f.exists():
            a = pd.read_csv(f, parse_dates=["data"]).rename(columns={"c": "c_r"})
            if list(a.data.iloc[:30]) != list(x.data.iloc[:30]):
                x = a
        prezzo = M.prezzo[r.file] if r.file in M.index and pd.notna(M.prezzo[r.file]) else r.prezzo
        k = dict(file=r.file, col=r.col, simbolo=r.sim, cik=r.cik, nome=r.nome, deposito=r.data, fonte=r.fonte, coll=prezzo,
                 primo=str(x.data.iloc[0].date()), sedute=len(x), veicolo_scout=r.veicolo_scout)
        if len(x) >= 10:
            k.update(prima=x.c_r.iloc[0], decima=x.c_r.iloc[9], giorno10=str(x.data.iloc[9].date()), dollari=x.dollari.iloc[:10].median() / 1e6)
        if len(x) >= 20:
            k.update(ventesima=x.c_r.iloc[19], dollari20=x.dollari.iloc[:20].median() / 1e6)
        R.append(k)
    c = pd.DataFrame(R)
    c["anno"] = c.deposito.str[:4].astype(int)
    c["universo"] = c.coll.ge(8) & c.dollari.ge(2)
    c["segnale"] = c.universo & (c.decima <= c.coll)
    c.to_csv(CASA / "debutti.csv", index=False)
    strani = c[(c.coll.notna()) & ((c.prima / c.coll < 0.4) | (c.prima / c.coll > 5))]
    strani[["file", "simbolo", "coll", "prima", "decima", "nome"]].to_csv(CASA / "tmp" / "strani.csv", index=False)
    print("debutti con serie", len(c), "senza prezzo letto", int(c.coll.isna().sum()), "da rileggere (rapporto fuori 0,4-5)", len(strani))
    print("universo per anno", c[c.universo].groupby("anno").size().to_dict(), int(c.universo.sum()))
    print("segnale A per anno", c[c.segnale].groupby("anno").size().to_dict(), int(c.segnale.sum()))


if __name__ == "__main__":
    {"leggi": leggi, "serie": serie, "conta": conta}[sys.argv[1]]()
