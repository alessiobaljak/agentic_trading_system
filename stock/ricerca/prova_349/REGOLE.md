# Prova 349: i privilegiati e le piccole obbligazioni da 25 $ appena quotati, comprati prima che li debbano comprare i fondi

Scritta il 1° gennaio 2027 da chi cerca le idee, prima di ogni calcolo di rendimenti. Dei dati del 2016-2024 è stato fatto solo un conteggio di casi (2019).

## Perché dovrebbe funzionare
Quando una società già quotata emette un privilegiato o un'obbligazione da 25 $, le banche collocano la serie in pochi giorni, soprattutto a risparmiatori e intermediari, e una parte rivende subito. I fondi che replicano
l'indice dei privilegiati (il più grande è PFF, con la sigla di borsa PFF) possono comprare la serie nuova solo al loro ricambio di fine mese, qualunque sia il prezzo. Chi compra nei primi giorni di borsa prende il titolo da
chi ha fretta di venderlo e lo rivende a chi è obbligato a comprarlo. Dall'altra parte perdono il rivenditore frettoloso e il fondo.

Fonti, e quanto sono deboli:
* l'idea è nostra, sul meccanismo dei fondi indice (chi è costretto a scambiare);
* l'abitudine dei risparmiatori di comprare le serie nuove prima e subito dopo la quotazione è discussa in pubblico (per esempio Seeking Alpha, «The Preferred Stock IPO Market 'Unfroze' In May», https://seekingalpha.com/article/4791580);
* il fondo PFF ha cambiato indice fra febbraio e novembre 2019 (da quello di S&P a quello di ICE; prospetto, https://www.sec.gov/Archives/edgar/data/0001100663/000119312518339754/d667127d497.htm);
* **non è stato trovato uno studio che misuri questo guadagno** (due ricerche di studi e due di video il 1° gennaio 2027). Il ricambio mensile dei due indici **non è verificato sul documento ufficiale**.

Parenti nel registro (solo il nome): la 200 (privilegiati e obbligazioni da 25 $ comprati in asta a fine mese quando il fondo vende), la 201 (privilegiati caduti mentre il resto sta fermo), la 158 (fine mese nelle obbligazioni non
di Stato). La domanda qui è diversa: le **serie appena nate**, comprate al debutto e vendute al primo ricambio in cui il fondo le deve prendere.

## Dato e disponibilità
* **Elenco dei casi**: moduli 8-A12B della SEC (registrazione di un titolo in borsa), da `https://www.sec.gov/Archives/edgar/full-index/<anno>/QTR<n>/form.idx`, gratuiti. Codice di partenza: `stock/ricerca/dati/p349/tmp/otto.py`, `classe.py`, `filtro.py`.
* **Simbolo**: dal prospetto (modulo 424B5) o dal comunicato dello stesso emittente, dove è scritto il simbolo chiesto alla borsa; in aiuto `stock/ricerca/dati/titoli_alpaca.csv` (507 simboli con `.PR`, soprattutto quelli di oggi).
* **Prezzi**: barre giornaliere di Alpaca. In casa c'è per esempio SCHW.PRC (1.361 barre dal 2016 al 2021, cioè anche serie già rimborsate). **Non è stata fatta una richiesta nuova ad Alpaca** (il blocco delle prove
  indipendenti ha fermato la lettura del codice che la fa): il ricercatore, prima di tutto, chiede 10 serie del 2019 dell'elenco e si ferma se ne tornano meno di 7.
* `barre_tutte.parquet` **non ha** privilegiati: serve uno scarico apposta (poche centinaia di serie).
* Fondo di copertura PFF: barre di Alpaca; cedole dalle operazioni societarie di Alpaca (o da Yahoo se ne mancano).
* Cedole dei privilegiati: dalle operazioni societarie di Alpaca; il prezzo grezzo più la cedola il giorno dello stacco. Se mancano, si conta il solo prezzo e lo si scrive (è prudente per chi compra).

## I casi contati (2019, un anno intero)
| Passo | Casi |
|---|---|
| Moduli 8-A12B di società con bilanci depositati da 11 a 25 mesi prima (cioè già quotate o già registrate) | 331 |
| Privilegiati (94) e obbligazioni in dollari con cedola da 4,5% in su (36) | 130 |
| Senza i convertibili | 126 (123 contando una volta sola società e giorno) |

Dieci letti a mano: nove sono serie nuove da 25 $ (Affiliated Managers, Duke Energy, Seaspan, Brookfield Property, Entergy Texas, Northern Trust, B. Riley, Global Net Lease e una a tasso fisso poi variabile), uno è un
privilegiato convertibile di una società minuscola, che si toglie. **Non ancora controllato**: quante di queste serie hanno le barre su Alpaca e quante superano la soglia degli scambi. Casi al mese nel 2019: da 4 a 18.
Negli anni di tassi alti (2022-2023) le emissioni sono probabilmente molte meno.

Il minimo per leggere la prova: **400 operazioni nel 2016-2024 e almeno 25 in ogni anno**. Sotto, la prova si dice «non leggibile per pochi casi».

## Universo
* Emittente già quotato (le prime quotazioni di società nuove sono fuori).
* Privilegiati e azioni di deposito, oppure obbligazioni quotate, con valore nominale 25 $ (anche 1/1.000 o 1/40 di un privilegiato più grande, che vale 25 $), in dollari, su NYSE, Nasdaq o NYSE American.
* Fuori: convertibili, obbligatoriamente convertibili, diritti, warrant, unità, titoli di 50 $, 100 $ o 1.000 $, titoli in valute estere, obbligazioni a tasso solo variabile, fondi chiusi compresi (le loro serie restano fuori).
* Il primo giorno di barre su Alpaca deve cadere fra 7 giorni prima e 45 dopo il modulo, e il simbolo non deve avere barre precedenti.
* Controvalore scambiato il primo giorno almeno 100.000 $ e prima chiusura fra 23 e 27 $.

## Segnale e ora
Il segnale è la nascita della serie: il modulo 8-A12B e il prospetto col simbolo sono pubblici prima del primo giorno di borsa. Che oggi è il primo giorno si sa la mattina stessa. La soglia degli scambi e la fascia di prezzo si
leggono alle 15:45 del giorno di entrata (controvalore fino a quell'ora se ci sono le barre al minuto; con le sole barre del giorno si usa la barra intera e lo si scrive).

## Entrata, uscita, quote, spese
* **Entrata** in chiusura (ordine «cls», quote intere).
* **Uscita** in chiusura dell'**ultima seduta del mese** in cui la serie entra nel ricambio: il mese di entrata se dall'entrata all'ultima seduta ci sono almeno 3 sedute, altrimenti il mese dopo. Chi viene rimborsato o sparisce
  esce all'ultima chiusura disponibile.
* **Quota**: un ottavo del conto per serie (1.250 $ su 10.000 $, circa 50 quote). Se le serie aperte sono più di 8, tutte scalano allo stesso peso (100% diviso il numero); il ribilancio si fa solo quando entra o esce una serie.
* **Copertura**: PFF venduto allo scoperto per lo stesso valore delle serie comprate, ricalcolato a ogni entrata e uscita. Comprato più venduto al massimo 200%.
* **Spese**: sulle serie **0,15% per lato** (più prudente dello 0,05% della scheda: sono titoli sottili, e anche in asta si conta); PFF 0,05% per lato; tasse SEC e FINRA sulle vendite; 0,0043 $ per quota per lato nelle aste;
  prestito di PFF 3% l'anno; la cedola di PFF si paga, quelle delle serie si incassano; interessi sui contanti come in `prova_001/esame.py`; il ricavato dei corti non riduce il debito.
* Posizioni che non si possono aprire con 10.000 $: nessuna per il prezzo (una quota vale circa 25 $); il ricercatore riporta quanto è investito davvero.

## Versioni (tre, la prima è quella fissata)
1. **A (fissata)**: entrata in chiusura del primo giorno di borsa, uscita a fine mese del ricambio, coperta con PFF.
2. **B**: entrata in chiusura del sesto giorno di borsa (dopo le rivendite dei primi giorni), stessa uscita, coperta con PFF.
3. **C**: come A, senza PFF, sopra uno SPY tenuto al 100% (le serie al massimo al 100% del conto; si paga il 6,75% sul debito).

## Come può chiudere in guadagno un anno di borsa che scende forte
La versione A non ha borsa sotto: le serie comprate sono coperte con il fondo degli stessi titoli, quindi un anno di crollo conta solo per quanto le serie nuove vanno meglio o peggio di quelle vecchie.

## Il conto a mente
Circa 120 serie l'anno (2019), 15 sedute di media, quindi circa 7 aperte insieme, al 12% l'una. Con 1% di guadagno medio sopra PFF: 120 × 12% × 1% = 14%, meno le spese delle serie (120 × 12% × 0,30% = 4%), meno la
copertura (spese e prestito, circa 3%), più i contanti (circa 2%): **circa 9% l'anno, meno dello SPY degli stessi anni**. Ci arriva solo se il guadagno medio è almeno 1,4% a operazione, e non c'è uno studio che lo
dica. **Per questo la prova va in fondo alla fila**: il perché è chiaro e il conto è quasi sempre fuori dalla borsa, ma non promette di battere lo SPY.

## La lettura, scritta prima (2016-2024)
Passa la versione A se **tutte** queste cose sono vere:
1. **criterio del proprietario**: rende più dello SPY degli stessi giorni con una discesa non peggiore;
2. le due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra quello dello SPY, e serie differenza con lo sconto per le versioni), con `stock/ricerca/prova_001/esame.py` e `contanti=`, `sharpe_versioni=` e
   `n_versioni=3`, solo le versioni di questa prova;
3. segnale rimescolato: le stesse date e lo stesso numero di serie, ma comprando serie da 25 $ **già quotate da almeno un anno** prese a caso fra quelle dell'elenco: il criterio del punto 1 passa al massimo 5 volte su 100;
4. **esame intero** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita contato oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

Accanto, solo come informazione: spese doppie sulle serie; prestito di PFF zero e cinque volte più caro; solo privilegiati e solo obbligazioni; il guadagno medio per operazione con e senza copertura; mesi in guadagno su cento.

## Cosa deve succedere nel 2025-2026 per passare
Stesso codice, versione A, aperto una volta sola dopo esame e revisione: rende più dello SPY degli stessi giorni con una discesa non peggiore, e il guadagno medio per operazione sopra PFF resta positivo dopo le spese.

## Cosa la farebbe fallire
Le serie debuttano già sopra il prezzo che pagherà il fondo; lo scarto denaro-lettera mangia il guadagno; i guadagni vengono solo da un anno (per esempio la primavera 2020); PFF si muove in modo troppo diverso dalle serie
nuove (durata, cedola) e la copertura lascia il rischio dei tassi; le emissioni del 2022-2023 sono troppo poche; il simbolo non si ricostruisce per più di 2 casi su 10.
