"""Prova della regola di lettura sui 61 casi del 2022 (solo conteggio)."""
import re
from pathlib import Path

import pandas as pd

T = Path("/home/user/agentic_trading_system/stock/ricerca/dati/p352/tmp")
ACCORDO = re.compile(r"collaborat|licen[sc]|co-?promotion|commerciali[sz]ation|supply agreement|distribution agreement|"
                     r"(?<!stock )(?<!asset )(?<!share )(?<!note )(?<!securities )purchase agreement", re.I)
FUORI = re.compile(r"merger|credit agreement|loan|indenture|equity distribution|sales agreement|underwrit|\blease|"
                   r"severance|share purchase|note purchase", re.I)
ALTRI = re.compile(r"received (a |the )?(written )?notice|company received,? (a )?notice|(notified|informed) (the company|us\b|[A-Z][a-z]+)|"
                   r"has elected to terminate|sent (a )?notice to the company|received notice of|"
                   r"company.s (partner|licensee),? .{0,80}is discontinuing|termination for convenience", re.I)

c = pd.read_csv(T / "casi.csv", dtype={"acc": str})
si = []
for i, r in c.iterrows():
    s = (T / "testi" / f"{r.acc}.txt").read_text()
    s = s.split("SIGNATURE")[0]
    testa = s[:1500]
    if re.search(r"non-renewal|not extend the term|Company (has )?(delivered|terminated|provided [A-Z])|Company\W{0,3} ?\) delivered", testa[:700]):
        continue
    if ACCORDO.search(testa) and not FUORI.search(testa[:600]) and ALTRI.search(testa):
        si.append(i)
print(len(si), si)
