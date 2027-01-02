"""Il confronto giorno per giorno fra i conti paper a prezzi veri e la ricerca (`gate2/confronto_giorni.py`, secondo semaforo di `docs/soglie_soldi_veri.md`)."""
from gate2 import confronto_giorni as c


def test_la_tabella_dello_stato_si_legge_e_il_giorno_in_corso_si_scarta():
    testo = ("x\nValore a fine giornata in USDT (ultimo valore scritto nel giorno; l'ultima riga è in corso):\n\n| giorno | f5 | f5t | f5tb | g1 |\n|---|---|---|---|---|\n"
             "| 2026-12-28 | 996.80 | 1,031.87 | 1,031.87 | — |\n| 2026-12-29 | 1,046.78 | 1,086.58 | 1,086.58 | 1,045.65 |\n| 2026-12-30 | 1 | 1 | 1 | 1 |\n\n## altro\n")
    assert c.paper(testo) == {"2026-12-28": {"f5": 996.8, "f5tb": 1031.87}, "2026-12-29": {"f5": 1046.78, "f5tb": 1086.58, "g1": 1045.65}}


def test_lo_stato_di_oggi_ha_la_tabella_con_le_tre_candidate():
    valori = c.paper(c.STATO.read_text(encoding="utf-8"))
    assert valori and set(c.NOMI) <= set(valori[max(valori)])


def test_f5_e_i_crolli_insieme_contano_un_terzo_dei_crolli_e_solo_i_giorni_interi():
    from research.insieme import misura_357 as m
    v = {"2027-01-03": {"f5tl": 1000.0, "crolli": 1000.0}, "2027-01-04": {"f5tl": 1010.0, "crolli": 1030.0}, "2027-01-05": {"f5tl": 1010.0}, "2027-01-06": {"f5tl": 1000.0, "crolli": 1000.0}}
    r = m.insieme(v)
    assert [x[0] for x in r] == ["2027-01-04"] and abs(r[0][3] - (0.01 + 0.03 / 3)) < 1e-12
    assert m.insieme(v, "2027-01-05") == [] and m.conto([0.1, -0.5])[1] == -0.5
