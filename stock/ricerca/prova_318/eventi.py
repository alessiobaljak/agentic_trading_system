"""Prova 318: filtri del segnale, universo, regola del calo del 10%, controllo dei 50 e accordi di vendita. Nessun rendimento delle operazioni.
  filtra     -> eventi.csv (tutti i primi depositi con il motivo di scarto e l'entrata)
  campione   50 eventi a caso da controllare a mano -> campione50.csv
  accordi    cerca gli accordi di vendita dopo l'evento (SEC, una richiesta ogni 2 secondi) -> accordi.csv
Uso: python3 -m stock.ricerca.prova_318.eventi <passo>"""
import json, re, sys
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import taglia
from stock.ricerca.prova_318.scarica import D, QUI, RIC, RX_FRASE, sec, trova, paragrafi

FINE = pd.Timestamp("2024-12-31")
SEME = 318
FONDO = re.compile(r"\bETF\b|\bETN\b|\bFunds?\b|iShares|SPDR|ProShares|Direxion|Vanguard|\b[23]X\b|Acquisition Corp|Acquisition Co\b|Acquisition Company|Blank Check|Royalty Trust", re.I)
SETTORI_FUORI = {"6770", "6722", "6726", "6792", "6189"}


def prezzi():
    """Tavole giorni x serie: chiusura corretta, chiusura grezza, dollari; nomi delle serie."""
    p = pd.read_parquet(RIC / "dati" / "barre_tutte.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    p = p[(p.dollari > 0) & (p.c_a > 0) & (p.c_r > 0) & (p.data <= FINE)]
    nome = p.groupby("col").simbolo.first()
    T = {k: taglia(p.pivot(index="data", columns="col", values=k)).astype("float64" if k in ("c_a", "o_a") else "float32") for k in ("o_a", "c_a", "c_r", "dollari")}
    del p
    R = pd.read_csv(ELENCO, keep_default_na=False); K = T["c_a"].index
    per_simbolo = nome.reset_index().groupby("simbolo").col.apply(list).to_dict()
    inv = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g in K:
            for c in per_simbolo.get({"UTX": "RTX"}.get(s, s), []):
                if T["c_r"].at[g, c] > 0: inv.setdefault(s, c)
    if inv:
        cc = pd.DataFrame({s: T["c_a"][c] for s, c in inv.items()}); oo = pd.DataFrame({s: T["o_a"][c].where(T["o_a"][c] > 0) for s, c in inv.items()})
        cc2, _ = correggi(cc, oo)
        for s, c in inv.items(): T["c_a"][c] = cc2[s]
    del T["o_a"]
    med = T["dollari"].fillna(0).rolling(20, min_periods=20).median().astype("float32")
    return T, nome, med


def nomi_alpaca():
    t = pd.read_csv(RIC / "dati" / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo")
    return dict(zip(t.simbolo, t.nome)), dict(zip(t.simbolo, t.facile_prestito))


def minimi_corretti(T, nome):
    """Minimo del giorno portato sulla serie corretta col rapporto minimo/chiusura della stessa barra. Solo dove la chiusura della barra combacia con la serie."""
    m = pd.read_parquet(D / "minimi.parquet")
    L = m.pivot_table(index="data", columns="simbolo", values="l", aggfunc="first"); C = m.pivot_table(index="data", columns="simbolo", values="c", aggfunc="first")
    K = T["c_a"].index; cols = [c for c in T["c_a"].columns if nome[c] in L.columns]
    out = {}
    for c in cols:
        s = nome[c]; l, ch = L[s].reindex(K), C[s].reindex(K)
        ok = (ch / T["c_r"][c] - 1).abs() < 0.02
        out[c] = (l / ch).where(ok) * T["c_a"][c]
    return pd.DataFrame(out, index=K)


def filtra():
    g = pd.read_parquet(D / "primi.parquet")
    soc = {x["cik"]: x for x in map(json.loads, (D / "societa.jsonl").read_text().splitlines())}
    testi = {(x["cik"], x["data"]): x for x in map(json.loads, (D / "testi.jsonl").read_text().splitlines())}
    T, nome, med = prezzi(); K = T["c_a"].index; C = T["c_a"]
    lm = pd.read_parquet(RIC / "dati" / "legame_tutte.parquet")
    nA, _ = nomi_alpaca(); MIN = minimi_corretti(T, nome)
    iwm = None
    R = []
    for r in g.itertuples():
        rec = dict(cik=int(r.cik), deposito=str(r.data.date()), adsh=r.adsh, nome=r.nome, voci=r.voci, scarto="", ora_ny="", col="", simbolo="", ingresso="", rinvii=0, paragrafo="")
        R.append(rec)
        def via(m): rec["scarto"] = m
        if not r.ha_prezzi: via("senza serie di prezzi"); continue
        s = soc[r.cik]; x = testi[(r.cik, rec["deposito"])]
        o = s["ore"].get(r.adsh)
        if o is None: via("ora di accettazione mancante"); continue
        ny = pd.Timestamp(o).tz_convert("America/New_York").tz_localize(None); rec["ora_ny"] = str(ny)
        P = [p for d in x["documenti"] for p in d.get("par", [])]
        if not P: via("frase non ritrovata nel testo"); continue
        if "1.01" in r.voci.split(",") and x["principale_accordo"]: via("accordo gia' firmato (1.01)"); continue
        veri = [p for p in P if not re.search(r"forward[- ‐‑–]?looking\s+statements?", p, re.I)]
        if not veri: via("solo nelle avvertenze"); continue
        if any(re.search(r"\bconcluded\b|completed\s+(?:its|the)\s+review", p, re.I) for p in veri): via("valutazione conclusa"); continue
        rec["paragrafo"] = veri[0]
        if s["sic"] in SETTORI_FUORI or FONDO.search(s["nome"] or ""): via("fondo, veicolo o fiduciaria"); continue
        giorno = ny.normalize() + pd.Timedelta(int(ny.hour * 60 + ny.minute >= 570), "D")
        t = int(K.searchsorted(giorno))
        if giorno > FINE or t >= len(K): via("entrata oltre il 2024"); continue
        righe = lm[lm.cik == r.cik]
        motivo = None
        for k in range(4):
            if t + k >= len(K): motivo = "entrata oltre il 2024"; break
            v = t + k - 1
            if v < 0: motivo = "prima dei prezzi"; break
            cand = [c for c, da, a in righe[["col", "da", "a"]].itertuples(index=False) if da <= K[v] <= a and c in C.columns and not FONDO.search(nA.get(nome[c], ""))]
            if not cand: motivo = "senza serie in quel giorno"; break
            c = max(cand, key=lambda q: (med.at[K[v], q] if med.at[K[v], q] == med.at[K[v], q] else 0))
            d = t + k
            rec["col"], rec["simbolo"] = c, nome[c]
            if not (T["c_r"].at[K[v], c] >= 5): motivo = "prezzo sotto 5 $"; break
            if not (med.at[K[v], c] >= 2e6): motivo = "scambi sotto 2 milioni"; break
            if not (C.at[K[d], c] > 0): motivo = "nessun prezzo il giorno d'entrata"; break
            ristretto = False
            for q in (d, d - 1):
                if q < 1: continue
                base = C[c].iat[q - 1]
                m = MIN[c].iat[q] if c in MIN.columns else np.nan
                if not m == m: m = C[c].iat[q]; rec["senza_minimo"] = 1
                if base > 0 and m <= 0.9 * base: ristretto = True
            if not ristretto:
                rec["ingresso"], rec["rinvii"] = str(K[d].date()), k
                break
        else:
            motivo = "calo del 10% per quattro sedute"
        if motivo: via(motivo)
    d = pd.DataFrame(R)
    d.to_csv(QUI / "eventi.csv", index=False)
    print(d.scarto.replace("", "BUONO").value_counts().to_dict())
    b = d[d.scarto == ""]
    print("per anno", pd.to_datetime(b.ingresso).dt.year.value_counts().sort_index().to_dict(), "rinviati", int((b.rinvii > 0).sum()), "senza minimo", int(d.get("senza_minimo", pd.Series(dtype=float)).notna().sum()))


def campione():
    d = pd.read_csv(QUI / "eventi.csv", keep_default_na=False); b = d[d.scarto == ""].sample(50, random_state=SEME).reset_index(drop=True)
    b[["cik", "simbolo", "nome", "deposito", "adsh", "voci", "paragrafo"]].to_csv(QUI / "campione50.csv", index_label="n")


def nome_breve(n):
    p = re.sub(r"\(.*?\)|/.*", " ", n)
    p = [w for w in re.findall(r"[A-Za-z0-9&'\-\.]+", p) if w.lower().strip(".") not in ("the",)]
    if not p: return "@@@"
    if len(p) > 1 and p[0].lower() in ("first", "american", "united", "national", "new", "general", "global", "us", "u.s.", "international"): return re.escape(p[0]) + r"\s+" + re.escape(p[1].strip("."))
    return re.escape(p[0].strip(",."))


def venduta(testo, n):
    """La societa' del deposito e' quella venduta? Frasi del testo, col suo nome o con «the Company»."""
    N = nome_breve(n)
    chi = rf"(?:\bthe\s+Company\b|\b{N}\b)"
    prove = [rf"with\s+and\s+into\s+{chi}", rf"{chi}(?:[^.;]{{0,120}})\b(?:to\s+be|will\s+be)\s+acquired", rf"\b(?:to\s+acquire|will\s+acquire|acquisition\s+of)\s+(?:all\s+(?:of\s+)?(?:the\s+)?(?:issued\s+and\s+)?outstanding\s+(?:shares|common\s+stock|stock)\s+of\s+)?{chi}",
             rf"each\s+(?:issued\s+and\s+outstanding\s+|outstanding\s+)?share\s+of\s+(?:Company\s+common|(?:the\s+)?Company(?:'|’)?s|{N})", rf"tender\s+offer[^.]{{0,200}}shares\s+of\s+(?:Company\s+Common|{chi})",
             rf"\b{N}\b[^.]{{0,100}}\b(?:stockholders|shareholders)\s+will\s+receive", rf"agreement\s+to\s+be\s+acquired"]
    for k, p in enumerate(prove):
        m = re.search(p, testo, re.I)
        if m: return k, testo[max(0, m.start() - 80): m.end() + 80]
    return None


def accordi():
    d = pd.read_csv(QUI / "eventi.csv", keep_default_na=False); b = d[d.scarto == ""]
    f = D / "accordi.jsonl"
    fatti = {(x["cik"], x["deposito"]) for x in map(json.loads, f.read_text().splitlines())} if f.exists() else set()
    soc = {x["cik"]: x for x in map(json.loads, (D / "societa.jsonl").read_text().splitlines())}
    for i, r in enumerate(b.itertuples()):
        if (r.cik, r.deposito) in fatti: continue
        fine = min(pd.Timestamp(r.ingresso) + pd.Timedelta(190, "D"), FINE)
        H = pd.DataFrame(trova("merger agreement", r.deposito, str(fine.date()), f"&ciks={r.cik:010d}"))
        rec = dict(cik=int(r.cik), deposito=r.deposito, trovato=None)
        if len(H):
            H = H[(H.cik == r.cik) & (H.adsh != r.adsh) & (H.data <= str(fine.date()))].drop_duplicates(["adsh", "file"]).sort_values(["data", "adsh", "tipo"])
            for adsh, x in H.groupby("adsh", sort=False):
                voci = x.voci.iat[0].split(",")
                if not ({"1.01", "8.01", "7.01"} & set(voci)): continue
                testo = ""
                for y in x.head(3).itertuples():
                    if y.file.lower().endswith(".pdf"): continue
                    q = sec(f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{adsh.replace('-', '')}/{y.file}")
                    if q is not None: testo += " " + " ".join(paragrafi(q.text))[:60000]
                if not (("1.01" in voci and re.search(r"merger agreement|definitive agreement", testo, re.I)) or re.search(r"definitive\s+(?:merger\s+)?agreement|agreement\s+and\s+plan\s+of\s+merger", testo, re.I)): continue
                v = venduta(testo, soc[r.cik]["nome"] or r.nome)
                if v:
                    rec["trovato"] = dict(adsh=adsh, data=x.data.iat[0], voci=",".join(voci), prova=v[0], brano=v[1])
                    break
        with f.open("a") as h: h.write(json.dumps(rec) + "\n")
        if i % 100 == 0: print(i, len(b), flush=True)
    # ora di accettazione dei depositi trovati
    R = [x for x in map(json.loads, f.read_text().splitlines()) if x["trovato"]]
    g = D / "accordi_ore.jsonl"
    ore = dict(json.loads(x) for x in g.read_text().splitlines()) if g.exists() else {}
    for x in R:
        a = x["trovato"]["adsh"]
        if a in ore: continue
        q = sec(f"https://www.sec.gov/Archives/edgar/data/{x['cik']}/{a.replace('-', '')}/{a}-index.htm")
        m = re.findall(r'Accepted</div>\s*<div class="info">([^<]*)', q.text) if q is not None else []
        ore[a] = m[0] if m else x["trovato"]["data"] + " 23:00:00"          # la pagina scrive l'ora di New York
        with g.open("a") as h: h.write(json.dumps([a, ore[a]]) + "\n")
    out = pd.DataFrame([dict(cik=x["cik"], deposito=x["deposito"], adsh=x["trovato"]["adsh"], ora_ny=ore[x["trovato"]["adsh"]], voci=x["trovato"]["voci"], prova=x["trovato"]["prova"], brano=x["trovato"]["brano"]) for x in R])
    out.to_csv(QUI / "accordi.csv", index=False); print("accordi di vendita", len(out), "su", len(b))


if __name__ == "__main__":
    {"filtra": filtra, "campione": campione, "accordi": accordi}[sys.argv[1]]()
