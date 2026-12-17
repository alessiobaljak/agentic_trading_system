"""Aiuti per il periodo chiuso 2025-2026, gruppo prove 49-59 (17 dicembre 2026, ricerca/CHIUSO_TUTTE.md). Riusa chiuso_g1 senza modificarlo:
apre la prova (vault.segna_apertura PRIMA di ogni dato 2025), sposta la fine dei dati, misura, e aggiunge alla riga il numero dei giorni con posizione."""
from __future__ import annotations

import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import vault

MOTIVO = "decisione del proprietario del 17 dicembre 2026; versione fissata in ricerca/CHIUSO_TUTTE.md"
ALIAS = g.DATI / "chiuso_gb_alias"      # copie dei dati con la fine all'11 dicembre 2026 (i file della prova non si toccano)


def apri(n: int) -> None:
    if not vault.aperta(n):
        vault.segna_apertura(n, MOTIVO)
    assert vault.aperta(n)
    g.sposta_fine()
    ALIAS.mkdir(exist_ok=True)


def misura(x: pd.Series, prova: int, versione: str, cartella, tipo: str, spy=None, nota: str = "", pos=None) -> dict:
    """pos (facoltativo): serie della posizione aperta (diversa da zero = posizione); se manca, posizione = rendimento della prova diverso da zero."""
    riga = g.misura(x, prova, versione, cartella, tipo, spy=spy, nota=nota)
    xs = pd.Series(x)
    xs = xs[(xs.index >= g.INI) & (xs.index <= g.FIN)].dropna()
    ordine = ["prova", "versione", "tipo", "giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "giorni_in_guadagno"]
    if pos is None:
        mask = xs != 0
    else:
        mask = pd.Series(pos).reindex(xs.index).fillna(0.0) != 0
    c = g.contanti(xs.index)
    e = xs if tipo == "E" else xs - c
    riga["giorni_con_posizione"] = int(mask.sum())
    alt = g._m(xs, c, "C0" if tipo == "E" else "E")      # lettura alternativa del tipo, solo per trasparenza
    riga["tipo_lettura_alt"] = "C0" if tipo == "E" else "E"
    riga["sharpe_lettura_alt"] = alt["sharpe_oltre_contanti"]
    riga["annuo_conto_lettura_alt"] = alt["annuo_conto"]
    riga["giorni_in_guadagno"] = float((e[mask] > 0).mean()) if mask.any() else float("nan")
    d = {k: riga[k] for k in ordine} | {"giorni_con_posizione": riga["giorni_con_posizione"]} | {k: v for k, v in riga.items() if k not in ordine and k != "giorni_con_posizione"}
    pd.DataFrame([d]).to_csv(cartella / "risultati" / "chiuso_2025_2026.csv", index=False)
    return d


def fred_curl(serie: str, destinazione, inizio: str = "2009-01-01", nome_colonna: str | None = None) -> None:
    """FRED con curl (come per DTB3), fino all'11 dicembre 2026. Scrive il file nel formato dei file della prova (indice Date, una colonna col nome della serie,
    «.» = vuoto); non riscrive se esiste."""
    import io
    import subprocess
    if destinazione.exists():
        return
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={serie}&cosd={inizio}&coed=2026-12-11"
    out = subprocess.run(["curl", "-sS", "-f", "-L", "--http1.1", "--retry", "4", "--retry-delay", "3", "-A", "Mozilla/5.0", url], capture_output=True, text=True, timeout=180)
    if out.returncode != 0 or serie not in out.stdout:
        raise RuntimeError(f"FRED {serie} non scaricato: " + out.stderr[:200])
    d = pd.read_csv(io.StringIO(out.stdout))
    d.columns = ["Date", nome_colonna or serie]
    d["Date"] = pd.to_datetime(d["Date"])
    d[d.columns[1]] = pd.to_numeric(d[d.columns[1]], errors="coerce")
    d = d.set_index("Date").sort_index()
    d = d[d.index <= g.FIN]
    d.to_csv(destinazione)
