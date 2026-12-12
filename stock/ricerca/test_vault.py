import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parent))
import vault  # noqa: E402


def test_taglia_e_controlla():
    s = pd.Series(1.0, index=pd.date_range("2024-12-30", "2025-01-03"))
    t = vault.taglia(s)
    assert t.index.max() == pd.Timestamp("2024-12-31")
    vault.controlla_serie(t)
    with pytest.raises(vault.PeriodoChiuso):
        vault.controlla_serie(s)
