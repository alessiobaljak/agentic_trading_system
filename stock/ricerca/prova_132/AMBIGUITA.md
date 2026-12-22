# Prova 132: ambiguità delle regole (22 dicembre 2026, prima di ogni rendimento)

La prova si è fermata al controllo del salvataggio (vedi `RISULTATI.md`). Questo elenco serve se verrà riscritta su un altro periodo:
le voci del primo gruppo vanno chiuse e committate **prima** di ogni calcolo.

## Cambiano l'esito: proposta
| # | Punto | Proposta |
|---|---|---|
| 1 | Inizio del periodo: le regole dicono 1/3/2019, ma fino al 9/4/2021 i dati sono caricati in ritardo. | Prova nuova con inizio scritto nelle regole: primo segnale 30/4/2021, primo ordine 3/5/2021. |
| 2 | «Le 300 azioni più scambiate»: non dice su quale finestra, né fra quali titoli. | Controvalore in dollari mediano dei 63 giorni di borsa fino alla data dei dati, fra i simboli presenti nella catena quel giorno, comprese le società poi uscite; rifatto ogni mese. |
| 3 | «Fondi esclusi»: non dice come si riconoscono, né cosa fare con ricevute estere, fondi immobiliari, classi doppie. | Solo azioni ordinarie e ricevute estere; escluso ogni fondo o titolo a leva; una sola classe per società (la più scambiata). |
| 4 | «Delta più vicino a -0,25 / 0,50»: nessuna distanza massima. | Accettare solo se il delta trovato dista al massimo 0,10; altrimenti il titolo salta quel mese. |
| 5 | SCARTO: «stessi prezzi di esercizio», senza un minimo di coppie. | Stessa scadenza, entrambe con denaro maggiore di zero; almeno 2 coppie, altrimenti il titolo salta. |
| 6 | «Scadenza fra 20 e 60 giorni, la più vicina a 30»: non dice se si contano giorni di calendario, né cosa fare a parità. | Giorni di calendario; si sceglie la scadenza più vicina a 30 fra 20 e 60, poi si filtrano le opzioni; a parità la più lunga. Se manca, il titolo salta. |
| 7 | «Alla chiusura del giorno di borsa dopo la data dei dati» e «solo dati noti il giorno prima»: l'ultima data del mese può essere salvata in ritardo. | Ordine alla chiusura del giorno di borsa dopo la data, solo se il salvataggio è precedente; altrimenti si usa la data disponibile prima. Dal 30/4/2021 tutte le date di fine mese sono salvate il giorno dopo. |
| 8 | Società che spariscono durante il mese di tenuta. | Ultimo prezzo di Alpaca, incassato e tenuto liquido fino al mese dopo; per i fallimenti, controllo con perdita del 100% sui lunghi. |
| 9 | V4 «SCARTO più cresciuto sul mese prima». | Differenza fra le due date di fine mese; il titolo serve con SCARTO in entrambe; il primo mese V4 è solo SPY. |

## Minori: lettura prudente
* Volatilità = colonna `vol`; righe con `vol` o `delta` mancanti o nulli scartate.
* V5: ranghi solo fra i titoli che hanno entrambe le misure; a parità vince il più scambiato.
* Pesi uguali, riportati al bersaglio a ogni ordine mensile; fra un ordine e l'altro derivano; i costi si pagano sul cambio effettivo.
* «Le 100 più scambiate»: fra le 300, alla data della decisione; lo SPY paga 0,02%.
* V2 e V4 partono al 200% del conto (limite massimo): la deriva fra un ordine e l'altro non forza chiusure finché il margine regge.
* 200 portafogli a caso: 30 titoli estratti dai 300 ogni mese, stessi costi, seme 132. «Ritardo di un mese»: segnale del mese prima.
* «Giudizio dal 2016 o, per questa prova, dal primo mese con dati»: vale il primo mese con dati.
* Le regole dicono 70 mesi: le date di fine mese da febbraio 2019 a dicembre 2024 sono 71 (febbraio 2019 serve al primo segnale o a V4).
