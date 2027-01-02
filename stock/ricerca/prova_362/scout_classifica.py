"""Prova 362, conteggio dei casi del 2019 con i filtri delle regole. Nessun rendimento dopo l'entrata viene calcolato."""
import gzip, json, re, sys
from pathlib import Path
import pandas as pd

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p362/tmp")
DATI = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
S = pd.read_parquet(QUI / "scelte.parquet")

MESI = "january|february|march|april|may|june|july|august|september|october|november|december"
DATA = rf"((?:{MESI})\s+\d{{1,2}}\s*,\s*20\d\d)"


def leggi(f):
    p = QUI / "doc" / (f.split("/")[-1].replace(".txt", "") + ".json.gz")
    if not p.exists():
        return None
    return json.loads(gzip.decompress(p.read_bytes()))


def copertina(t):
    """Dalle prime parole del prospetto (dopo l'intestazione del deposito) per 5.000 caratteri."""
    m = re.search(r"(?i)prospectus supplement|filed pursuant to|424\s*\(\s*b", t[800:12000])
    i = 800 + m.start() if m else 1500
    return t[i:i + 5000].lower()


ATM = r"at[- ]the[- ]market|sales agreement|equity distribution agreement|distribution agency agreement"
DEBITO = r"notes due|senior notes|subordinated notes|debentures|depositary shares|% series|preferred (?:stock|shares)[^.]{0,40}liquidation|mortgage bonds"
AZIONI = r"shares\s+(?:of\s+)?(?:our\s+)?(?:class [abc]\s+)?(?:common stock|ordinary shares|common shares)|(?:class [abc]\s+)?common stock\s+offered|[\d,]{5,}\s+(?:class [abc]\s+)?(?:common|ordinary) shares"
DIRETTO = r"registered direct|placement agent|best[- ]efforts|rights offering|subscription rights|exchange offer"
UNITA = r"(?:accompanying|and)\s+(?:series [a-z]\s+)?warrants to purchase|common units|\bunits,? each consisting"


def motivo(a, b):
    ca, cb = copertina(a["testo"]), copertina(b["testo"])
    if "subject to completion" not in a["testo"][:9000].lower():
        return "il primo non è preliminare"
    if "subject to completion" in b["testo"][:9000].lower():
        return "il secondo è ancora preliminare"
    if re.search(ATM, ca[:3500]) or re.search(ATM, cb[:3500]):
        return "vendita a poco a poco"
    if re.search(DEBITO, cb[:1800]):
        return "obbligazioni o privilegiate"
    if not re.search(AZIONI, cb[:2500]):
        return "non sono azioni ordinarie"
    if re.search(DIRETTO, cb[:3500]):
        return "diretta, diritti o scambio"
    if re.search(UNITA, cb[:2000]):
        return "con buoni d'acquisto o quote"
    if "underwrit" not in b["testo"].lower():
        return "senza banche che comprano"
    if not re.search(r"\$\s*\d[\d,]*\.\d\d", cb[:3000]):
        return "senza prezzo"
    return ""


def data_prezzo(b, dal, al):
    """L'ultima data della copertina che sta fra l'annuncio (meno un giorno) e il deposito del prospetto finale, senza contare le date di consegna."""
    c = copertina(b["testo"])
    d = [pd.to_datetime(m.group(1), errors="coerce") for m in re.finditer(DATA, c) if "on or about" not in c[max(0, m.start() - 60):m.start()]]
    d = [x for x in d if not pd.isna(x) and dal - pd.Timedelta(1, "D") <= x <= al]
    return (max(d), "copertina") if d else (pd.NaT, "manca")


B = pd.read_parquet(DATI / "barre_tutte.parquet", columns=["col", "data", "c_r", "dollari"], filters=[("col", "in", list(S.col.unique()))])
B = B[(B.data >= "2018-10-01") & (B.data <= "2020-03-31") & (B.dollari > 0)].sort_values(["col", "data"])
per = {k: v.reset_index(drop=True) for k, v in B.groupby("col")}
giorni = pd.DatetimeIndex(sorted(B.data.unique()))

scarti, R = {}, []
for r in S.itertuples():
    a, b = leggi(r.f0), leggi(r.f1)
    if a is None or b is None:
        scarti["non scaricato"] = scarti.get("non scaricato", 0) + 1
        continue
    m = motivo(a, b)
    if not m:
        oa, ob = pd.to_datetime(a["ora"], format="%Y%m%d%H%M%S"), pd.to_datetime(b["ora"], format="%Y%m%d%H%M%S")
        P, come = data_prezzo(b, oa.normalize(), ob.normalize())
        # s1: prima seduta che scambia sapendo dell'offerta
        s1 = giorni[giorni.searchsorted(oa.normalize(), side="right" if oa.hour >= 16 else "left")]
        if pd.isna(P):
            m = "data del prezzo mancante o fuori posto"
        else:
            # entrata: prima chiusura dopo il giorno del prezzo in cui il prospetto finale è già accettato entro le 15:30
            disp = ob.normalize() if ob.hour * 60 + ob.minute <= 930 else ob.normalize() + pd.Timedelta(1, "D")
            e = giorni[giorni.searchsorted(max(disp, P + pd.Timedelta(1, "D")), side="left")]
            v = per[r.col]
            prima = v[v.data < s1].tail(1)
            al_p = v[v.data <= P].tail(1)
            all_e = v[v.data == e]
            if not len(all_e) or not len(prima) or not len(al_p):
                m = "manca la barra"
            else:
                sedute = int(((giorni >= s1) & (giorni < P)).sum())
                ritardo = int(((giorni > P) & (giorni <= e)).sum())
                R.append(dict(notte=not s1 < P, dollari=float(r.dollari), cik=r.cik, simbolo=r.simbolo, col=r.col, annuncio=oa, prezzo_del=P, entrata=e, sedute=sedute, ritardo=ritardo, come=come,
                              calo=float(al_p.c_r.iloc[0] / prima.c_r.iloc[0] - 1), prezzo=float(prima.c_r.iloc[0]), f0=r.f0, f1=r.f1))
    if m:
        scarti[m] = scarti.get(m, 0) + 1
R = pd.DataFrame(R)
print("scarti:", scarti, "accettati", len(R))
R = R[(R.entrata <= "2019-12-31") & (R.entrata >= "2019-01-01") & (R.sedute <= 10)]
R = R.sort_values("entrata").drop_duplicates(["cik", "entrata"]).reset_index(drop=True)
R.to_parquet(QUI / "casi.parquet", index=False)
print("scarti:", scarti)
print("casi 2019:", len(R), "società", R.cik.nunique())
print("per mese:", R.entrata.dt.month.value_counts().sort_index().tolist())
print("sedute fra annuncio e prezzo:", R.sedute.value_counts().sort_index().to_dict())
print("sedute fra il giorno del prezzo e l'entrata:", R.ritardo.value_counts().sort_index().to_dict())
print("calo noto all'entrata (fino al giorno del prezzo) di almeno 5%:", int((R.calo <= -0.05).sum()), " data presa:", R.come.value_counts().to_dict())
aperte = [int(((R.entrata <= g) & (R.entrata > g - pd.Timedelta(10, "D"))).sum()) for g in giorni[(giorni >= "2019-01-01") & (giorni <= "2019-12-31")]]
s = pd.Series(aperte)
print("posizioni aperte insieme (circa 7 sedute): media", round(s.mean(), 1), "mediana", int(s.median()), "massimo", int(s.max()), "giorni senza", int((s == 0).sum()))
print("non nella notte:", int((~R.notte).sum()), "nella notte o un giorno:", int(R.notte.sum()))
print("per trimestre tutti:", R.entrata.dt.quarter.value_counts().sort_index().tolist(), "mediana scambi mln", round(R.dollari.median()/1e6,1), "mediana prezzo", round(R.prezzo.median(),1))
x=R.sample(10, random_state=7).sort_values("entrata")
x[["simbolo","annuncio","prezzo_del","entrata","notte","calo","f1"]].to_csv(QUI/"dieci.csv", index=False)
