"""Prova 285: tutti i frazionamenti e raggruppamenti 2016-2024 dall'elenco delle operazioni societarie di Alpaca (servono anche ai titoli presi a caso)."""
import json
from stock.ricerca.prova_285.passo2_prezzi import D, alpaca

tutte = {}
for anno in range(2016, 2025):
    tok = None
    while True:
        p = dict(start=f"{anno}-01-01", end=f"{anno}-12-31", types="forward_split,reverse_split", limit=1000)
        if tok:
            p["page_token"] = tok
        j = alpaca("v1/corporate-actions", p)
        for t, L in (j.get("corporate_actions") or {}).items():
            tutte.setdefault(t, []).extend(L)
        tok = j.get("next_page_token")
        if not tok:
            break
(D / "splits_tutti.json").write_text(json.dumps(tutte))
print({k: len(v) for k, v in tutte.items()})
