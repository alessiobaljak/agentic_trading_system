# Il piano di miglioramento delle strategie nel paper delle azioni (aperto il 30 dicembre 2026)

**Obiettivo**: più dello SPY degli stessi giorni con discesa non peggiore; nessun anno in perdita nel 2016-2024 oltre gli interessi (esame dal 31/12/2026); base 10.000 $. Ogni variante entra **accanto** all'originale; nessuna
strategia si spegne. Si guarda solo fino al 31/12/2024. Guadagni e probabilità qui sotto sono **stime del miglioratore, non misure**.

## Le voci in fila dal 1° gennaio 2027 (guadagno se riesce × probabilità)
Accese solo quattro (il proprietario, 31/12/2026: «Ok solo queste 4»): la notte con il modello (176), la regola sul VIX (34), le feste a leva 2 (20) e il conto insieme (224, è del regista: non sta qui).
**Obiettivo dal 1° gennaio 2027**: ogni mese in guadagno quando si può, **ogni anno sempre**, senza rendere meno dello SPY. Ognuna delle tre ha un anno in perdita (34 e 176: 2018; 20: 2022; `../paper/CONFRONTO_SPY.md`). Le probabilità sono di passare anche «nessun anno in perdita».

| # | Strategia | Cosa si cambia e perché (motivo economico) | Dato | Cosa la fa fallire | Stima | Stato |
|---|---|---|---|---|---|---|
| A | La regola sul VIX (34) | La quota cambia con la variabilità: di più quando lo SPY è calmo, di meno quando è agitato (il guadagno atteso non cresce quanto il rischio; Moreira e Muir 2017) | in casa | crollo che parte dalla calma; debito; l'effetto è solo più leva | +1/+4 punti l'anno; circa 10 su 100 | **provata il 1/1/2027 (prova 344): non passa**; 13,0% l'anno contro 17,3% dell'originale e 14,4% dello SPY; l'originale resta |
| D | La notte con il modello (176) | Lo SPY venduto al posto dei 25 titoli venduti: la commissione è per azione, quella della gamba venduta quasi sparisce; il modello impara già il rendimento meno lo SPY. Stessi titoli comprati | in casa | i titoli venduti rendevano più di quanto costano; notti più mosse | 0/+6 punti l'anno; circa 15 su 100 | **provata il 1/1/2027 (prova 348): non passa**; 16,2% l'anno contro 23,2% dell'originale e 13,6% dello SPY; l'originale resta |
| B | La notte con il modello (176) | Più somma (fino al 200%) quando il VIX è alto: chi offre liquidità è pagato di più quando gli altri ne hanno più bisogno (Nagel 2012). La 178 ha provato solo a ridurre con la variabilità della strategia; la 112 è un'altra strategia | in casa | le perdite crescono con la somma; il debito; spese d'asta con conto piccolo | +2/+5 punti l'anno; circa 5 su 100 | **provata il 1/1/2027 (prova 350): non passa**, 5 condizioni su 7; 34,1% l'anno contro 23,2% dell'originale e 27,7% della stessa leva fissa; 2018 ancora in perdita |
| C | Le feste a leva 2 (20) | La stessa dose della voce A sulla finestra delle feste (a variabilità alta il premio per unità di rischio è più basso) | in casa | la dose riduce una perdita ma difficilmente la trasforma in guadagno | circa 0; circa 4 su 100 | non si scrive: la dose della voce A non ha aggiunto niente (prova 344) |

## Voci nuove del 2 gennaio 2027 (solo motivo economico, nessun filtro scelto su un anno)
| # | Strategia | Cosa si cambia e perché | Dato | Cosa la fa fallire | Stima | Stato |
|---|---|---|---|---|---|---|
| E | La regola sul VIX (34) | La variabilità appena vista si misura con le barre di 5 minuti più la notte invece che con 10 chiusure: meno rumore nel premio (lo studio di partenza usa dati dentro la giornata) | in casa (barre al minuto 2016-2024) | i giorni che cambiano sono pochi e a caso; lo studio guarda a mesi, la regola a giorni | 0/+3 punti l'anno; meglio dell'originale circa 35 su 100; passa tutto circa 4 su 100 | **regole scritte** (`../ricerca/prova_361/REGOLE.md`, visto in `VISTO_361.md`); nessun calcolo |

**Non sono prove, sono scelte del proprietario** (guadagno di costo, non di segnale; l'esame conta già al netto degli interessi, quindi non cambiano l'esito):
* **Feste a leva 2 (20), fondo a leva al posto del debito**: già misurato (prova 205, 2016-2024 a leva 2: 20,7% contro 18,6% l'anno, discesa −26,0% contro −27,3%; oggi circa 0,5-1 punto). Il 28/12 il consiglio fu ritirato perché nel conto c'erano altre parti ferme che coprivano il debito: dal 31/12 le feste sono sole, quel motivo non c'è più. Serve il suo sì e la revisione degli ordini.
* **Soldi fermi in un fondo di buoni del Tesoro** (feste fuori circa metà dei giorni, regola sul VIX molto meno): stima 0,5-2 punti l'anno a seconda dei tassi, solo sul conto vero (il conto demo di Alpaca non paga cedole: da ricontrollare), meno lo scarto di circa 10 giri l'anno. Il 12/12 sulle crypto l'interesse sulla garanzia fu messo da parte «per ora».

**Cercato e non scritto**: notte (176) senza chi ha i conti stanotte (il modello della prova 184 riceveva già la data prevista dei conti: quasi un doppione, e un taglio a mano sarebbe scelto dopo aver visto); ricompra dei venduti più tardi nella mattina (il motivo non dice da che parte va); feste in altro strumento o altra finestra (già nella griglia della 20); feste con obbligazioni fuori finestra e regola sul VIX con obbligazioni o all'apertura (40, 41 e parenti); leva, stop e presa di profitto (già provati). Per la 176 e per la 20 **nessuna voce nuova con un perché forte**.

## Uscite dalla fila (restano scritte, con il motivo)
* Il rimbalzo del Nasdaq (35), più borsa quando è calma (60), la paura a breve (50): non sono fra le quattro accese. La 35 e la 50 erano già state provate (256, 265) e non erano passate; la 60 non è mai stata scritta.
* La 176 riaddestrata ogni tre mesi (258): provata, non passa (4 condizioni su 7). Resta il modello annuale.
* La 176 che impara al netto della commissione: quasi un doppione della 194; non si scrive.
* La verifica della 176 con le società mancanti: chiusa il 31/12, la 176 resta com'è.

## Fuori dall'elenco: cose già misurate o di altri
* La notte con il modello a leva 1,5 (prove 180 e 193): già misurata, non si ricalcola. Restano gli ostacoli veri (le aste chiedono 30.000 $, i 10.000 $ non bastano).
* Le strategie del paper **insieme**: è il lavoro del regista (`../insieme/`), non di questo piano.
* Leva sulle singole strategie (prove 118, 119, 121, 205), scelta al netto della commissione (194), uscita senza aste (199), pesi e numero di titoli (178, 197), stop e prese di profitto (182, 183): già provate.
* Il prestito dei corti facili che Alpaca non fa pagare (riga del `../backlog.md`): è un errore di conto del paper, non un guadagno di una regola.

## Diario delle voci
* **30/12/2026**: piano aperto. Scritte le regole della voce 1 (prova 256). Nessun rendimento calcolato.
* **30/12/2026, voce 1 chiusa** (`../ricerca/prova_256/RISULTATI.md`): il paniere fa 5,2% l'anno con discesa −53,9%; lo SPY 14,4% e −33,7%; l'originale sul solo Nasdaq, rifatto a leva 1,5, 18,1% e −19,0% (t 2,92 con i giorni efficaci limitati ai veri). Aggiungere indici e settori peggiora: l'originale resta com'è. Regole salvate prima del calcolo; la frase sulla prova 119 (leva dell'originale già vista da chi ha scritto) risulta da questo diario.
* **30/12/2026, voce 2**: scritte le regole (prova 258). Nessun rendimento calcolato.
* **31/12/2026, voce 4**: doppioni controllati per nome, scritte le regole (prova 265). Nessun rendimento calcolato.
* **31/12/2026, voce 6**: scritte le regole (`verifica_notte_prezzi_completi/REGOLE.md`). Contate le società senza rendimenti (`conta.py`): 24 delle 31 mancano in almeno un giorno, 1.814 giorni-società su 23.751, 156 mesi-società; modelli di oggi, riallenamento solo accanto; circa 2.520 richieste ad Alpaca. Nessun rendimento calcolato.
* **31/12/2026, voce 6 chiusa** (`verifica_notte_prezzi_completi/RISULTATI.md`): con le società 30,17% l'anno e discesa −8,58% contro 30,41% e −8,64%; t 6,94 contro 6,96; stessi anni in perdita. Dentro il caso su tutti e quattro i punti; riallenando (informazione) 29,13% e −7,98%. La 176 resta com'è.
* **1/1/2027**: piano rifatto sulle quattro accese. Voce A: doppioni controllati solo per nome (parenti 34, 36, 40-42, 60, 118, 119, 121), scritte le regole (prova 344), 3 versioni, fissata il tetto 1,5. Nessun rendimento calcolato.
* **1/1/2027, voce A chiusa** (`../ricerca/prova_344/RISULTATI.md`): la versione fissata fa 13,0% l'anno con discesa −14,6% (originale 17,3% e −16,4%, SPY 14,4% e −33,7%), esame intero no (2018, t 2,69); la dose supera solo 105 rimescolamenti su 1.000. La voce C non si scrive. Prossima: voce B.
* **1/1/2027, voce D (prima della B)**: rivista la B; prezzo minimo, scelta al netto della commissione e numero di titoli risultano già provati (194, 197, 178): non si rifanno. Doppioni controllati per nome, scritte le regole (`../ricerca/prova_348/REGOLE.md`), 3 versioni, fissata lo SPY al posto di tutti i venduti. Nessun rendimento calcolato.
* **1/1/2027, voce D, calcolo fermato** (`../ricerca/prova_348/RISULTATI.md`): l'originale rifatto torna (differenza 1e-16); la notte dello SPY di Yahoo non torna con quella della tavola (20 notti oltre 0,10%, 3,8 punti; le aste ufficiali danno ragione a Yahoo in 17). Proposta: gamba SPY sui prezzi d'asta di `dati/aste1500`, da salvare nelle regole prima del calcolo.
* **1/1/2027, voce D chiusa** (`../ricerca/prova_348/RISULTATI.md`): la V0 fa 16,2% l'anno con discesa −12,9% (originale 23,2% e −9,0%, SPY 13,6% e −33,7%), anni in perdita 2018, 2019, 2022; 2 condizioni su 7. I 25 venduti in titoli valgono più delle commissioni che costano: la gamba venduta pesa −1,2 punti l'anno in titoli e −7,1 con lo SPY. Periodo chiuso non aperto. Resta la B.
* **1/1/2027, voce B**: doppioni controllati per nome, scritte le regole (`../ricerca/prova_350/REGOLE.md`), 3 versioni, fissata la somma proporzionale al VIX fra 1 e 1,9, confronto con la leva fissa media; i numeri già visti in `VISTO_350.md`. Nessuna altra voce scritta con stima migliore. Nessun rendimento calcolato.
* **1/1/2027, voce B chiusa** (`../ricerca/prova_350/RISULTATI.md`): la V0 fa 34,1% l'anno con discesa −15,2% (originale 23,2% e −9,0%, somma media fissa 27,7% e −11,0%, SPY 13,6% e −33,7%); mancano la condizione sulla sola leva (probabilità 0,52) e il 2018 (−2,9%). Senza 2020 e 2021 il vantaggio sulla leva fissa è 0,3 punti. Periodo chiuso non aperto. Nel piano non restano voci da provare.
* **2/1/2027**: tre voci cercate da motivo economico; scritta la E (prova 361, la regola sul VIX con la variabilità dentro la giornata; doppioni controllati per nome; 3 versioni, fissata barre di 5 minuti più notte su 10 sedute). Fondo a leva e fondo di buoni del Tesoro: scelte del proprietario, non prove. Nessun rendimento calcolato.
