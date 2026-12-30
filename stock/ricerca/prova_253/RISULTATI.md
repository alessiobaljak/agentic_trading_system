# Prova 253: chi entra nel Russell 2000 a giugno. Risultati (30 dicembre 2026)

## Riepilogo
**Esame intero: no** (t robusto 2,42 sotto 3; 2 anni in perdita oltre gli interessi, 2018 e 2022, al massimo 1). Lettura scritta prima **non passata**: il 2025-2026 non si apre.

Da leggere insieme al resto:
* **La ricostruzione delle entranti è debole.** L'elenco ufficiale 2016-2024 non si è trovato. Con un sostituto (i portafogli del fondo iShares Russell 2000 alla SEC) solo il **44%** delle entranti ricostruite del 2020-2023 risulta nuovo nel fondo (40%, 44%, 33%, 69%): sotto la metà in tre anni su quattro. Il 2024 non è verificato.
* Con i giorni efficaci fermi ai giorni veri (2.264, l'esame ne conta 2.842) il t scende da 2,42 a **2,16**: non passa comunque.
* Gli eventi sono 8 (2017-2024): nel 2016 il conto tiene solo lo SPY.

| Condizione, V1, 2016-2024 | Numero | Esito |
|---|---|---|
| 1. Rende più dello SPY, discesa non superiore | conto +229,0% contro +235,3%; discesa -33,7% contro -33,7% | no |
| 2. Due probabilità di battere lo SPY almeno 0,80 | Sharpe sopra lo SPY 0,48; differenza con lo sconto 0,29 | no |
| 3. Rimescolato: criterio 1 passa al massimo 5 giri su 100 | 0 su 100 | sì, ma vuoto: non passa nemmeno il segnale vero |
| 4. Esame intero | t 2,42; probabilità 0,98; anni in perdita 2018 e 2022 | no |

Sul rimescolato: il lungo meno corto vero è +0,60% a evento; la media dei titoli a caso è +0,40% e 36 giri su 100 fanno almeno quanto il vero. Il segnale non si distingue dal caso.

## La prova come è scritta, e scala di tempo
`REGOLE.md` (nella stessa cartella, non modificata). In breve dal testo: «**Entrante** = posizione 1001-3000 quest'anno e [...] oltre la 3000 (o non quotata) alla classifica dell'anno prima»; «Entrata all'asta di apertura della seconda seduta dopo il giorno di classifica. Uscita all'asta di chiusura del giorno di ricostituzione»; «V1 (**fissata**): 30% lunghi e 30% corti. V2: lunghi 30% al posto di SPY, senza corto. [...] V3: come V1 ma entrata 10 sedute prima della ricostituzione». Scala: giornaliera. Conto di partenza 10.000 $.

## Implementazione
Tutto in `stock/ricerca/prova_253/` (nessun salvataggio in git, per vincolo): `scarica.py` (barre grezze, frazionamenti), `classifica.py` (classifica ed entranti), `copertura_2015.py` e `copertura_2015_b.py`, `finestre.py` (barre corrette e aste), `prova.py` (conto, rimescolato, esame), `controlli.py`, `sostituto.py`; fonti delle date `cerca_sec.py`, `date_sec.py`, `date_sec_b.py`. Dati in `stock/ricerca/dati/p253/` (53 MB). Ordine: `scarica frazionamenti`, `scarica barre`, `classifica`, `copertura_2015`, `finestre`, `prova`, `controlli`, `sostituto`. Seme 253. Commit non letto.

Che le regole fossero salvate in git è stato controllato solo con lo stato dei file (nessuna modifica in sospeso), non con la storia.

## Varianti provate
Tre versioni (V1, V2, V3), `n_versioni=3`, registrate in `varianti.csv`. Ci sono **6 righe**: un primo calcolo e uno dopo la correzione delle serie doppie (AMBIGUITA, punto 18). Parametri identici. Primo calcolo: V1 +228,6%, V2 +241,0%, V3 +238,6%; stesso esito. Accanto, solo come informazione: prestito zero, debito compensato, scarto anche in asta. Il rimescolato sono 100 giri di controllo.

## Risultati (2016-2024)
| | conto finale | totale | annuo | discesa | Sharpe oltre contanti | t | P Sharpe sopra SPY | P differenza scontata |
|---|---|---|---|---|---|---|---|---|
| SPY | | +235,3% | 12,19% | -33,7% | 0,734 | | | |
| **V1** | 32.896 $ | +229,0% | 11,95% | -33,7% | 0,720 | 2,42 | 0,48 | 0,29 |
| V2 | 34.135 $ | +241,4% | 12,41% | -33,7% | 0,738 | 2,49 | 0,50 | 0,50 |
| V3 | 33.872 $ | +238,7% | 12,32% | -33,7% | 0,739 | 2,49 | 0,51 | 0,51 |

V2 e V3 rendono più dello SPY con la stessa discesa (le differenze sono alla sesta cifra decimale: a rigore è «superiore» per un soffio). Non sono la versione fissata e non passano né le probabilità né l'esame. Tutte e tre: 2 anni in perdita (2018, 2022), gli stessi contando col composto o con la somma.

Accanto, V1: prestito zero +231,9%; debito compensato dal ricavato del corto +235,7%; scarto anche in asta +228,1%; solo SPY senza finestre +235,3% (controllo del motore).

### Lungo meno corto, anno per anno (V1, rendimento medio nella finestra)
| anno | comprate | lungo | IWM | lungo meno corto | effetto sul conto, netto | V3 sul conto |
|---|---|---|---|---|---|---|
| 2017 | 92 | -1,5% | +1,4% | -2,9% | -0,85% | +0,3% |
| 2018 | 111 | +10,9% | +5,7% | +5,1% | +1,54% | +0,9% |
| 2019 | 82 | -3,1% | +2,7% | -5,8% | -1,72% | +0,8% |
| 2020 | 88 | +12,8% | +3,7% | +9,1% | +2,75% | +3,2% |
| 2021 | 209 | +23,7% | +8,2% | +15,5% | +4,68% | -0,3% |
| 2022 | 173 | -4,4% | -1,2% | -3,2% | -0,97% | -0,3% |
| 2023 | 94 | +3,7% | +3,8% | -0,1% | -0,02% | -0,0% |
| 2024 | 121 | -10,6% | +2,3% | -12,9% | -3,88% | -2,2% |

Positivo in 3 anni su 8 (2018, 2020, 2021), il guadagno maggiore nel 2021; il 2024 è il peggiore. `entranti.csv` contiene le sole entranti con scambio di almeno 1 milione; 3 di loro non avevano prezzo d'entrata, quindi nel conto sono 970.

Contro lo SPY anno per anno (V1): 2017 -1,44; 2018 +1,11; 2019 -2,66; 2020 +2,69; 2021 +5,28; 2022 -1,16; 2023 -0,61; 2024 -5,09 punti. Conto oltre gli interessi (composto): 2016 +11,7%, 2017 +19,3%, 2018 -5,4%, 2019 +26,5%, 2020 +20,7%, 2021 +34,0%, 2022 -21,4%, 2023 +20,4%, 2024 +14,7%.

### Costi, quote, margine
Per evento, sul conto: ordini e tasse 0,03-0,06%, interessi 6,75% 0,21-0,33%, prestito IWM 0,09-0,15%. Quota per nome 32-76 $. **48 entranti su 970** hanno un prezzo più alto della quota e con quote intere non si comprerebbero. IWM corto: 26-44 azioni intere. Margine minimo: patrimonio 2,1 volte il richiesto, nessuna chiusura forzata.

## Variante migliore e sensibilità
Per rendimento V2 (+241,4%; Sharpe 0,738 contro 0,734 dello SPY). Nessuna versione si stacca dallo SPY. Anticipare o spostare l'entrata (V3) cambia molto il singolo anno (2021: da +4,7% a -0,3% sul conto): il risultato annuale dipende dal giorno d'entrata.

## Anomalie e possibili errori di motore o dati
1. **`ricerca/dati/conti/` non ha il numero di azioni di molte società grandi** (314-658 per anno senza azioni: per esempio MRK, V, BMY, FDX, UPS, LMT nel 2019). Per Merck l'interfaccia della SEC ha il dato e l'insieme di dati usato no [probabile: contiene solo le voci dei prospetti principali; non verificato fino in fondo]. In più 585-862 serie per anno non hanno numero SEC da `legame` (ANTM, SQ, BK, UTX nel 2019). Le posizioni quindi scivolano: la 3000ª della ricostruzione vale 47-161 milioni di dollari e la 1000ª 2,6-4,4 miliardi. Tra le «entranti» finiscono così società che non lo sono.
2. **Serie doppie** sotto due simboli con numeri SEC diversi (4-8 per anno fra le classificate): corretto dentro la prova dopo il primo calcolo.
3. Quotate l'anno prima ma senza azioni note (41-174 per anno): posizione ignota, escluse dalle entranti.
4. Controllo dei prezzi: nessuna asta lontana dalla barra oltre il 10%; 13 salti di un giorno oltre il 60% (biotecnologiche, plausibili, non verificati uno per uno); 6 senza barra all'uscita (chiuse all'ultima chiusura); 1 frazionamento dentro la finestra.
5. **Aste e frazioni**: la prova compra frazioni di azione alle aste. [Da verificare: su Alpaca gli ordini frazionari non sarebbero ammessi con «opg» e «cls».]
6. Sostituto dell'elenco: confronto per nome, può perdere corrispondenze; 2016-2019 non fatto; la riga 2024 di `sostituto_elenco.csv` (0 nuove) **non vale**: il portafoglio del 30 giugno 2024 non sembra contenere la ricostituzione del 28 giugno [ipotesi]. La correzione (usare il 30 settembre) è stata fermata da un blocco del controllo delle aree e non è stata rifatta.

## Blocchi incontrati e cose da sapere
* Il controllo delle aree ha fermato tre comandi: uno con un percorso corto (`web`), due modifiche con `sed` (`diag.py`, `sostituto.py`). Dopo il primo ho letto le pagine web con un programma che non salva niente; la diagnosi e il 2024 del sostituto non sono stati rifatti.
* L'archivio web (web.archive.org) è bloccato dalle regole di uscita: non aggirato.
* Cercando l'indirizzo degli elenchi ufficiali, un indirizzo del **2025** di FTSE Russell ha risposto: ho guardato solo che fosse un PDF, senza leggerlo né salvarlo. Nessun dato del 2025-2026 è nei calcoli.
* Le date 2015 e 2016 di classifica vengono da documenti che danno i valori «al» 27 o 29 maggio, non da un comunicato che le chiami giorno di classifica.

## Varianti non previste che proporrei (non eseguite)
Nessuna di strategia. Solo, se si volesse giudicare davvero l'idea, una prova nuova con azioni in circolazione dal frontespizio dei bilanci (`EntityCommonStockSharesOutstanding`, interfaccia XBRL della SEC), con regole scritte prima.

## Domande aperte
1. `ricerca/dati/conti/` va completato con il numero di azioni del frontespizio? Lo decide la sessione principale: serve a ogni prova che usa la capitalizzazione.
2. Il confronto col fondo IWM vale come «elenco ufficiale» ai fini di «coincide per meno della metà»? Le regole non lo prevedono.

## Letture delle regole che ho dovuto scegliere
Tutte in `AMBIGUITA.md` (punti 1-19). Le più pesanti: deposito di azioni più recente con ripiego sulla media ponderata; frazionamenti dal giorno di deposito; quotata senza azioni = non entrante; 2015 impossibile (Yahoo copre il 34%, soglia fissata al 90%) ed eventi dal 2017; scarto 0 in asta; pesi fissi all'entrata; IWM arrotondato per difetto.
