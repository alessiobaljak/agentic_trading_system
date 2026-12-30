"""Prova 219, controlli 1 e 3 e controllo dell'ora SEC (nessun rendimento). Uso: python3 -m stock.ricerca.prova_219.controllo_fonte"""
import html, random, re, time
import pandas as pd, requests
from stock.ricerca.prova_219.comune import *

UA = {"User-Agent": "ricerca-azioni contatto@example.com"}; RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)


def sec(url):
    for t in range(5):
        time.sleep(0.6)
        r = requests.get(url, headers=UA, timeout=60)
        if r.status_code == 200: return r
        if r.status_code == 404: return None
        time.sleep(60 if r.status_code in (403, 429) else 5)
    raise RuntimeError("SEC " + url)


cal = spy("all").index
a = annunci(cal, con_cik(righe_eps()))
e = righe_eps(); print("righe eps", len(e), "| con societa'", round(float((con_cik(e).cik > 0).mean()), 3), "| annunci trovati", len(a), "| in seduta (esclusi)", int((a.i < 0).sum()))
u = a[(a.i >= 0) & a.completo]
q = u.groupby(pd.PeriodIndex(cal[u.i.to_numpy()], freq="Q")).size(); q.to_csv(RIS / "controllo3_per_trimestre.csv")
print("controllo 3: annunci con data e sorpresa per trimestre dal 2017, minimo", int(q[q.index >= "2017Q1"].min()), "massimo", int(q[q.index >= "2017Q1"].max()), "| 2016Q4", int(q.get(pd.Period("2016Q4"), 0)))
# controllo 1: 40 a caso fra quelli dal 2017
x = u[u.pe >= "2016-09-30"].sort_values(["cik", "pe"]).reset_index(drop=True)
scelti = x.loc[random.Random(219).sample(range(len(x)), 40)]
R = []
for r in scelti.itertuples():
    base = f"https://www.sec.gov/Archives/edgar/data/{r.cik}/{r.acc.replace('-', '')}/"
    pagina = sec(base + f"{r.acc}-index.htm"); testo = pagina.text if pagina is not None else ""
    acc = re.search(r'Accepted</div>\s*<div class="info">([\d\- :]+)<', testo); acc = acc.group(1) if acc else ""
    doc = []
    for riga in re.findall(r"<tr.*?</tr>", testo, re.S):
        h = re.search(r'href="(/Archives/[^"]+\.(?:htm|txt))"', riga)
        if h and re.search(r"EX-99", riga): doc.append("https://www.sec.gov" + h.group(1))
    tx = ""
    for d in doc[:3]:
        p = sec(d)
        if p is not None: tx += " " + re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", p.text)))
    v = abs(float(r.reported)); cifre = f"{v:.2f}"
    num = r"(?<![\d.,])" + cifre + r"(?![\d])" if v >= 1 else r"(?<![\d,])0?\." + cifre.split(".")[1] + r"(?![\d])"
    pezzi = [tx[max(0, m.start() - 160): m.end() + 60] for m in re.finditer(num, tx)]
    vicini = [p for p in pezzi if re.search(r"per (diluted |basic |common |ordinary )*(share|unit)|EPS|per-share|earnings per|FFO", p, re.I)]
    R.append(dict(cik=r.cik, simbolo=r.act_symbol, pe=str(r.pe.date()), reported=r.reported, acc=r.acc, file_ny=str(r.t), pagina_accepted=acc, ora_uguale=str(r.t) == acc, documenti=len(doc), trovato=bool(vicini), occorrenze=len(pezzi), pezzo=(vicini or pezzi or [""])[0]))
R = pd.DataFrame(R); R.to_csv(RIS / "controllo1.csv", index=False)
print("controllo 1: reported trovato accanto a 'per share' nel comunicato", int(R.trovato.sum()), "su 40 | senza allegato", int((R.documenti == 0).sum()), "| ora SEC uguale alla pagina", int(R.ora_uguale.sum()), "su 40")
