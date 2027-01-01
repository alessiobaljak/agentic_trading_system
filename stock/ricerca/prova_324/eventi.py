"""Prova 324: filtri sulla copertina, numero di azioni, soglia, un evento ogni 63 sedute. Nessun rendimento.
  python3 -m stock.ricerca.prova_324.eventi   ->  eventi.csv, conteggi.json, campione30.txt"""
import glob, json, re
import numpy as np, pandas as pd
from stock.ricerca.prova_324.comune import CAL, DATI, P, QUI, candidati

VENDITORI = re.compile(r"selling\s+(stock|share|security|unit)[\s-]*holders?", re.I)
NIENTE = re.compile(r"not\s+receive\s+any\s+(of\s+the\s+)?proceeds", re.I)
OFFRIAMO = re.compile(r"\bwe\s+are\s+offering\b", re.I)
ORDINARIE = re.compile(r"common\s+(stock|shares?)", re.I)
VEICOLO = re.compile(r"we\s+are\s+a\s+(newly\s+(organized|incorporated)\s+)?blank\s+check", re.I)
FONDO = re.compile(r"\b(ETF|ETN|Fund|iShares|SPDR|ProShares|Direxion|Invesco|Vanguard)\b", re.I)
AZIONI = re.compile(r"(?<![\$\d.,])(\d{1,3}(?:,\d{3})+)\s+(?:(?:additional|outstanding|restricted|ordinary|class\s+[a-z])\s+)?(?:shares\b|common\s+shares\b)", re.I)


def copertine():
    return {x["fn"]: x for x in map(json.loads, open(P / "copertine.jsonl"))}


def filtro_copertina(t):
    """(motivo dello scarto o None, numero di azioni o None) sui primi 8.000 caratteri."""
    c = t[:8000]
    if not VENDITORI.search(c): return "senza_selling_holders", None
    if not NIENTE.search(c): return "senza_not_receive", None
    if OFFRIAMO.search(c): return "we_are_offering", None
    if not ORDINARIE.search(c) or "american depositary" in c.lower(): return "non_azioni_ordinarie", None
    if VEICOLO.search(c): return "veicolo", None
    m = AZIONI.search(c)
    if not m: return "azioni_non_leggibili", None
    return None, int(m.group(1).replace(",", ""))


def in_circolazione():
    F = pd.read_parquet(DATI / "azioni_frontespizio.parquet").dropna(subset=["depositato", "data"])
    F = F[F.azioni >= 1e6]
    K = pd.concat([pd.read_parquet(f, columns=["cik", "tag", "ddate", "value", "accettato"]) for f in sorted(glob.glob(str(DATI / "conti" / "*.parquet")))
                   if "2014" <= f.split("/")[-1][:4] <= "2024"])
    K = K[K.tag.str.startswith("WeightedAverageNumberOfSharesOutstanding") & (K.value >= 1e6)]
    K = K.assign(data=pd.to_datetime(K.ddate.astype(str), errors="coerce"), quando=pd.to_datetime(K.accettato)).dropna(subset=["data", "quando"])
    F = F.assign(data=pd.to_datetime(F.data), quando=pd.to_datetime(F.depositato))
    return ({c: x for c, x in F.groupby("cik")}, {c: x for c, x in K.groupby("cik")})


def numero(T, cik, pub, h, vig):
    for k, (tav, col) in enumerate(zip(T, ("azioni", "value"))):
        x = tav.get(cik)
        if x is None: continue
        x = x[(x.quando < pub) & (x.data >= pub - pd.Timedelta(days=400)) & (x.data < pub)]
        if x.empty: continue
        r = x.sort_values(["data", "quando"]).iloc[-1]; n = float(r[col])
        p = h.loc[:r.data]
        if len(p):                                     # frazionamento fra la data del numero e l'evento
            f = (p.c_r.iloc[-1] / p.c_a.iloc[-1]) / (h.c_r[vig] / h.c_a[vig])
            if abs(np.log(f)) > np.log(1.2): n *= f
        return n, "frontespizio" if k == 0 else "conti"
    return np.nan, ""


def main():
    C, S, conta = candidati(); cop = copertine(); T = in_circolazione()
    motivi, righe, campione = {}, [], []
    for r in C.itertuples():
        x = cop.get(r.fn)
        if x is None or not x["testo"]: m, n = "documento_mancante", None
        elif r.settore == "6770": m, n = "veicolo", None
        elif r.settore == "6726" or FONDO.search(r.nome): m, n = "fondo", None
        else: m, n = filtro_copertina(x["testo"])
        vera = x is not None and m in (None, "azioni_non_leggibili")
        if vera: campione.append((r.fn, r.cik, r.nome, str(r.entrata.date()), r.modulo, n, x["acc"], x["doc"], x["testo"][:8000]))
        if m: motivi.setdefault(m, []).append(r.entrata.year); continue
        vig = CAL[r.i - 1]; tot, fonte = numero(T, r.cik, r.pub, S[r.col], vig)
        righe.append(dict(cik=r.cik, fn=r.fn, nome=r.nome, col=r.col, pub=r.pub, i=r.i, entrata=r.entrata, dol=r.dol, offerte=n, circolanti=tot, fonte=fonte,
                          quota=n / tot if tot > 0 else np.nan, prezzo=float(S[r.col].c_r[vig])))
    E = pd.DataFrame(righe).sort_values(["pub", "dol"], ascending=[True, False])
    ultimo, tieni = {}, []
    for r in E.itertuples():
        k = r.i - ultimo.get(r.cik, -10**6) >= 63; tieni.append(k)
        if k: ultimo[r.cik] = r.i
    conta["prima_di_un_evento_ogni_63"] = len(E); E = E[tieni].sort_values(["i", "dol"], ascending=[True, False])
    E.to_csv(QUI / "eventi.csv", index=False)
    an = lambda s: {int(k): int(v) for k, v in s.value_counts().sort_index().items()}
    cerca = pd.read_csv(P / "cerca.csv", names=["chiave", "cik", "file_num", "form", "data", "tot"])
    cerca = cerca[cerca.file_num.str.startswith("333-")]
    from stock.ricerca.prova_324.comune import registrazioni
    R = registrazioni()
    conta.update(scartati_copertina={k: len(v) for k, v in motivi.items()}, fascicoli_trovati_per_anno={int(k): int(v) for k, v in cerca.groupby(cerca.data.str[:4]).file_num.nunique().items()},
                 effect_collegati_per_anno=an(R.pub.dt.year), candidati_per_anno=an(C.entrata.dt.year),
                 eventi_per_anno=an(E.entrata.dt.year), eventi_V1_per_anno=an(E[E.quota >= 0.10].entrata.dt.year), eventi=len(E), eventi_V1=int((E.quota >= 0.10).sum()),
                 senza_circolanti=int(E.circolanti.isna().sum()), da_conti=int((E.fonte == "conti").sum()),
                 leggibili_per_anno={int(a): round(float(len([1 for y in campione if y[5] and y[3][:4] == str(a)]) / max(1, len([1 for y in campione if y[3][:4] == str(a)]))), 3) for a in range(2016, 2025)},
                 quota_azioni_leggibili=round(sum(1 for y in campione if y[5]) / len(campione), 3))
    (QUI / "conteggi.json").write_text(json.dumps(conta, indent=1))
    rng = np.random.default_rng(324); k = rng.choice(len(campione), 30, replace=False)
    with open(P / "campione30.jsonl", "w") as f:
        for j in k: f.write(json.dumps(dict(zip("fn cik nome entrata modulo offerte acc doc testo".split(), campione[j]))) + "\n")
    print(json.dumps({k: v for k, v in conta.items() if not k.endswith("per_anno")}))
    for k, v in conta.items():
        if k.endswith("per_anno"): print(k, v)


if __name__ == "__main__":
    main()
