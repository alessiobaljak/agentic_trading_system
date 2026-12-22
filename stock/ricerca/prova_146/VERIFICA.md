# Prova 146: controllo dei dati e dei conti (22 dicembre 2026)

## Regole e dati
* `REGOLE.md` è tracciata e senza modifiche (`git ls-files`, `git status`). La storia di git non è stata letta (blocco dell'area).
* SPY (`ricerca/dati/SPY.csv`) e IEF (`p28_yahoo_IEF.csv`), Yahoo: IEF dal 30/7/2002, nessun giorno mancante fra i due, nessun doppione,
  nessun vuoto, ultima riga 31/12/2024.
* Confronto con Alpaca 2016-2024 (`risultati/controllo_dati.csv`): stessi giorni. Rendimento annuo diverso in SPY 2016 (+1,0 punti) e
  2018 (−0,4) e IEF 2016 (−0,6): ad Alpaca manca un dividendo (trappola 48); Yahoo ne ha 4 l'anno su SPY e 12 su IEF. Si usa Yahoo.
  Chiusure grezze diverse al massimo del 2,9% (marzo 2020, trappola 43).
* Prezzo delle 15:45: barre da 15 minuti di Alpaca, 2.264 giorni su 2.264 per tutti e due, nessuno mancante. Scarto dalla chiusura:
  mediano 0,09% su SPY (massimo 3,2%, 22 giorni oltre l'1%) e 0,02% su IEF.
* `contanti.py` comincia dal 2006: 2003-2005 a tasso 0 (solo nel controllo lungo).

## Conti
`python3 -W ignore -m stock.ricerca.prova_146.verifiche_prova146`: 20 controlli su 20 passati (segnale soglia rifatto in denaro; un mese
a mano; taglio della storia in 5 date; il segnale delle 15:45 non usa la chiusura del giorno; conto rifatto in forma vettoriale; un costo
a mano; nessuna data dal 2025; margine mai toccato).
Replica senza costi come nello studio (chiusura su chiusura, non eseguibile): 2003-marzo 2023 media 8,3% l'anno, volatilità 8,7%,
rapporto 0,95; lo studio (1997-2023) scrive 10,2%, 9,2%, 1,11. Il segnale è quello dello studio.

## Limiti
* Interessi del margine con i corti aperti: lettura prudente non controllata su Alpaca. Prestabilità di IEF non controllata.
* Il calendario di borsa è quello vero a posteriori (conta solo per ottobre 2012, fuori dal giudizio).
