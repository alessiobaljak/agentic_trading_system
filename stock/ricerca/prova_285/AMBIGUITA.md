# Prova 285: letture scelte prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 06:14 UTC (ora dell'orologio della macchina), prima di ogni calcolo di rendimento. Fonte del testo: `REGOLE.md` (congelato, non modificato).
Le regole non citano rendimenti di altre prove né del 2025-2026 da usare qui. Contengono una stima dichiarata «non misurata» e un numero preso da uno studio esterno.

## Eventi e depositi
1. Evento = prima comunicazione con voce 5.06 di ogni società in `eventi_506.csv`. «Scrive trust account» = la ricerca a testo intero della SEC trova «trust account» nel modulo o
   in un suo allegato di quello stesso deposito (stesso giorno di deposito, stessa società, voce 5.06).
2. Momento del deposito = ora di accettazione della SEC in ora di New York. Se è prima delle 16 di una seduta, quella seduta è la «seduta del deposito» (g0); se è dalle 16 in poi,
   o in un giorno senza borsa, g0 è la seduta dopo. Quarta seduta dopo = g4; entrata all'apertura di g5; le «5 sedute dal deposito» sono g0-g4.
3. Simbolo: in ordine, simbolo scritto nel modulo; simbolo dei moduli degli amministratori (3, 4, 5) depositati nei giorni attorno (da 5 giorni prima a 120 dopo); legame comune
   delle serie; simbolo di oggi della SEC. Si prende il primo che ha barre in g4. Warrant, unità e diritti si scartano. Due eventi sulla stessa serie contano una volta.

## Prezzi e filtri
4. Barre di Alpaca (`asof` = fine del mese dell'evento più 7 giorni), barre a volume zero buttate. Prezzo vero = chiusura non corretta di g4, da 5 $. Dollari scambiati = prezzo
   medio pesato della barra per volume, mediana su g0-g4 (un giorno senza barra conta zero), da 1 milione. Chi non ha la barra di g5 non entra (ordine non eseguito).
5. «Senza prezzi» (soglia 1 su 4): eventi con «trust account» per i quali nessun simbolo ha barre in g4.
6. Una serie con più di 20 sedute di buco si considera uscita dalla borsa all'ultimo prezzo prima del buco (dopo può esserci un'altra società).
7. Rendimenti dai prezzi corretti di Alpaca (`all`, contengono i dividendi: chi è venduto li paga); `correggi()` per gli scorpori; raggruppamenti e frazionamenti controllati con
   l'elenco delle operazioni societarie di Alpaca: se la serie corretta salta del rapporto, il salto si toglie.

## Operazioni
8. Numero di azioni deciso prima dell'apertura: intero sotto il 3% del conto alla chiusura precedente diviso il prezzo vero della chiusura precedente. Se è zero, l'operazione non si apre
   e si conta. Tetto 40%: valore dei corti alla chiusura precedente più i nuovi già scelti; chi non entra per intero si salta per sempre.
9. «Tenuta 252 sedute»: l'entrata è la seduta 1, si ricompra in chiusura alla seduta 252 (V2: 126). A fine 2024 le posizioni aperte restano valutate alla chiusura del 31/12/2024.
10. Entrata e uscita a fine tenuta sono in asta (prezzo dell'asta ufficiale; dove manca, apertura o chiusura della barra, e si conta). Il rientro al 3% sopra il 6% è in asta di
    chiusura della seduta dopo. Uscita per abbandono della borsa: ultima chiusura, con 0,05% di scarto (non è un'asta); offerta in contanti: il prezzo dell'elenco delle operazioni.
    Chiusura forzata di margine: chiusura del giorno con 0,05%.
11. V3 (2% per titolo): la soglia del rientro resta il doppio del peso (4%) e si torna al 2%.
12. SPY: 100% del conto, riportato al 100% a ogni chiusura, quote frazionabili, prezzo corretto di Yahoo (rendimento totale). IWM: quote frazionabili, Yahoo corretto; si porta al
    valore dei corti all'apertura nei giorni di entrata, in chiusura nei giorni di uscita, di rientro e l'ultima seduta del mese.

## Dove sta ogni costo di `stock/README.md`
| Costo | Valore | Dove nel calcolo (`conto.py`) |
|---|---|---|
| Commissione Alpaca | 0 | nessuna voce |
| Tassa SEC sulle vendite | 20,60 $ per milione | `tasse()`: vendite allo scoperto, vendite di SPY e IWM |
| Tassa FINRA sulle vendite | 0,000166 $ per azione, al massimo 8,30 $ a ordine | `tasse()` |
| Aste | 0,0043 $ per azione per lato | `eseguito()`, ordini in asta sui titoli |
| Scarto fuori asta | 0,05% titoli, 0,02% SPY e IWM | uscite e chiusure non in asta; ogni scambio di SPY e IWM |
| Prestito | 3% e 20% (criterio), 0% e 50% accanto, su 360 giorni di calendario | ogni giorno sul valore dei corti della chiusura precedente |
| Debito | 6,75% su 360 giorni, sui lunghi (SPY+IWM) oltre il 100% del conto; il ricavato dei corti non lo riduce e non rende interessi | ogni giorno |
| Dividendi | pagati dai corti, incassati da SPY e IWM | dentro i prezzi corretti |
| Margine | corti: sotto 5 $ il più alto fra 2,50 $ e 100%; da 5 $ il più alto fra 5 $ e 30%; SPY e IWM 30% | controllo a ogni chiusura, chiusura forzata |
| Operazioni volontarie (100 $) | non si applica: un corto non aderisce a offerte | nessuna voce |

## Lettura
13. Probabilità 1 = `probabilita_di_battere_lo_spy` dell'esame; probabilità 2 = quella con lo sconto per 3 versioni sulla serie differenza strategia meno SPY. Lo stesso nell'esame intero
    (`giudizio.py` sulla strategia). «Un anno in perdita» = rendimento della strategia oltre gli interessi sui contanti, non oltre lo SPY.
## Aggiunte del 31 dicembre 2026, 07:21 UTC (dopo i controlli dei dati, prima di ogni rendimento)
15. **Correzione unica.** Nel primo giro di 20 casi a caso gli errori di dato sono stati 0. Un controllo in più sui nomi (tutti gli eventi che passano) ha trovato due società
    sbagliate: `BTHC X INC` legata a SBLK e `Kaixin Holdings` legata ad ATHM. Causa: la forma «(NASDAQ: XYZ)» nel testo del modulo, usata nelle biografie degli amministratori
    per altre società. Regola generale: quella forma non vale più come simbolo. Cambia 3 eventi (SBLK, ATHM e BVXV che non passava). La soglia delle regole (più di 2 su 20) non
    era scattata: la correzione è una scelta del ricercatore, è l'unica e non se ne fanno altre. Poi ricontrollati 20 casi nuovi: 0 errori.
16. I criteri 2 e 4 si leggono sul conto comune (prestito 3%); al 20% si riportano accanto. Il criterio 3 («il criterio 1 passa») vuole tutti e due i prestiti, 3% e 20%.
17. Segnale rimescolato: per ogni operazione vera, stesso giorno di entrata, stesso giorno di uscita e stesso peso; titolo a caso fra le serie di `barre_complete` con una società legata che
    non è fra quelle del 5.06, fondi esclusi per nome, prezzo da 5 $ e dollari della vigilia fra 1 e 50 milioni. Se il titolo a caso esce prima, ultimo prezzo vero.
    Il tetto del 40% non si riapplica (le operazioni sono quelle vere); rientro al 3% e margine valgono. Titoli a caso in apertura e chiusura della barra, senza scarto, con
    0,0043 $. Seme 285, 100 giri.
