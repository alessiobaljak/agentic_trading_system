"""Il periodo chiuso si apre solo con un verdetto PASS vero, non con la parola scritta altrove (revisione della 183)."""
from pathlib import Path
import pytest
from stock.ricerca import vault
REV = Path(__file__).resolve().parents[1] / "revisioni"


@pytest.mark.parametrize("testo, esito", [
    ("## Verdetto: PASS\n", True), ("| Verdetto tecnico | **PASS**: vero |\n", True), ("## Verdetto: FAIL\nserviva un PASS\n", False),
    ("il PASS del revisore\n", False), ("## Verdetto: INCONCLUSIVE\n", False), ("## Verdetto: PASS\n### Verdetto della parte B: FAIL\n", False), ("", False)])
def test_verdetto(testo, esito): assert vault.revisione_passata(testo) is esito


def test_rapporti_veri():
    assert vault.revisione_passata((REV / "2026-12-24-prova-176.md").read_text(encoding="utf-8"))
    assert not vault.revisione_passata((REV / "2026-12-24-prova-183.md").read_text(encoding="utf-8"))
