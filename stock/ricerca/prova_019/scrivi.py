"""Prova 19: scrive RISULTATI.md dai numeri di risultati/risultati.json (e dalle note a mano in risultati/note.md, se esistono).
Lancio dalla radice:  python3 -m stock.ricerca.prova_019.scrivi"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).parent
RIS = QUI / "risultati"


def fmt(x, d=2):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{d}f}"


def vicini(nome: str, tutti: list[str]) -> list[str]:
    """Le varianti che differiscono dalla migliore per un solo parametro (stessa sigla)."""
    base = nome.replace("|LIMITE", "")
    parti = base.split("|")
    out = []
    for n in tutti:
        if n == nome:
            continue
        p = n.replace("|LIMITE", "").split("|")
        if p[0] != parti[0] or len(p) != len(parti):
            continue
        diff = sum(a != b for a, b in zip(p, parti)) + int(n.endswith("|LIMITE") != nome.endswith("|LIMITE"))
        if diff == 1:
            out.append(n)
    return out


def main():
    j = json.loads((RIS / "risultati.json").read_text(encoding="utf-8"))
    V = j["variabili"]
    df = pd.DataFrame(V).T
    for c in ("sharpe", "annuo_composto", "discesa_max", "t_robusto", "probabilita", "p_sconto", "p_famiglie", "p_11", "beta", "operazioni", "lordo_bp",
              "costo_bp", "sharpe_senza_costi", "sharpe_costi_doppi", "sharpe_senza_salti", "non_eseguite", "p_batte_spy", "sharpe_spy", "op_giorno", "giorni", "giorni_efficaci"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df = df.sort_values("sharpe", ascending=False)
    cm = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    n = len(df)
    cand = df[df["candidata"].astype(bool)]
    resto = df[df["resto_ok"].astype(bool)]
    L = []
    L.append("# Prova 19: la fabbrica in giornata, 462 varianti sulle barre al minuto (rapporto)\n")
    L.append("Dati e codice: `stock/ricerca/prova_019/`. Regole: `REGOLE.md` (commit fe1282b), letture scelte: `VERIFICA.md`. Non giudico la credibilità: la valuta il revisore.\n")
    L.append("## Riepilogo")
    L.append(f"* Varianti calcolate **{n}** su 462 (fallite: {len(j['falliti'])}); registro `varianti.csv`.")
    L.append(f"* **Candidate** (esame, sconto per 462 prove, anni, t robusto, beta, almeno 1.000 operazioni, tre controlli): **{len(cand)}**. "
             f"Passano tutto tranne il controllo del ritardo: {len(resto)}.")
    L.append(f"* Sharpe netto: mediana **{fmt(df['sharpe'].median())}**, 90° percentile **{fmt(df['sharpe'].quantile(.9))}**, massimo **{fmt(df['sharpe'].max())}** "
             f"({df.index[0]}), minimo {fmt(df['sharpe'].min())}. Varianti con Sharpe netto sopra zero: {(df['sharpe'] > 0).sum()} su {n}.")
    L.append(f"* Sharpe lordo (senza costi): mediana {fmt(df['sharpe_senza_costi'].median())}, massimo {fmt(df['sharpe_senza_costi'].max())}. Costo medio per operazione (mediana delle varianti): {fmt(df['costo_bp'].median(), 1)} punti base; guadagno lordo medio per operazione (mediana): {fmt(df['lordo_bp'].median(), 1)} punti base.\n")
    L.append("## La prova come è scritta (citata) e scala di tempo")
    L.append("«**dentro la seduta, con le barre al minuto, nessuna posizione la notte**. Ogni cella è una variante registrata.» Scala di tempo: **minuti**; segnale con le barre fino a k−1, entrata all'apertura della barra k, "
             "uscita al più alla chiusura della barra 388 (15:58:59). Giorni: 1° febbraio 2016 – 31 dicembre 2024 (famiglia 11: dal 1° gennaio 2019). Esame: `prova_001/esame.py` non modificato più lo sconto di Bailey e López de Prado con **N = 462**, V = dispersione degli Sharpe delle 462.\n")
    L.append("## Implementazione (file, commit)")
    L.append("`scarica.py` (scarico giorno per giorno, un file compresso per giorno in `stock/ricerca/dati/`, ignorato da git), `pannello.py` (righe strumento-giorno, U, volumi normali, giorno prima), `motore.py` (entrate, stop, obiettivi, limite, costi), "
             "`segnali.py` (famiglie 1-10), `auto.py` (famiglia 11), `prova.py` (esegue, registra, esame, conto delle prove), `scrivi.py` (questo file), `test_motore.py` (8 prove del motore con barre inventate), "
             f"`controllo_indipendente.py` (riscrive a mano 13 segnali e li confronta riga per riga: 0 differenze). Commit di base al lancio: {cm} (il codice della prova è committato dalla sessione principale dopo il rapporto).\n")
    L.append("## Varianti provate")
    fam = df.groupby("famiglia").agg(n=("sharpe", "size"), mediana=("sharpe", "median"), massimo=("sharpe", "max"), sopra_zero=("sharpe", lambda s: int((s > 0).sum())),
                                      operazioni_mediana=("operazioni", "median"))
    L.append(f"Totale **{n}** (316 a mercato + 146 copie con ordine limite), 11 famiglie. Registro: `stock/ricerca/prova_019/varianti.csv` (una riga per variante, in sola aggiunta). Serie giornaliere nette: `risultati/serie_nette.csv.gz`; tutti i numeri: `risultati/risultati.json`.\n")
    L.append("| famiglia | varianti | Sharpe mediano | Sharpe massimo | con Sharpe > 0 | operazioni (mediana) |\n|---|---|---|---|---|---|")
    for f, r in fam.iterrows():
        L.append(f"| {f} | {int(r['n'])} | {fmt(r['mediana'])} | {fmt(r['massimo'])} | {int(r['sopra_zero'])} | {int(r['operazioni_mediana'])} |")
    L.append("\n## Risultati")
    L.append("Le prime 10 per Sharpe netto (tutte le 462 sono nella tabella sotto e in `risultati/tabella.csv`). «p» = probabilità di battere lo SPY senza sconto; «p462» = probabilità che non sia fortuna con lo sconto per 462 prove; "
             "«p11» = sconto con N = 11 famiglie (non ufficiale); «p fam» = conto a famiglie per correlazione (non ufficiale).\n")
    intest = "| variante | Sharpe | rend. annuo | discesa | t | p vs SPY | p462 | p11 | p fam | anni neg. | beta | operazioni | lordo bp | costo bp | costi x2 | senza 10 giorni | ritardo | candidata |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"
    def riga(nm, r):
        an = r["anni_non_positivi"]
        an = ",".join(map(str, an)) if isinstance(an, list) else str(an)
        yn = lambda b: "sì" if b is True or b == 1 else ("no" if b is False or b == 0 else "n.d.")
        return (f"| {nm} | {fmt(r['sharpe'])} | {fmt(r['annuo_composto']*100,1)}% | {fmt(r['discesa_max']*100,1)}% | {fmt(r['t_robusto'])} | {fmt(r['p_batte_spy'])} | {fmt(r['p_sconto'])} | "
                f"{fmt(r['p_11'])} | {fmt(r['p_famiglie'])} | {an} | {fmt(r['beta'])} | {int(r['operazioni'])} | {fmt(r['lordo_bp'],1)} | {fmt(r['costo_bp'],1)} | "
                f"{yn(r['costi_doppi_ok'])} | {yn(r['senza_10_migliori_ok'])} | {yn(r.get('ritardo_ok'))} | {yn(r['candidata'])} |")
    L.append(intest)
    for nm, r in df.head(10).iterrows():
        L.append(riga(nm, r))
    L.append("\n### Distribuzione degli Sharpe netti (quanto ci si aspetta dal caso)")
    q = df["sharpe"].quantile([0.05, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99])
    L.append("Percentili 5/25/50/75/90/95/99: " + " / ".join(fmt(v) for v in q.values) + f". Media {fmt(df['sharpe'].mean())}, dispersione (deviazione standard) {fmt(df['sharpe'].std())} "
             "(la coda negativa è lunga: molte varianti scambiano decine di volte al giorno con un guadagno lordo vicino a zero e pagano 4 punti base a giro). "
             f"Sharpe dello SPY tenuto sugli stessi giorni: {fmt(df['sharpe_spy'].iloc[0])}. Varianti con t robusto sopra 3: {(df['t_robusto'] >= 3).sum()} (massimo {fmt(df['t_robusto'].max())}).")
    mg = V[df.index[0]]["gruppi"]
    L.append("Sottogruppi del migliore (stessi pesi): " + "; ".join(f"{k}: Sharpe {fmt(v['sharpe'])}, {v['operazioni']} operazioni" for k, v in mg.items()) + ".")
    L.append("\n## Variante migliore e sua sensibilità alle varianti vicine")
    best = df.index[0]
    vic = vicini(best, list(df.index))
    L.append(f"Migliore per Sharpe netto: **{best}**, Sharpe {fmt(df.iloc[0]['sharpe'])}, operazioni {int(df.iloc[0]['operazioni'])}, probabilità con sconto 462: {fmt(df.iloc[0]['p_sconto'])}.")
    if vic:
        L.append("Varianti vicine (un solo parametro diverso): " + "; ".join(f"{v.split('|',1)[1]} → {fmt(df.loc[v,'sharpe'])}" for v in vic))
        L.append(f"Mediana delle vicine {fmt(df.loc[vic,'sharpe'].median())}, minima {fmt(df.loc[vic,'sharpe'].min())}, massima {fmt(df.loc[vic,'sharpe'].max())}.")
    note = RIS / "note.md"
    L.append("\n" + (note.read_text(encoding="utf-8") if note.exists() else "## Anomalie e possibili errori di motore o dati\n(da scrivere)\n"))
    L.append("\n## Tabella di tutte le varianti (ordinate per Sharpe netto)\n")
    L.append(intest)
    for nm, r in df.iterrows():
        L.append(riga(nm, r))
    (QUI / "RISULTATI.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    df_out = df.drop(columns=[c for c in ("gruppi", "motivi") if c in df.columns])
    df_out.to_csv(RIS / "tabella.csv")
    print("scritto RISULTATI.md", n, "varianti")


if __name__ == "__main__":
    main()
