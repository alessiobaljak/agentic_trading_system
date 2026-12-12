# Prova 21: la fabbrica sulle azioni piccole (regole scritte prima del calcolo, 12 dicembre 2026)

## Perché
Il proprietario, 12 dicembre 2026: strategie con guadagni alti, centinaia di prove. La prova 18 ha provato 111 segnali dai soli prezzi sulle
500 azioni più scambiate: niente regge dopo i costi. Le 500 più scambiate sono le più efficienti: i premi pubblicati sui prezzi sono molto
più grandi fra le azioni piccole e poco scambiate, ma lì i costi sono più alti. Qui si prova se il premio resta **dopo costi più alti e
motivati**, con tenute più lunghe per pagarne meno. Stima nostra, non misura: 10-25% l'anno lordo se il premio esiste, dopo i costi
probabilità di riuscita 0,05-0,08 (costi fino a 0,20% per lato, prestito caro, sconto per 252 varianti).
Cercato nel registro (`stock/REGISTRO.md`): nessuna prova ha mai usato le azioni oltre la 500ª. La prova 18 resta un'altra prova (altro universo,
altri costi): i suoi segnali qui sono ripetuti con un motivo nuovo (universo e costi diversi).

## Dati
* **Universo**: ogni mese M, le azioni **dalla 501ª alla 2000ª** per scambi in dollari del mese M−1 (volume × prezzo medio), prezzo di
  chiusura di M−1 almeno 5 $, fuori i fondi quotati riconosciuti dal nome (come `dati_comuni.universo_mensile`; il calcolo è
  `universo_mensile(2000)` meno `universo_mensile(500)`, stesse regole, tutte con i dati già noti a inizio mese). Misurato oggi su
  `mensili_tutti()` già in casa: 1.500 azioni al mese, 160.500 coppie mese-azione, **4.130 azioni diverse** nel 2016-2024, delle quali 1.218 sono già
  nel file delle 500 (`giornalieri_universo_500.csv.gz`) e **2.912 sono da scaricare**.
* **Da scaricare**: barre giornaliere aggiustate (Alpaca, stesse chiamate di `giornalieri_universo`, gruppi da 50 simboli, 1/1/2016-31/12/2024,
  tagliate da `vault.py`) delle 2.912 azioni nuove. Stima: circa **4,7 milioni di righe** (2.912 azioni × i loro mesi quotati × 21 giorni), circa
  **90 MB compressi** (250-350 MB aperti), circa 470 chiamate a pagina da 10.000 righe: da minuti a un'ora. Non c'è altro da scaricare: i
  mensili e l'elenco titoli di Alpaca (compresi i campi «vendibile allo scoperto» e «facile da prendere in prestito») sono già in casa.
  SPY dal file già in casa.
* Una azione entra nel calcolo del giorno t solo se è nell'universo del mese di t e ha almeno 63 giorni di prezzi prima di t. Se in un giorno
  gli ammessi con segnale sono meno di 300 non si opera (la prova 18 aveva 50 con 500 azioni).
* Periodo di sviluppo: 2016-2024 (`vault.py`). Dal 1° gennaio 2025 chiuso (`stock/VAULT.md`).

## Famiglie e segnali (21 segnali in 13 famiglie; definizioni uguali alla prova 18, `prova_018/REGOLE.md` e `segnali.py`)
Scelti solo se hanno un perché forte per le azioni piccole (non tutti i 43 della prova 18).
1. **Rimbalzo** K = 5, 10 (Avramov, Chordia e Goyal 2006, *Journal of Finance*: il rimbalzo si concentra nei titoli poco scambiati; Lehmann 1990).
2. **Tendenza** (126,21) e (252,21) (Jegadeesh e Titman 1993, *JF*; la tendenza a 12 mesi è più forte nelle piccole).
3. **Notte e giorno**: media di n su 21 e su 252; (media n − media g) su 63 (Lou, Polk e Skouras 2019, *JFE*; Hendershott, Livdan e Schürhoff 2015, *JFE*).
4. **Volatilità bassa** K = 63 (Ang, Hodrick, Xing e Zhang 2006, *JF*).
5. **Lotteria**: −massimo di r su 21 (Bali, Cakici e Whitelaw 2011, *JFE*: le azioni da lotteria sono le piccole e poco care).
6. **Asimmetria**: −asimmetria su 63 e su 252 (Boyer, Mitton e Vorkink 2010, *RFS*).
7. **Volume insolito**: V(t)/media 63 con il segno di r(t), numeratore a 1 e a 5 giorni (Gervais, Kaniel e Mingelgrin 2001, *JF*).
8. **Salto della notte**: −n(t) e +n(t) (sovrareazione nei titoli poco scambiati).
9. **Distanza dal massimo** K = 252 (George e Hwang 2004, *JF*).
10. **Illiquidità e dimensione** (nuovi): media su 63 giorni di |r|/dollari scambiati (Amihud 2002, *Journal of Financial Markets*); meno la media su 63 giorni dei
    dollari scambiati (Banz 1981: le azioni piccole). Qui il premio è comprare le meno scambiate: la prova più dura sui costi.
11. **Beta basso** K = 252 (Frazzini e Pedersen 2014, *JFE*).
12. **Stagione**: media di r nello stesso mese di calendario degli anni prima (almeno 2 anni) (Heston e Sadka 2008, *JFE*).
13. **Combinazione**: media delle classifiche di rimbalzo K=5, tendenza (252,21) e volatilità bassa K=63.

Tutti calcolati solo con dati fino alla chiusura del giorno t, compresa. L'elenco esatto è `griglia.py` (SEGNALI).

## Come si opera
* Classifica fra gli ammessi del giorno t. **Quota** q ∈ {5%, 10%}: comprato il q% più alto, il lato basso secondo la **copertura**:
  **«pari»**: venduto allo scoperto il q% più basso; **«spy»**: venduto SPY per lo stesso valore (nessun prestito di azioni piccole). Pesi uguali,
  metà capitale per lato, lordo 100%, senza leva.
* **Tenuta H** ∈ {5, 21, 63} giorni di borsa, portafogli sovrapposti (1/H del capitale si rinnova ogni giorno). Entrata all'asta di
  chiusura del giorno t, uscita all'asta di chiusura di t+H. Il segnale usa la chiusura di t (limite dichiarato come nella prova 18).
* **Costi** (per lato, sul valore cambiato, stesso motore di `prova_018/fabbrica.py` con costi per fascia): scarto per fascia di scambi del
  mese: **0,10%** ranghi 501-1000, **0,15%** ranghi 1001-1500, **0,20%** ranghi 1501-2000. Il rango è quello del mese di t. Su SPY 0,01%.
  Tassa SEC 0,00206% sulle vendite. Titoli usciti dalla borsa: ultima chiusura disponibile.
* **Prestito** del lato venduto (solo copertura «pari»): **3%** l'anno per le azioni con «facile da prendere in prestito» sì nell'elenco di
  Alpaca, **10%** l'anno per le altre (compresi i titoli non più attivi, per cui il dato manca). **Quota non prestabile**: ogni giorno il 30% delle
  azioni scelte per il lato corto è saltato e rimpiazzato dalla successiva in classifica; quali sono saltate si decide con un numero fisso
  derivato da (simbolo, mese) con seme 21, uguale a ogni rilancio. Limite dichiarato: i due campi dell'elenco sono di oggi, non di allora.
* **Sensibilità** (stesse serie, non contate come varianti): scarti +0,05 punti per fascia; 0% e 50% di quota non prestabile. Una candidata deve avere Sharpe
  netto positivo anche con gli scarti più alti e con il 50%.

## Varianti (contate da `griglia.py`: `python3 -I stock/ricerca/prova_021/griglia.py`)
21 segnali × 3 tenute × 2 quote × 2 coperture = **252 varianti** in **13 famiglie**; nomi tutti distinti. Per famiglia: asimmetria 24, beta basso 12,
combinazione 12, distanza dal massimo 12, illiquidità e dimensione 24, lotteria 12, notte e giorno 36, rimbalzo 24, salto della notte 24,
stagione 12, tendenza 24, volatilità bassa 12, volume insolito 24. Tutte registrate in `varianti.csv`, anche quelle che falliscono.

## L'esame (come la prova 18)
`ricerca/prova_001/esame.py` (battere lo SPY con probabilità almeno 0,80) più il conto delle prove di `prova_018/conto.py`: **N = 252**
varianti, le famiglie per correlazione con `gruppi` (taglio 0,5), V simmetrica senza le bocciate (|t| sopra 3). Una variante è
**candidata** solo se: passa con lo sconto (probabilità almeno 0,80), ogni anno 2016-2024 positivo, t robusto almeno 3, beta verso lo SPY fra −0,3 e
+0,3 (per la copertura «spy» è la beta residua), batte lo SPY con probabilità 0,80, Sharpe netto positivo nelle sensibilità. Accanto, non
ufficiale: lo stesso conto con N = 252 + 111 (le varianti della prova 18 sullo stesso tipo di segnali), perché i segnali si ripetono; lo Sharpe senza
costi; il costo medio al giorno; la correlazione con le altre candidate. Il revisore controlla il programma, non l'idea.

## Cosa si consegna
`RISULTATI.md`: tabella delle 252 varianti per Sharpe netto (Sharpe, rendimento, t robusto, anni negativi, beta, costo al giorno), le candidate, la distribuzione
degli Sharpe, le prime 10, la parte dei guadagni lordi mangiata dai costi per fascia. Le candidate vanno a backtest-auditor; poi il periodo
chiuso (`stock/VAULT.md`), una volta sola ciascuna. Non si calcola prima che le regole siano committate.

## Limiti dichiarati prima
Costi e quota non prestabile sono ipotesi (non misure); i campi di prestito sono di oggi; l'ingresso all'asta di chiusura è ottimistico per titoli
poco scambiati; i fattori pubblicati su dati vecchi spesso non reggono più.
