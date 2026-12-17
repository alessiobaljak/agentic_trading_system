"""Aiuto per il gruppo 1, 2, 46, 47, 76-85 (17 dicembre 2026): come chiuso_g1.misura ma con la colonna giorni_con_posizione."""
from __future__ import annotations
import pandas as pd
from stock.ricerca import chiuso_g1 as g


def misura_e_scrivi(x, prova, versione, cartella, tipo, come, nota="", pos=None):
    """pos: serie booleana dei giorni con posizione (se None: rendimento diverso da zero)."""
    x = pd.Series(x).dropna()
    x = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    riga = g.misura(x, prova, versione, cartella, tipo, spy=g.spy_rend(), nota=nota)
    n = int((x != 0).sum()) if pos is None else int(pd.Series(pos).reindex(x.index).fillna(False).sum())
    riga["giorni_con_posizione"] = n
    pd.DataFrame([riga]).to_csv(cartella / "risultati" / "chiuso_2025_2026.csv", index=False)
    f = cartella / "CHIUSO_2025_2026.md"
    pre = f.read_text(encoding="utf-8").split("\n---\n")[0] if f.exists() else ""
    g.scrivi_md(riga, cartella, come)
    t = f.read_text(encoding="utf-8")
    f.write_text(pre + "\n---\n" + t + f"\nGiorni con una posizione aperta: {n} su {riga['giorni']}.\n", encoding="utf-8")
    return riga


def misura_mensile(x, prova, versione, cartella, tipo, come, nota="", spy_m=None, pos=None):
    """Serie MENSILE (indice = data di fine mese). tipo E: x e' gia' oltre i contanti; C: x e' sul conto, si tolgono i contanti del mese.
    Sharpe su 12 mesi; giorni_* = mesi. SPY mensile (rendimento del mese) allineato per mese di calendario."""
    import math
    x = pd.Series(x).dropna()
    x = x[(x.index >= g.INI) & (x.index <= g.FIN)]
    per = x.index.to_period("M")
    cd = g.contanti(pd.bdate_range("2024-12-01", "2026-12-11"))
    cm = (1 + cd).groupby(cd.index.to_period("M")).prod() - 1
    c = pd.Series(cm.reindex(per).fillna(0.0).to_numpy(), index=x.index)

    def m(r, t):
        e, conto = (r, r + c.reindex(r.index)) if t == "E" else (r - c.reindex(r.index), r)
        eq = (1 + conto).cumprod()
        sd = e.std(ddof=1)
        nz = e[pos.reindex(e.index).fillna(True)] if pos is not None else e
        return {"sh": float(e.mean() / sd * math.sqrt(12)) if sd > 0 else float("nan"),
                "annuo": float(eq.iloc[-1] ** (12 / len(r)) - 1), "dd": float((eq / eq.cummax() - 1).min()),
                "gg": float((nz > 0).mean()) if len(nz) else float("nan"),
                "a25": float((1 + conto[conto.index.year == 2025]).prod() - 1) if (conto.index.year == 2025).any() else float("nan"),
                "a26": float((1 + conto[conto.index.year == 2026]).prod() - 1) if (conto.index.year == 2026).any() else float("nan")}
    r = m(x, tipo)
    s = None
    if spy_m is not None:
        s = pd.Series(spy_m.to_numpy(), index=spy_m.index.to_period("M")).reindex(per)
        s.index = x.index
        s = s.dropna()
        s = m(s, "C")
    riga = {"prova": prova, "versione": versione, "tipo": tipo, "giorni": len(x), "sharpe_oltre_contanti": r["sh"], "annuo_conto": r["annuo"],
            "discesa_max": r["dd"], "giorni_in_guadagno": r["gg"], "anno_2025": r["a25"], "anno_2026": r["a26"], "inizio": str(x.index[0].date()),
            "fine": str(x.index[-1].date()), "spy_sharpe_oltre_contanti": s["sh"] if s else float("nan"),
            "spy_anno_2025": s["a25"] if s else float("nan"), "spy_anno_2026": s["a26"] if s else float("nan"), "spy_giorni": 0, "nota": nota,
            "giorni_con_posizione": len(x) if pos is None else int(pos.reindex(x.index).fillna(True).sum())}
    (cartella / "risultati").mkdir(exist_ok=True)
    pd.DataFrame([riga]).to_csv(cartella / "risultati" / "chiuso_2025_2026.csv", index=False)
    x.rename("netto").to_csv(cartella / "risultati" / "chiuso_2025_2026_mensile.csv")
    f = cartella / "CHIUSO_2025_2026.md"
    pre = f.read_text(encoding="utf-8").split("\n---\n")[0] if f.exists() else ""
    pc = lambda v: "n/d" if v != v else f"{v * 100:+.1f}%"
    t = (f"# Prova {prova}: periodo chiuso 2025-2026, risultati (serie MENSILE)\n\nVersione: **{versione}**. Tipo: {tipo} "
         f"({'già oltre i contanti' if tipo == 'E' else 'sul conto: contanti tolti ogni mese'}). Periodo {riga['inizio']} - {riga['fine']}, {len(x)} mesi "
         f"(nelle colonne «giorni» del csv ci sono MESI; Sharpe su 12 mesi).\n\n| | Prova | SPY tenuto |\n|---|---|---|\n"
         f"| Sharpe oltre i contanti | {riga['sharpe_oltre_contanti']:.2f} | {riga['spy_sharpe_oltre_contanti']:.2f} |\n| Annuo sul conto | {pc(riga['annuo_conto'])} | |\n"
         f"| Discesa massima (sui fine mese) | {pc(riga['discesa_max'])} | |\n| Mesi in guadagno | {riga['giorni_in_guadagno'] * 100:.1f}% | |\n"
         f"| 2025 | {pc(riga['anno_2025'])} | {pc(riga['spy_anno_2025'])} |\n| 2026 | {pc(riga['anno_2026'])} | {pc(riga['spy_anno_2026'])} |\n\n"
         f"## Come\n{come}\n\nNota: {nota}\n")
    f.write_text(pre + "\n---\n" + t, encoding="utf-8")
    return riga


def preambolo(cartella, n: int, versione: str, lettura: str) -> None:
    """Scrive (se non c'e' gia') la versione fissata PRIMA di aprire, nel CHIUSO_2025_2026.md della prova."""
    f = cartella / "CHIUSO_2025_2026.md"
    if f.exists():
        return
    f.write_text(f"# Prova {n}: periodo chiuso 2025-2026 (17 dicembre 2026)\n\n## Versione fissata PRIMA di aprire (da ricerca/CHIUSO_TUTTE.md e dal 2016-2024)\n{versione}.\nLettura del tipo: {lettura}.\n", encoding="utf-8")


def scrivi_md_finale(riga: dict, cartella, come: str) -> None:
    """Come g.scrivi_md ma conserva il preambolo e aggiunge i giorni con posizione."""
    f = cartella / "CHIUSO_2025_2026.md"
    pre = f.read_text(encoding="utf-8").split("\n---\n")[0] if f.exists() else ""
    g.scrivi_md(riga, cartella, come)
    t = f.read_text(encoding="utf-8")
    f.write_text(pre + "\n---\n" + t + f"\nGiorni con una posizione aperta: {riga.get('giorni_con_posizione')} su {riga['giorni']}.\n", encoding="utf-8")


# ------------------------------------------------------------------ dati comuni estesi (cartella propria, i file delle prove non si toccano)
AL = g.DATI / "chiuso_c_alias"


def alias_base() -> "Path":
    """Sposta la fine dei dati all'11/12/2026 e prepara in dati/chiuso_c_alias/ le copie con lo stesso formato dei file della prova:
    SPY.csv (Yahoo, colonne Adj Close, Close, High, Low, Open, Volume) e p61_fred_DTB3.csv (DTB3 gia' scaricato con curl). Restituisce la cartella."""
    g.sposta_fine()
    AL.mkdir(exist_ok=True)
    d = g.yahoo("SPY").rename(columns={"AdjClose": "Adj Close"})[["Adj Close", "Close", "High", "Low", "Open", "Volume"]]
    d.index.name = "Date"
    d.to_csv(AL / "SPY.csv")
    t = g.tassi().rename("DTB3")
    t.index.name = "Date"
    t.to_csv(AL / "p61_fred_DTB3.csv")
    return AL
