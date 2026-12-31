"""Passo 4: dai testi agli eventi. Simbolo dal prospetto, azioni ordinarie dopo il collocamento (somma delle classi o riga del totale), capitalizzazione al giorno 1.
Scrive dati/p292/eventi_tutti.parquet (una riga per serie candidata, col motivo di esclusione)."""
import gzip, json, re
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as S
from stock.ricerca.prova_292.candidati import finestra
from stock.ricerca.prova_292.sec import esclusa

QUI = Path(__file__).parent
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p292")
ET = re.compile(r"outstanding[^.;]{0,60}?\b(after|following|upon)\b[^.;]{0,50}?\boffering|\b(after|following)\b (this|the) offering[^.;]{0,30}?outstanding", re.I)
NO = re.compile(r"based on|percentage|beneficial|dilut|book value|excludes|preferred|option|warrant|voting (?:power|rights)|lock-?up|owned|held by|LLC (Units|Interests)\b(?!.*common stock)", re.I)
NUM = re.compile(r"(?<![\d$.,])\d{1,3}(?:,\d{3}){2,}(?![\d%])|(?<![\d$.,])\d{3},\d{3}(?![\d%,])")
PROSA = re.compile(r"(\d{1,3}(?:,\d{3}){2,}) shares of (?:our )?(?:(class [a-d]) )?common stock (?:that )?(?:will be |to be )?(?:issued and )?outstanding (?:immediately )?(?:after|upon|following)", re.I)
SIM = re.compile(r"under the (?:(?:trading|ticker|stock) )?symbols?:? ?[“\"'‘(]{0,2}([A-Z][A-Z.\-]{0,6})\b")


def leggi(acc):
    f = D / "testi" / f"{acc}.txt.gz"
    if not f.exists(): return None
    with gzip.open(f, "rt") as g: return g.read()


def azioni(t):
    """(numero, come) oppure (None, '')."""
    t = re.sub(r"(?i)\b((?:after|following|upon)(?: this| the)?)[ |]*\n[ |]*(?=(?:this |the )?(?:offering|completion))", r"\1 ", t)
    L = t.split("\n"); primo = None; trovati = []
    for i, r in enumerate(L):
        if primo is not None and i > primo + 30: break
        m = ET.search(r)
        if not m or len(r) > 260 or NO.search(r[:m.end() + 20]) or re.match(r"\s*[•·]", r): continue
        coda = r[m.end():]; n = NUM.search(coda); j = i; sotto = []
        if not n:
            for j in range(i + 1, min(i + 4, len(L))):
                if ET.search(L[j]) or re.match(r"[ |]*(total )?class [a-d]\b", L[j], re.I): break
                n = NUM.search(L[j])
                if n: break
        etichetta = r[:m.start()] + r[m.start():m.end()]
        if not n:                                   # elenco per classi sotto l'intestazione
            for k in range(i + 1, min(i + 12, len(L))):
                c = re.match(r"[ |]*(total\b.*|class [a-d]\b[^|]*)", L[k], re.I)
                if c:
                    v = NUM.search(L[k]) or (NUM.search(L[k + 1]) if k + 1 < len(L) else None)
                    if v: sotto.append((c.group(1), int(v.group(0).replace(",", ""))))
                if ET.search(L[k]) or re.search(r"use of proceeds|voting rights", L[k], re.I): break
            if sotto: trovati += sotto; primo = i if primo is None else primo
            continue
        trovati.append((etichetta, int(n.group(0).replace(",", "")))); primo = i if primo is None else primo
    if trovati:
        tot = [v for e, v in trovati if re.search(r"\btotal\b", e, re.I)]
        if tot: return tot[0], "totale"
        per = {}
        for e, v in trovati:
            k = re.findall(r"class ([a-d])\b", e, re.I)
            per.setdefault(k[0].upper() if len(set(x.upper() for x in k)) == 1 else "comune", v)
        if len(per) > 1 and "comune" in per:
            classi = sum(v for k, v in per.items() if k != "comune")
            if per["comune"] >= classi: return per["comune"], "comune (totale)"
            per.pop("comune")
        return sum(per.values()), "classi " + "".join(sorted(per)) if len(per) > 1 else "una riga"
    per = {}
    for m in PROSA.finditer(t):
        per.setdefault((m.group(2) or "comune").lower(), int(m.group(1).replace(",", "")))
    return (sum(per.values()), "prosa") if per else (None, "")


def main():
    exec_ = {}
    c = pd.read_parquet(D / "coppie.parquet")
    storie = {int(f.stem): json.loads(f.read_text()) for f in (D / "storia").glob("*.json")}
    a_mano = pd.read_csv(QUI / "azioni_a_mano.csv").set_index("col") if (QUI / "azioni_a_mano.csv").exists() else pd.DataFrame(columns=["azioni", "nota"])
    R = []
    for col, x in c.groupby("col"):
        r0 = x.iloc[0]; d0 = r0.d0; g = str(d0.date()); da, a = (str(y.date()) for y in finestra(d0))
        ok = []
        for cik in x.cik.unique():
            o = storie.get(int(cik))
            if o is None: continue
            fin = sorted([z for z in o["moduli"] if z[0] == "424B4" and da <= z[1] <= a], key=lambda z: z[1])
            if not fin: continue
            t = leggi(fin[0][2])
            if t is None: continue
            y = x[x.cik == cik].iloc[0]
            sim = [S.pulito(s) for s in SIM.findall(t[:120000])]
            voto = 4 * (S.pulito(r0.simbolo) in sim) + 2 * bool(y.per_legame) + 1 * bool(y.per_nome)
            if voto: ok.append((voto, -int(cik), o, fin[0], t, sim))
        base = dict(col=col, simbolo=r0.simbolo, d0=d0, c_r=r0.c_r, dollari=r0.dollari)
        if not ok: R.append(dict(base, motivo="nessuna società col 424B4")); continue
        voto, _, o, fin, t, sim = max(ok, key=lambda z: z[:2])
        cik = o["cik"]; base.update(cik=cik, nome=o["nome"], sic=o["sic"], deposito=fin[1], acc=fin[2], voto=voto, simbolo_prospetto=sim[0] if sim else "")
        testa = t[:60000]
        m = esclusa(o, d0)
        if not m and re.search(r"American [Dd]epositary [Ss]hares|AMERICAN DEPOSITARY SHARES", testa[:6000]): m = "ricevuta estera"
        if not m and re.search(r"\bcommon units\b|\bCOMMON UNITS\b", testa[:4000]): m = "quote di accomandita"
        if m: R.append(dict(base, motivo=m)); continue
        fonte, tt = "424B4", t
        if fin[1] > g:
            prima = sorted([z for z in o["moduli"] if z[0] in ("S-1", "S-1/A", "S-11", "S-11/A") and z[1] <= g], key=lambda z: (z[1], z[2]))
            fonte = "S-1"; base["acc_azioni"] = prima[-1][2] if prima else ""; tt = None
            for z in prima[::-1]:                                  # l'ultimo S-1 che scrive il numero (le correzioni di soli allegati non l'hanno)
                tt = leggi(z[2])
                if tt and azioni(tt)[0]: base["acc_azioni"] = z[2]; break
        else: base["acc_azioni"] = fin[2]
        n, come = azioni(tt) if tt else (None, "")
        if col in a_mano.index: n, come = int(a_mano.azioni[col]), "a mano"
        if not n: R.append(dict(base, motivo="azioni non trovate", fonte=fonte)); continue
        R.append(dict(base, motivo="", fonte=fonte, azioni=n, come=come, cap=n * r0.c_r))
    e = pd.DataFrame(R)
    e.to_parquet(D / "eventi_tutti.parquet", index=False)
    print(e.motivo.replace("", "quotazione vera").value_counts().to_dict())
    v = e[e.motivo == ""]
    print("vere", len(v), "grandi", int((v.cap >= 1e9).sum()), "per anno", v[v.cap >= 1e9].groupby(v.d0.dt.year).size().to_dict())
    print("come", v.come.str[:6].value_counts().to_dict(), "fonte", v.fonte.value_counts().to_dict())


if __name__ == "__main__":
    main()
