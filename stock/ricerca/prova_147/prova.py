"""Prova 147 (REGOLE.md con l'aggiunta del 28/12/2026, AMBIGUITA.md). MASSIMO POSSIBILE, non un guadagno atteso. Solo fino al 31/12/2024.
Uso: python3 -m stock.ricerca.prova_147.prova controllo    (passo 4: prezzi, nessun rendimento)
     python3 -m stock.ricerca.prova_147.prova conti        (versioni V1-V5)"""
import hashlib, json, math, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import vault, contanti
from stock.ricerca.prova_001 import esame as es
from stock.ricerca.prova_143.prova import accanto, correlazioni
from stock.ricerca.prova_147.eventi import D, QUI, calendario

RIS = QUI / "risultati"; COSTO = 0.02; DEBITO = 0.0675; COSTO_SPY = 0.0002


def carica():
    E = pd.read_csv(QUI / "eventi.csv", parse_dates=["efficacia", "ultimo_giorno"], keep_default_na=False, na_values=[""])
    S = pd.read_csv(RIS / "simboli_prezzi.csv", parse_dates=["efficacia"])
    B = pd.read_csv(D / "barre.csv.gz", parse_dates=["data", "efficacia"])
    B = vault.taglia(B.set_index("data")).reset_index()
    return E, S, {k: x.set_index("data").sort_index() for k, x in B[B.volume > 0].groupby(["cik", "efficacia"])}


def salto(b, cal, i, n):
    """Primo giorno fra efficacia-5 ed efficacia+5 in cui il prezzo sale almeno della soglia rispetto alla chiusura prima (AMBIGUITA 18)."""
    soglia = min(math.sqrt(n), 1 + 0.35 * (n - 1))
    for j in range(max(i - 5, 0), min(i + 6, len(cal))):
        g = cal[j]
        if g not in b.index: continue
        prima = b[b.index < g]
        if len(prima) and max(b.open[g], b.close[g]) / prima.close.iloc[-1] >= soglia: return j
    return None


def controllo():
    E, S, B = carica(); cal = calendario()
    k = E[E.esito == "tenuto"].merge(S, on=["cik", "efficacia"], how="left")
    stato = []
    for r in k.itertuples():
        i = cal.searchsorted(r.efficacia)
        otc = bool(r.fuori_testo) or (isinstance(r.sim, str) and len(r.sim) == 5 and r.sim[-1] in "FQ")
        if i + 10 >= len(cal): stato.append("vendita oltre il 31/12/2024"); continue
        if not bool(r.trovato):
            stato.append("fuori borsa" if otc else "senza prezzo"); continue
        b = B.get((r.cik, r.efficacia))
        if b is None or r.ultimo_giorno not in b.index: stato.append("senza prezzo"); continue
        j = salto(b, cal, i, r.n)
        if j is None: stato.append("salto non visto"); continue
        if j <= i - 1: stato.append("salto prima dell'acquisto"); continue
        stato.append("buono")
    k["stato"] = stato
    d = k[k.stato == "buono"].duplicated(["sim_prezzo", "efficacia"]); k.loc[d[d].index, "stato"] = "doppione"
    k.to_csv(RIS / "eventi_prezzi.csv", index=False)
    c = k.stato.value_counts().to_dict(); print("tenuti dal testo", len(k), c)
    base = len(k) - c.get("fuori borsa", 0) - c.get("vendita oltre il 31/12/2024", 0) - c.get("doppione", 0)
    m = sum(c.get(x, 0) for x in ("senza prezzo", "salto non visto", "salto prima dell'acquisto"))
    print(f"senza prezzo o dato sbagliato: {m} di {base} = {m / base:.1%} (limite 20%)")
    print(k[k.stato == "buono"].efficacia.dt.year.value_counts().sort_index().to_dict())
    return m / base


def operazioni(k, B, cal, seduta, dispari):
    """Una riga per evento: percorso in dollari di 1 quota comprata alla chiusura dell'ultimo giorno e venduta all'apertura di efficacia+seduta."""
    R = []
    for r in k.itertuples():
        b = B[(r.cik, r.efficacia)]; i = cal.searchsorted(r.efficacia); L = cal[i - 1]; s = cal[salto(b, cal, i, r.n)]
        v = b[b.index >= cal[i + seduta]]
        giorno = v.index[0] if len(v) else None; incasso = float(v.open.iloc[0]) if len(v) else 0.0
        fine = min(cal.searchsorted(giorno) if giorno is not None else i + 15, len(cal) - 1)
        q = 1.0 / r.n if (dispari and r.cik % 2 == 1) else 1.0
        pagato = float(b.close[L]) * (1 + COSTO); preso = q * incasso * (1 - COSTO)
        valori = {}; ultimo = float(b.close[L])
        for g in cal[i - 1:fine]:
            if g in b.index: ultimo = float(b.close[g]) * (q if g >= s else 1.0)
            valori[g] = ultimo
        R.append(dict(cik=r.cik, sim=r.sim_prezzo, nome=r.nome, gruppo=r.gruppo, fonte=r.fonte, n=r.n, acquisto=L, chiusura_prima=float(b.close[L]), vendita=cal[fine],
                      apertura_vendita=incasso, q=q, pagato=pagato, preso=preso, netto=preso - pagato, valori=valori))
    return R


def serie(O, giorni, spy, cassa, capitale, base):
    """base = 'spy' (SPY 100% sempre, eventi a debito) o 'cassa' (contanti, eventi pagati dai contanti)."""
    flusso = pd.Series(0.0, index=giorni); tenuto = pd.Series(0.0, index=giorni)     # flusso di cassa del giorno e valore delle quote a fine giorno
    for o in O:
        flusso[o["acquisto"]] -= o["pagato"]; flusso[o["vendita"]] += o["preso"]
        for g, v in o["valori"].items(): tenuto[g] += v
    E = capitale; prima_v = 0.0; prima_g = giorni[0] - pd.Timedelta(days=1); r = []; interessi = pd.Series(0.0, index=giorni)
    for n, g in enumerate(giorni):
        pl = flusso[g] + tenuto[g] - prima_v
        if base == "spy":
            interesse = prima_v * DEBITO * (g - prima_g).days / 360
            guadagno = E * spy[g] - (E * COSTO_SPY if n == 0 else 0.0) + pl - interesse
        else:
            interesse = 0.0
            guadagno = (E - prima_v) * cassa[g] + pl
        interessi[g] = interesse; r.append(guadagno / E); E += guadagno; prima_v = tenuto[g]; prima_g = g
        assert E > 0
    return pd.Series(r, index=giorni), interessi


def registra(nome, parametri, riga):
    f = QUI / "varianti.csv"; p = json.dumps(parametri, ensure_ascii=False, sort_keys=True)
    d = dict(ora_utc=datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M"), prova=147, variante=nome, parametri=p, impronta_parametri=hashlib.sha256(p.encode()).hexdigest()[:10],
             scala_di_tempo="a eventi", seme="nessuno", **riga)
    pd.DataFrame([d]).to_csv(f, mode="a", header=not f.exists(), index=False)


def conti():
    E, S, B = carica(); cal = calendario()
    k = pd.read_csv(RIS / "eventi_prezzi.csv", parse_dates=["efficacia", "ultimo_giorno"]); k = k[k.stato == "buono"]
    a = pd.read_csv(QUI.parent / "dati" / "alpaca_SPY_1Day_2015-01-01_2024-12-31_all.csv.gz")
    a.index = pd.to_datetime(a.ora.str[:10]); p = vault.taglia(a[~a.index.duplicated()].sort_index()).Close
    giorni = cal[(cal >= "2015-12-31") & (cal <= "2024-12-31")]
    spy = p.pct_change().reindex(giorni).fillna(0.0); giorni9 = giorni[giorni >= "2016-01-01"]
    cassa = contanti.contanti_giornalieri(giorni)
    O = {("base", 5): operazioni(k, B, cal, 5, False), ("base", 10): operazioni(k, B, cal, 10, False), ("disp", 5): operazioni(k, B, cal, 5, True)}
    v3 = [o for o in O[("base", 5)] if o["chiusura_prima"] * o["n"] >= 5]
    V = {"V1": (O[("base", 5)], "spy", "SPY più tutti gli eventi, vendita alla 5ª"), "V2": (O[("base", 5)], "cassa", "contanti più tutti gli eventi"),
         "V3": (v3, "spy", "come V1, prezzo per N almeno 5 $"), "V4": (O[("base", 10)], "spy", "come V1, vendita alla 10ª"),
         "V5": (O[("disp", 5)], "spy", "come V1, CIK dispari senza l'intera")}
    out = {}; S9 = {}; serie_tutte = {}; sh = {}
    for capitale in (10000, 40000):
        for v, (o, base, testo) in V.items():
            r, inte = serie(o, giorni, spy, cassa, capitale, base)
            serie_tutte[(v, capitale)] = (r[giorni9], inte[giorni9])
        spy9 = spy[giorni9].copy(); spy9.iloc[0] -= COSTO_SPY
        sh[capitale] = [es.sharpe(serie_tutte[(v, capitale)][0] - cassa[giorni9]) for v in V]
    spy9 = spy[giorni9].copy(); spy9.iloc[0] -= COSTO_SPY
    for capitale in (10000, 40000):
        for v, (o, base, testo) in V.items():
            r, inte = serie_tutte[(v, capitale)]
            X = es.esame(r, confronto=spy9, contanti=cassa[giorni9], sharpe_versioni=sh[capitale], n_versioni=5)
            A = accanto(r, spy9)
            T = pd.DataFrame([{x: y for x, y in z.items() if x != "valori"} for z in o])
            anno = T.groupby(T.vendita.dt.year).netto.agg(["size", "sum", "median"])
            anni = {int(y): round(float(anno["sum"].get(y, 0)), 2) for y in range(2016, 2025)}
            n_anni = {int(y): int(anno["size"].get(y, 0)) for y in range(2016, 2025)}
            dol = (T.netto.sum() - inte.sum()) / 9
            gruppi = {g: {"eventi": int(len(x)), "dollari_anno": round(float(x.netto.sum() / 9), 2), "mediana": round(float(x.netto.median()), 2),
                          "per_anno": {int(y): round(float(s), 2) for y, s in x.groupby(x.vendita.dt.year).netto.sum().items()}} for g, x in T.groupby("gruppo")}
            top = T.netto.sort_values(ascending=False)
            J = {"testo": testo, "capitale": capitale, "eventi": len(T), "dollari_totale": float(T.netto.sum()), "interessi_totale": float(inte.sum()), "dollari_anno": float(dol),
                 "punti_anno": float(dol / capitale * 100), "differenza_composto_punti": float((A["annuo_conto"] - A["annuo_spy"]) * 100),
                 "media_per_evento": float(T.netto.mean()), "mediana_per_evento": float(T.netto.median()), "quota_eventi_in_guadagno": float((T.netto > 0).mean()),
                 "capitale_medio_per_evento": float(T.pagato.mean()), "primi5_dollari": float(top.head(5).sum()), "primi5_quota": float(top.head(5).sum() / T.netto.sum()) if T.netto.sum() else None,
                 "senza_primi5_dollari_anno": float((T.netto.sum() - top.head(5).sum()) / 9), "dollari_per_anno": anni, "eventi_per_anno": n_anni, "gruppi": gruppi,
                 "esame": X, "accanto": A, "vendite_senza_apertura": int((T.apertura_vendita == 0).sum())}
            out[f"{v}_{capitale}"] = J
            if capitale == 10000: S9[v] = r
            registra(v, {"versione": testo, "conto": capitale, "costo_lato": COSTO, "debito": DEBITO},
                     dict(giorni=len(r), eventi=len(T), dollari_anno=round(dol, 2), punti_anno=round(J["punti_anno"], 3), annuo_conto=round(A["annuo_conto"], 4), discesa=round(A["discesa"], 4),
                          annuo_spy=round(A["annuo_spy"], 4), discesa_spy=round(A["discesa_spy"], 4), sharpe_oltre_contanti=round(X["misure"]["sharpe"], 3), t_robusto=round(X["in_vigore"]["t_robusto"], 2),
                          anni_non_positivi=";".join(map(str, X["esame"]["anni_non_positivi"])), prob_batte_spy=round(X["confronto_spy"]["probabilita_di_battere_lo_spy"], 3),
                          criterio_proprietario=A["criterio_proprietario"], esame="passa" if X["esame"]["passa_esame_e_confronto"] else "non passa",
                          esito="massimo possibile, non un guadagno atteso", note=""))
    cor = correlazioni(S9)
    for v in S9: out[f"{v}_10000"]["correlazioni_promosse"] = {n: round(c[v], 3) for n, c in cor.items()}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    R = pd.DataFrame(S9); R["contanti"] = cassa[giorni9]; R["SPY"] = spy9; vault.controlla_serie(R, prova=147); R.to_csv(RIS / "rendimenti_giornalieri.csv")
    T = pd.DataFrame([{x: y for x, y in z.items() if x != "valori"} for z in O[("base", 5)]]); T.sort_values("acquisto").to_csv(RIS / "operazioni.csv", index=False)
    for x, J in out.items():
        print(f"{x}: ev {J['eventi']} $/anno {J['dollari_anno']:.0f} punti {J['punti_anno']:.2f} composto {J['differenza_composto_punti']:+.2f} med {J['mediana_per_evento']:.2f} t {J['esame']['in_vigore']['t_robusto']:.2f} P {J['esame']['confronto_spy']['probabilita_di_battere_lo_spy']:.2f}")


if __name__ == "__main__": {"controllo": controllo, "conti": conti}[sys.argv[1]]()
