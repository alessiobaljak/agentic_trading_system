# Lo storico dei perpetui in USDT di Bybit

Scaricato dalla macchina con `python -m research.bybit.scarica_bybit`, finito il 2026-12-18 23:58 UTC (interfaccia pubblica v5, senza chiavi). Un file compresso per dato e per anno; colonne `simbolo`, `ts` (millisecondi UTC) e i valori. **Gli anni 2025 e 2026 sono il periodo chiuso** (`research/VAULT.md`): si aprono solo con `research/src/vault.py`.

Monete in elenco: 1185 (fonti: interfaccia con ogni stato e archivio pubblico).

| dato | monete con dati | righe per anno |
|---|---|---|
| funding | 1182 | 1970: 1, 2020: 1757, 2021: 28711, 2022: 218918, 2023: 251998, 2024: 423562, 2025: 1094503, 2026: 1212979 |
| candele | 1180 | 2020: 516, 2021: 8791, 2022: 58414, 2023: 83202, 2024: 136666, 2025: 193686, 2026: 230417 |
| oi | 1180 | 2020: 450, 2021: 9599, 2022: 59828, 2023: 87242, 2024: 137762, 2025: 192769, 2026: 230717 |
| rapporto | 1145 | 2020: 450, 2021: 9574, 2022: 59828, 2023: 87242, 2024: 126550, 2025: 174014, 2026: 223764 |

Monete o dati non scaricati (errore dell'interfaccia o della rete): 10.
* funding ANTHROPICUSDT: retCode 10001: params error: Symbol Invalid
* candele ANTHROPICUSDT: retCode 10001: params error: Symbol Is Invalid
* oi ANTHROPICUSDT: retCode 10001: params error: Symbol Is Invalid
* oi DATAOLD01USDT: retCode 10001: params error: Symbol Is Invalid
* oi LITENTRYUSDT: retCode 10001: params error: Symbol Is Invalid
* oi MONPROUSDT: retCode 10001: params error: Symbol Is Invalid
* rapporto ANTHROPICUSDT: retCode 10001: params error: symbol not support
* rapporto DATAOLD01USDT: retCode 10001: params error: symbol not support
* rapporto LITENTRYUSDT: retCode 10001: params error: symbol not support
* rapporto MONPROUSDT: retCode 10001: params error: symbol not support
