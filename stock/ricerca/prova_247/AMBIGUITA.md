# Prova 247: ambiguità chiuse prima di ogni rendimento (lettura più ovvia)

Scritte il 30 dicembre 2026 alle 18:15 UTC, prima di scaricare i documenti e prima di ogni prezzo o rendimento.

1. **Periodo**: accordi con il primo documento col rapporto accettato dall'1/1/2016 al 31/12/2024; quelli annunciati nel 2015 sono fuori. Posizioni aperte al 31/12/2024 valutate all'ultima chiusura.
2. **Accordo firmato**: solo accordo definitivo. Proposte non richieste, lettere d'intenti e offerte ostili senza firma non contano (conta il primo documento dopo la firma).
3. **Almeno 90% in azioni**: rapporto x chiusura di chi compra del giorno prima dell'annuncio, diviso (quello + contanti per azione), almeno 0,90. Il contante per le frazioni di azione non conta. La parte in contanti (se c'è) entra nello scarto e si incassa alla chiusura.
4. **Rapporto fisso**: esclusi collari, scelta del socio, rapporti che dipendono da un prezzo, dalla cassa o dal patrimonio al momento della chiusura. Le sole rettifiche per frazionamenti non contano.
5. **Due società quotate**: tutte e due su NYSE, Nasdaq o NYSE American al segnale. Esclusi: le fusioni in cui entrambe ricevono azioni di una capogruppo nuova (non c'è un'azione di chi compra da vendere), i fondi chiusi, i veicoli senza attività (SPAC) che comprano società non quotate.
6. **Prezzo e controvalore della presa**: prezzo almeno 5 $ all'ultima chiusura prima dell'entrata; controvalore mediano delle 60 sedute prima del segnale almeno 1 milione di $.
7. **Seconda seduta dopo**: si contano le sedute che aprono dopo l'ora di accettazione (accettato prima delle 9:30: quel giorno è la prima). Entrata all'asta d'apertura della seconda; lo scarto usa le chiusure grezze della prima.
8. **Quote**: SPY al 100% del conto sempre; sopra, per ogni accordo, la presa per il 10% del conto (azioni intere, per difetto) e il corto di rapporto x quantità (intere, per difetto). Se una delle due è zero non si apre (si conta). Al massimo 5 accordi insieme; con i posti pieni l'accordo nuovo si salta per sempre.
9. **Uscita a buon fine**: le azioni della presa diventano rapporto x azioni di chi compra, che coprono il corto senza scambi e senza spese; l'eventuale contante e la frazione si incassano. Fra l'ultimo giorno di scambi della presa e la chiusura la presa vale rapporto x prezzo di chi compra + contanti.
10. **Accordo annullato**: tutte e due le gambe all'asta d'apertura della prima seduta che apre dopo l'ora di accettazione del primo documento con la rottura. **Rapporto cambiato** (accordo modificato): dal documento della modifica, all'apertura seguente si adegua il corto; se la modifica non è più a rapporto fisso in azioni, si esce.
11. **V2**: in più, scarto x 365 / durata mediana (giorni di calendario dal segnale alla chiusura) degli accordi dell'universo **conclusi** prima del segnale, almeno 8%. Se non ce n'è ancora nessuno, non si entra.
12. **SPY**: rendimento totale da Yahoo (`dati/SPY.csv`), sia per la gamba della strategia sia per il confronto; si ribilancia al 100% ogni giorno alla chiusura.
13. **Controllo col segnale rimescolato**: per ogni operazione di V1, stesse date di entrata e uscita; al posto della presa e di chi compra due società a caso con lo stesso settore (prime due cifre del codice SIC) e controvalore mediano vicino (metà-doppio) dell'originale; il corto ha lo stesso rapporto in dollari (rapporto x prezzo di chi compra / prezzo della presa) dell'operazione vera. 100 giri, semi 1-100.
14. **Due probabilità**: la prima è `probabilita_di_battere_lo_spy` di `esame`; la seconda `esame` sulla serie differenza (strategia - SPY) con `sharpe_versioni` delle due differenze e `n_versioni=2`.
15. **Uso del codice di altre prove**: non si aprono le cartelle delle parenti (70, 77, 144); l'implementazione è scritta nuova.

## Dove sta ogni costo di `stock/README.md`
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna riga da sommare |
| Aste: scarto 0, più 0,0043 $ per azione per lato | ogni acquisto e vendita (presa, chi compra, SPY) |
| Tassa SEC 20,60 $ per milione venduto | ogni vendita, anche allo scoperto |
| Tassa FINRA 0,000166 $ per azione venduta, max 8,30 $ | ogni vendita |
| Scarto 0,02% / 0,05% / 0,10% fuori dalle aste | non si applica: si scambia solo alle aste |
| Prestito 3% l'anno sui corti | ogni notte sul valore dei corti, giorni di calendario / 360 |
| Titoli difficili da prestare | **non filtrabili**: manca il segno storico; quello di oggi non si usa (guarderebbe avanti). Non verificato |
| Dividendi | incassati sulla presa, pagati su chi compra, al giorno di stacco |
| Debito 6,75% su 360 giorni | sui lunghi oltre il 100% del conto; il ricavato dei corti non lo riduce (accanto, solo informazione, la versione compensata) |
| Margini e chiusura forzata | controllo ogni giorno |
| Fondi quotati nei corti | esclusi (punto 5) |
| Azioni intere allo scoperto, conto 10.000 $ | punto 8, con il conto di quelle non apribili |

(Nota sull'ora qui sopra: il file risulta scritto alle 18:09 UTC; «18:15» era una stima.)

## Letture aggiunte durante il lavoro
Fino al punto 22 sono state applicate **prima di ogni rendimento** (registrate qui alle 21:20 UTC, dopo il calcolo; l'ora dei file di codice e di lettura è la prova dell'ordine solo per `lettura_a_mano.txt` 19:59 e `simboli_a_mano.txt` 20:00).

16. Accordi cercati con i moduli 425 (con S-4/F-4/DEFM14A per gli episodi di una sola società e per il secondo giro). Restano fuori quelli senza 425 (per esempio gli schemi di diritto estero come Aon-Willis).
17. Esclusi perché non a rapporto fisso: collare, scelta del socio, rapporto legato al patrimonio, approssimativo, da formula o rifatto alla chiusura (elenco `FUORI` in `accordi.py` e note in `lettura_a_mano.txt`).
18. Rapporti convertiti nel titolo quotato: MiX (1 ADS = 25 azioni); Western Refining Logistics 0,5233 (unità pubbliche); CB&I 2,47221 (prima del raggruppamento).
19. Rotture dagli 8-K voce 1.02 letti a brani; chiusura = ultimo giorno di scambi della presa; dove la serie di Alpaca continua con un'altra società le date sono in `correzioni_esiti.txt`. CTWS e SATS: data della modifica messa a mano (controllata poi sull'elenco dei depositi: stesso giorno e prima dell'apertura).
20. Giorno senza asta: si usa l'apertura della barra (non è mai capitato).
21. Controvalore mediano con meno di 60 sedute (inizio 2016): quelle che ci sono, almeno 5.
22. Controllo rimescolato: la coppia a caso si vende e ricompra alla chiusura **senza spese** nei casi «buon fine» (le operazioni vere non ne hanno); se non ci sono 3 candidati si allarga il settore (una cifra, poi qualunque).

## Cambiate **dopo** il primo calcolo (errori di dati trovati guardando le operazioni)
23. Distribuzioni di UTX (3/4/2020), BEP, CUZ, SIR: la serie di Alpaca dava valore zero; ora chiusura di prima meno apertura. Per UTX e BEP chi riceve le azioni non ha la distribuzione.
24. EURN: uscita spostata dal 10 all'11 gennaio 2023, perché il primo documento SEC con la rottura è il 6-K del 10/1 alle 14:58 (punto 10). La notizia vera era la sera del 9.
Il primo calcolo resta in `varianti.csv` (V1 208,3% contro SPY 235,3%; V2 232,8%): la conclusione non cambia.
