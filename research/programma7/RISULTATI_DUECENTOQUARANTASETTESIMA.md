# Risultati della prova 247 (RR): l'inversione del residuo dal mercato, a settimana come F5

Solo periodo di sviluppo: 194 lunedì, dal 12 aprile 2021 al 23 dicembre 2024 (ultima settimana finita entro il 31 dicembre 2024). Nessun dato dopo il 2024 letto né stampato.
Commit di base: quello della cartella di lavoro alla data (regole dfc094e). Nulla committato da me.

## Riepilogo
* Cancello 0: passa per A e per B (nessuna fermata). Esame in vigore: NON PROMETTENTE per entrambe. Sotto il caso (percentile 54 e 47 dei 200 giri; 95° percentile 0,70 e 0,56). Regola delle compagne: non conta, né a 80/20 né a 90/10.
* Esito secondo l'esame scritto prima: **non promettente**. Il verso non si ribalta (regole, sezione 4).
* A: Sharpe −0,14, −10,5% l'anno, discesa −61%. B: Sharpe −0,28, −13,0% l'anno, discesa −54%. F5 sulle stesse settimane: Sharpe 1,98, +69% l'anno, discesa −27%.

## La prova come è scritta (citata) e scala di tempo
«Ogni lunedì 00:00 UTC [...] Short il 20% con il segnale più alto, long il 20% con il più basso [...] entrata nel 20%, uscita oltre il 40%, pesi come F5 (inverso della volatilità a 30 giorni, ogni lato 100%, esposizione 200%)». Segnale: residuo giornaliero dal mercato, regressione con intercetta su 90 giorni da i−97 a i−8 (minimo 70 validi); A somma dei residui di 7 giorni (minimo 6), B di 3 giorni (minimo 3). Scala: settimanale, lunedì a lunedì, ordini a limite con candele a 1 ora.

## Implementazione
`research/programma7/duecentoquarantasettesima.py` (fasi `cancello` e `calcolo`), non committato. Importati senza modifiche: contesto e rendimenti della 196, pesi, pesi di G1 e quota in comune della 189, conti e spese a limite veloci della 231 (controllate contro `cinquantaseiesima.spese_a_limite`: differenza massima 0), `mescola` della 232, F5 + 20% Bitcoin da 224 e 205. Seme 247 (caso: 247+i).
Nome dei file: la sezione 9 delle regole dice `quarantottesima_rr`; ho usato i nomi del brief (`duecentoquarantasettesima`).

## Chiuso prima del calcolo (non cambia i numeri)
* Universo del giorno per la media del mercato `m`: quello della settimana di ogni giorno (come la 196); media dei rendimenti validi.
* Segnali nel verso «long l'alto» per i ranghi: −residuo contro −(funding a 7 giorni di F5), −residuo contro −rendimento grezzo; il valore assoluto è ciò che conta per le soglie. Con la 196 A il rango è calcolato sul residuo grezzo contro lo scarto tipico.
* «Quota sullo stesso lato»: quota dei nomi della lista (lunghi e corti) che sono dalla stessa parte nella lista di F5 o di G1, media sui lunedì (`quota_comune`, stesso_lato); a caso circa 25%.
* G1 per le correlazioni: `risultati_prima/settimane_G1.csv.gz` tagliato al 2024. F5: `risultati_controllo_parita/settimane_F5.csv.gz` (194 lunedì uguali ai miei).
* Caso: rimescolo il segnale fra le monete con segnale valido, in universo e con volatilità valida (come la 241).
* Compagne: miscele a quote fisse sulle serie al 200%, senza riscalare al 300% (non cambia lo Sharpe); «batte» = rendimento composto e Sharpe più alti di entrambe le basi; «non peggiore in discesa» = discesa non più profonda di entrambe. Tutte le componenti sono in `risultati.json`.

## Cancello 0 (scritto prima dei rendimenti, `cancello.json`)
| | A | B |
|---|---|---|
| monete con segnale (min / mediana) | 57 / 100 | 57 / 100 |
| lunedì sotto 40 (saltati) | 0 | 0 |
| stesso lato di F5 / di G1 | 25,9% / 26,6% | 26,8% / 28,0% |
| rango con il segnale di F5 | −0,05 | −0,02 |
| rango con l'inversione grezza (7 giorni per A, 3 per B) | +0,87 | +0,89 |
| rango con la 196 A (scarto tipico) | −0,06 | −0,11 |
Rango di A con B: +0,57. Soglia 0,9 per l'inversione grezza: B passa per 0,01.

## Varianti provate
2 varianti (A, B) più i controlli (cancello 0 per variante, controllo delle spese, caso per variante, esame). Registro: `research/trials/duecentoquarantasettesima.csv` (8 righe).

## Risultati (194 settimane)
| | A (7 giorni) | B (3 giorni) | F5 stesse settimane |
|---|---|---|---|
| rendimento composto totale | −33,8% | −40,4% | +605% |
| rendimento annuo composto | −10,5% | −13,0% | +69,1% |
| Sharpe su 52 settimane | −0,14 | −0,28 | 1,98 |
| discesa più grande | −61,2% | −54,2% | −26,9% |
| per anno 2021 / 22 / 23 / 24 | +11 / +24 / +16 / −59 | +13 / +1 / −9 / −43 | |
| spese l'anno / funding l'anno / lordo l'anno (punti) | 0,053 / 0,015 / 0,020 | 0,054 / 0,008 / −0,027 | |
| giro medio a settimana / costo medio per unità di giro | 2,52 / 0,040% | 2,48 / 0,042% | |
| correlazione con F5 / con G1 | −0,04 / −0,12 | −0,02 / −0,13 | |
| Sharpe dopo F5 (alfa su F5, t) | −0,06 (t −0,11) | −0,24 (t −0,47) | |
| beta verso il Bitcoin | 0,02 | 0,04 | |
| senza la settimana migliore / senza il 2021 | −42% / −41% | −48% / −47% | |
| dieci settimane peggiori di F5 (F5 somma −72,5 punti): la variante somma / positive | −7,8 punti / 6 su 10 | −17,1 punti / 5 su 10 | |
Esame in vigore: A e B «non promettente» (netto non positivo, t −0,26 e −0,53, probabilità 0,00, settimane efficaci 180 e 182; la regola di prima del 27 novembre dice lo stesso). Gruppo: famiglia con 181 A, 181 B_media e P2.
Caso (200 giri): A 95° percentile 0,70, mediana −0,19, variante al percentile 54; B 0,56, −0,22, percentile 47. Il segnale non si distingue dal caso.
Compagne (F5 sola: composto +605%, Sharpe 1,98, discesa −27%; F5 + 20% Bitcoin: +454%, 2,03, −17%): F5 80 + A 20 = +368%, 1,88, −28%; F5 90 + A 10 = +477%, 1,96, −27%; F5 80 + B 20 = +355%, 1,85, −25%; F5 90 + B 10 = +468%, 1,94, −26%. Nessuna batte le due basi.

## Variante migliore e sensibilità
Nessuna variante utile. A (7 giorni) è meglio di B (3 giorni) ma resta negativa e dentro il caso. A positiva nel 2021-23 (+11, +24, +16%) e −59% nel 2024: un solo anno la distrugge; non è una variante vicina da provare (non prevista).

## Anomalie e possibili errori di motore o dati
* Nessun errore trovato. Il controllo delle spese a limite veloci contro quelle ufficiali è zero.
* Il rango con l'inversione grezza è 0,87-0,89, vicino alla soglia di stop 0,9: il «segnale nuovo» è quasi l'inversione grezza a 7 o 3 giorni.
* `research/programma6/buchi_archivio.json` risulta modificato nel repository: non da me (non ho lanciato quel controllo).

## Varianti non previste che proporrei (non eseguite)
Nessuna. Il verso opposto (momento del residuo) è vietato dalle regole e, dato il Sharpe negativo e il caso a metà, sarebbe una prova nuova da giustificare con un perché proprio.

## Domande aperte
* Nel brief e nelle regole i nomi dei file di consegna differiscono (`quarantottesima_rr...` contro `duecentoquarantasettesima...`): ho seguito il brief; la sezione 9 va corretta o i file rinominati dalla sessione principale.
* La regola delle compagne dice «batte tutte e due» senza dire su quale misura: ho usato rendimento composto e Sharpe insieme, e la discesa non più profonda; con la tolleranza di 5 punti della 241 non cambierebbe nulla (le compagne perdono anche su rendimento).
* Il conto delle prove (+2 varianti, famiglia nuova) lo conferma la sessione principale con `asticella.py`: l'esame mostra il gruppo di correlazione con 181 A, 181 B_media e P2.
