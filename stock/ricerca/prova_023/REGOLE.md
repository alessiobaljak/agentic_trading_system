# Prova 23: i riacquisti di azioni con i dati puliti (regole scritte prima del calcolo, 12 dicembre 2026)

## Perché e cosa è già stato visto
Nella prova 22 il segnale «riacquisti degli ultimi 4 trimestri diviso la capitalizzazione» (Ikenberry, Lakonishok e Vermaelen 1995 *JFE*; Grullon e Michaely
2004 *JF*; Peyer e Vermaelen 2009 *RFS*) è stato il più pulito di 22 prove: 10% per lato, in pari, tenuta 63 giorni, Sharpe 0,97, t robusto 3,05, rendimento
5,0% l'anno, discesa più grande −6%, beta +0,05, nessun anno negativo, ma trovato fra **108 varianti** (probabilità con sconto 0,49) e con due difetti di dati
(`prova_022/RISULTATI.md`, `VERIFICA.md`). **Il segnale è già stato visto: questa prova è della stessa famiglia della 22** («riacquisti ed emissioni»). Perché
riprovarlo: chi ha ragione dei riacquisti sono i dirigenti, che comprano quando credono che l'azione valga più del prezzo (e il mercato reagisce piano, perché
il dato sta in un documento trimestrale); chi perde sono i venditori che non lo sanno. Se il segnale è vero, i due difetti dei dati lo cambiano poco; se è un
caso della ricerca fra 108 varianti, con dati puliti e una regola sola svanisce. Stima nostra, non misura: 5-7% l'anno, probabilità 0,30 che regga.

## Cosa cambia rispetto alla prova 22 (solo i tre punti dei dati; il segnale è lo stesso)
**(a) Anche le società uscite dalla borsa.** Misurato oggi: dei 1.472 simboli dell'universo (`giornalieri_universo_500.csv.gz`) **172 non sono nell'elenco attuale
della SEC** (`dati/sec_company_tickers.json`), cioè il 6,9% delle righe prezzo-giorno; 125 di questi 172 hanno un nome nell'elenco Alpaca (`elenco_titoli()`,
`dati/titoli_alpaca.csv`), 47 no. Come si copre, nell'ordine, senza scelte a mano:
1. nome normalizzato (maiuscolo, senza punteggiatura, senza «INC, CORP, CO, LTD, PLC, HOLDINGS, CLASS A/B, THE») dell'elenco Alpaca confrontato **per uguaglianza
   esatta** con i nomi normalizzati di `https://www.sec.gov/Archives/edgar/cik-lookup-data.txt` (nome:CIK); si accetta solo se il nome dà **un solo** CIK;
2. controllo dell'abbinamento con `data.sec.gov/submissions/CIK##########.json`: serve almeno un 10-K o 10-Q depositato nei 400 giorni prima dell'ultimo giorno di
   prezzo del simbolo, e il nome attuale o uno dei `formerNames` uguale al nome Alpaca; senza questo controllo l'abbinamento si scarta;
3. i simboli senza nome (47) e quelli senza abbinamento unico o senza controllo restano **fuori**, e si scrive quanti sono.
`scarica_sec.py` della prova 22 si lancia sui CIK nuovi (al massimo circa 250 chiamate, 2 al secondo, intestazione `User-Agent: ricerca-azioni/1.0`, mai dati
personali). **Si scrive in `RISULTATI.md`**: simboli abbinati su 172, quota di righe prezzo-giorno con CIK prima (misurata dalla 22: 95,4% con dati SEC) e dopo.
**Limite noto oggi**: dall'indirizzo condiviso di questa sessione `www.sec.gov` risponde 403 («Request Rate Threshold Exceeded», provato il 12 dicembre alle
14:43 sul file `cik-lookup-data.txt`); `data.sec.gov` risponde. Se al momento del calcolo il file ancora non risponde, la parte (a) **non si fa** (si scrive
«non eseguita: file bloccato») e la prova va avanti con (b) e (c); non si cerca un'altra fonte di nomi a prova iniziata.

**(b) Capitalizzazione con prezzi non aggiustati.** Nella 22 il denominatore era azioni (copertina del documento, nel valore di allora) × prezzo **aggiustato per
frazionamenti e dividendi**: i due numeri non erano nelle stesse unità. Ora: capitalizzazione alla data di deposito f del documento = `Close` **non aggiustato**
(Alpaca `raw`, `dati/p20_raw_universo.csv.gz`) dell'ultimo giorno di borsa ≤ f × azioni in circolazione di quella copertina; poi, fino al deposito
successivo, la capitalizzazione del giorno t = quella del giorno f × (chiusura aggiustata **solo per frazionamenti**, `dati/p20_split_universo.csv.gz`, del giorno t
/ la stessa del giorno f). Un frazionamento fra f e t non cambia la capitalizzazione. I riacquisti restano i dollari del primo deposito (`PaymentsForRepurchaseOfCommonStock`,
somma di 4 trimestri singoli consecutivi, costruiti come `segnali22.trimestri_flusso`); la sola riga che cambia in `segnali22.py` è il denominatore.

**(c) Solo la data in cui il dato era pubblico.** Il valore dei riacquisti entra alla chiusura del primo giorno di borsa dopo la data di deposito (`filed`) del
documento che lo contiene per la prima volta (mai i valori riformulati dopo); le azioni in circolazione valgono dal primo giorno di borsa dopo il `filed` del
documento di copertina; il controllo `controlla_deposito` della prova 22 resta, più un secondo controllo nuovo: un asserto che la capitalizzazione del giorno t
non usi nessun deposito con data > t−1 (si scrive il numero di righe controllate). Nessun valore vale più di 400 giorni dopo la pubblicazione.

## Dati (tutti già in casa tranne i CIK nuovi)
Prezzi aggiustati `giornalieri_universo(500)` per i rendimenti; universo = le 500 azioni più scambiate del mese prima (come la 18); SPY; `dati/p22_sec/` (documenti
tagliati al 31 dicembre 2024); `dati/p20_raw_universo.csv.gz` e `p20_split_universo.csv.gz` (1.472 simboli, già in casa); i CIK nuovi da (a).

## Varianti: una regola principale e due controlli (contate da `griglia.py`, `python3 -I stock/ricerca/prova_023/griglia.py`)
1. **Principale, fissata ora**: riacquisti/capitalizzazione, 10% per lato (50 azioni), in pari (lato corto = il 10% con il valore più basso, prestito 3%), tenuta 63.
2. Controllo: stessa cosa, tenuta 21.
3. Controllo: tenuta 63, lato corto = SPY per lo stesso valore.
Totale 3 varianti, 1 famiglia (la stessa della 22). Motore: `prova_018/fabbrica.py` (entrata e uscita all'asta di chiusura, portafogli sovrapposti, il segnale usa
solo dati fino alla chiusura del giorno t e si guadagna dal giorno dopo), costi come la 18/22: commissione 0,02% sulle 100 azioni più scambiate del mese, 0,05% sulle
altre, 0,01% su SPY, tassa SEC 0,00206% sulle vendite, prestito 3% annuo; minimo 50 titoli con segnale, sotto non si opera (e si conta quanti giorni).

## L'esame (come la prova 18)
`prova_001/esame.py` più `prova_018/conto.py`, V simmetrica e settimane efficaci. **Conto ufficiale con N = 111** (le 108 della prova 22 + queste 3, perché il segnale nasce
da quella ricerca) e famiglie con `gruppi` (taglio 0,5); accanto, non ufficiale, lo stesso con N = 3. Candidata solo se, sulla variante principale: probabilità con sconto
almeno 0,80, ogni anno 2016-2024 positivo, t robusto almeno 3, beta fra −0,3 e +0,3, batte lo SPY con probabilità 0,80. I due controlli servono a vedere se il risultato è
stabile (stesso segno e stessa grandezza): non sostituiscono la principale. Si scrive anche l'effetto di ogni cambio dei dati (a, b, c) da solo, per vedere quale pesa.
Il paragone con la prova 22 (Sharpe 0,97 e t 3,05) va detto ma **non** serve per decidere.

## Periodo chiuso (`stock/VAULT.md`)
Il calcolo e il giudizio si fermano al 31 dicembre 2024; nessun documento depositato dopo si scarica. Se la prova passa esame e revisione, si apre **una volta sola** con lo stesso
codice: servono (1) i documenti SEC depositati dal 1° gennaio 2025 (stessi CIK, stesso codice di `scarica_sec.py` senza il taglio, compresi i CIK di (a)), (2) prezzi Alpaca
aggiustati, `raw` e solo-frazionamenti del 2025-oggi per il nuovo universo (500 più scambiate del mese prima, stessa regola), (3) SPY. Condizioni scritte ora: rendimento netto positivo,
Sharpe almeno metà di quello dello sviluppo, discesa più grande non oltre 1,5 volte, e batte lo SPY.

## Cosa si consegna
`RISULTATI.md` come la 18, più: quota di righe con CIK prima e dopo (a), simboli abbinati, giorni senza posizione, i controlli di data (c), l'effetto di ogni cambio dei dati da solo.

## Limiti dichiarati prima
Simboli cambiati nel tempo non agganciati; i riacquisti sono solo il concetto `PaymentsForRepurchaseOfCommonStock` (le società che usano altri concetti non hanno segnale); il
quarto trimestre è dedotto da progressivi; società con più classi di azioni (si prende il valore più grande depositato lo stesso giorno); i premi pubblicati si sono indeboliti.
