# Prova 321: letture scelte, chiuse prima di ogni rendimento

Chiuse il 2027-01-01 alle 01:39 (ora universale). Nessun rendimento era stato calcolato. Le regole sono quelle di `REGOLE.md`, compresa la nota della sessione.

## Elenco e universo
1. Il file di un giorno porta anche righe con data del giorno e ora prima delle 09:30 (il divieto non può scattare a borsa chiusa): contano come **ereditate** (fuori da tutti e due i gruppi). Sono ereditate anche le righe con data precedente e gli scatti di seduta scritti nel file del giorno di borsa prima.
2. «Comparso in un file prima di t»: si conta dai file dal 4 gennaio 2016 (inizio del periodo). Con 20 sedute di storia richieste (le barre di Alpaca partono dal 2016) non ci sono operazioni nel gennaio 2016.
3. Controvalore scambiato, chiusura di ieri e minimo del giorno: barre giornaliere grezze di Alpaca (chiusura per scambi), non `barre_tutte.parquet`, così simbolo e serie sono gli stessi dell'elenco (con `asof`: primo giorno di seduta del mese per le giornaliere, il giorno stesso per quelle a 5 minuti e le aste). Servono 20 barre precedenti e la chiusura della seduta subito prima.
4. Barre di seduta **a 5 minuti** invece che al minuto: minimo fino alle 10:55 = barre che partono da 09:30 a 10:50; prezzo delle 11:00 = apertura della barra delle 11:00; per la B minimo fino alle 15:45 = barre fino alle 15:40 e prezzo di riferimento delle 15:50 = chiusura della barra delle 15:45.
5. Titoli non ordinari: dal nome nell'elenco e dalla lettera finale dei simboli di cinque lettere (`comune.motivo_fuori`). Fondi: regole sui nomi di `prova_280/nomi.py` sul nome dell'elenco e di Alpaca, più `fondi_a_mano.csv` e, per gli errori delle regole, `ordinarie_a_mano.csv` (si guardano solo i nomi). Le ricevute estere di azioni ordinarie restano (le regole non le escludono).
6. Frazionamenti e raggruppamenti: elenco delle operazioni societarie di Alpaca (anche le azioni date come dividendo).

## Segnale ed esecuzione
7. Le quote si calcolano sui titoli davvero trattati (dopo le vendite saltate). Comprati: quota = lato pari diviso il numero dei comprati, anche a frazioni.
8. Vendita saltata se il minimo fino alle 11:00 (B: fino alle 15:50) è già a meno 10% o sotto. Il gruppo si conta all'ora della decisione, prima di questo salto.
9. Se dopo i salti e le quote intere non resta nessuna vendita, quel giorno non si fa niente (conto sempre pari). La parte comprata è pari al valore venduto davvero.
10. C: stessi giorni della A (servono almeno 2 titoli per gruppo), comprati i protetti per al massimo il 100%, venduto il fondo IWM per la stessa somma.
11. Nessuna barra all'ora di entrata: il titolo non si tratta. Asta di chiusura mancante: chiusura giornaliera della stessa data, e si conta quante volte.
12. B: entrata e uscita in asta, senza scarto; dividendo con stacco in t+1 incassato dai comprati e pagato dai venduti; frazionamento in t+1 rettificato; scorpori non valutati (si contano). Nessuna entrata il 31 dicembre 2024.
13. Rimescolato: le etichette si ridistribuiscono fra i titoli scelti del giorno (al massimo 10 più 10); nei giri a caso tutte le vendite si fanno (il salto per meno 10% toglierebbe per costruzione quasi solo i protetti). 1.000 giri, seme 321, per A e B.
14. «Differenza nelle ore prima dello scatto»: movimento dall'apertura alle 10:55 dei due gruppi, accanto al calo minimo medio.
15. Scarto 0,15% (informazione): sulle entrate a mercato di A e C; per la B sulle entrate in asta, solo in quella riga.

## Dove sta ciascun costo di `stock/README.md` (`conto.py`, funzione `giorno`)
* Commissione Alpaca: 0. Tassa SEC 20,60 $ per milione e tassa FINRA 0,000166 $ per azione (massimo 8,30 $) sulle vendite (chiusura dei comprati, apertura dei venduti).
* Scarto 0,05% per lato all'entrata a mercato, su tutti e due i lati (anche IWM: lo dicono le regole). 0,0043 $ per azione per lato in asta.
* Prestito 3% l'anno su 360 giorni, sul valore venduto, un giorno per operazione. Accanto: zero, 15%, senza i titoli oggi non facili, scarto 0,15%.
* Interessi sui contanti: buoni del Tesoro a 3 mesi (`contanti.py`) sul conto intero per A e C (di notte è tutto contante); per la B nella notte con posizioni solo sulla parte non spesa nei comprati.
* Debito per comprare oltre il 100%: non c'è (comprato al massimo 100%). Margine: A e C chiudono in giornata (massimo 200%); B apre al massimo 200% (100 più 100), dentro il limite di notte.
* Adesione a operazioni volontarie: non ce ne sono. Dividendi: solo la B tiene la notte (punto 12).
* Vendite allo scoperto solo a quote intere; regola 201: la vendita si salta (punto 8). Conto di partenza 10.000 $.

## Avviso della sessione sulle rettifiche (ricevuto dopo le 05:50 del 1° gennaio 2027)
La prova usa solo prezzi grezzi (`adjustment=raw`) e non passa da `correggi()` né da `rettifiche_sbagliate.csv`: niente da rifare. Alla ricezione nessun rendimento era stato calcolato.

## Controlli dei dati e nomi (2027-01-01 09:32 ora universale, prima di ogni rendimento)
* Sedute 2.264, senza file dell elenco 0; 100 casi a caso, minimo al minuto almeno il 10% sotto la chiusura di ieri entro l ora dello scatto, 100 su 100 (`controlli.json`, `controllo_minimi.csv`).
* Nomi dei titoli nei gruppi riguardati a mano: 5 società tolte per errore dalle regole sui fondi rimesse (`ordinarie_a_mano.csv`); nessun fondo quotato trovato rimasto dentro. Restano le società di investimento quotate (ARCC, PSEC, TCPC, SSSS), i fondi immobiliari societari e le ricevute estere.
* Aste mancanti: ripiego sulla chiusura giornaliera (39 trovate su 44); senza entrata il titolo non si tratta.

## Errore di calcolo corretto dopo il primo giro (2027-01-01 09:36 ora universale)
Nel primo giro la C applicava il tetto del 20% per titolo anche al fondo IWM, quindi comprava e vendeva al massimo il 20% del conto invece della somma dei protetti. Corretto in `conto.py` (la regola dice: IWM per la stessa somma dei protetti). A e B non cambiano. Le tre righe del primo giro restano in `varianti.csv`; valgono le ultime tre.
