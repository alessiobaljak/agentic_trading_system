# Prova 70 bis: letture scelte, scritte il 25/12/2026 PRIMA di qualunque rendimento, scarto o copertura

Letti: `REGOLE_BIS.md`, `REGOLE.md`, `VERIFICA.md`, `prova.py`, `prova_184/scarica.py` (`moduli()`), `prova_001/esame.py`, `vault.py`.
La riga «70 bis» del registro indica le regole nel commit 3e540f83; la storia di git non l'ho letta (vietato dall'incarico).

## Simbolo e prezzi
1. Ultimo modulo 3/4/5: data di deposito **strettamente prima** del giorno `D` e non più di 540 giorni di calendario prima. Con più moduli nella stessa ultima data vale il simbolo più frequente (a parità il primo in ordine alfabetico).
2. Simbolo accettato solo se ha la forma `ABCDE` o `ABCDE.X` e non è NONE, NA, N.A, NULL. Se quello dell'ultimo modulo non è accettabile, l'evento è senza simbolo (non si risale indietro).
3. Prezzi: solo i file `alpaca_*_2015-01-01_2024-12-31_{raw,all}`; i file che arrivano al 2026 non si aprono. Mancanti scaricati con `barre_alpaca` (un tentativo per simbolo e tipo, ripetuto solo in caso di errore).
4. Controlli (a)-(e) con `validita()` della 70, invariati (il (d) guarda dopo il 25-NSE: è un controllo sul simbolo, non un segnale; limite dichiarato).
5. **Frazionamento**: la 70 confronta il rapporto raw/aggiustato fra `D−1` e `D+5`, perché decideva a `D+5`. Qui si decide a `D+1`: finestra **`D−1` … `D+1`**, soglia 1% invariata. Usare `D+5` sarebbe informazione dopo la decisione. Si conta a parte quanti eventi la finestra vecchia avrebbe tolto in più.
6. Copertura: (eventi con simbolo, prezzi presenti, controlli a-e e frazionamento superati) / 2.260. Sotto il 60%: stop.

## Prezzo dell'offerta
7. Il numero di deposito non è nei file della 70: si prende dagli indici trimestrali `full-index/<anno>/QTR<q>/form.idx` di www.sec.gov, **2015 T4 - 2023 T4** (nessun contenuto del 2025-2026), abbinando società, modulo e data. Se ce n'è più di uno, il primo che contiene il documento principale.
8. Documento principale assente nell'elenco: si legge il primo documento del file `.txt` del deposito.
9. Si scaricano solo i documenti degli eventi che hanno superato i controlli sui prezzi. Al massimo 4 richieste al secondo.
10. Testo: tolti script, stili e marcature (i blocchi diventano spazi, le marcature dentro una riga spariscono), entità decodificate, spazi compattati; primi 60.000 caratteri.
11. Importi: `$` (spazio ammesso) e cifre, senza decimali o con esattamente due. «per share» (senza distinzione di maiuscole) entro 120 caratteri dopo la fine dell'importo o prima del suo inizio; parola «cash» entro 200 caratteri prima o dopo. Fra quelli nella fascia 0,90-1,60 volte la chiusura non aggiustata di `D` vale il più frequente, a parità il primo comparso.
12. «exchange ratio» (senza distinzione di maiuscole) 3 volte o più nei 60.000 caratteri: escluso.
13. Controllo dei 30: estratti a caso (seme 70) fra gli eventi con importo letto e non esclusi per le azioni. «Giusto» = è il prezzo in contanti per azione offerto in quell'accordo per le azioni della società del modulo, alla data del documento. Riletti da me (agente), non da una persona. Accanto, **solo come informazione e senza soglia**, altri 30 estratti fra gli accordi che la V0 comprerebbe (lì gli errori di lettura pesano di più).

## Decisione e conto
14. Scarto = offerta / chiusura non aggiustata di `D+1` − 1. Serve la barra di `D+1` e quella di `D+2` (altrimenti escluso e contato). Soglie strette: `annuo` > 10% (V0), scarto > 0 (V1), `annuo` > 20% (V2); V3 = gli accordi della V0.
15. Valore scambiato: mediana di chiusura non aggiustata × volume sulle 20 sedute del calendario che finiscono a `D+1` (seduta senza barra = 0).
16. Ingresso all'apertura (aggiustata) di `D+2`; uscita come `uscita()` della 70 (senza stop). Un accordo con lo stesso simbolo di uno già aperto non si compra. Posizione ancora aperta al 31/12/2024: valutata, non venduta.
17. **Pesi solo agli ingressi**: all'apertura in cui entra un accordo nuovo, tutti gli aperti tornano a `min(5%, L/n)` (comprando e vendendo le differenze, 0,07% per lato). Alle uscite non si ribilancia (la 70 lo faceva; le regole nuove dicono «all'ingresso di ogni nuovo accordo»). Un accordo senza barra quel giorno non si scambia.
18. SPY: quota 80% già in casa alla chiusura del 31/12/2015 (spesa 0,01% addebitata il primo giorno), così il conto e lo SPY coprono gli stessi giorni. Riportato all'80% del conto all'apertura della prima seduta di ogni mese. Prezzi Yahoo aggiustati, apertura = apertura × aggiustata/chiusura.
19. Contanti positivi: `contanti_giornalieri` (DTB3 del giorno prima / 252, lo stesso che l'esame sottrae). Contanti negativi: 6,75% × giorni di calendario / 360 sul saldo della sera prima. Le spese di un ribilancio escono dal valore da dividere. Il debito è solo il saldo negativo (parte oltre il 100%).
20. «Accanto 0,15%»: la stessa versione con 0,15% per lato sugli accordi; SPY sempre 0,01%. Uscita per titolo uscito dalla borsa senza spese.

## Lettura
21. Condizione 1: rendimento annuo composto **totale** (non oltre i contanti) sopra quello dello SPY sugli stessi giorni, e discesa massima in valore assoluto non superiore.
22. Condizione 2: parte accordi del giorno = (guadagni e perdite degli accordi − loro spese − interessi sul debito) / valore del conto della sera prima. Anno positivo = somma del giorno per giorno > 0; almeno 6 anni su 9; somma di tutto il periodo senza il 2020 > 0 e senza il 2021 > 0 (ciascuno da solo). Accanto, senza giudicare: senza tutti e due insieme, e al netto anche degli interessi persi sui contanti usati.
23. Condizione 3: t robusto (20 ritardi, come `esame.py`) della differenza giornaliera V0 − SPY.
24. Condizione 4, «probabilità di battere lo SPY, con lo sconto»: due letture, come nella 184; devono stare **tutte e due** almeno a 0,80: (a) l'esame con lo sconto (N = 10) sulla serie differenza versione − SPY, con gli Sharpe delle quattro differenze; (b) la probabilità che lo Sharpe oltre i contanti della V0 superi quello dello SPY (riga «confronto» di `esame`, senza sconto). Accanto si riporta l'esame intero chiesto dalle regole, e la lettura più dura (soglia = Sharpe dello SPY + soglia dello sconto).
25. «Perdita oltre il 15%»: rendimento finale dell'accordo sotto −15% (accanto: anche solo di passaggio). Pareggio del debito: tasso a cui il rendimento composto della V0 uguaglia quello dello SPY.
26. Rimescolati: lo scarto si rimescola fra gli eventi ammessi (offerta letta e filtri di `D+1` superati) dello stesso anno di `D` e dello stesso modulo (i quattro distinti), 20 volte, semi 7001-7020; soglie e versioni ricalcolate da capo.
