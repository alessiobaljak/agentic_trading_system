"""Prova 242: incrocio di medie mobili. Uso: python3 -m stock.ricerca.prova_242.prova [conta]"""
import sys
from pathlib import Path

from stock.ricerca.prova_238 import motore as M


def segnale(close, breve, lunga):
    return (close.rolling(breve).mean() > close.rolling(lunga).mean()).astype(float)


def versioni():
    spy, qqq = M.dati("SPY"), M.dati("QQQ")
    casi = [("V1", "50/200 SPY", spy, 50, 200, "SPY"), ("V2", "20/50 SPY", spy, 20, 50, "SPY"), ("V3", "50/200 QQQ", qqq, 50, 200, "QQQ")]
    return [dict(nome=n, titolo=t, d=d, voluta=M.voluta_da(segnale(d["Close"], a, b)), base=0.0, parametri={"mercato": m, "breve": a, "lunga": b})
            for n, t, d, a, b, m in casi]


if __name__ == "__main__":
    if sys.argv[1:] == ["conta"]:
        for v in versioni():
            e = v["voluta"] > 0
            n = e & ~e.shift(1, fill_value=False)
            print(v["nome"], "ingressi 16-24:", int(n.loc["2016":].sum()), "prima:", int(n.loc[:"2015"].sum()), "dentro:", round(float(e.loc["2016":].mean()), 3))
    else:
        incroci = []
        for v in versioni():
            cambi = v["voluta"].diff()
            incroci.append(f"### {v['nome']}\n" + "\n".join(f"* {'entrata' if x > 0 else 'uscita'} all'apertura del {t.date()}" for t, x in cambi[cambi != 0].dropna().loc["2016":].items()))
        M.valuta(242, Path(__file__).parent, versioni(), info_1993=True, extra="## Date degli incroci 2016-2024\n" + "\n".join(incroci),
                 note="**Solo 4 ingressi nel 2016-2024 per V1: poca forza statistica.**")
