# Prova 140: la 13 rifatta con l'elenco completo dei titoli (22 dicembre 2026)

## Riepilogo
**La 13 regge secondo la regola scritta.** Con l'universo completo (V1) lo Sharpe oltre i contanti resta sopra quello dello SPY nei due
periodi (1,16 contro 0,73; 1,04 contro 0,46) e il rendimento è positivo. V1 e riferimento sono quasi uguali. Non giudico la credibilità.
Attenzione: la regola del 17 dicembre non chiede il resto dell'esame; nello sviluppo restano anni non positivi oltre i contanti (2018, 2019, 2023).

## La prova come è scritta, e scala di tempo
«V1 (la sola che decide): la 13 fissata con l'universo completo.» «D1, con l'aggiunta delle sole società uscite; D2, con l'aggiunta delle sole
società ancora quotate che l'elenco non dava.» «La 13 regge se V1 rispetta ancora la regola del 17 dicembre: Sharpe oltre i contanti più alto
di quello dello SPY in entrambi i periodi e rendimento positivo.» Scala giornaliera (la notte, dalla chiusura all'apertura).

## Implementazione
`riferimento.py`, `scarica.py` (estensione 2025-2026), `comune.py` (titoli aggiunti e universo), `prova.py` (V1, D1, D2), `verifiche_prova140.py`;
letture in `AMBIGUITA.md`, controlli in `VERIFICA.md`. Il codice della 13 e della 6 è importato senza modifiche. Niente commit.

## Riferimento (universo vecchio, codice di oggi)
Uguale alle serie registrate giorno per giorno: sviluppo 2036 giorni, chiuso 488 giorni, scarto massimo 1e-16. Sharpe 1,17 e 1,04 come scritto.

## Varianti provate
3 dichiarate (V1, D1, D2) più il riferimento, ognuna su due periodi: 8 righe in `varianti.csv`, nessuna fallita.

## Risultati
Rendimento e discesa sul conto (interessi compresi); Sharpe su 252 giorni.

| Sviluppo, 28/11/2016 - 31/12/2024 (2036 giorni) | annuo | discesa max | Sharpe oltre contanti | t robusto |
|---|---|---|---|---|
| riferimento | 10,5% | -9,1% | 1,17 | 3,52 |
| **V1** | **10,6%** | **-9,1%** | **1,16** | **3,73** |
| D1 (solo uscite) | 10,5% | -8,9% | 1,15 | 3,71 |
| D2 (solo ancora quotate) | 10,6% | -9,1% | 1,19 | 3,57 |
| SPY | 14,7% | -33,8% | 0,73 | 2,31 |

| Chiuso, 2/1/2025 - 11/12/2026 (488 giorni) | annuo | discesa max | Sharpe oltre contanti | t robusto |
|---|---|---|---|---|
| riferimento | 23,5% | -10,7% | 1,04 | 1,92 |
| **V1** | **23,5%** | **-10,6%** | **1,04** | **1,94** |
| D1 | 24,2% | -10,6% | 1,07 | 1,99 |
| D2 | 24,0% | -10,7% | 1,06 | 1,97 |
| SPY | 11,1% | -18,8% | 0,46 | 0,80 |

Anni (sul conto, composto):

| Anno | riferimento | V1 | SPY |
|---|---|---|---|
| 2016 (dal 28/11) | 1,2% | 1,2% | 1,5% |
| 2017 | 9,3% | 12,4% | 21,7% |
| 2018 | 3,0% | 1,8% | -5,0% |
| 2019 | 1,1% | 2,0% | 31,1% |
| 2020 | 20,8% | 18,9% | 18,5% |
| 2021 | 17,9% | 14,7% | 28,6% |
| 2022 | 12,1% | 12,4% | -18,2% |
| 2023 | 1,7% | 3,6% | 26,2% |
| 2024 | 19,6% | 20,1% | 24,9% |
| 2025 | 20,1% | 18,8% | 17,7% |
| 2026 (all'11/12) | 25,2% | 26,7% | 4,2% |

Costi: gli stessi della 13 (tabella d'asta non rimisurata).

## Quanti titoli cambiano e quanto viene dagli aggiunti
* Titoli cambiati al mese in V1 (su 500): sviluppo 38 di media dal 2017 (da 13 a 73); per anno 81 (2016), 66, 47, 38, 37, 35, 33, 29, 18 (2024).
  Periodo chiuso 11 (da 1 a 19). Quasi tutti società uscite: sviluppo 41,5 su 42,4 al mese, chiuso 9,5 su 11,0.
* Posizioni su titoli aggiunti: in media 11 su 100 nello sviluppo, 1,2 su 100 nel periodo chiuso.
* Le posizioni sugli aggiunti rendono (somma annua, netta) +0,58% su 8,15% nello sviluppo e -0,09% su 18,8% nel chiuso. La differenza V1 meno
  riferimento è più piccola (+0,10% e +0,01% l'anno), perché gli aggiunti tolgono il posto ad altri. Per anno va da -2,8% (2021) a +2,8% (2017).

## Variante migliore e varianti vicine
Decide solo V1. D2 ha lo Sharpe più alto nello sviluppo e D1 nel chiuso: differenze di pochi centesimi, senza significato.

## Anomalie e possibili errori dei dati
1. **La premessa sulle «ancora quotate» è sbagliata per gli esempi scritti.** ROKU (comprata da Fox, ultimo giorno 6/11/2026), AVB (fusa in EQR,
   14/8/2026; EQR poi VMRK), QRVO (in Skyworks, 2/10/2026), WBD (5/10/2026), EA (4/8/2026), KVUE (30/10/2026) non hanno più scambi: Alpaca le dà
   «inactive» perché sono uscite nel 2026. Non sono nell'elenco comune: questo resta vero. Davvero ancora quotate e mancanti sono poche (11 nello
   sviluppo, circa 1-2 al mese), per esempio CBOE (borsa BATS) ed ET (borsa TXSE), escluse dal filtro `BORSE` di `dati_comuni`.
2. **La 13 usa barre a volume zero**: 31.559 nei giornalieri dell'universo vecchio (300 in mesi in cui il titolo era scelto, 22 titoli: AMTD, SE,
   NBIS, LB, SAIL...). Non toccate: il riferimento deve restare identico. Non ho misurato se entrano nelle posizioni.
3. La classifica della 13 usa controvalori e prezzi rettificati anche per i dividendi (contengono un poco di informazione futura). Lasciata così.
4. Rettificato di Alpaca: volume arrotondato a zero dopo raggruppamenti enormi (penny stock); due barre con prezzo medio zero (GLOW, SPCK).
5. Trappole sugli aggiunti: nessuna posizione di V1 cade in un giorno corretto dalla pulizia. 16 notti oltre il 30% nello sviluppo (FRC, SAGE,
   SPI, PACW...) valgono +3,1 punti dei +4,7 cumulati dagli aggiunti; nel chiuso nessuna. Non confrontate con una seconda fonte.
6. La ricerca su tutti i simboli di 1-4 lettere nel 2025-2026 ha trovato solo 4 barre mensili fuori dagli elenchi noti.
7. Simboli riusati da fondi: ETF ed ETN passati dal filtro dei nomi (UWTI, DWTI, DRAM, ETH, SSPC) e ZZK (collaudo) tolti a mano prima dei
   rendimenti. UWTI e DWTI toccano anche la prova 134: non ho controllato se lì contano.
8. Copertura: non esiste un elenco ufficiale di confronto; la completezza dell'universo non è provata.

## Varianti non previste che proporrei (non eseguite)
* D2 con «ancora quotata» intesa al 31/12/2024 (ROKU, AVB eccetera fra le quotate).
* La 13 senza le barre a volume zero nell'universo vecchio.

## Domande aperte
1. Il paper della 13 sceglie con `dati_comuni.elenco_titoli`, che non dà CBOE ed ET (filtro delle borse senza BATS e TXSE) e forse altri: la
   sessione principale vuole aggiungere BATS e TXSE, o passare all'elenco della 134, per il paper? Il caricatore non l'ho toccato.
2. Per D1 e D2 «ancora quotata» vuol dire oggi (dicembre 2026), come l'ho letta, o alla data in cui le regole credevano quotate ROKU e AVB?
3. Le barre a volume zero nei dati della 13 vanno controllate dal revisore?

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (si aggiunge e non si sostituisce; soglie di copertura; classifica degli aggiunti; pulizia solo sugli aggiunti; fondi;
uscite e quotate; estensione; Sharpe e conto; attribuzione; costi).
