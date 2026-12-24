# Prova 160: vendere opzioni sullo SPY che scadono in giornata. Non passa, famiglia chiusa (24/12/2026)
Prezzi veri al minuto delle opzioni (Alpaca), 10.000 $, rischio massimo 10% per operazione. File: `risultati/tabella_SPY_*.csv`, `serie_SPY_*.csv`.

| | 2024 (11 mesi) | 2025-2026 (aperto il 24/12) |
|---|---|---|
| Versioni in guadagno, su 216 (scarto 0,01 $) | 40 | 6 |
| Mediana della griglia, $ al giorno | −4,29 | −6,92 |
| V0 (condor 10:30, stop 2 volte, presa a metà) | −12,0 $ al giorno, 72,5% giorni buoni | −11,5 $, 71,9% |
| V1 (call vendute 9:45, distanza 1,3, senza stop) | +4,4 $, 86,2% | −3,8 $, 86,2% (2025 +1.885, 2026 −3.741) |
| Versioni in guadagno con scarto 0,02 $ | 0 | 0 |

**Cosa abbiamo capito.** I giorni buoni si comprano: put vendute alle 10:30, distanza 1,3, presa a metà premio, senza stop danno il **92,1% di giorni in guadagno** nel 2025-2026 e **perdono 4.236 $**. Lo stop peggiora (media −5,6 $ con stop a 2 volte
contro −3,2 $ senza, 2024), la presa di profitto peggiora (−7,9 contro −1,3 $). Il premio di queste opzioni è quasi giusto: restano le spese. Controllo di lunga durata con prezzi calcolati (`lunga_durata.py`, 2016-2024): V1 90% di giorni
buoni, +1,6 $ al giorno con t 0,74, 2018 −1.420 $, 2022 −3.495 $; V0 perde ogni anno.
**Limiti**: niente quote storiche, scarto supposto; undici mesi di sviluppo.
