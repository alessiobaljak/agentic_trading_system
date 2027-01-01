# Prova 332: letture delle regole e controlli fermati (1° gennaio 2027, ora universale)

Nessun rendimento è stato calcolato, né della strategia né del rimescolato.

## Perché mi sono fermato (08:43)
Il primo controllo delle regole non passa.
1. Nelle cedole di Alpaca la data di registrazione (e quella di pagamento) manca su 75.388 righe su 75.398 del 2016-2018, sul 92% del 2019, sul 7% del 2020; completa dal 2021. Controllato anche con una richiesta a parte sui campi grezzi (KO, IBM, JNJ: il campo non c'è).
2. Le cedole di Alpaca cominciano il 4 gennaio 2016. La regola «almeno 3 cedole pagate nei 400 giorni precedenti» non si può quindi applicare per gran parte del 2016: i casi di V1 del 2016 sono 83, sotto i 100 scritti nelle regole.

Decidere se e come sostituire questi dati cambia la regola: lo deve fare la sessione principale, per iscritto.

## Letture fatte per contare i casi (08:10-08:43), da confermare prima di un rendimento
* Società americana: ha depositato un 10-K negli ultimi 730 giorni prima della decisione (indice trimestrale della SEC usato dalla prova 250, solo dati).
* Settore: codice 6798 (immobiliari quotate) fuori; fuori anche 6792 (fondi di diritti estrattivi: non sono azioni di società). Il codice è quello del 10-K noto a quel giorno.
* Società di persone: nel nome SEC «LP», «L.P.», «Limited Partnership». Manca ancora il controllo delle «Partners» senza sigla (come nella prova 296).
* Società di credito alle imprese: **ripiego**, solo l'elenco SEC del 2024 (176 società; gli anni prima non sono a quell'indirizzo). Per i rendimenti servono i moduli N-54A e N-54C degli indici trimestrali.
* Fondi e titoli non ordinari: anche per nome (elenco di Alpaca di oggi). Titoli di prova della borsa tolti.
* Cedole: estere, straordinarie e a importo zero fuori. **Ripiego solo per il conto**: «3 cedole nei 400 giorni» contate sulla data di stacco.
* X = giorno di stacco; decisione alla chiusura di X-6 (sei sedute prima).
* Mancate consegne: saldo totale del file diviso per i giorni di regolamento del file (giorni senza riga = zero). Prima metà del mese m usabile dal 1° di m+1, seconda metà dal 16 di m+1. File ridotti già scaricati dalla prova 280 (2016 - novembre 2024, 214 file) più i due di dicembre 2015 scaricati ora.
* Legame con le serie: codice SEC del titolo (CUSIP) legato alla serie col prezzo scritto nel file (entro 0,5%), rifatto su `barre_tutte.parquet`.
* Azioni scambiate: dollari scambiati diviso chiusura grezza, media a 20 sedute. I frazionamenti fra il file e la decisione non sono ancora corretti.
* «10% più alto»: rango percentuale sopra 0,9 fra tutte le serie dell'universo di quel giorno, e difficoltà sopra zero.

## Da chiudere insieme
* V2 compra a X-10: il preavviso di 10 giorni di calendario non garantisce che X si conosca già lì (la data di annuncio non è nei dati). Proposta: eseguirla come scritta e dirlo accanto.
* Stacchi di inizio 2025 con acquisto a fine 2024: fuori (nessun dato del 2025).

## Dove staranno i costi (non ancora scritto il conto)
0,05% per lato sui titoli, 0,02% su IWM, 0,0043 $ per azione, tassa SEC 20,60 $ per milione e FINRA sulle vendite, registro scambi 0,000003 $, prestito IWM 3% (accanto zero e 15%), cedole IWM pagate, interessi sui contanti con `contanti.py`, debito 6,75% solo oltre il 100% di comprato (qui al massimo 95%), margine 25% comprato e 30% venduto, vendita IWM saltata nei giorni della regola 201, comprato più venduto sotto il 200%.

## Seconda parte: dopo la «Nota della sessione», prima di ogni rendimento (scritta il 1° gennaio 2027)
La nota chiude le tre domande. Letture ancora da fissare:
* Inizio: il giorno della prima entrata possibile di V1, 24 maggio 2016, per le tre versioni, i controlli e lo SPY (che quel giorno vale zero: si compra alla stessa chiusura). La V2 avrebbe potuto entrare dal 17 maggio: quei pochi casi restano fuori.
* Frazionamento: rapporto corretto / non corretto (dopo `correggi()`) all'inizio del periodo del file confrontato con quello del giorno di decisione.
* Società di credito: elenco SEC 2024 più i nomi scritti in `casi.py` (`CREDITO`).
* Società americana = deposita il 10-K (come scritto sopra). Restano così alcune società con sede fuori (per esempio Canadian Pacific, Genpact).
* Legami controllati a mano (punto 6): 30 su 30 giusti, prezzi e nomi (`controllo_legami.csv`).
* Dimensione: 9,5% del conto alla chiusura prima. Precedenza alla difficoltà più alta; una posizione per società (numero SEC).
* Prezzo: asta di chiusura; se manca o è lontana oltre il 10% dalla barra, la chiusura non corretta (si conta).
* Cedole diverse da quella del caso con stacco dentro la tenuta: incassate. Frazionamenti dentro la tenuta: quote moltiplicate.
* Contanti = conto meno titoli comprati (il ricavato di IWM non rende e non riduce il debito), al tasso di `contanti.py`. Prestito IWM 3% su 360 giorni di calendario.
* IWM: quote intere arrotondate alla più vicina; se IWM perde il 10% o più in una seduta, quel giorno e il seguente non si vende altro.
* Rimescolato: ogni giorno tante entrate quante ne ha fatte V1 quel giorno, pescate a caso (seme 332) fra tutte le cedole dell'universo che entrano quel giorno.
* Metà con meno mancate consegne: rango fino a 0,5, stessa precedenza di V1. Immobiliari e credito: difficoltà almeno pari alla soglia del 10% delle azioni di quel giorno.
