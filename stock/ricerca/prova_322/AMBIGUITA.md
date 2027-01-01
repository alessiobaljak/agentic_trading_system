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

## Ripresa: letture chiuse il 2027-01-01 02:37 ora universale, prima di ogni rendimento

Controlli rifatti sui soli articoli di nasdaq.com (Nota della sessione): controllo 1 passa (minimo 680 titoli, gennaio 2016), controllo 2 passa (45 coppie su 50, seme 3222), controllo 3: dei 928 titoli dell'universo poi usciti solo 67 hanno collegati (prima 534).

1. Valgono le letture proposte sopra, come chiuse dalla Nota; anche i comprati sono a quote intere.
2. Quantita' decisa alla chiusura del segnale: quote intere = 4,5% del conto di quella chiusura / prezzo grezzo di quella chiusura. Chi costa di piu' si salta e si prende il successivo; chi e' gia' dentro e costa di piu' esce.
3. Regola SEC 201: calo della seduta del segnale di almeno 10% -> la vendita nuova si salta e si prende il successivo; apertura a -10% -> la vendita (nuova o aumento) non si fa e il posto resta vuoto.
4. Prezzo d'esecuzione: asta d'apertura di Alpaca, solo se torna con la serie (entro 5% in apertura e, se c'e', in chiusura); altrimenti l'apertura della barra, contata. Senza prezzo il giorno d'esecuzione: chi e' dentro esce all'ultima chiusura, chi e' nuovo non entra.
5. V3: decide e riporta al peso una volta al mese (ultima seduta del mese, esecuzione la prima del mese dopo).
6. V2: settore = prime due cifre del codice dell'ultimo bilancio depositato prima dell'inizio del mese; coppia con un settore ignoto esclusa.
7. Serie della stessa societa': stesso numero della SEC a fine mese del legame.
8. Interessi: lo stesso tasso dell'esame (`contanti.py`, per seduta) sui contanti oltre il valore dei comprati.
9. Rimescolato: ogni mese una permutazione a caso fra i titoli che hanno collegati (seme 322), la stessa per tutte le settimane del mese; tolti il titolo stesso e le serie della sua societa'.
10. Le due probabilita': (a) quella di `esame` di battere lo Sharpe dello SPY; (b) `esame` sulla serie differenza (conto meno SPY) con gli Sharpe delle tre serie differenza, 3 versioni. La «probabilita' da 0,80» del punto 3 e' quella della serie del conto con lo sconto.
11. Fine periodo: le posizioni aperte si valutano alla chiusura del 31/12/2024, senza spese d'uscita.
12. "Titoli oggi non facili da prestare": quelli senza il segno in `titoli_alpaca.csv`, comprese le societa' uscite che non sono nell'elenco.

## Dove sta ogni spesa di `stock/README.md` (in `motore.py`)
| Voce | Dove |
|---|---|
| Commissione 0 | nessuna voce |
| 0,0043 $ per azione per lato (aste) e registro scambi 0,000003 $ | `paga()` |
| Tassa SEC 20,60 $ per milione e tassa FINRA 0,000166 $ per azione (max 8,30) sulle vendite | `paga()` |
| Scarto in asta 0 | prezzo d'asta |
| Prestito 3% sul valore vero dei corti, per i giorni di calendario | `simula()`, `prestito` |
| Dividendi (incassati e pagati) | prezzi corretti `o_a`, `c_a` piu' `correggi()` |
| Debito 6,75% (360 giorni) sui comprati oltre il 100%; il ricavato dei corti non lo riduce | `simula()`, `debito` |
| Margine minimo e chiusura forzata | `simula()`, ogni chiusura |
| Tetto 200%: gambe riportate al peso (V1, V2 ogni settimana; V3 ogni mese) | `simula()`; i giorni sopra il 200% si contano |
| Adesioni volontarie 100 $ | non si aderisce a niente |
