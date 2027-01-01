# Prova 357: «Comprare i crolli» sullo stesso conto di F5

Regole scritte il 1° gennaio 2027 (sera) da strategy-combiner, **prima di calcolare qualunque conto insieme**. Da salvare e mettere nel registro prima del calcolo. Solo 2021-2024; il periodo chiuso non si apre qui.

## La domanda
La prova 348 versione C («Comprare i crolli», nel paper dal 1° gennaio 2027) tiene posizioni il 9,6% del tempo (revisione `audits/reports/2027-01-01-PROVA_348.md`). Messa **sopra** la base sullo stesso conto, usando il margine che avanza, fa guadagnare di più a parità di discesa?

## Cosa si sapeva quando sono state scritte (la prova non è vergine)
* Base: **F5 con la tendenza solo sulle comprate** (F5TL), la migliore da sola delle regole di `PROVA_323.md` e `PROVA_324.md`: scelta guardando il 2021-2024, si dichiara (226% l'anno, discesa -34%, serie salvata).
* Le altre dieci strategie sul funding e gli eventi non entrano: metterle insieme è già stato provato (168, 228, 239, 256, 284, 323, 324). Qui cambia solo l'aggiunta dei crolli.
* Di «Comprare i crolli» il regista ha letto, oltre al 2021-2024, i risultati 2025-2026 scritti nella prova e nella revisione (anni positivi; 10 ottobre 2025 pesantissimo). Le quote sotto vengono da un conto sul margine e da una convenzione già in uso, non da quei numeri, ma chi le ha scritte li conosceva.
* Nessun rendimento insieme è stato calcolato. Fatti solo conteggi (sotto).
* Versioni già provate su strategie insieme negli stessi anni: 17 (`PROVA_324.md`). Con queste due sono **19**.

## Le versioni (due, e nessun'altra)
| Versione | F5TL | Crolli: quota per posizione (moneta) | Da dove viene il numero |
|---|---|---|---|
| **A, principale: «sopra»** | intera, 300% | **1/30 del conto** (3,33%) | la più grande con cui, con F5TL al 300% e leva 5, stanno in margine tutti i 50 ordini, le 10 posizioni e le 10 coperture: (5 - 3) / (50 + 10) |
| **B: «a fette»** | ×0,8 (240%) | **2%** (un quinto di quella del paper) | le quote 80 e 20 già usate per le compagne (15 dicembre); sta dentro il 300% del conto vero |

Tutto il resto dei crolli è la versione C com'è: 50 monete, distanza 12%, 10 posti, uscita al rapporto d'entrata o dopo 24 ore, riposo di 24 ore, copertura in Bitcoin, ordini limite 0,02%, mercato 0,05% più scarto, funding vero. F5TL è com'è: pesi del lunedì, nessun tetto per moneta aggiunto.
**A supera il 300% lordo** (fino a 367% con le coperture, 333% senza). Nel paper si può misurare; per il conto vero servirebbe il sì del proprietario a un limite più alto (`bot/portafoglio/conto_vero.py`, somma dei pesi 3,0). La leva resta 5 (`hard_limits.MAX_LEVERAGE`), non si tocca.

## Le regole del conto unico
1. **Un conto** da 1.000 USDT, composto. Ogni strategia tiene il suo registro delle posizioni; sulla borsa la posizione di una moneta è la somma (se F5 la vende e i crolli la comprano, la comprata riduce la venduta). Commissioni: quelle dei singoli ordini di ciascuna, nessuno sconto per l'annullamento.
2. **Quota dei crolli**: q × valore del conto intero all'ultima 00:00.
3. **Chi vince quando il margine non basta** (leva 5, margine = valore nominale / 5), in quest'ordine: (1) chiusure e stop; (2) le posizioni e i ribilanci di F5TL; (3) le coperture delle posizioni crolli già aperte; (4) gli ordini dei crolli in attesa. Una posizione aperta non si chiude mai per far posto a un'altra.
4. **Quanti ordini crolli restano in attesa**, ricalcolato ogni 5 minuti: margine libero = conto - (nominale F5TL + nominale crolli aperto, ai prezzi della candela prima) / 5. Ogni ordine costa q × conto / 5. Si riserva anche q × conto / 5 per la copertura di ognuna delle posizioni ancora libere (10 meno le aperte), solo se la copertura è possibile. Gli ordini che non ci stanno si tolgono partendo dalle monete **con meno volume** nella classifica del mese. Mai più di 50.
5. Alla decima posizione si tolgono gli altri ordini, come nel motore della 348.
6. **Stop**: uno solo, quello di F5TL, sul conto intero: -35% dal massimo, segnato ogni ora, con la ripartenza della prova 275. Chiude F5TL e crolli (alla chiusura dell'ora) e toglie gli ordini; finché è fermo non si mettono ordini. I crolli da soli non hanno stop: qui ne prendono uno, ed è un cambiamento dichiarato.
7. **Minimi**, calcolati sempre **come se il conto restasse da 1.000 USDT** (come in 324): F5TL con la trasformazione dei minimi di `prova_324.minimi`; moneta dei crolli almeno `valore_minimo`, quantità arrotondata al passo.

## La copertura in Bitcoin: quando è possibile
Serve almeno 0,001 Bitcoin **e** 50 USDT (`bot/portafoglio/filtri_conto_vero.json`), con la quantità arrotondata in giù. **Sotto la soglia si salta solo la copertura e la moneta si compra lo stesso** (regola della 348, «Prima dell'apertura», punto 2). Non si arrotonda in su e non si allarga la quota.
La posizione minima coperta V è il primo multiplo di (0,001 × prezzo del Bitcoin) che arriva a 50 USDT; il conto minimo è V / q.

| Bitcoin | V | crolli da soli (10%) | A (3,33%) | B (2%) |
|---|---|---|---|---|
| 45.000 | 90 | 900 | 2.700 | 4.500 |
| 50.000 | 50 | 500 | 1.500 | 2.500 |
| 80.000 | 80 | 800 | 2.400 | 4.000 |
| 100.000 | 100 | 1.000 | 3.000 | 5.000 |
| 120.000 | 120 | 1.200 | 3.600 | 6.000 |

Conteggi sulle 581 entrate 2021-2024 della C (`operazioni_C.csv.gz`; prezzo del Bitcoin = chiusura dell'ora prima, quindi approssimati; mediana 47.600, da 15.800 a 102.800). Entrate copribili (2021 / 2022 / 2023 / 2024):

| posizione moneta | conto in A | conto in B | coperte |
|---|---|---|---|
| fino a 50 USDT | fino a 1.500 | fino a 2.500 | **0 su 581** |
| 60 | 1.800 | 3.000 | 214 (118 / 37 / 41 / 18) |
| 75 | 2.250 | 3.750 | 444 (168 / 70 / 91 / 115) |
| 100 | 3.000 | 5.000 | 578 (239 / 79 / 114 / 146) |
| 150 | 4.500 | 7.500 | 581 |

Quindi **con 1.000 USDT, in A (33 USDT) e in B (20 USDT), i crolli non sono mai coperti**: è la strategia senza la vendita di Bitcoin. Il calcolo dei criteri si fa così. Colonna di servizio, non un criterio: copertura esatta (conto grande).

## Margine e lordo nei momenti peggiori (conti sulla carta, leva 5, F5TL al 300% del conto)
| | A coperta | A senza copertura (1.000) | B senza copertura (1.000) |
|---|---|---|---|
| lordo massimo, 10 posizioni | 367% | 333% | 260% |
| margine con F5TL e 50 ordini, nessuna posizione | 93% | 93% | 68% |
| al decimo riempimento, altri ordini ancora su | 100% | 93% | 68% |
| dopo l'annullamento | 73% | 67% | 52% |
| 10 monete -30% con Bitcoin fermo, sul conto | -10% (se non si coprono, idem) | -10% | -6% |

* Se il conto scende dentro la giornata, il lordo di F5TL in rapporto al conto sale sopra il 300%: la regola 4 toglie ordini, mai posizioni.
* I crolli da soli al 10% sono arrivati a -35% dentro il 19 maggio 2021 (revisione): in proporzione circa -12% in A e -7% in B, **sopra** quello che quel giorno fa F5TL. La prova misura il caso peggiore vero, non questa proporzione.
* Con la leva 5 nemmeno i crolli da soli al 10% tengono tutti i 50 ordini quando c'è una posizione aperta: da scrivere per il paper dei crolli prima di qualunque demo.

## I confronti (stessi giorni, stesse spese e funding, 1.000 USDT)
1. **F5TL da sola**, (a) serie salvata e (b) passata per lo stesso conto unico con gli stessi minimi. I criteri valgono contro tutte e due.
2. **Tutte a parti uguali**: le dodici del paper (le undici della 323 più i crolli), un dodicesimo ciascuna, conti separati, ribilancio il lunedì: è un metro, a 1.000 USDT non si compra. Di servizio: F5TL e crolli 50 e 50.
3. **F5TL alla stessa discesa** della versione: leva ridotta o, **solo come misura**, aumentata oltre il 300% (al massimo 400%). È il confronto che dice se i crolli valgono più di un po' di leva in più.

## Criteri (tutti, 2021-2024)
Discesa = sul valore del conto **segnato ogni ora** (F5TL con il motore orario, i crolli con le candele a 5 minuti lette alla fine di ogni ora), per versioni e confronti.
1. Guadagno annuo più alto di F5TL con discesa non peggiore, **oppure** almeno uguale con discesa più piccola di almeno 5 punti.
2. Batte le dodici a parti uguali: Sharpe più alto e guadagno annuo non più basso.
3. Batte F5TL alla stessa discesa (confronto 3): guadagno annuo più alto.
4. Ogni anno positivo, e in ogni anno la versione non rende meno di F5TL (confronto 1b) di oltre 2 punti.
5. Non un episodio solo: il criterio 1 resta vero togliendo le 4 settimane di fila col vantaggio più grande, e togliendo i 10 giorni migliori dei crolli.
6. Regge, separatamente: **un passo di ritardo** (F5TL un'ora; crolli livello con il Bitcoin di una candela da 5 minuti più vecchio) e **spese doppie** (anche ai confronti): restano veri 1, 3 e gli anni positivi.
7. **Batte il caso**, 200 ripetizioni, seme 0: ogni entrata dei crolli tiene quota, durata e mese ma va a un'ora a caso su una moneta a caso dell'universo del mese (durata arrotondata in su all'ora; entrata e uscita alle chiusure orarie; stesse aliquote di spese e funding vero; copertura solo dove ce l'ha l'originale; se supera le 10 posizioni insieme l'entrata si riestrae). Dice se le entrate dei crolli valgono più di entrate qualunque messe accanto a F5TL; non dice niente sulla quota. Lo Sharpe della versione almeno al 95° percentile.
8. L'esame in vigore (`asticella.esame`: ogni anno positivo, t robusto da 3, probabilità da 0,80) sulla serie del conto insieme. Detto prima: lo passa quasi di sicuro perché lo passa la base; a decidere sono 1-7.

Passa chi ha tutti i sì. Se passano tutte e due si apre A. Se passa solo B si apre B. Se nessuna passa: nessun conto insieme, F5TL e crolli restano due conti separati nel paper; niente ritocchi.

## Controlli, prima dei rendimenti
1. Il motore dei crolli ridà le 581 operazioni e lo stesso netto (`operazioni_C.csv.gz`, `giorni_C.csv.gz`).
2. F5TL da sola ridà la serie salvata entro l'1% del capitale finale (con le correzioni dei dati scritte in `PROVA_323.md`).
3. Con q = 0 il conto unico ridà F5TL (confronto 1b); con F5TL a zero, q = 10%, **senza stop, senza la regola del margine e senza minimi**, ridà i crolli della 348 (scarto del netto sotto 0,000001).
4. Regola del margine: in nessun istante il margine impegnato supera il conto dopo le rimozioni; se succede per le sole posizioni, si conta e si riporta.
5. Nessun giorno oltre il 29 dicembre 2024 (`vault.controlla_serie`). Se mancano le candele a 5 minuti su questa macchina, ci si ferma e si chiede prima di riscaricarle.

## Da riportare a parte (informano, non bloccano)
I 10 giorni peggiori con il momento peggiore; ordini crolli tolti per margine (quante candele, quante entrate perse); monete in cui F5TL era venduta quando i crolli comprano; quante entrate coperte; stop e date; valori con copertura esatta; con **tutti** i riempimenti possibili nella candela della decima posizione (come se l'annullamento non arrivasse in tempo); la stessa versione A con F5 con la tendenza e il tetto al 50% come base (quella del demo: non cambia la scelta); quanto resta sotto il 300%.

## Il periodo chiuso (scritto ora; una versione sola, una volta, dopo il PASS del revisore)
Stesso codice, dal 30 dicembre 2024 al 27 dicembre 2026, conto che riparte da 1.000. Passa se: netto positivo; Sharpe almeno la metà di quello 2021-2024; discesa non oltre 1,5 volte; e rispetto a F5TL negli stessi giorni guadagno non più basso con discesa non peggiore, oppure discesa più piccola di 5 punti a guadagno pari.
Tutte e due le strategie quel periodo l'hanno già visto, e i crolli sono entrati nel paper anche perché lo hanno passato: **questa apertura conferma pochissimo**. La conferma vera è il conto «insieme» nel paper.

## File che il calcolo leggerà
* Codice: `research/insieme/prova_323.py`, `prova_324.py`, `misure_323.py`; `research/programma7/trecentoquarantottesima.py` (motore dei crolli), `duecentosettantacinquesima.py` (stop orario); `research/programma6/asticella.py`; `research/src/vault.py`; `bot/portafoglio/filtri_conto_vero.json`.
* Serie e operazioni: `research/programma7/risultati_trecentoquarantottesima/` (`operazioni_C`, `giorni_C`, `settimane_C`, `universo.json`); le serie delle strategie del paper elencate in `PROVA_323.md`.
* Prezzi e funding: solo attraverso le funzioni di `vault` e del motore della 348 (candele a 1 ora, candele a 5 minuti 2021-2024, funding).

## Consegna del calcolo
`research/insieme/prova_357.py`, `RISULTATI_357.md`, serie in `research/insieme/risultati_357/`, `research/trials/trecentocinquantasettesima.csv` (solo righe aggiunte).

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, ore 21:05 UTC; nessun rendimento insieme calcolato)
1. **A oltre il 300%**: si calcola e si misura. È una misura sulla carta: il limite del conto vero e dei conti in corso non cambia, e se passa si chiede al proprietario.
2. **Uno stop solo**, quello di F5TL sul conto intero, anche per i crolli. Si riporta accanto, senza farne un criterio, quanto cambia se i crolli non si fermano.
3. **Sotto i minimi niente copertura**, senza arrotondare in su; accanto il valore con la copertura esatta.
4. **Candele a 5 minuti**: in casa (Bitcoin intero, tutte le monete della C); se ne manca una il programma si ferma e lo scrive.
5. Il controllo «un passo di ritardo», «spese doppie» e «a caso» si fanno solo se la versione passa i criteri 1-4; altrimenti si scrive che non servono.
6. Una lettura non scritta qui si sceglie dal codice del paper (`bot/portafoglio/paper_crolli.py`, `bot/portafoglio/f5.py`) e si dichiara nel rapporto.

## Correzione dopo la revisione (sessione principale, 1° gennaio 2027, ore 22:15 UTC; `audits/reports/2027-01-01-PROVA_357.md`)
Il revisore ha trovato che il programma riportava F5 ai pesi del lunedì ogni mezzanotte. Le regole dicevano «F5TL è com'è», cioè come nel paper e nella sua prova: **quantità ferme fino al lunedì dopo**. È un errore del programma, non una scelta nuova: si corregge e si rifanno tutti i criteri, B compresa. I numeri di prima restano scritti accanto.
1. **Stop**: quello delle regole, segnato ogni ora, ripartenza della prova 275. Accanto, solo come informazione, lo stesso con lo stop al minuto.
2. **Annullamento degli ordini alla decima posizione**: il criterio resta com'è scritto; accanto si riporta il conto se arrivano fino a 20 posizioni.
3. **Periodo chiuso**: il confronto con «F5TL negli stessi giorni» è con tutte e due, la serie della sua prova e quella passata per il conto unico. Il programma per il periodo chiuso si scrive ora, non si lancia, e si salva in git prima dell'apertura.
4. Dopo la correzione il revisore riguarda solo quello che è cambiato. Se A passa ancora tutti i criteri e il revisore dà il PASS, si apre.
