"""«L'obiettivo è trovare, non andare a indovinare ma a trovare» (il proprietario, 2 gennaio 2027): `REGOLE_COMUNI.md` sezione 4. I freni tolti quel giorno non devono tornare."""
import re
from pathlib import Path

import pytest

RADICE = Path(__file__).resolve().parents[1]
leggi = lambda p: (RADICE / p).read_text(encoding="utf-8")
AREE = ("", "-azioni", "-forex")


def test_le_regole_comuni_hanno_le_due_strade_e_gli_anni_separati():
    t = leggi("REGOLE_COMUNI.md").split("**Trovare, non indovinare**", 1)[1].split("\n5. ", 1)[0]
    for pezzo in ("Nessun limite di forma", "Due strade", "anni di ricerca", "anni di giudizio", "Almeno una ricerca nei dati sempre in corso in ogni area", "Prima le idee grandi", "Nessun esame in più", "La regola di pietra non cambia"):
        assert pezzo in t, pezzo
    anni = re.findall(r"ricerca (\d{4}-\d{4})[^;.]*? giudizio (\d{4}-\d{4})", t)
    assert len(anni) == 2
    for ricerca, giudizio in anni:
        assert int(ricerca[-4:]) < int(giudizio[:4]) and int(giudizio[-4:]) == 2024          # mai sovrapposti, mai nel periodo chiuso


@pytest.mark.parametrize("area", AREE)
def test_chi_cerca_puo_pensare_in_grande(area):
    t = leggi(f".claude/agents/strategy-scout{area}.md")
    assert "Trovare, non indovinare" in t and "almeno un terreno nuovo" in t and "almeno 10 punti" in t and re.search(r"^model: opus$", t, re.M)


@pytest.mark.parametrize("area", AREE)
def test_chi_calcola_sa_cercare_nei_dati_senza_leggere_gli_anni_di_giudizio(area):
    t = leggi(f".claude/agents/strategy-researcher{area}.md").split("## Modalità ricerca nei dati", 1)[1].split("\n## ", 1)[0]
    assert "non li leggi mai" in t and "Il giudizio lo calcola un altro ricercatore" in t and "Spese, margine e minimi veri sempre accesi" in t
