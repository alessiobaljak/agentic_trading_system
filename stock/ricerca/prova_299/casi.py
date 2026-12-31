"""Prova 299: eventi (chiusura sotto 5 $), esclusioni, controlli. Nessun rendimento. Uso: python3 -m stock.ricerca.prova_299.casi"""
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.serie_complete import barre, attacca_serie

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_299")
R = Path("/home/user/agentic_trading_system/stock/ricerca")
D = R / "dati" / "p299"
FINE = pd.Timestamp("2024-12-31")

FONDI = r"\bETF|\bETN\b|\bETP\b|\bFunds?\b|iShares|ProShares|Direxion|SPDR|Vanguard|WisdomTree|VanEck|Global X|First Trust|Closed.?End|Municipal|Income Trust|Income Opportunit"
NON_AZIONI = r"Preferred|\bNotes\b|Debentures|Warrants?\b|\bRights?\b|\bUnits?, each\b|\bUnits each\b|When.?Issued"
VEICOLI = r"Acquisition (Corp|Co\b|Company|Holdings|Inc|Limited|Ltd)|Acquisition [IVX]+\b|Blank Check|\bSPAC\b|Capital Acquisition"


def calendario():
    s = pd.read_csv(R / "dati" / "SPY.csv", parse_dates=["Date"])
    return pd.DatetimeIndex(s.Date[(s.Date >= "2016-01-04") & (s.Date <= FINE)])


def cambi():
    out = {}
    for r in pd.read_csv(D / "cambi_simbolo.csv", keep_default_na=False).itertuples():
        out.setdefault(r.old_symbol, []).append((pd.Timestamp(r.process_date), r.new_symbol))
    return out


def nomi_serie(C, s, g):
    """Il simbolo del giorno g e quelli che la società ha preso dopo (le serie portano l'ultimo)."""
    fatti, t = [s], g
    while s in C and len(fatti) < 7:
        dopo = [(d, n) for d, n in C[s] if d >= t]
        if not dopo: break
        t, s = min(dopo); fatti.append(s)
    return fatti


def frazionamenti():
    """(simbolo di oggi o di allora, giorno, rapporto azioni nuove / vecchie, tipo)."""
    f = pd.read_csv(D / "frazionamenti.csv", low_memory=False)
    C = cambi(); R_ = []
    for r in f.itertuples():
        g = r.ex_date if isinstance(r.ex_date, str) else (r.effective_date if isinstance(getattr(r, "effective_date", None), str) else r.process_date)
        if not isinstance(g, str) or g > "2024-12-31": continue
        g = pd.Timestamp(g)
        if r.tipo in ("forward_splits", "reverse_splits"):
            s, k = r.symbol, float(r.new_rate) / float(r.old_rate)
        elif r.tipo == "stock_dividends":
            s, k = r.symbol, 1 + float(r.rate)
        elif r.tipo == "unit_splits":
            s, k = r.old_symbol, float(r.new_rate) / float(r.old_rate)
        else:
            continue
        for n in nomi_serie(C, s, g): R_.append((n, g, k, r.tipo))
    return pd.DataFrame(R_, columns=["simbolo", "g", "k", "tipo"]).drop_duplicates(["simbolo", "g", "k"])


def carica():
    b = barre(["col", "simbolo", "data", "o_a", "c_a", "c_r", "dollari"])
    b = b[(b.data <= FINE) & (b.c_r > 0) & (b.c_a > 0)]
    b = b[b.data.isin(set(calendario()))]
    return b.sort_values(["col", "data"], kind="mergesort").reset_index(drop=True)


def misure(b):
    g = b.groupby("col", sort=False)
    b["n_prima"] = g.cumcount()
    b["min_prima"] = g.c_r.transform(lambda s: s.shift(1).rolling(120, min_periods=120).min())
    b["dv"] = g.dollari.transform(lambda s: s.shift(1).rolling(60, min_periods=60).median())
    b["prec"] = g.data.shift(1); b["c_prec"] = g.c_r.shift(1); b["a_prec"] = g.c_a.shift(1); b["d120"] = g.data.shift(120)
    return b


def classifica(u):
    """Motivo di esclusione di una serie per nome, settore o moduli (vuoto = azione)."""
    titoli = pd.read_csv(R / "dati" / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome
    u = attacca_serie(u)
    nome = u.simbolo.map(titoli).fillna("")
    sic = pd.read_csv(R / "dati" / "sec_sic.csv").drop_duplicates("cik").set_index("cik").sic
    s = u.cik.map(sic)
    f = pd.read_csv(D / "fondi_cik.csv")
    reg = set(f.cik[f.modulo.isin(["N-CSR", "N-CSRS", "N-CEN", "N-Q", "NPORT-P"])]); n2 = set(f.cik[f.modulo.str.startswith("N-2")])
    motivo = pd.Series("", index=u.index)
    for cond, m in ((nome.str.contains(VEICOLI, case=False, regex=True), "veicolo (nome)"), (s == 6770, "veicolo (settore 6770)"),
                    (nome.str.contains(NON_AZIONI, case=False, regex=True), "non è un'azione (nome)"),
                    (nome.str.contains(FONDI, case=False, regex=True), "fondo (nome)"), (s.isin([6722, 6726]), "fondo (settore)"),
                    (u.cik.isin(reg), "fondo (moduli)"), (u.cik.isin(n2) & s.isna(), "fondo chiuso (modulo N-2)")):
        motivo[cond.fillna(False).astype(bool) & (motivo == "")] = m
    return u.assign(motivo=motivo, nome=nome)


def main():
    K = calendario(); pos = {d: i for i, d in enumerate(K)}
    b = misure(carica())
    ev = b[(b.c_r < 5) & (b.min_prima >= 5)].copy()
    conta = {"attraversamenti": len(ev)}
    # frazionamenti fra la barra di prima e il giorno t, che da soli spiegano il passaggio sotto 5 $
    F = frazionamenti(); per = {s: x for s, x in F.groupby("simbolo")}
    via = []
    for r in ev.itertuples():
        x = per.get(r.simbolo); q = False
        if x is not None:
            y = x[(x.g > r.prec) & (x.g <= r.data) & (x.k > 1)]
            q = len(y) > 0 and r.c_r * y.k.prod() >= 5
        via.append(q)
    ev["fraz"] = via
    conta["da_frazionamento"] = int(sum(via)); ev[ev.fraz][["col", "data", "c_prec", "c_r"]].to_csv(D / "esclusi_frazionamento.csv", index=False)
    ev = ev[~ev.fraz]
    # controllo: il prezzo grezzo crolla e quello corretto no (frazionamento o scorporo non in elenco)
    mec = ev[(ev.c_a / ev.a_prec) / (ev.c_r / ev.c_prec) > 1.3]
    conta["salti_meccanici_non_in_elenco"] = len(mec); mec[["col", "data", "c_prec", "c_r", "a_prec", "c_a"]].to_csv(D / "salti_meccanici.csv", index=False)
    ev = classifica(ev.reset_index(drop=True))
    ev[ev.motivo != ""][["col", "simbolo", "data", "cik", "motivo", "nome"]].to_csv(QUI / "fondi_esclusi.csv", index=False)
    conta["esclusi_per_tipo"] = ev.motivo[ev.motivo != ""].value_counts().to_dict()
    ev = ev[ev.motivo == ""].copy()
    conta["senza_nome_e_senza_cik"] = int(((ev.nome == "") & ev.cik.isna()).sum())
    conta["con_buco_oltre_180_sedute"] = int(sum(pos[r.data] - pos[r.d120] > 180 for r in ev.itertuples()))
    # nome vecchio e nuovo: stesso giorno e stessi prezzi
    n0 = len(ev); ev = ev.sort_values(["data", "dv", "col"], ascending=[True, False, True]); ev = ev.drop_duplicates(["data", "c_r", "c_prec"]); conta["doppioni"] = n0 - len(ev)
    # nessun altro evento della serie nelle 250 sedute prima
    ultimo, tieni = {}, []
    for r in ev.sort_values(["col", "data"]).itertuples():
        i = pos[r.data]; tieni.append((r.Index, r.col not in ultimo or i - ultimo[r.col] > 250)); ultimo[r.col] = i
    ev = ev.loc[[k for k, ok in tieni if ok]]
    conta["dopo_250_sedute"] = len(ev)
    ev = ev[ev.dv >= 2e6].sort_values(["data", "dv"], ascending=[True, False])
    conta["segnali"] = len(ev); conta["per_anno"] = ev.data.dt.year.value_counts().sort_index().to_dict()
    conta["segnali_senza_cik"] = int(ev.cik.isna().sum())
    ev[["col", "simbolo", "data", "c_r", "c_prec", "dv", "d120", "cik", "nome"]].to_csv(D / "segnali.csv", index=False)
    for k, v in conta.items(): print(k, v)


if __name__ == "__main__":
    main()
