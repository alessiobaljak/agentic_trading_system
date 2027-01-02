# 0925-installa-azioni-268de705.req

_eseguito: 2027-01-02 16:45 UTC_

**richiesta:** `installa-azioni`
**eseguito:** `.venv/bin/python -m scripts.installa_azioni`
**esito:** codice 0 in 61.0s

```
Versione 268de7053024 per il secondo demo: sul secondo demo si spegne la strategia delle feste (20), in perdita nel 2022: al primo giro vende tutto lo SPY e non compra più niente («Fallo se queste perdono dal 2021 a oggi», il proprietario, chat, 2 gennaio 2027)
Ordinata da sessione principale delle azioni («trading stock»), rapporto stock/revisioni/2027-01-02-demo2-chiusura-20.md
== stock/demo2/macchina/installa_demo2.sh: codice 0
Ultimo giro: sulla macchina 2026-12-31, nel repository 2026-12-22.
controllo del codice nuovo: bene (Python 3.12.3, numpy 2.5.3, pandas 2.2.3)

Installata la versione 268de7053. Il timer non l'ho toccato.
1. Prova (nessun ordine):  sudo systemctl start trading-stock-demo2-prova.service; journalctl -u trading-stock-demo2-prova -n 25 --no-pager
   deve finire con «PROVA, TUTTO A POSTO». Se dice «PROVA, PROBLEMI», copia la riga alla sessione e non accendere.
2. Accensione:             sudo systemctl enable --now trading-stock-demo2.timer
Ferma gli ordini:          sudo touch /var/lib/trading-stock-demo2/FERMO        (si riparte con: sudo rm /var/lib/trading-stock-demo2/FERMO)
Spegnimento:               sudo systemctl disable --now trading-stock-demo2.timer
Starting trading-stock-demo2-prova.service - Azioni: prova a secco del secondo conto demo (nessun ordine)...
versione 268de7053, installata il 2027-01-02
PROVA giro per la chiusura del 2027-01-04 (ora 11:45 New York, 3134 minuti alla chiusura)
conto 99,529.49 USD, contante 79,886.09, potere d'acquisto della notte 179,415.58, leva 2, posizioni {'SPY': 27.1539, 'IEF': 0.0, 'BOXX': 0.0}, prezzi SPY 722.28, IEF 89.64, BOXX 119.69
  20-vigilia (SPY): peso 0, parte 9,788.69, quote volute 0.0000, soldi fermi: 0.0000 BOXX
  50-VIX9D (SPY): peso 0, parte 9,818.01, quote volute 0.0000
  56-incertezza (SPY): peso 0, parte 10,095.14, quote volute 0.0000
  88-IEF-fine-mese (IEF): peso 0, parte 9,775.35, quote volute 0.0000
  96-volatilità (SPY): peso 0, parte 10,000.00, quote volute 0.0000
SPY: voluta 0, ordine che manderebbe: sell 27.1539 a mercato «day» - prova: nessun ordine (lo rifiuterebbe: mercato chiuso; mancano 3134.3 minuti alla chiusura (serve fra 5 e 30); prezzo di SPY vecchio o senza ora (2026-12-31 21:24:43.231470803+00:00))
IEF: voluta 0, ordine che manderebbe: nessuno a mercato «day» - prova: nessun ordine (lo rifiuterebbe: mercato chiuso; mancano 3134.3 minuti alla chiusura (serve fra 5 e 30))
BOXX: voluta 0, ordine che manderebbe: nessuno a mercato «day» - prova: nessun ordine (lo rifiuterebbe: mercato chiuso; mancano 3134.3 minuti alla chiusura (serve fra 5 e 30))
  - 20: chiusa dal proprietario il 2027-01-02, peso 0
  - 50: chiusa dal proprietario il 2026-12-31, peso 0
  - 56: chiusa dal proprietario il 2026-12-23, peso 0
  - 88: chiusa dal proprietario il 2026-12-31, peso 0
  - 96: chiusa dal proprietario il 2026-12-31, peso 0
  - prestito virtuale: 7.36 $ di interessi per 4 giorni (debito del gruppo 9,816.66 $, 6.75% su 360): 20 7.36
PROVA, TUTTO A POSTO
trading-stock-demo2-prova.service: Deactivated successfully.
Finished trading-stock-demo2-prova.service - Azioni: prova a secco del secondo conto demo (nessun ordine).
trading-stock-demo2-prova.service: Consumed 3.743s CPU time.
NEXT                            LEFT LAST                         PASSED UNIT                      ACTIVATES
Sat 2027-01-02 16:50:15 UTC 4min 30s Sat 2027-01-02 16:45:16 UTC 28s ago trading-stock.timer       trading-stock.service
Mon 2027-01-04 17:33:00 UTC   2 days Fri 2027-01-01 20:43:01 UTC 20h ago trading-stock-demo2.timer trading-stock-demo2.service

2 timers listed.
Pass --all to see loaded but inactive timers, too.
INSTALLATA la versione 268de7053024
```
