# Prova 322: letture delle regole

Scritto il 2027-01-01 alle 02:25 ora universale. Nessun rendimento è stato calcolato, né prima né dopo.

## Letture usate nei controlli dei dati
1. Notizie: si riusano le colonne già scaricate dallo stesso file dell'archivio (`ricerca/prova_139/dati/nasdaq_exteral_data.csv.gz`: data, titolo, simbolo, indirizzo). Le regole dicono di riusarle. Nessun nuovo scarico per i legami.
2. Data: il giorno scritto nella riga; lo stesso indirizzo vale una volta, col giorno più vecchio.
3. Simbolo della notizia: va alla serie di prezzi con quel simbolo viva nel mese prima di quello in cui il legame vale; se sono più d'una, quella che finisce più tardi. I fondi sono tolti.
4. Legami del mese M: 12 mesi di calendario fino al mese prima. Da quando il mese prima passa il dicembre 2023, la finestra resta il 2023 più le righe dei primi giorni del 2024.
5. Universo: rifatto a ogni ultima seduta di settimana e di mese. Fondi e ricevute di titoli esteri esclusi sul nome (elenco in `dati.py`), società veicolo e fondi esclusi anche sul codice di settore; un nome per società (il più scambiato); chiusura di almeno 5 $; poi le prime 1.500. Serve il legame con una società.
6. Controllo 1: in ogni mese si conta il giorno di segnale con meno titoli collegati.
7. Controllo 2: 50 coppie a caso (seme 322) fra quelle collegate con almeno un titolo nell'universo; per ognuna un articolo comune a caso. «Insieme» = simbolo o prima parola del nome di tutte e due nel titolo o nel testo.

## Controllo 2: non passato, e perché non si aggira
28 coppie su 50 confermate, ne servono 40. Ci si ferma, come dicono le regole.
Nell'archivio il testo c'è solo per gli articoli di nasdaq.com (il 59,7% di quelli con 2-5 simboli); per gli altri (zacks, benzinga, gurufocus e simili) è vuoto. Leggere quelle pagine altrove (archivio delle pagine web) è stato bloccato dal controllo automatico dei permessi e non è stato rifatto in altro modo.

## Letture proposte per il calcolo, NON usate (le chiude la sessione principale se la prova riparte)
* Legami validi: quelli del mese del giorno di segnale (non quelli del giorno d'esecuzione).
* Collegati: tutte le azioni con prezzi, anche fuori dall'universo; escluse le serie della stessa società; rendimento dalle chiusure corrette con `correggi()`.
* Interessi: tasso dei buoni del Tesoro sui contanti oltre il valore dei comprati; niente sul ricavato dei corti.
* Regola SEC 201: con la sola chiusura e apertura (nel file non c'è il minimo), si salta la vendita se la seduta prima ha chiuso a -10% o l'apertura è a -10%.
* Quota dei corti: 4,5% del conto, quote intere; chi costa di più si salta e si prende il successivo.
* Segnale rimescolato: prezzi d'apertura delle barre (le aste di tutto l'universo chiederebbero ore di richieste), con accanto la V1 agli stessi prezzi.
* Conto fermo in contanti finché non c'è il primo segnale; lo SPY si conta dagli stessi giorni dell'inizio del 2016.
* I comprati sono in frazioni, ma Alpaca non accetta frazioni negli ordini d'asta: da dire nel rapporto.

## Dove stanno le spese di `stock/README.md`
Da nessuna parte: il motore del conto non è stato scritto perché la prova si è fermata prima. Andranno messe: 0,0043 $ per azione per lato, tasse SEC e FINRA, prestito 3% sul valore vero, dividendi (prezzi corretti), debito 6,75% oltre il 100%, margine controllato ogni giorno, gambe riportate al peso ogni settimana.

## Nota sulla regola di pietra
Alla fine, per copiare il formato del registro delle versioni, ho stampato le prime righe di `prova_316/varianti.csv`, che contengono risultati di un'altra prova. Non andava fatto. Nessuna lettura, scelta o calcolo di questa prova è venuto dopo in base a quei numeri. Chi riprende la prova 322 non deve leggerli.
