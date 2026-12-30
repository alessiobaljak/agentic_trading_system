"""Archivi «Form 13F Data Sets», uno alla volta, poi cancellati. Tiene solo azioni (SH, senza PUTCALL) con CUSIP dell'universo. Niente depositi dal 2025."""
import re, sys, time, zipfile
sys.path.insert(0, "/home/user/agentic_trading_system/stock/ricerca/prova_230")
from comune import *
import pandas as pd, requests

def leggi(z, nome, col, **k):
    m = next(n for n in z.namelist() if n.upper().endswith(nome))
    return pd.read_csv(z.open(m), sep="\t", usecols=col, dtype=str, keep_default_na=False, quoting=3, encoding="utf-8", encoding_errors="replace", **k)

def data(s): return pd.to_datetime(s, format="%d-%b-%Y", errors="coerce")

def lista():
    L = (DATI / "lista13f.txt").read_text().split(); fuori = []
    for p in L:
        n = p.split("/")[-1]
        m = re.match(r"(\d{4})q(\d)_", n)
        if m:
            if (int(m.group(1)), int(m.group(2))) >= (2015, 3): fuori.append(p)
        else:
            fine = pd.to_datetime(re.search(r"-(\d{2}[a-z]{3}\d{4})_", n).group(1), format="%d%b%Y")
            if fine <= pd.Timestamp("2024-12-31"): fuori.append(p)
    return sorted(fuori)

def main():
    C = set(pd.read_parquet(DATI / "candidati.parquet").cusip.dropna()); out = DATI / "d13f"; out.mkdir(exist_ok=True)
    for p in lista():
        n = p.split("/")[-1][:-4]; f = out / f"{n}.parquet"
        if f.exists(): continue
        zf = DATI / "zip" / f"{n}.zip"
        for k in range(5):
            time.sleep(2)
            r = requests.get("https://www.sec.gov" + p, headers=UA, timeout=600, stream=True)
            if r.status_code == 200: break
            print("errore", n, r.status_code, flush=True); time.sleep(60 * (k + 1))
        r.raise_for_status()
        with open(zf, "wb") as h:
            for b in r.iter_content(1 << 20): h.write(b)
        mb = zf.stat().st_size / 1e6
        with zipfile.ZipFile(zf) as z:
            s = leggi(z, "SUBMISSION.TSV", ["ACCESSION_NUMBER", "FILING_DATE", "SUBMISSIONTYPE", "CIK", "PERIODOFREPORT"])
            c = leggi(z, "COVERPAGE.TSV", ["ACCESSION_NUMBER", "ISAMENDMENT", "AMENDMENTTYPE"])
            P = []; Q = []; righe = 0
            for t in leggi(z, "INFOTABLE.TSV", ["ACCESSION_NUMBER", "CUSIP", "VALUE", "SSHPRNAMT", "SSHPRNAMTTYPE", "PUTCALL", "NAMEOFISSUER", "TITLEOFCLASS"], chunksize=500000):
                righe += len(t); t["CUSIP"] = t.CUSIP.str.strip().str.upper()
                t = t[t.CUSIP.isin(C) & (t.SSHPRNAMTTYPE.str.strip().str.upper() == "SH") & (t.PUTCALL.str.strip() == "")]
                Q.append(pd.DataFrame({"cusip": t.CUSIP, "nome": t.NAMEOFISSUER.str.strip().str.upper(), "classe": t.TITLEOFCLASS.str.strip().str.upper()}).value_counts().reset_index(name="n"))
                t = pd.DataFrame({"acc": t.ACCESSION_NUMBER, "cusip": t.CUSIP, "val": pd.to_numeric(t.VALUE, errors="coerce"), "q": pd.to_numeric(t.SSHPRNAMT, errors="coerce")})
                P.append(t.groupby(["acc", "cusip"], as_index=False)[["val", "q"]].sum())
        zf.unlink()
        x = pd.concat(Q).groupby(["cusip", "nome", "classe"], as_index=False).n.sum().sort_values("n", ascending=False).groupby("cusip").head(8)
        x.assign(arch=n).to_parquet(out / f"{n}.nomi.parquet", index=False)
        h = pd.concat(P).groupby(["acc", "cusip"], as_index=False)[["val", "q"]].sum()
        s = s.merge(c, on="ACCESSION_NUMBER", how="left")
        s = pd.DataFrame({"acc": s.ACCESSION_NUMBER, "data": data(s.FILING_DATE), "tipo": s.SUBMISSIONTYPE, "cik": s.CIK.astype("int64"), "periodo": data(s.PERIODOFREPORT), "emenda": s.AMENDMENTTYPE.fillna("").str.strip().str.upper()})
        assert s.data.notna().mean() > .99 and s.periodo.notna().mean() > .99, n
        s = s[(s.data <= "2024-12-31") & s.tipo.str.startswith("13F-HR")]
        s.to_parquet(out / f"{n}.sub.parquet", index=False); h[h.acc.isin(s.acc)].to_parquet(f, index=False)
        print(n, f"MB {mb:.0f} righe {righe} tenute {len(h)} depositi {len(s)}", flush=True)
    print("FINITO", len(list(out.glob("*.sub.parquet"))))

if __name__ == "__main__":
    main()
