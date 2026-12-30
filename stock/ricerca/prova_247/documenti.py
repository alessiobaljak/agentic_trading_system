"""Legge i primi moduli 425 di ogni episodio e tiene ora di accettazione, societa', simboli citati e i brani col rapporto. SEC: una richiesta ogni 1,15 s."""
import html, json, re, time, sys
from pathlib import Path
import pandas as pd, requests
D = Path(__file__).resolve().parents[1] / "dati" / "p247"; OUT = D / "doc.jsonl"; UA = {"User-Agent": "ricerca-azioni contatto@example.com"}
W = r"(?:share|ADS|American Depositary Share|common share|ordinary share|unit)s?"
RAP = [re.compile(p, re.I) for p in (
    r"(?<![\$\d,])\b\d{0,3}\.\d{2,6}\s*(?:\([^)]{0,30}\)\s*)?(?:of (?:a|an|one) )?(?:newly[- ]issued |validly issued |fully paid )?(?:[\w'’.&-]+ ){0,4}?" + W,
    r"exchange ratio[^.]{0,80}?(?<![\$\d])\d{0,3}\.\d+",
    r"\b(?:one|two|three|1|2)\s*(?:\(\d\)\s*)?(?:newly[- ]issued )?" + W + r" of [^.;]{2,90}? (?:for|in exchange for) (?:each|every)",
    r"(?:receive|converted into(?: the right to receive)?)\s+(?:\d{0,3}\.\d+|one|two)\b[^.]{0,60}?" + W)]
TK = re.compile(r"\b(NYSE American|NYSE MKT|NYSE Arca|NYSE|NASDAQ(?:GS|GM|CM)?|Nasdaq(?:GS|GM|CM)?|OTCQ[XB]|OTC|TSX|LSE)\b[^():;]{0,25}?:\s*([A-Z]{1,5}(?:[.\-][A-Z]{1,2})?)\b")
def netto(t):
    t = re.sub(r"(?s)<TYPE>(?:GRAPHIC|ZIP|EXCEL|PDF).*?</DOCUMENT>", " ", t); t = re.sub(r"(?s)\nbegin 644 .*?\nend\n", " ", t)
    t = re.sub(r"(?s)<[^>]{0,2000}>", " ", t); t = html.unescape(t).replace("\xa0", " "); return re.sub(r"\s+", " ", t)
def blocco(h, tit):
    R = []
    for m in re.finditer(tit + r":(.*?)(?=SUBJECT COMPANY:|FILED BY:|</SEC-HEADER>|</IMS-HEADER>)", h, re.S):
        b = m.group(1); n = re.search(r"COMPANY CONFORMED NAME:\s*(.+)", b); c = re.search(r"CENTRAL INDEX KEY:\s*(\d+)", b); s = re.search(r"STANDARD INDUSTRIAL CLASSIFICATION:.*?\[(\d+)\]", b)
        if c: R.append(dict(nome=n.group(1).strip() if n else "", cik=int(c.group(1)), sic=int(s.group(1)) if s else 0))
    return R
ultimo = [0.0]
def prendi(f):
    for k in range(6):
        time.sleep(max(0, 1.15 - (time.time() - ultimo[0]))); ultimo[0] = time.time()
        try:
            r = requests.get("https://www.sec.gov/Archives/" + f, headers=UA, timeout=90)
        except requests.RequestException: time.sleep(5); continue
        if r.status_code == 200: return r.content[:12_000_000].decode("latin-1")
        if r.status_code == 404: return ""
        print("stato", r.status_code, flush=True); time.sleep(30 * (k + 1))
    raise SystemExit("SEC non risponde: mi fermo")
def main():
    E = pd.read_parquet(D / "episodi.parquet"); fatti = set()
    if OUT.exists(): fatti = {json.loads(l)["i"] for l in OUT.open()}
    nomi = pd.read_parquet(D / "indice.parquet").drop_duplicates("cik", keep="last").set_index("cik").nome
    with OUT.open("a") as o:
        for i, r in E.iterrows():
            if i in fatti: continue
            if r.n == 1 and re.search(r"acquisition (corp|co\b|company|holdings)|acquisition [ivx]+\b|capital corp\.? [ivx]+\b", str(nomi.get(r.ciks[0], "")), re.I): continue
            docs = []
            for f, dt in list(zip(r.file, r.date))[:6]:
                if (pd.Timestamp(dt) - r.da).days > 20 and docs: break
                t = prendi(f)
                if not t: continue
                fine = max(t.find("</SEC-HEADER>"), t.find("</IMS-HEADER>")); h = t[: fine + 14]; x = netto(t[fine:])[:600_000]
                acc = re.search(r"<ACCEPTANCE-DATETIME>(\d{14})", h)
                br, last = [], -999
                for m in sorted((m for p in RAP for m in p.finditer(x)), key=lambda m: m.start()):
                    if m.start() - last > 300: br.append(x[max(0, m.start() - 250): m.end() + 250]); last = m.start()
                    if len(br) >= 5: break
                docs.append(dict(file=f, data=dt, acc=acc.group(1) if acc else "", soggetto=blocco(h, "SUBJECT COMPANY"), da_chi=blocco(h, "FILED BY"), tk=list(dict.fromkeys(TK.findall(x)))[:10], br=br, testa=x[:600] if not br else ""))
                if br: break
            o.write(json.dumps(dict(i=int(i), ciks=[int(c) for c in r.ciks], docs=docs)) + "\n"); o.flush()
            if i % 200 == 0: print(i, len(E), flush=True)
    print("fatto")
if __name__ == "__main__": main()
