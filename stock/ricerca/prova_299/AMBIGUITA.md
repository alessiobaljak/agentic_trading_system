# Prova 299: letture chiuse prima di ogni rendimento

Chiuse il 31 dicembre 2026 alle 14:40 (ora UTC della macchina), dopo il solo conteggio degli eventi (`casi.py`). Nessun rendimento della strategia visto.

## Eventi e universo
1. **Evento** = l'attraversamento (chiusura non corretta sotto 5 $ al giorno t, tutte le 120 barre prima della serie a 5 $ o più). La regola «nessun altro evento nelle 250 sedute prima» conta gli attraversamenti (dopo aver tolto frazionamenti e
   fondi), anche quelli con pochi scambi. 120 e 60 «prima» sono barre della serie; 250 sono sedute di borsa.
2. **Frazionamento**: escluso se Alpaca registra un frazionamento (o dividendo in azioni) con più azioni nuove che vecchie, data fra la barra prima e t, e prezzo per il rapporto di nuovo a 5 $ o più. Il simbolo si segue nei cambi di nome
   (anche dopo il 2024: solo il nome, nessun prezzo).
3. Un passaggio sotto 5 $ dovuto a un **dividendo straordinario o a uno scorporo** resta un evento (le regole escludono solo i frazionamenti).
4. **Azioni**: si tengono anche le azioni estere quotate tramite ricevute e le quote delle società di persone; fuori fondi, fondi chiusi, società veicolo, azioni privilegiate, obbligazioni, diritti (nome di Alpaca, settore e moduli della SEC).
   Le serie senza nome e senza società (quasi tutte estere o uscite dalla borsa) restano dentro.
5. Lo stesso giorno con gli stessi due prezzi = nome vecchio e nuovo: conta una volta.

## Conto
6. Partenza alla chiusura della seduta numero 121 del 2016 (prima in cui un evento è possibile), uguale per tutte le versioni e per lo SPY (`ricerca/dati/SPY.csv`, prezzo con dividendi).
7. Entrata alla chiusura della seduta t+n; uscita h sedute dopo l'entrata. Le uscite del giorno liberano il posto prima delle entrate. Posto pieno = segnale perso. Priorità: valore scambiato mediano a t.
8. Quota: 7% del valore del conto alla chiusura, **quote intere** anche sui lunghi (Alpaca non ammette frazioni negli ordini d'asta).
9. IWM: nei soli giorni con entrate o uscite, quote = valore dei lunghi diviso il prezzo non corretto, arrotondato. Spese solo sulle quote che cambiano. Fra un aggiornamento e l'altro paga i dividendi.
10. Se il giorno dell'uscita non c'è la barra ma la serie continua: si vende alla prima barra dopo. Se non ne ha più (ultima barra prima del 20/12/2024): al giorno di uscita previsto, ultima chiusura.
11. **Accordo di acquisto**: la società è la parte comprata in una fusione registrata da Alpaca, oppure la SEC ha per lei un modulo di offerta o di fusione (DEFM14A, PREM14A, DEFM14C, SC 14D9, SC TO-T) nei 365 giorni prima
    dell'ultima barra. Altrimenti altro 30% di perdita.
12. Posizioni ancora aperte il 31/12/2024: valutate all'ultima chiusura.
13. **Margine**: ogni giorno il conto deve coprire lunghi sotto 5 $ al 100%, lunghi da 5 $ al 25%, IWM venduto al 30%; se no si chiude il lungo più grande.
14. **Raggruppamenti** nella tenuta: se il prezzo corretto salta del rapporto del raggruppamento (non applicato), il salto si annulla.

## Lettura
15. Segnale rimescolato: stessi giorni t dei segnali veri, serie a caso (diverse nello stesso giorno) fra le azioni con 60 barre prima, mediana di almeno 2 milioni e chiusura non corretta fra 5 e 15 $. Seme 299.
16. Le due probabilità: Sharpe oltre i contanti sopra quello dello SPY, e serie differenza (strategia meno SPY) con lo sconto per 3 versioni.
17. Scarto 0,05%: su ogni compravendita, IWM compreso; solo informazione. Soglie 7 e 10 $: stesse regole con la soglia al posto di 5.

## Dove sta ogni costo di `stock/README.md` (`motore.py`)
| costo | dove |
|---|---|
| Commissione 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | `spese_vendita`, vendite dei lunghi e IWM venduto |
| Tassa FINRA 0,000166 $ per azione, max 8,30 $ per ordine | `spese_vendita` |
| Asta 0,0043 $ per azione per lato | `ASTA`, ogni compravendita (azioni di quel giorno, al prezzo non corretto) |
| Scarto 0 nelle aste; accanto 0,05% per lato | parametro `scarto` |
| Prestito IWM 3% l'anno | `PRESTITO`, sul valore del corto del giorno prima, giorni di calendario / 360 |
| Dividendi (incassati sui lunghi, pagati sul corto) | prezzi corretti «all» (lunghi e IWM) |
| Debito 6,75% oltre il 100%, senza compenso dal corto | `DEBITO` (con lunghi al 70% di norma non scatta) |
| Margine | controllo del punto 13 |
| Interessi sui contanti | `contanti_giornalieri`, su max(0, conto meno valore dei lunghi); il ricavato del corto non frutta |
| Adesione a operazioni volontarie (100 $) | non si aderisce mai: nessuna voce |
