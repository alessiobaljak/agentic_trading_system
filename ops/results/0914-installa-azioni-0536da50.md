# 0914-installa-azioni-0536da50.req

_eseguito: 2026-12-31 14:31 UTC_

**richiesta:** `installa-azioni`
**eseguito:** `.venv/bin/python -m scripts.installa_azioni`
**esito:** codice 0 in 59.3s

```
Versione 0536da505b45 per il secondo demo: sul secondo demo si spengono paura a breve, borsa agitata e titoli di Stato a fine mese; le feste restano accese («Ok solo queste 4»)
Ordinata da sessione principale crypto, custode, per la sessione delle azioni, rapporto stock/revisioni/2026-12-31-demo2-chiusura-50-96.md
== stock/demo2/macchina/installa_demo2.sh: codice 0
Ultimo giro: sulla macchina 2026-12-30, nel repository 2026-12-22.
controllo del codice nuovo: bene (Python 3.12.3, numpy 2.5.3, pandas 2.2.3)

Installata la versione 0536da505. Il timer non l'ho toccato.
1. Prova (nessun ordine):  sudo systemctl start trading-stock-demo2-prova.service; journalctl -u trading-stock-demo2-prova -n 25 --no-pager
   deve finire con «PROVA, TUTTO A POSTO». Se dice «PROVA, PROBLEMI», copia la riga alla sessione e non accendere.
2. Accensione:             sudo systemctl enable --now trading-stock-demo2.timer
Ferma gli ordini:          sudo touch /var/lib/trading-stock-demo2/FERMO        (si riparte con: sudo rm /var/lib/trading-stock-demo2/FERMO)
Spegnimento:               sudo systemctl disable --now trading-stock-demo2.timer
Starting trading-stock-demo2-prova.service - Azioni: prova a secco del secondo conto demo (nessun ordine)...
versione 0536da505, installata il 2026-12-31
PROVA giro per la chiusura del 2026-12-31 (ora 09:31 New York, 388 minuti alla chiusura)
conto 99,846.29 USD, contante 40,144.10, potere d'acquisto della notte 139,990.39, leva 2, posizioni {'SPY': 54.801, 'IEF': 220.1953}, prezzi SPY 728.14, IEF 89.91
  20-vigilia (SPY): peso 1, parte 9,956.42, quote volute 27.3476
  50-VIX9D (SPY): peso 0, parte 9,956.42, quote volute 0.0000
  56-incertezza (SPY): peso 0, parte 10,095.14, quote volute 0.0000
  88-IEF-fine-mese (IEF): peso 0, parte 9,821.59, quote volute 0.0000
  96-volatilità (SPY): peso 0, parte 10,000.00, quote volute 0.0000
SPY: voluta 27.3475, ordine che manderebbe: sell 27.4535 a mercato «day» - prova: nessun ordine (lo rifiuterebbe: mancano 388.2 minuti alla chiusura (serve fra 5 e 30))
IEF: voluta 0, ordine che manderebbe: sell 220.1953 a mercato «day» - prova: nessun ordine (lo rifiuterebbe: mancano 388.2 minuti alla chiusura (serve fra 5 e 30))
  - 20: dentro la finestra 2026-12-18 -> 2027-01-04 (la regola entrava il 2026-12-17, prima della partenza: entrata alla prima chiusura possibile)
  - 50: chiusa dal proprietario il 2026-12-31, peso 0
  - 56: chiusa dal proprietario il 2026-12-23, peso 0
  - 88: chiusa dal proprietario il 2026-12-31, peso 0
  - 96: chiusa dal proprietario il 2026-12-31, peso 0
  - prestito virtuale: 5.62 $ di interessi per 1 giorni (debito del gruppo 29,960.50 $, 6.75% su 360): 20 1.87, 50 1.87, 88 1.87
PROVA, TUTTO A POSTO
trading-stock-demo2-prova.service: Deactivated successfully.
Finished trading-stock-demo2-prova.service - Azioni: prova a secco del secondo conto demo (nessun ordine).
trading-stock-demo2-prova.service: Consumed 3.876s CPU time.
NEXT                            LEFT LAST                             PASSED UNIT                      ACTIVATES
Thu 2026-12-31 14:35:14 UTC 3min 24s Thu 2026-12-31 14:30:47 UTC 1min 1s ago trading-stock.timer       trading-stock.service
Thu 2026-12-31 17:33:00 UTC  3h 1min Wed 2026-12-30 20:43:01 UTC     17h ago trading-stock-demo2.timer trading-stock-demo2.service

2 timers listed.
Pass --all to see loaded but inactive timers, too.
INSTALLATA la versione 0536da505b45
```
