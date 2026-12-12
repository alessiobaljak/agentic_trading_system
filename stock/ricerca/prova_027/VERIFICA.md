# Prova 27: verifica delle regole (scritta prima del calcolo, 12 dicembre 2026)

Esito: **la prova è eseguibile.** Nessuna ambiguità cambia in modo prevedibile l'esito; ognuna è chiusa qui sotto, e dove una scelta potrebbe spostare un
candidato lo scrivo e calcolo le due letture accanto (la lettura scelta è quella che decide). Nessun calcolo di variante prima di questo file.
Il commit delle regole (30478d1) non l'ho potuto rileggere con `git log` (bloccato dalla regola dell'area «stock» sulla storia): `REGOLE.md` e `griglia.py` risultano senza
modifiche non salvate (`git status`) e `griglia.py` stampa 36 varianti, 4 famiglie, nomi tutti distinti.

## Una correzione ai dati (non cambia l'esito)
1. **Gli 8-K «già in casa» non bastano**: `dati/p22_sec/sub_*.json.gz` contiene SOLO gli 8-K con la voce 2.02 (lo scaricatore della 22 filtra su 2.02). Le voci 4.02, 4.01, 3.01, 2.04, 2.06,
   3.02, 2.05 non ci sono. Chiusura: riscarico gli stessi `submissions` dei 1.292 CIK con tutte le voci, più NT 10-K, NT 10-Q, SC 13D e SC 13D/A, in `dati/p27_sec/`
   (i file della 22 non si toccano). Stesse regole di accesso (intestazione generica, 2 richieste al secondo, 403/429: attesa 60 secondi, fino a 5 tentativi). Taglio al 31/12/2024.

## Ambiguità e come le chiudo
2. **Moduli contati**: solo i moduli originali («8-K», «NT 10-K», «NT 10-Q», «SC 13D»); le modifiche («8-K/A», «NT 10-K/A», «SC 13D/A») non scatenano eventi (il /A del 13D si scarica ma non si usa, come le regole).
3. **«SCHEDULE 13D»**: le regole dicono che il nome nuovo vale «dal dicembre 2024 ma il periodo di sviluppo finisce prima»; in realtà il nome cambia il 18 dicembre 2024, quindi gli ultimi 9 giorni di borsa
   del 2024 potrebbero avere 13D con il nome nuovo. Non li scarico (non scritto nelle regole); effetto: al più alcuni eventi che guadagnerebbero al massimo 9 giorni. Limite dichiarato.
4. **Pesi**: come le prove 18 e 22, 0,5 del capitale sulle azioni (a pesi uguali fra i titoli attivi di quel giorno, ricalcolati ogni giorno) e 0,5 su SPY dall'altra parte. Non uso le «cohorti da 1/H» della 18:
   la regola «meno di 5 titoli attivi in un giorno: posizione ferma» presuppone l'insieme dei titoli attivi del giorno. Il motore della 18 gira con H = 1 sulle posizioni giornaliere (costi sul valore cambiato,
   tassa SEC, prestito 3% sul corto di ieri, azioni usate ferme all'ultima chiusura).
5. **Entrata**: primo giorno di borsa STRETTAMENTE dopo `filingDate`, alla chiusura; guadagno dal giorno ancora dopo; H giorni di borsa di tenuta (esce alla chiusura di entrata + H). L'evento entra solo se il titolo
   è «ammesso» il giorno di entrata (universo del mese, 63 chiusure di storia) e ha una chiusura; poi lo si tiene per H giorni anche se esce dall'universo. Eventi con deposito prima del primo giorno del pannello: fuori.
6. **«Uno solo ogni H giorni per titolo»**: un nuovo evento dello stesso titolo conta solo se la sua entrata è almeno H giorni di borsa dopo l'ultima entrata accettata (non allunga, non ripete). Documenti diversi lo stesso
   giorno: un evento solo. I gruppi sono l'unione delle date dei loro eventi con la stessa regola.
7. **Titoli con più simboli per lo stesso CIK** (classi di azioni): l'evento vale per ogni simbolo con quel CIK (come la prova 22).
8. **Giorni fermi**: la serie parte dal primo giorno con titoli ammessi e comprende tutti i giorni fino al 31/12/2024; i giorni con meno di 5 titoli attivi hanno rendimento zero e sono contati (anche nello Sharpe).
   Un anno senza posizioni ha media zero: conta come non positivo (l'esame lo tratta così: «non v > 0»).
9. **«Sotto 60 eventi in tutto»**: conto gli eventi entrati nella variante (dopo le regole 5 e 6, quindi dipende dalla tenuta); scrivo anche gli eventi grezzi (prima della regola 6). Se un ordine di grandezza cambiasse
   quali varianti sono giudicabili lo scrivo.
10. **Prestito** («vendute lo stesso con prestito 3% e 30% a costo maggiorato, come la prova 21; si scrive la differenza»): lettura che decide = 3% l'anno su tutte le azioni vendute e 10% per quelle che nel mese cadono nel 30%
    «non prestabile» (numero fisso derivato da simbolo e mese con seme 21, stessa formula della prova 21, copiata); accanto, la stessa variante con 3% per tutte. Se la candidatura cambia fra le due, lo scrivo.
    Il lato lungo (13D) non ha azioni vendute; SPY venduto paga 3%.
11. **Esame**: `esame.py` non modificato; N = 36; candidata = nessun motivo dell'esame (netto positivo, ogni anno positivo, t robusto 3, probabilità 0,80) E non «pochi eventi» E beta fra −0,3 e +0,3 E batte lo SPY con
    probabilità 0,80 E «probabilità con sconto» almeno 0,80. Per «probabilità con sconto» uso come la 22 la formula con N = 36 e la dispersione V di tutti gli Sharpe calcolati (il codice della 18 e della 22);
    accanto calcolo (a) la lettura con le famiglie (`gruppi`, taglio 0,5, V simmetrica, N = numero di gruppi) e (b) la V solo delle varianti giudicabili. Se una candidata dipende dalla lettura lo scrivo.
12. **Controllo SC 13D**: lo scrivo e lo faccio dopo lo scarico (Apple e 5 società a caso con seme fisso, più il conteggio su tutte le società). Apple ha solo moduli 13G (nessun 13D): da sola non decide. Se la lista della
    società non riporta i 13D, la famiglia attivisti resta «senza dato» (3 varianti registrate come tali, N resta 36).
13. **Controllo di data**: per ogni variante un controllo a campione indipendente verifica che nessun titolo sia attivo prima del giorno dopo il deposito; periodo di sviluppo `vault.controlla_serie` sul pannello e sulle serie.
14. **Correlazione con le candidate delle altre prove** (non ufficiale): solo se ci fossero candidate; non leggo i risultati di altre prove, quindi la scrivo come non fatta.

## Esito dei controlli sui dati (scritti prima di calcolare le varianti)
* Scarico finito: 1.292 società, nessun 403/429, nessuna non risolta (`scarica.py`, `dati/p27_sec/`).
* Controllo SC 13D (`controllo_13d.py`, `risultati/controllo_13d.txt`): le liste delle società **riportano** gli SC 13D (1.450 originali in 600 società; 4 delle 5 società a caso ne hanno, Apple ne ha zero perché ha solo 13G);
  la famiglia attivisti **non** è «senza dato». Limite: la lista della società può contenere anche 13D depositati dalla società stessa come investitore (nessun filtro, come scritto nelle regole).
* Moduli trovati: NT 10-K 225, NT 10-Q 293 (2014-2024, prima dei filtri di universo e di data).
