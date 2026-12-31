"""Controllo dei dati: barre attorno a un giorno sospetto. Uso: python3 guarda.py SIMBOLO AAAA-MM-GG"""
import sys, pandas as pd
sys.path.insert(0, '/home/user/agentic_trading_system')
from stock.ricerca import serie_complete as S

p = pd.read_parquet(S.BARRE, filters=[('simbolo', '==', sys.argv[1])]).set_index('data')
k = p.index.searchsorted(pd.Timestamp(sys.argv[2]))
print(p.iloc[max(0, k - 4):k + 4][['col', 'o_a', 'c_a', 'c_r', 'dollari']].to_string())
