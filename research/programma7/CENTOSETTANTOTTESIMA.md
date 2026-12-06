# Prova 178 — G1 e F5 con l'esposizione che cambia nel tempo fra 200%, 300% e 400% (strategia separata)

Regole scritte il 6 dicembre 2026 da strategy-improver, **prima di ogni calcolo**: nessun risultato di questa prova è stato guardato.
Richiesta del proprietario (6 dicembre 2026): «non c'è qualcosa che puoi controllare o testare per capire quando usare 200 o 300 o 400,
insomma un dinamismo e non sempre un valore statico? [...] nel caso avviamo una strategia separata dalle attuali». Il numero 178 segue la 177
(ultima riga del riepilogo del registro vista il 6 dicembre). La esegue strategy-researcher (prima in modalità verifica: le ambiguità si
chiudono e si ricommittano prima del calcolo), il giudizio lo dà backtest-auditor.
**Non spegne e non sostituisce niente**: G1 sul demo, G1, G1 neutra, G11, F5 ed eventi nel paper e il conto vero (spento) restano come sono.
Se passa, vive come strategia **nuova accanto alle altre** (nomi di lavoro «G1 dinamica» e «F5 dinamica»); il paper lo decide la sessione principale.

## Avviso onesto, da leggere per primo
Oltre il 200% di esposizione **si cambiano i limiti fissi** del conto vero (somma dei pesi, 60% per moneta: `docs/conto_vero.md`, punto 4b; nel
bot `somma_pesi_massima 2.5` e `peso_massimo_moneta 0.6`). **Li cambia solo il proprietario**, con una decisione scritta. Questa prova non lo
autorizza, nemmeno se l'esame è superato: un PASS vuol dire «sul passato, con queste regole, l'esposizione che cambia ha reso più del 200% fisso
senza più stop del 300% fisso», non «alzare i limiti». Con m = 2 il peso per moneta supera il 60% in alcuni giorni (G1 e F5 arrivano al 43,7% con
m = 1: 87% con m = 2); le prove 158 e 174 lo hanno già mostrato.

## Già provato (non si ripete)
* **Leva fissa**: prova 158 (G1, `NOVANTASEIESIMA.md`, `RISULTATI_NOVANTASEIESIMA.md`) e 174 (F5, `CENTOSETTANTAQUATTRESIMA.md`, `RISULTATI_CENTOSETTANTAQUATTRESIMA.md`):
  la leva non cambia lo Sharpe; il composto sale (G1 +1.758% / +6.699% / +24.443%; F5 +2054% / +6298% / +14157% con lo stop) ma **gli stop del conto vero
  salgono**: G1 1 stop a 300% e 2 a 400%; F5 3 a 300% e 6 a 400%; garanzia usata oltre il 100% per F5; probabilità che non sia fortuna 0,74-0,76 (G1) e 0,63-0,78 (F5) contro 0,80.
* **Frenare con la volatilità**: prova 173 (`RISULTATI_G1_VOL_BERSAGLIO.md`): no, taglia proprio i giorni in cui G1 guadagna di più (+87% l'anno nei giorni tagliati contro +37%),
  come le prove 42 e 155. **Quindi la volatilità non è un segnale di questa prova**: non si prova «riduci quando c'è agitazione».
* **Mercato su o giù** (`misure_g1/G1_F5_MERCATO_SU_GIU.md`): G1 e F5 guadagnano di più nelle settimane col Bitcoin giù (+1,94% e +2,16% contro +1,03% e +1,00%), ma la correlazione è −0,10:
  e il Bitcoin della settimana si conosce solo dopo. **Non si usa** come segnale (non è noto alla decisione); si scrive solo che, se un domani lo fosse, si apre un'altra prova.
* **Non provato**: livello di esposizione che cambia con il guadagno atteso (funding) e con la discesa del conto stesso. Quindi si prova, **sapendo** (lo dico prima) che i precedenti sono sfavorevoli
  a qualunque messa in tempo della leva (42, 155, 173).

## Cosa cambia (una sola cosa)
Le scelte delle monete e i pesi **non si toccano**: G1 = matrice `W` giornaliera di `research/programma7/prima.py` (`esegui`), F5 = `W5` settimanale di `research/programma6/controllo_parita.py`
(righe 29-38, `vq.pesi_banda`). Ogni giorno di decisione (G1: ogni mezzanotte; F5: ogni lunedì) il peso si moltiplica per **m(D) ∈ {1; 1,5; 2}**, noto a quel momento:
`W_variante(D) = m(D) × W(D)` (esposizione lorda 200%, 300%, 400%; garanzia 40%, 60%, 80% con leva 5). Fra due decisioni le quantità restano ferme, come oggi.

## I segnali (al massimo 2 regole, soglie fissate ora, nessuna scelta dopo i numeri)

### Regola 1 — il guadagno atteso dal funding (decide fra 1, 1,5 e 2)
* **Perché**: G1 e F5 vivono in buona parte del funding incassato fra le monete vendute (funding alto) e quelle comprate (funding basso): 24,7 punti l'anno su 70 per F5 con lo stop
  (`RISULTATI_CENTOSETTANTAQUATTRESIMA.md`). Il funding è la parte **prevedibile** del guadagno (si conosce al momento della decisione; il prezzo no) e **la scelta delle monete lo
  rende più largo o più stretto da un giorno all'altro**: quando il portafoglio scelto promette più funding per unità di esposizione, più esposizione compra più guadagno atteso; quando
  è stretto, la leva paga solo le spese e il rischio di prezzo. Non dipende dalla volatilità (che la 173 ha escluso) né dal mercato (non noto).
* **Numero**: `FA(D) = − Σ_j W[D,j] · S7[D,j] / Σ_j |W[D,j]|`, con `S7 = se.funding_7(pan, indice)` (il **funding recente per moneta che G1 e F5 usano già per scegliere**, `prima.py` riga 67),
  sommato su tutte le monete con peso non nullo; segno + = il portafoglio incassa funding. Dato per unità di esposizione (non dipende da m) e noto a mezzanotte.
* **Livello**: `r(D)` = quota dei valori `FA` dei **180 giorni precedenti** (G1) o delle **26 settimane precedenti** (F5), D escluso, che sono ≤ `FA(D)` (rango dentro il proprio passato:
  la soglia si adatta da sola ai regimi, nessun numero assoluto scelto guardando i dati). Servono almeno **90 giorni** (G1) o **13 settimane** (F5) di storia: prima, m = 1.
  `r < 1/3` → m = 1 (200%); `1/3 ≤ r < 2/3` → m = 1,5 (300%); `r ≥ 2/3` → m = 2 (400%).
* **Banda per non pagare spese a ogni oscillazione** (scritta ora): il livello cambia solo se `r` supera la soglia di **0,05**: da 1 a 1,5 serve `r ≥ 0,38`, da 1,5 a 1 `r < 0,28`,
  da 1,5 a 2 `r ≥ 0,72`, da 2 a 1,5 `r < 0,62`; si può saltare due livelli se `r` li attraversa (da 1 a 2 se `r ≥ 0,72`).

### Regola 2 — il freno sulla discesa del conto stesso (può solo riportare a m = 1)
* **Perché**: i costi veri della leva nelle prove 158 e 174 sono gli **stop** (F5 a 300%: 3, a 400%: 6) e arrivano quando il conto è già in discesa; lo stop del conto vero chiude a −35% dal massimo.
  Ridurre l'esposizione a metà strada è l'unico modo, scelto dalla struttura dello stop, di non arrivarci con la leva piena. Non è la volatilità del mercato (173) ma la **discesa del conto**.
* **Numero**: discesa del conto della variante dal suo massimo (equity composta con lo stop, chiusura del giorno prima per G1, del lunedì per F5, massimo della fase corrente). Se la discesa è
  **≥ 15%**, m = 1 qualunque cosa dica la regola 1, e ci si resta finché la discesa torna **≤ 10%**. Il 15% è tondo, meno della metà dello stop, scritto ora.
* **Circolarità**: la discesa dipende da m e m dalla discesa, ma solo da giorni **precedenti**: si risolve **in avanti** (giorno per giorno, o con ripetizioni finché la sequenza di m non cambia più; si scrive
  quante ripetizioni) con spese e funding **ricalcolati** a ogni passaggio.

## Varianti (fissate, al massimo 2 per strategia; nessun'altra dopo i risultati)
* **A**: solo regola 1. **B**: regola 1 + regola 2. Per **G1** e per **F5**: **4 serie, 4 prove**. Riferimenti, ricalcolati oggi con **lo stesso motore e gli stessi giorni**: la strategia con **200% fisso** (m = 1) e
  con **300% fisso** (m = 1,5), tutte con lo stop; in più la leva **fissa a 400%** (descrittiva).

## Il motore (fissato qui)
* **Periodo**: come le prove 158 e 174: dal lunedì 4 gennaio 2021 (`se.INIZIO`) al 4 ottobre 2026 compreso (300 settimane, 5,75 anni); il 2021 e il 2026 parziali contano per «ogni anno positivo».
  I giorni con m = 1 per storia mancante contano nel totale; si scrive **anche** il confronto dal primo giorno con `r` disponibile (stessi giorni per tutte le serie).
* **Spese e funding ricalcolati sulla matrice vera, nessuna scorciatoia**: `te.conto(m(D)·W, R, F, costo)` e la versione a limite `cs.spese_a_limite(m(D)·W, ...)` come nelle 158 e 174 (commissioni 0,05% a mercato
  e 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, confermati il 7 novembre). Il **cambio di livello paga le spese** come ogni variazione di peso. Esame e stop sulla versione **a limite**
  (a mercato accanto). Si scrivono le spese annue e il numero di giorni (o lunedì) con m ≠ 1, la quota di tempo ai tre livelli e il **livello medio**.
* **Controllo di parità prima di tutto**: con m fisso = 1 e m fisso = 1,5 il nuovo codice deve riprodurre le serie già pubblicate (G1: `risultati_novantaseiesima/settimane_*.csv.gz`; F5:
  `risultati_centosettantaquattresima/settimane_*.csv.gz`) entro 1e-9 per settimana. Se i dati sono cambiati (candele a 1 ora, pannello) e non coincide, si scrive e **si usano per tutti i numeri nuovi ricalcolati
  oggi**, mai un confronto con numeri vecchi.
* **Lo stop del conto vero** esattamente come nella 158 (G1) e nella 174 (F5): −35% dal massimo, pavimento al 65% del capitale della fase, chiusura all'ora dello stop con commissione a mercato, perdita oltre
  il livello tenuta, fuori fino alla mezzanotte del primo lunedì con data ≥ giorno dello stop + 3, riparte con i pesi del giorno e con m deciso dalle regole in quel giorno (massimo e discesa azzerati sul nuovo capitale della fase).
  Conto **per ora** dentro la giornata (G1) o la settimana (F5) con le candele a 1 ora, caso peggiore dell'ora e margine 1% (sensibilità 2,5%), garanzia usata, peso massimo per moneta: stesse formule delle 158 e 174.
  Serie senza stop accanto (se Binance blocca l'indirizzo della macchina lo stop non protegge, `docs/conto_vero.md`, 4i).
* Sharpe e t sulle 300 settimane dell'equity composta (rendimento della settimana = equity al lunedì dopo / equity al lunedì − 1; fuori = 0); la settimana appartiene all'anno del suo lunedì.

## L'esame
**1. L'esame in vigore** (`research/programma6/asticella.py`, funzione `esame`, `research/programma6/ASTICELLA.md` sezione 7, decisione del 27 novembre): netto positivo; **ogni anno positivo** (anni composti con lo stop);
**t robusto da 3** (Newey e West, 4 ritardi); **probabilità che non sia fortuna almeno 0,80** (V simmetrica, settimane efficaci). Chiamata come nella 174:
`ast.esame({"178 G1 A": ..., "178 G1 B": ..., "178 F5 A": ..., "178 F5 B": ...}, {...mis...})`; i riferimenti (200% e 300% fissi, con stop) in una chiamata a parte con nomi «178 …» nuovi.
Il conto delle prove conta le **4 serie** (e le due leve fisse di riferimento non contano come prove). Si scrivono accanto, non ufficiali, la regola fino al 27 novembre e il controllo con 13 ritardi.
**Nota scritta prima**: A e B hanno correlazione quasi 1 con la strategia di base, quindi stanno nella stessa famiglia e lo Sharpe sarà vicino a quello fisso (G1 0,74-0,76, F5 0,63-0,78 a 300-400%). Per superare 0,80
l'esposizione che cambia deve **alzare la qualità** (Sharpe), non solo il livello: questo è il test vero del segnale.

**2. Il criterio del proprietario (6 dicembre)** — «rende più del 200% fisso senza più stop del 300% fisso» — letto così, scritto prima e non cambiato:
* il **composto sul periodo con lo stop** della variante è **maggiore** di quello della stessa strategia al **200% fisso** con lo stop **e** il suo **annuo** pure; e
* gli **stop scattati** della variante (ogni pavimento superato conta come scatto) sono **≤ quelli della stessa strategia a 300% fisso** (stesso motore, stessi giorni; dalle prove pubblicate: G1 1, F5 3, da riconfermare);
* **nessuna liquidazione** con margine 1% e caso peggiore dell'ora, sulla serie con lo stop (senza stop accanto);
* la **discesa a fine settimana** della variante non è peggiore di quella del 300% fisso (descrittivo ma si scrive il verdetto).
Se manca uno solo: «non migliora la leva fissa», anche con l'esame superato.

**3. Il controllo contro il caso** (descrittivo, non decide): **200 rimescolamenti** (seme 178) della sequenza dei livelli della variante A (stessa quota di tempo a 1, 1,5 e 2, stessi blocchi di durata), con spese
ricalcolate e stop: composto e stop della variante contro la distribuzione dei casuali. Se la variante sta sotto il **75° percentile** dei casuali, la regola non dice niente più della sola leva media: lo si scrive.
Descrittiva anche la **tabella per terzile di `FA`** (rendimento netto medio della base a m = 1 nel periodo dopo: terzile basso, medio, alto, con numero di periodi e t): mostra se il segnale prevede davvero, senza scegliere nulla.
Il giudizio vero lo dà backtest-auditor.

## Controlli descrittivi (non varianti)
Rendimento composto anno per anno con stop (2021 parziale … 2026 parziale) per 200% fisso, 300% fisso, 400% fisso, A e B; discesa (fine giornata/settimana, caso peggiore dentro); spese e funding annui in punti del capitale;
giorno e settimana peggiori; quota di tempo ai tre livelli e livello medio; giorni con peso per moneta oltre il 60% (descrittivo: sopra il 60% non rispetta i limiti attuali nemmeno oltre il 200%);
come cambia il livello nei mesi dei grandi stop (febbraio 2021, gennaio 2024, agosto 2026); correlazione della variante con la base (attesa ~1); a mercato contro a limite.

## Cosa si consegna
Rapporto `research/programma7/RISULTATI_CENTOSETTANTOTTESIMA.md`; serie in `research/programma7/risultati_centosettantottesima/` (`settimane_*.csv.gz`, `esame.json`, `parita.json`, `PER_IL_PROPRIETARIO.md` al massimo 30 righe,
niente sigle, per 200% fisso, 300% fisso, A, B); script `research/programma7/centosettantottesima.py` (struttura di `novantaseiesima.py` e `centosettantaquattresima.py`); registro delle varianti
`research/trials/centosettantottesima.csv` via `research.src.prove.registra` (parità, 2 riferimenti, 4 varianti; **non si tronca, anche se fallite**), seme 178; a schermo al massimo 20 righe.
Non si tocca `research/REGISTRO.md`. Nessun vault per data. **Nessuna parte in avanti ora**: se l'esame e backtest-auditor passano, il paper separato (e le misure in avanti) lo decide la sessione principale.

## Testo della riga del registro
| 178 | **G1 e F5 con l'esposizione che cambia fra 200%, 300% e 400%** (richiesta del proprietario del 6 dicembre: «un dinamismo e non sempre un valore statico»; regole di strategy-improver): pesi ×1, ×1,5 o ×2 sulle stesse scelte, livello dal guadagno atteso del funding (rango sui 180 giorni / 26 settimane precedenti, terzili con banda 0,05, A) e in più freno a m = 1 se il conto è sotto del 15% dal massimo (B), con lo stop del conto vero, spese ricalcolate, esame in vigore dal 27 novembre + rende più del 200% fisso senza più stop del 300% fisso + nessuna liquidazione (`programma7/CENTOSETTANTOTTESIMA.md`); strategia separata accanto alle attuali; oltre il 200% i limiti del conto vero li cambia solo il proprietario | 4 | da fare | da fare |
