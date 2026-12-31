"""2. Scelta degli eventi ed entrata: testo del modulo, ora, simbolo e società, filtro, posti saltati, eventi famosi mancanti."""
import gzip, json, re, sys
sys.path.insert(0, "/home/user/agentic_trading_system/stock/revisioni/repro_prova285")
import numpy as np, pandas as pd
import motore as M

e, B, A, f, S = M.prepara()
D = M.D
T = json.loads((D / "trust.json").read_text())
trovati = {}
for L in T.values():
    for c, d, adsh, form, items, doc, tipo in L:
        if "5.06" in (items or []):
            trovati.setdefault((c, d, adsh), set()).add((doc, tipo))
scelti = {(x.cik, str(x.data.date()), x.adsh) for x in e.itertuples()}
print("eventi", len(e), "| il deposito scelto è fra quelli con «trust account» e voce 5.06, stesso giorno:", len(scelti & set(trovati)))
print("moduli", e.form.value_counts().to_dict())
ev = pd.read_csv("/home/user/agentic_trading_system/stock/ricerca/prova_285/eventi_506.csv", parse_dates=["data"]).set_index("cik").data
print("data uguale al primo 5.06 della società", int((ev.reindex(e.cik).to_numpy() == e.data.to_numpy()).sum()), "su", len(e))


def testo(c):
    p = D / "doc" / f"{c}.txt.gz"
    return gzip.decompress(p.read_bytes()).decode("utf-8", "ignore") if p.exists() else ""


tx = {c: testo(c) for c in e.cik}
dentro = {c: bool(re.search(r"trust\s+account", t, re.I)) for c, t in tx.items()}
print("«trust account» nel modulo principale salvato:", sum(dentro.values()), "| fra i 210:", sum(dentro[c] for c in f.cik), "| gli altri dagli allegati dello stesso deposito")
# simbolo scelto scritto nel modulo; fonti
s = pd.read_csv(D / "eventi_simboli.csv", keep_default_na=False, na_values=[""]).set_index("cik")
f["fonte"] = f.cik.map(s.fonte); f["cand"] = f.cik.map(s.candidati)
f["nel_testo"] = [bool(re.search(r"\b" + re.escape(x.sim) + r"\b", tx[x.cik])) for x in f.itertuples()]
print("fra i 210: fonte", f.fonte.value_counts().to_dict(), "| simbolo scritto nel modulo", int(f.nel_testo.sum()))
# società giusta? una veicolo sta vicino a 10 $ prima della fusione e la sua serie non è vecchia
R = []
for x in f.itertuples():
    b = B[x.cik]; i = x.i
    prima = b.c_raw[b.index < M.K[max(i - 6, 0)]].tail(15)
    R.append(dict(cik=x.cik, sim=x.sim, nome=x.nome, entrata=M.K[i].date(), cand=x.cand, sedute_prima=len(prima), mediana_prima=float(prima.median()) if len(prima) else np.nan, prezzo=x.prezzo, fonte=x.fonte, nel=x.nel_testo))
q = pd.DataFrame(R)
q["strana"] = ~q.mediana_prima.between(8.5, 14)
print("prezzo mediano nelle sedute prima della fusione fuori da 8,5-14 $:", int(q.strana.sum()))
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300); pd.set_option("display.max_colwidth", 45)
print(q[q.strana | (q.fonte != "modulo") | ~q.nel].to_string())
nomi = pd.read_csv(M.RIC / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome


def parole(z):
    return set(re.sub(r"[^a-z0-9 ]", " ", str(z).lower()).split()) - set("inc corp the co ltd plc common stock class a b of and company corporation group holdings limited holding ordinary shares new de technologies acquisition".split())


m = []
for x in f.itertuples():
    n = nomi.get(x.sim, "")
    capo = " ".join(tx[x.cik][:6000].split())
    if n and not (parole(n) & parole(x.nome)) and not any(p in capo.lower() for p in parole(n) if len(p) > 3):
        m.append((x.sim, x.nome, n))
print("nome di Alpaca senza parole in comune né con la SEC né con l'inizio del modulo:", len(m))
for z in m:
    print("  ", z)
noti = "LCID SOFI OPEN QS CLOV FSR LAZR JOBY ACHR IONQ RKLB DNA MTTR MP HIMS SKLZ UWMC UTZ NKLA HYLN RMO XL GOEV CHPT STEM PLBY WISH OWLT BARK TMC PSFE LILM ASTR SPIR BKSY PL RDW MNTS VACQ LUNR DWAC DJT VRT SMR OKLO GRAB HOOD NNE JOBY SPCE DKNG WKHS EVGO BLDE FFIE LIDR INVZ OUST AEVA VLDR SOUN BBAI QBTS RGTI".split()
tutti = pd.read_csv(D / "filtro.csv", keep_default_na=False, na_values=[""])
ha = dict(zip(tutti.sim, tutti.motivo.fillna("") + tutti.passa.map({True: "passa", False: ""})))
print("fusioni famose:", {k: ha.get(k, "MANCA") for k in dict.fromkeys(noti)})
