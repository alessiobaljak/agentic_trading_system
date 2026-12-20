"""La regola del proprietario dell'8 novembre 2026: nessuna strategia del paper o del demo si spegne o si perde.

«Non voglio che nessuna delle strategie ora in paper o in demo vada persa, devono rimanere tutte in corso: queste sono le uniche su
cui stiamo testando live e che potrebbero andare con soldi veri.» Questo test fallisce se si toglie l'interruttore di una di loro o
se il bot smette di crearla o di farla girare. Spegnerne una si fa solo con l'ok del proprietario, cambiando anche questo test.
"""
from pathlib import Path

from bot.portafoglio.demo_binance import INTERRUTTORE as DEMO
from bot.portafoglio.eventi import INTERRUTTORE as EVENTI
from bot.portafoglio.f5 import PaperF5, PaperF5T, PaperF5TB, PaperF5TC, PaperG1, PaperG11, PaperG1N, PaperG1T, PaperG1TM

RADICE = Path(__file__).resolve().parents[1]

# strategia -> (interruttore in ops/, attributo del bot)
IN_CORSO = {
    "G1 sul conto demo di Binance": ("demo_binance_acceso", "demo_g1"),
    "G1 nel paper": ("paper_g1_acceso", "paper_g1"),
    "G1 neutra al mercato (paper)": ("paper_g1n_acceso", "paper_g1n"),
    "G11 (paper)": ("paper_g11_acceso", "paper_g11"),
    "F5, il lunedi' (paper)": ("paper_f5_acceso", "paper_f5"),
    "Eventi (paper)": ("paper_eventi_acceso", "paper_eventi"),
    "G1 con la tendenza, pieno (paper)": ("paper_g1t_acceso", "paper_g1t"),
    "G1 con la tendenza, a meta' peso (paper)": ("paper_g1tm_acceso", "paper_g1tm"),
    "F5 con la tendenza (paper)": ("paper_f5t_acceso", "paper_f5t"),
    "F5 con la tendenza e il tetto (paper)": ("paper_f5tc_acceso", "paper_f5tc"),
    "F5 con la tendenza e il tetto al 50% (paper)": ("paper_f5tb_acceso", "paper_f5tb"),
}
# Il secondo conto demo (F5 con la tendenza e il tetto, bot/portafoglio/demo_binance_2.py, attributo `demo_f5tc`) NON è ancora qui:
# il suo interruttore ops/demo_binance_2_acceso entra nel repository solo con l'ok del proprietario al riavvio del bot (revisione del
# 20 dicembre 2026, C414: committato prima, un riavvio dopo un guasto lo accenderebbe). Nello stesso commit dell'interruttore si
# aggiunge qui la riga «"F5 con la tendenza e il tetto sul secondo conto demo di Binance": ("demo_binance_2_acceso", "demo_f5tc")»
# e `demo_binance_2.INTERRUTTORE` fra gli interruttori letti in `test_ogni_strategia_legge_il_suo_interruttore`.


def test_gli_interruttori_ci_sono_tutti():
    mancanti = [nome for nome, (file, _) in IN_CORSO.items() if not (RADICE / "ops" / file).is_file()]
    assert not mancanti, f"strategie spente (manca l'interruttore in ops/): {mancanti}"


def test_ogni_strategia_legge_il_suo_interruttore():
    letti = {p.name for p in (DEMO, EVENTI, PaperF5.INTERRUTTORE_DI_SERIE, PaperG1.INTERRUTTORE_DI_SERIE,
                              PaperG11.INTERRUTTORE_DI_SERIE, PaperG1N.INTERRUTTORE_DI_SERIE,
                              PaperG1T.INTERRUTTORE_DI_SERIE, PaperG1TM.INTERRUTTORE_DI_SERIE,
                              PaperF5T.INTERRUTTORE_DI_SERIE, PaperF5TC.INTERRUTTORE_DI_SERIE, PaperF5TB.INTERRUTTORE_DI_SERIE)}
    assert letti == {file for file, _ in IN_CORSO.values()}


def test_il_bot_le_crea_e_le_fa_girare_tutte():
    testo = (RADICE / "bot" / "main.py").read_text(encoding="utf-8")
    for nome, (_, attributo) in IN_CORSO.items():
        assert f"self.{attributo} = " in testo, f"{nome}: il bot non la crea piu'"
        assert f"self.{attributo}.tick(" in testo, f"{nome}: il bot non la fa piu' girare"
