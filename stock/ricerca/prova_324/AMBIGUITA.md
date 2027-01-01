# Prova 324: ambiguità chiuse prima di ogni rendimento

## 1 gennaio 2027, ore 02:27 UTC (nessun rendimento calcolato)
1. Ritmo verso la SEC: le regole dicono 1 richiesta ogni 2 secondi, l'incarico (successivo, che tiene conto degli altri agenti) al massimo una al secondo. Si usa una ogni 1,1 secondi.
2. Ricerca a testo: oltre alla frase «will not receive any proceeds» si cerca anche «will not receive any of the proceeds» (la regola 2 le accetta tutte e due; la ricerca serve solo a trovare i candidati). Anni di deposito 2015-2024, numeri di fascicolo 333-.
3. Società con prezzi: solo quelle legate a una serie in `legame_tutte.parquet` (senza prezzi non c'è prova). Serie a volume zero buttate; scorpori sbagliati resi neutri (`rettifiche_sbagliate.csv`).
4. Primo «EFFECT» = il primo di tutta la storia del fascicolo; primo deposito = il primo S-1/S-3 dello stesso fascicolo. Fascicoli che nascono come S-3ASR fuori.
5. Pubblicazione = `acceptanceDateTime` (ora universale) dell'avviso; entrata = prima seduta il cui inizio (09:30 di New York) è almeno 30 minuti dopo.
6. 126 sedute: barre della serie prima del giorno del primo deposito. Le serie che cominciano nella prima settimana del 2016 (inizio dei dati) contano come già quotate.
7. Più serie della stessa società (classi di azioni): si tiene la più scambiata.
8. Copertina: primi 8.000 caratteri di testo dell'ultimo S-1/S-3 (o correzione) depositato prima dell'EFFECT; se quel documento è solo un allegato (meno di 4.000 caratteri o senza la parola «prospectus») si va al precedente, al massimo tre indietro.
9. «Azioni ordinarie americane»: la copertina parla di «common stock» o «common shares» e non di «American Depositary»; fondi esclusi per nome e codice 6726; società veicolo = codice 6770 oppure copertina che dice «we are a blank check company».
10. Numero di azioni offerte: primo numero con le migliaia separate seguito da «shares» (anche «shares of ... common stock», «ordinary», «class A») nella copertina. Se non c'è, l'evento si scarta (vale per tutte le versioni, regola 3).
11. Azioni in circolazione: `azioni_frontespizio.parquet`, ultimo valore depositato prima della pubblicazione (non più vecchio di 400 giorni, almeno 1 milione); dove manca, la media delle azioni di `dati/conti/` accettata prima (regola del README). Se fra la data del numero e l'evento il rapporto prezzo grezzo/corretto cambia oltre il 20% (frazionamento), il numero si riporta alla nuova unità. Se manca del tutto l'evento esce da V1 e V3, resta in V2.
12. «Un evento per società ogni 63 sedute»: si conta sugli eventi che hanno passato i filtri 1-4 e 6 (prima della soglia del 10% delle versioni).
13. Tenuta: entrata all'apertura della seduta t, ricompra alla chiusura della seduta t+20 (t+63 per V3).
14. Aste: prezzi d'asta di Alpaca per entrata e uscita; se mancano, apertura e chiusura della barra (si conta quante volte). Nei 100 giri rimescolati si usano le barre.
15. Regola 201: la vendita si salta se nella seduta prima dell'entrata il minimo è almeno il 10% sotto la chiusura precedente (il blocco dura il giorno del calo e il seguente: conta solo la seduta prima). Minimi dalle barre giornaliere di Alpaca; nei giri rimescolati e nei ribilanciamenti si usano le chiusure.
16. Posti: stesso giorno, prima i più scambiati (mediana a 20 sedute).
17. Ogni fine settimana le due gambe tornano ai pesi (ogni titolo 4,5%, IWM = somma dei corti): vale anche la regola mensile del README. Con la regola 201 attiva non si aumenta il corto.
18. Doppio del prezzo: le regole dicono «nessuno stop», quindi non si ricompra. Margine del README: se il conto scende sotto il minimo si chiude tutto alla chiusura del giorno.
19. Titolo che smette di scambiare: ultimo prezzo (chiusura dell'ultima barra), senza penalità.
20. Rimescolato: 100 giri, seme 324; stessi giorni di entrata degli eventi veri, titoli a caso fra quelli dello stesso terzo per prezzo e dello stesso terzo per scambi quel giorno (universo: serie legate a una società, prezzo da 3 $, scambi da 1 milione), stesse quote e copertura.

## Dove sta ogni costo del README (`conto.py`)
* Commissioni 0; scarto 0,05% per lato sui titoli anche in asta e sulle quote dei ribilanciamenti, 0,02% sull'IWM (per prudenza anche quando si scambia in chiusura).
* Tassa SEC 20,60 $ per milione e FINRA 0,000166 $ per azione (max 8,30 $) su ogni vendita; 0,0043 $ per azione per lato sui titoli e sull'IWM: funzione `costi`.
* Prestito 3% l'anno sul valore vero dei corti, giorni di calendario su 360 (accanto 0% e 15%, e solo i facili di oggi).
* Dividendi: i rendimenti usano i prezzi corretti (chi è corto li paga); IWM con prezzi corretti.
* Interessi: buoni a 3 mesi sui contanti oltre il valore dell'IWM (il ricavato dei corti non frutta); debito 6,75% su 360 sui lunghi oltre il conto, non compensato dal ricavato.
* Margine: corti sotto 5 $ il più alto fra 2,50 $ a quota e 100%; da 5 $ il più alto fra 5 $ e 30%; IWM 30%; chiusura forzata alla chiusura. Tetto 200%: a pieno carico 180%.
* Quote intere per i corti (si contano le posizioni non apribili). Adesioni volontarie (100 $): non pertinenti.

## Controllo a mano delle 30 copertine, 2027-01-01 03:52 UTC (nessun rendimento calcolato)
Campione casuale (seme 324) fra le copertine che passano i filtri di testo. Rivendite non tipiche: Scilex (linea di capitale con YA II), Anavex (linea di capitale con Lincoln Park), Old API (distribuzione ai propri soci): 3.
Dubbie ma con una vera parte di rivendita: TriState e Medpace (registrazione mista, anche azioni nuove a scaffale). Al massimo 5 su 30: sotto il limite di 6, si va avanti (le regole non sono cambiate).
Errore di lettura del numero: 1 (Ondas, letta la riga delle azioni da certificati, 1,6 milioni, invece del totale 8,3 milioni). Enphase e Kraft: numero non leggibile, scartate.
