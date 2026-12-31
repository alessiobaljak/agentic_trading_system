"""La regola di pietra per le azioni (il proprietario, 29 dicembre 2026): testo in stock/VAULT.md."""
import csv, json, re
from pathlib import Path
import pytest
from stock.paper import ordine as O

S = Path(__file__).resolve().parent


@pytest.mark.parametrize("file", ["README.md", "VAULT.md", "INCARICHI.md"])
def test_la_regola_e_scritta(file):
    t = (S / file).read_text(encoding="utf-8"); assert re.search("ogni strategia è indipendente", t, re.I) and "REGOLE_COMUNI.md" in t and "2025-2026" in t


def test_gli_incarichi_fissi_non_portano_risultati_di_altre_prove():
    t = (S / "INCARICHI.md").read_text(encoding="utf-8"); assert not re.search(r"[+−-]?\d+(?:[.,]\d+)?\s*(?:%|punti)", t) and not re.search(r"prova[_ ]\d{2,3}(?!/esame|\d)", t.replace("prova_001", ""))


def test_le_linee_del_paper_sono_tutte_conosciute():
    linee = {r["linea"] for f in ("paper_60_61.csv", "notte_t5.csv") for r in csv.DictReader(open(S / "paper" / f, encoding="utf-8"))}; O.controlla(linee - O.TOLTE)          # le tolte restano solo nello storico


def test_una_linea_nuova_entra_solo_dopo_il_2025_2026(tmp_path):
    a, g = tmp_path / "a.json", tmp_path / "R.md"; k = dict(registro=g, aperture=a); a.write_text("{}"); g.write_text("| 212 | passa il 2016-2024 |\n")
    with pytest.raises(O.FuoriOrdine): O.controlla(["212-nuova"], {}, **k)
    with pytest.raises(O.FuoriOrdine): O.controlla(["212-nuova"], {"212-nuova": 212}, **k)              # periodo chiuso mai aperto
    a.write_text(json.dumps({"212": {}})); g.write_text("| 212 | passa il 2016-2024, non passa il 2025-2026 |\n")
    with pytest.raises(O.FuoriOrdine): O.controlla(["212-nuova"], {"212-nuova": 212}, **k)
    g.write_text("| 212 | passa il 2016-2024, passa il 2025-2026 |\n"); O.controlla(["212-nuova"], {"212-nuova": 212}, **k)


def test_le_tolte_dal_proprietario_non_scrivono_piu_e_restano_nello_storico():
    """«Togli dal paper quelle che non battono SPY» (31/12/2026): nessuna riga dopo il 30/12, le vecchie ci sono ancora, e in dashboard non sono fra le accese."""
    righe = list(csv.DictReader(open(S / "paper" / "paper_60_61.csv", encoding="utf-8")))
    ultima = {l: max(r["data"] for r in righe if r["linea"] == l) for l in O.FERMATE}
    assert set(ultima.values()) == {O.ULTIMA_RIGA}
    t = (S.parent / "dashboard" / "app" / "components" / "stock" / "elenco.ts").read_text(encoding="utf-8")
    pagine = dict(re.findall(r"^  paper\('([^']+)', '([^']+)'", t, flags=re.M)); tolte = set(re.findall(r"'(\w+)'", re.search(r"const TOLTE = \[(.*?)\]", t).group(1)))
    senza_pagina = {"QQQ", "13-notte+1pb", "13-notte+2pb"}
    assert {pagine[p] for p in tolte} == {l.replace("à", "a") for l in (O.FERMATE | O.MAI_PARTITE) - senza_pagina}
    assert not {r["linea"] for r in righe} & O.MAI_PARTITE and not (S / "paper" / "paper_insieme.csv").exists()          # il conto insieme: spento prima della prima riga
    assert set(pagine) - tolte == {"176"}
    spente = set(re.findall(r"'(\w+)'", re.search(r"const SPENTE_DEMO = \[(.*?)\]", t).group(1)))
    assert spente == {"demo1", "demo20", "demo50", "demo96"} and "!SPENTE_DEMO.includes(s.pagina)" in t
