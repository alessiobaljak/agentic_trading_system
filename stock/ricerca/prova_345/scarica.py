"""Prova 345, dati: conteggi delle parole per telefonata (il testo non si tiene) e composizione dell'S&P 500 alla data.
Uso: python3 -m stock.ricerca.prova_345.scarica parole | cambi      (tutti e due si possono interrompere e riprendere)
Le aste di chiusura si scaricano da prova.py (comando `aste`)."""
import io, os, re, subprocess, sys, time
from pathlib import Path
import pandas as pd, pyarrow.parquet as pq, requests

DATI = Path(__file__).resolve().parents[1] / "dati" / "p345"
TMP = DATI / "tmp"
NEG = """adverse adversely against bad breach challenge challenging charge claim closure concern constraint critical cut cutback damage decline decrease defer deficit delay delayed deteriorate deterioration difficult difficulty disappoint disappointing disappointment disrupt disruption downturn downward drag drop erosion fail failure fall fell headwind hurt impair impairment inability investigation lag lawsuit layoff litigation lose loss lost low lower miss negative negatively obsolete penalty poor pressure problem recall recession restructuring shortage shortfall shrink slow slowdown slower slowing sluggish soft soften softness struggle suffer terminate termination threat uncertain uncertainty underperform unfavorable volatile volatility weak weaken weaker weakness worse worsen write-down write-off""".split()
POS = """accelerate achieve advantage attractive beat benefit best better boost confident confidence delighted enhance excellent exceed excited exciting favorable gain good great grew grow growth improve improvement momentum opportunity outperform outstanding pleased positive profitable progress rebound record robust solid strength strong stronger succeed success successful tailwind upside win""".split()
DOPPIA = {"cut", "drag", "drop", "lag", "win"}
PAROLA = re.compile(r"[a-z]+(?:['’\-][a-z]+)*")
URL = "https://huggingface.co/datasets/zcyeee/sp500-earnings-call-turns/resolve/main/data/train-0000{}-of-00004.parquet"
PESI = [302529214, 299256394, 297610059, 292794776]


def forme(w):
    f = {w, w + "s", w + "ed", w + "ing"}
    if w.endswith(("s", "x", "ch", "sh")): f.add(w + "es")
    if w.endswith("e"): f |= {w + "d", w[:-1] + "ing"}
    if w.endswith("y") and w[-2] not in "aeiou": f |= {w[:-1] + "ies", w[:-1] + "ied"}
    if w in DOPPIA: f |= {w + w[-1] + "ed", w + w[-1] + "ing"}
    return f


N = set().union(*map(forme, NEG)); P = set().union(*map(forme, POS)); assert not N & P, N & P


def conta(turni):
    r = {f"{k}_{s}": 0 for k in ("pos", "neg", "n") for s in ("prepared", "qa", "altro")}
    for t in turni:
        if t["role"] != "management" or not t["text"]: continue
        s = t["section"] if t["section"] in ("prepared", "qa") else "altro"
        w = PAROLA.findall(t["text"].lower()); r["n_" + s] += len(w)
        for i, x in enumerate(w):
            if x in P: r["pos_" + s] += 1
            elif x in N and not {"no", "not", "without"}.intersection(w[max(0, i - 3):i]): r["neg_" + s] += 1
    return r


def parole():
    """Un pezzo alla volta: si scarica, si contano le parole (solo telefonate 2014-2024), si cancella."""
    for i, peso in enumerate(PESI):
        out = TMP.parent / f"conte_{i}.parquet"
        if out.exists(): continue
        (TMP / "dl").mkdir(parents=True, exist_ok=True); f = TMP / "dl" / f"parte{i}.parquet"
        while not f.exists() or os.path.getsize(f) < peso:
            if subprocess.run(["curl", "-sSfL", "-C", "-", "-o", str(f), URL.format(i)]).returncode: time.sleep(150)
        p = pq.ParquetFile(f); R = []
        for g in range(p.num_row_groups):
            m = p.read_row_group(g, columns=["symbol", "fiscal_year", "fiscal_quarter", "date", "cik", "company_check", "flags"]).to_pandas()
            m["riga"] = range(len(m)); ok = (m.date.str[:10] <= "2024-12-31") & (m.date.str[:10] >= "2014-01-01")
            if not ok.any(): continue
            turni = p.read_row_group(g, columns=["turns"]).column("turns")
            for x in m[ok].to_dict("records"):
                tt = turni[x.pop("riga")].as_py(); x["flags"] = "|".join(x["flags"]); x.update(conta(tt or [])); R.append(x)
        pd.DataFrame(R).to_parquet(str(out) + ".part"); os.replace(str(out) + ".part", out); os.remove(f); print("parte", i, len(R), flush=True)


def cambi():
    H = {"User-Agent": "ricerca-azioni contatto@example.com"}
    def tabella(nome):
        r = requests.get("https://en.wikipedia.org/wiki/" + nome, headers=H, timeout=60); r.raise_for_status(); return pd.read_html(io.StringIO(r.text))[0]
    oggi = tabella("List_of_S%26P_500_companies"); c = tabella("Historical_components_of_the_S%26P_500")
    d = pd.DataFrame({"data": pd.to_datetime(c.iloc[:, 0], errors="coerce"), "entra": c.iloc[:, 1], "esce": c.iloc[:, 3]})
    print("righe dei cambi", len(d), "senza data", int(d.data.isna().sum()), "dal", d.data.min(), "al", d.data.max())
    d.dropna(subset=["data"]).to_csv(DATI / "sp500_cambi_wikipedia.csv", index=False); oggi[["Symbol", "CIK"]].to_csv(DATI / "sp500_oggi_wikipedia.csv", index=False)


if __name__ == "__main__":
    {"parole": parole, "cambi": cambi}[sys.argv[1]]()
