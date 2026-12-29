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
