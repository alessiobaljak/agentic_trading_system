"""``scarico_metrics.riassunto``: l'interesse aperto «di fine giornata» e' quello dell'ora piu' tarda, non dell'ultima riga del file (dal
2024 l'archivio di Binance pubblica le righe in disordine; trovato il 23 dicembre 2026 dalla verifica della prova 294)."""
import io
import zipfile

import pytest

from research.programma6 import scarico_metrics as sm


def _file(righe, colonne=("create_time", "symbol", *sm.COLONNE)):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("X-metrics.csv", ",".join(colonne) + "\n" + "\n".join(righe) + "\n")
    return b.getvalue()


ORDINATE = ["2024-03-10 00:00:00,X,100,1,2,3,4", "2024-03-10 12:00:00,X,150,1,2,3,4", "2024-03-10 23:55:00,X,170,3,2,1,4"]


@pytest.mark.parametrize("ordine", [(0, 1, 2), (2, 1, 0), (1, 2, 0)])
def test_il_valore_di_fine_giornata_non_dipende_dall_ordine_delle_righe(ordine):
    r = sm.riassunto(_file([ORDINATE[i] for i in ordine]))
    assert r["oi_valore_fine"] == 170.0
    assert r["count_toptrader_long_short_ratio"] == pytest.approx(5 / 3) and r["sum_taker_long_short_vol_ratio"] == 4.0


def test_senza_il_valore_dell_ultima_ora_vale_l_ultimo_presente():
    assert sm.riassunto(_file([ORDINATE[2].replace("170", ""), ORDINATE[1], ORDINATE[0]]))["oi_valore_fine"] == 150.0
