# Prova 318: vendere allo scoperto chi annuncia che «valuta alternative strategiche»

Regole scritte il 31 dicembre 2026 da strategy-scout-azioni, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare
La società dice «stiamo valutando alternative strategiche»: il pubblico legge «la comprano» e il prezzo sale. In realtà circa due su tre non vengono comprate entro un anno e i conti che seguono sono peggiori del solito. Chi compra sul comunicato paga troppo.
Fonte: Hyun Jung Rim e Jenny Zha Giedt, «Mistaking Bad News for Good News? Mispricing of a Voluntary Disclosure», versione del 12 giugno 2023 (ssrn 4322045): 1.193 annunci raccolti a mano, reazione di circa +5% al comunicato e circa -10% nei sei mesi dopo; il calo c'è anche nelle società grandi e scambiate, e regge ai costi del prestito (lette le prime pagine). Lo stesso studio cita lavori precedenti (Oler e coautore) con lo stesso calo.
Chi perde: chi compra il titolo sperando nell'offerta.
Rischio contrario: chi viene comprato sale di colpo (noi siamo venduti).

## Parenti nel registro (solo nomi)
azioni 66, 70, 77, 144 (accordi per contanti già firmati, comprati), 311 (scioglimento, comprate), 27 (allarmi nei documenti). Domanda diversa: l'annuncio di una ricerca di compratori, prima di ogni accordo, venduto allo scoperto.

## Dati (controllati il 31 dicembre 2026, solo per contare)
* Ricerca nel testo della SEC (`efts.sec.gov/LATEST/search-index`, gratuita, dal 2001): con la sola frase «explore strategic alternatives» nei comunicati 8-K ci sono 141-240 documenti l'anno (2016: 191; 2018: 198; 2020: 240; 2022: 141; 2024: 150). Con «exploring strategic alternatives» 84 nel 2016 e con «evaluate strategic alternatives» 41: le frasi si sommano (con doppioni da togliere). Ogni risultato dà codice società (CIK), data di deposito e voci del comunicato.
* Ora esatta del deposito: `acceptanceDateTime` in `submissions` della SEC.
* Prezzi: `stock/ricerca/dati/barre_tutte.parquet`; società: `legame_tutte.parquet` con `attacca_serie()`; `correggi()` di `rettifiche.py`; barre a volume zero buttate. IWM: Alpaca, rendimento totale con i dividendi.
Richieste alla SEC: una ogni 2 secondi, nome generico.

## Segnale
Frasi cercate (tutte e sole queste, nei moduli 8-K e loro allegati): «explore strategic alternatives», «exploring strategic alternatives», «evaluate strategic alternatives», «evaluating strategic alternatives», «review of strategic alternatives».
Evento = primo documento di quella società con una delle frasi dopo almeno 365 giorni senza (si guarda dal 2014).
Si scarta l'evento se: il documento parla di un accordo definitivo già firmato (voce 1.01 con «merger agreement» o «definitive agreement» nel testo principale); la frase compare solo nelle avvertenze sulle dichiarazioni previsionali (si controlla che il paragrafo non sia quello che inizia o contiene «forward-looking statements»); il testo dice che la valutazione è conclusa («concluded», «completed its review») nello stesso paragrafo; la società è un fondo, una società veicolo (SPAC) o una fiduciaria.
Per questo si scarica il documento trovato (circa 2.000 in tutto). Prima del calcolo si controllano a mano 50 eventi presi a caso: se meno di 40 sono annunci veri, ci si ferma e si dice.
L'ora: nota all'`acceptanceDateTime`.

## Universo
Titoli NYSE, Nasdaq, NYSE American con serie in `barre_tutte`; alla vigilia dell'entrata prezzo di chiusura non corretto almeno 5 $ e scambi mediani di 20 sedute almeno 2 milioni di dollari al giorno. Fondi esclusi con un elenco proprio.

## Entrata, uscita, quote, spese
* Entrata: asta di chiusura della prima seduta intera che comincia dopo l'ora del deposito (si salta il balzo del comunicato). Se quel giorno vale la regola sul calo del 10% (regola SEC 201), si rimanda di una seduta, al massimo tre volte, poi si salta.
* Uscita: dopo 126 sedute, in asta di chiusura. Prima se: la società annuncia un accordo definitivo di vendita (voce 1.01 o comunicato con «definitive merger agreement»), chiusura della prima seduta dopo il deposito; uscita dal listino, ultima chiusura disponibile (se comprata, al prezzo pagato).
* Quote: 4% del conto a titolo (400 $ sul conto di partenza), al massimo 25 aperti; in più si saltano. Solo quote intere: si salta chi costa più di 400 $.
* Copertura: comprato IWM per lo stesso valore delle vendite aperte, riportato a pari il venerdì. Esposizione totale al massimo 200%.
* Spese di `stock/README.md`: 0 di commissione, tasse SEC e FINRA sulle vendite, scarto 0,05% per lato sulle azioni e 0,02% su IWM, aste senza scarto ma con 0,0043 $ per azione per lato, prestito 3% l'anno sul valore vero (accanto, solo informazione: zero, 15%, e senza i titoli oggi non facili da prestare), dividendi pagati sui venduti e incassati sul fondo, margine dei corti, interessi sui contanti, debito 6,75%.
Conto a 10.000 $: si dice quante posizioni non si aprono per il prezzo.

## Versioni (tre, fissata la V1)
* **V1 (fissata)**: tutto come sopra.
* V2: tenuta 63 sedute.
* V3: come V1 ma solo chi al comunicato è salito (dalla chiusura prima del deposito alla chiusura d'entrata, rendimento meno quello di IWM sopra zero).

## Conto a mente
Forse 100-150 eventi utili l'anno; con 25 posti e 126 sedute circa 50 operazioni l'anno × 4% del conto × 10% di calo relativo (se lo studio ha ragione) = circa 20 punti, meno prestito e spese circa 3, più interessi sui contanti. Può superare la borsa in un anno medio; con metà dell'effetto no.
Anno di borsa in forte calo: le vendite sono coperte da IWM, quindi il guadagno viene dalla differenza e può restare positivo.

## Lettura scritta prima
1. Criterio del proprietario: la V1 rende più dello SPY degli stessi giorni (2016-2024) con discesa peggiore non superiore.
2. Due probabilità di battere lo SPY almeno 0,80: Sharpe sopra quello dello SPY, e serie differenza con lo sconto, con `stock/ricerca/prova_001/esame.py` (`contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Esame intero con `stock/ricerca/giudizio.py`: nessun anno del 2016-2024 in perdita (oltre gli interessi sui contanti), t robusto almeno 3, probabilità almeno 0,80.
4. Segnale rimescolato: 200 giri con le stesse date d'entrata e titoli presi a caso dall'universo di quel giorno (stessa fascia di scambi); il criterio del punto 1 deve passare al massimo in 5 giri su 100.
Informazione, non decide: V1 meno la stessa regola con titoli a caso, anno per anno.

## Secondo periodo
Solo con tutto passato e il PASS del revisore: stesso codice dal 1° gennaio 2025; passa se rende più dello SPY degli stessi giorni con discesa peggiore non superiore.

## Cosa la fa fallire
Le acquisizioni a sorpresa che mangiano il calo degli altri; molte società piccole non prestabili; un solo anno in perdita; il controllo a mano del segnale sotto 40 su 50.
