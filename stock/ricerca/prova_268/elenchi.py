"""Prova 268, primo passo: elenco dei titoli e patrimonio netto di ogni fondo per deposito (N-Q e N-CSR in HTML fino a settembre 2019, poi NPORT-P).
Nessun prezzo. Uso: python3 -m stock.ricerca.prova_268.elenchi  ->  dati/p268/titoli.parquet, elenchi.csv; i file HTML scaricati si cancellano."""
import html, re
import numpy as np, pandas as pd
from stock.ricerca.prova_268 import depositi as d

FONDI = {"XBI": ("S000010018", "BIOTECH"), "XHB": ("S000010019", "HOMEBUILDERS"), "XOP": ("S000012319", "OIL & GAS EXPLORATION"),
         "XRT": ("S000012322", "RETAIL"), "KRE": ("S000012325", "REGIONAL BANKING"), "XME": ("S000012333", "METALS & MINING")}


def testo(x):
    x = html.unescape(re.sub(r"<[^>]+>", " ", x))
    return re.sub(r"\s+", " ", x.replace("\xa0", " ").replace("\x97", "-").replace("\x96", "-").replace("—", "-").replace("–", "-")).strip()


def numero(x):
    x = x.replace("$", "").replace(",", "").replace(" ", "")
    return float(x) if re.fullmatch(r"\d+(\.\d+)?", x) else None


def sezioni(s):
    """[(fondo, inizio, fine)]: ogni pagina di «Schedule of Investments» col fondo scritto subito sopra."""
    T = [m.start() for m in re.finditer(r"(?i)SCHEDULE(\s|&nbsp;|<[^>]*>)+OF(\s|&nbsp;|<[^>]*>)+INVESTMENTS", s)]
    R = []
    for i, a in enumerate(T):
        prima = testo(s[max(0, a - 2500):a]).upper()
        nomi = list(re.finditer(r"SPDR ?(?:®)? ?[A-Z&0-9 ®,\-\.']{0,80}?ETF", prima))
        nome = re.sub(r"\s+", " ", nomi[-1].group(0).replace("®", " ")) if nomi else ""
        R.append((nome, a, T[i + 1] if i + 1 < len(T) else len(s)))
    return R


def leggi_html(s):
    S = sezioni(s); out = {}
    for f, (_, chiave) in FONDI.items():
        righe, netto, totale, dentro, chiuso = [], None, None, False, False
        for nome, a, b in S:
            if chiuso or not re.fullmatch(rf"SPDR S ?& ?P {re.escape(chiave)}(?: & PRODUCTION)? ?ETF", nome): continue
            for tr in re.findall(r"(?is)<tr\b.*?</tr>", s[a:b]):
                c = [testo(x) for x in re.findall(r"(?is)<t[dh]\b[^>]*>(.*?)</t[dh]>", tr)]; c = [x for x in c if x and x not in ("$", ")", "%")]
                if not c: continue
                t = c[0].upper()
                if t.startswith("COMMON STOCK"): dentro = True
                if t.startswith("TOTAL COMMON STOCK"):
                    n = [numero(x) for x in c[1:] if numero(x) is not None]; totale = n[-1] if n else None; dentro = False
                if t.startswith(("SHORT-TERM", "SHORT TERM")): dentro = False
                if t.startswith("NET ASSETS"):
                    n = [numero(x) for x in c[1:] if numero(x) is not None]
                    if n: netto = n[-1]; chiuso = True; break
                if dentro and len(c) >= 3 and re.search(r"[A-Za-z]{2}", c[0]) and not t.startswith(("TOTAL", "COMMON", "SECURITY")):
                    az, val = numero(c[-2]), numero(c[-1])
                    if az is not None and val is not None: righe.append((re.sub(r"( ?\([a-z]{1,2}\))+\s*$|( ?\([a-z]{1,2}\))+", "", c[0]).strip(), "", az, val))
        out[f] = (righe, netto, totale)
    return out


def main():
    dep = pd.read_csv(d.Q / "depositi.csv"); R, E = [], []
    html_ = dep[dep.form.isin(["N-Q", "N-CSR", "N-CSRS"]) & (dep.filingDate >= "2016-03-01") & (dep.filingDate <= "2019-09-30")]
    for x in html_.itertuples():
        f = d.P / f"{x.accessionNumber}.htm"
        if not f.exists(): f.write_bytes(d.chiedi(f"https://www.sec.gov/Archives/edgar/data/1064642/{x.accessionNumber.replace('-', '')}/{x.primaryDocument}", True))
        s = f.read_bytes(); s = s.decode("utf-8") if b'charset=utf-8' in s[:3000].lower() else s.decode("cp1252", "replace")
        for fondo, (righe, netto, totale) in leggi_html(s).items():
            E.append(dict(fondo=fondo, periodo=x.reportDate, deposito=x.filingDate, modulo=x.form, documento=x.accessionNumber, titoli=len(righe),
                          somma=sum(r[3] for r in righe), totale_dichiarato=totale, patrimonio=netto))
            R += [dict(fondo=fondo, periodo=x.reportDate, deposito=x.filingDate, nome=r[0], cusip=r[1], azioni=r[2], valore=r[3]) for r in righe]
    for fondo, (serie, _) in FONDI.items():
        a = d.chiedi(f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={serie}&type=NPORT-P&count=100&output=atom")
        for e in re.findall(r"(?s)<entry>(.*?)</entry>", a):
            data = re.search(r"<filing-date>([^<]+)", e).group(1); href = re.search(r"<filing-href>([^<]+)", e).group(1)
            if data > "2024-12-13": continue
            fx = d.P / f"np_{href.split('/')[-2]}.parquet"; meta = d.P / f"np_{href.split('/')[-2]}.csv"
            if not fx.exists():
                x = d.chiedi(href.rsplit("/", 1)[0] + "/primary_doc.xml"); assert serie in x, (fondo, href)
                periodo = re.search(r"<repPdDate>([^<]+)", x).group(1); netto = float(re.search(r"<netAssets>([^<]+)", x).group(1)); righe = []
                for s in re.findall(r"(?s)<invstOrSec>(.*?)</invstOrSec>", x):
                    g = lambda t: (re.search(rf"<{t}>([^<]*)</{t}>", s) or [None, ""])[1]
                    if g("assetCat") != "EC": continue
                    righe.append(dict(fondo=fondo, periodo=periodo, deposito=data, nome=html.unescape(g("name")), cusip=g("cusip"), azioni=float(g("balance") or 0), valore=float(g("valUSD") or 0)))
                pd.DataFrame(righe).to_parquet(fx)
                pd.DataFrame([dict(fondo=fondo, periodo=periodo, deposito=data, modulo="NPORT-P", documento=href.split("/")[-2], titoli=len(righe), somma=sum(r["valore"] for r in righe),
                                   totale_dichiarato=np.nan, patrimonio=netto)]).to_csv(meta, index=False)
            R += pd.read_parquet(fx).to_dict("records"); E += pd.read_csv(meta).to_dict("records")
    E = pd.DataFrame(E).sort_values(["fondo", "deposito", "periodo"]); E.to_csv(d.Q / "elenchi.csv", index=False)
    pd.DataFrame(R).to_parquet(d.P / "titoli.parquet")
    for f in d.P.glob("*.htm"): f.unlink()
    for f in d.P.glob("np_*"): f.unlink()
    h = E[E.modulo != "NPORT-P"]; male = h[~(np.isclose(h.somma, h.totale_dichiarato, rtol=1e-6)) | h.patrimonio.isna()]
    print("elenchi", len(E), "html", len(h), "nport", len(E) - len(h), "| html che non tornano col totale:", len(male))
    print(male[["fondo", "periodo", "titoli", "somma", "totale_dichiarato", "patrimonio"]].head(14).to_string(index=False))


if __name__ == "__main__": main()
