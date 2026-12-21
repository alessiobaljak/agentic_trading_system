# Prova 119: tutte le prove già fatte rilette con la leva, e perché hanno fallito (regole scritte prima del calcolo, 21 dicembre 2026)

**Dichiarazione 1: nessun segnale nuovo.** Si prendono le serie giornaliere già salvate (una per prova, elenco in `elenco.csv`, scritto PRIMA di ogni calcolo da
`prepara_elenco.py`) e si cambia solo quanto conto è investito (la leva). Le serie non si ricalcolano e non si ritoccano (eccezione: la 89, vedi elenco).
**Dichiarazione 2: il periodo chiuso di quasi tutte le serie è GIÀ STATO APERTO** (`stock/ricerca/CHIUSO_TUTTE.md`: prove 3-85, 88, 89, 91, 96, 108, 113, 116; non aperte: 86, 87, 90, 92-95, 97-107, 110-112, 114, 115, 117).
Il giudizio vero è il 2016-2024. Il 2025-2026 si riporta soltanto (letto dai file del periodo chiuso già salvati, stesso codice, nessun ritocco) per le serie già aperte; per le altre
resta chiuso: una candidata non aperta si apre dopo, una alla volta, con la regola di `CHIUSO_TUTTE.md` (versione fissata, `vault.segna_apertura`) e solo dopo il sì della sessione principale.

## Perché (il perché forte)
* **Idea del proprietario del 21 dicembre**: «l'obiettivo è fare più dello SPY in rendimento sul conto; prova leve, stop, alternative; guarda dove le altre strategie hanno fallito».
  Il conto piccolo non ha un problema di Sharpe ma di rendimento: la 13 rende 10,5% l'anno senza leva, 18,9% a leva 2 (prova 118) contro 14,7% dello SPY sugli stessi giorni.
  Non si è mai riletta **ogni** prova con la leva: la 118 ha letto solo le otto promosse. Molte prove bocciate «per rendimento troppo basso» o «protegge ma rende meno» (motivi A, C, D di `ELENCO_PROVE.md`)
  hanno Sharpe sopra lo SPY e rischio non usato: con la leva possono fare più dello SPY. Il punto da misurare è se la leva li porta sopra lo SPY **con discesa non peggiore**.
* **Fonte**: Moreira e Muir 2017, «Volatility-Managed Portfolios», *Journal of Finance* (la leva sposta il rendimento, non lo Sharpe: prova 108 e 118). Contro la fortuna dei molti tentativi:
  White 2000, «A Reality Check for Data Snooping», *Econometrica* (il massimo su tutte le strategie provate si confronta con il massimo di strategie senza vantaggio).
* **Chi perde dall'altra parte**: nessuno in particolare; la leva compra solo più rischio già pagato (premio di mercato e premi delle strategie) e lo paga al 6,75% sulla parte presa a prestito. Per questo il guadagno si cerca
  solo dove la serie ha un premio proprio, non solo il mercato (controllo contro la fortuna sotto).
* **Stima del guadagno** (non misura): se almeno una serie regge, 18-25% l'anno sul conto (circa +4/+10 punti sullo SPY, 14,4%); probabilità circa 70% che almeno una serie a leva 1,5-2 batta lo SPY nel 2016-2024
  per costruzione (molte serie, molte leve), circa 15% che resti dopo il controllo contro la fortuna. **Guadagno atteso circa 1,0.**

## Cercato nel registro
Parole: «leva», «margine», «volatilità costante», «Moreira», «Muir», «SSO», «SPXL», «TQQQ», «stop», «presa di profitto». Trovate: 108 (fondi a leva con la media a 200 giorni), 118 (leva sulle otto promosse),
60 e 62 (più o meno borsa in base alla volatilità), 37, 38 e 89 (stop in giornata). La 119 è nuova perché estende la leva a **tutte** le serie salvate e aggiunge il controllo sul massimo di tutte; le 118 e 108 restano come sono.

## L'universo: una serie per prova (`elenco.csv`, 98 righe)
* **Prove 3-85**: la versione fissata in `CHIUSO_TUTTE.md` (colonna «file · colonna»), con il tipo della nota «Controllo dei tipi» di `ELENCO_PROVE.md` (20 e 28 C0; 54 e 57 E; 63, 64, 66, 67 C1).
  Dove la tabella dà solo la chiave della colonna (es. «CAL», «VWAP») e `prova_076/universo.csv` ha più colonne, la colonna è quella con **lo Sharpe oltre i contanti più alto sul 2016-2024**
  fra quelle che iniziano con la chiave: è la regola già usata per fissarle (`chiuso_scegli_a.py`); il programma la riapplica e confronta lo Sharpe con la riga di `ELENCO_PROVE.md`
  (passo 0). Colonna `stato` di `elenco.csv`: «da risolvere» per le 16 prove a più colonne (18, 19, 20, 21, 22, 23, 26, 27, 28, 29, 31, 32, 33, 34, 35, 45).
* **Prove 88, 89, 91, 96**: versioni di `CHIUSO_TUTTE.md` (88 V3 E, 89 V2 E, 91 V1 E, 96 V4 C0). La serie giornaliera della **89 V2 non è salvata** (si rifà col codice della 89; deve tornare a 0,93; altrimenti la 89 è esclusa e si scrive).
* **Prove 86-87, 90, 92-95, 97-106, 108, 110-117 (non in tabella)**: la variante con lo Sharpe oltre i contanti più alto sul 2016-2024 nel loro `varianti.csv`, **esclusi i controlli** («a caso», «placebo», «contrario»).
  Scelte fatte il 21/12 leggendo solo `varianti.csv` (nessun calcolo nuovo; i nomi sono in `elenco.csv`, colonna `fonte`). Di 108, 113, 116 vale la versione di `CHIUSO_TUTTE.md`.
* **Escluse e perché** (le righe di `elenco.csv` sono 98, una per prova con serie): 9, 24, 25, 30, 44, 48, 52 (nessuna serie o non è una strategia), 46 e 47 (solo mensile), 76 (miscela di serie già dentro, rifatta dopo i tipi),
  77 e 79 (nessuna serie), 107 (ferma per i dati), 109 (bocciata: il conto poteva andare sotto zero, revisore FAIL), 118 (è già la leva), 119-121 (questa e le sorelle).
* **Il tipo** (prima di tutto, passo 0): **E** = serie già oltre i contanti (conto = contanti + L × serie); **C0** = serie sul conto, i giorni fermi valgono zero; **C1** = serie sul conto con i contanti dentro nei giorni fermi
  (si tolgono una volta sola). Per le prove 86-117 il tipo di `elenco.csv` è una lettura del 21/12 da `REGOLE.md` di ciascuna: il passo 0 lo controlla **contando solo** i giorni fermi (serie uguale ai contanti = C1, uguale a zero = C0)
  e la correlazione con lo SPY nei giorni con posizione (vicina a 0 e coperta = E); se la lettura sbaglia si corregge **prima** di ogni misura e si scrive la differenza in `VERIFICA.md`.
* **Orizzonte**: «giornata» (nessuna posizione a fine seduta: 8, 14, 19, 37, 38, 54, 57, 68, 89, 100) o «notte» (tutte le altre).

## Contabilità della leva (scritta una volta, errore già fatto due volte)
Si riusa la contabilità della 118 (`stock/ricerca/prova_118/prova.py`: `rendimento(L, Lp, rb, cassa, lunga, inside, gc)`), che i suoi 4 test hanno verificato; non si riscrive.
* **Tipo E** (13, 19, 22, 27, 29, 33, 37, 38, 43, 45, 51, 54, 57, 59, 61, 68, 73, 88, 89, 91 e le E di `elenco.csv`): conto(L) = contanti + L × serie oltre i contanti; nessun debito (la gamba lunga è finanziata dalla corta);
  costi, tasse e prestito dei corti scalano con L (la serie è già netta).
* **Tipo C0** (serie sul conto, fuori dalla borsa zero): rendimento del giorno a leva L = L × r − 6,75%/360 × giorni di calendario × max(0, L × lunga − 1), con lunga = quota lunga del giorno (da `posizioni.csv` per 96, 108, 113, 116;
  altrimenti 1 nei giorni con rendimento diverso da zero e 0 negli altri); contanti **una volta sola** (nei giorni fermi la serie vale zero come nell'elenco e come nella 118: lettura prudente, scritta).
  Il tipo C0 della 96 e della 116 ha già i contanti sulla parte non investita (come nel codice 118) e la 116 il prestito del 3% sopra il 100%: si toglie e si rimette al 6,75% (come nella 118).
* **Tipo C1** (contanti dentro nei giorni fermi): giorno fermo = serie uguale ai contanti (scarto sotto 1e-10); conto(L) = L × (r − cassa) + cassa − debito, con cassa = contanti nei giorni fermi, 0 negli altri.
* **Limite di Alpaca** (`stock/README.md`, orari): leva al massimo 2 per le posizioni tenute la notte; esposizione lorda del conto × L ≤ 2. La lorda di una serie è quella scritta nella sua `REGOLE.md` (passo 0, colonna `lorda` di `VERIFICA.md`);
  dove non c'è, 1. Se lorda × L supera 2 la leva del giorno si taglia a 2/lorda e si scrive quanti giorni.
* **Dentro la giornata**: leve 1, 2, 3, 4. Fino a 4 solo con almeno 25.000 $ sul conto e per posizioni chiuse a fine seduta: **da verificare su Alpaca** (compresa la regola dei giorni di scambio ripetuti sotto 25.000 $, che il
  proprietario può non avere sul demo); nessun interesse sul debito dentro la giornata. Si scrivono **due letture**: tutte le leve; solo leve fino a 2 (conto sotto 25.000 $).
* **Leve provate**: serie tenute la notte 1, 1,5, 2; serie solo in giornata 1, 2, 3, 4. Fisse per tutto il periodo.
* Nessun costo di cambio di leva (fissa). Costi scalati con L. Costi d'asta delle quantità maggiori non rimisurati (limite dichiarato).

## Misure e criterio (scritti prima)
Per ogni serie × leva, sul 2016-2024 e sugli **stessi giorni dello SPY** (SPY tenuto, `dati/SPY.csv`, Adj Close; contanti di `contanti.py`): **rendimento annuo sul conto (composto)**, **discesa massima sul conto**
(chiusure), **anni negativi** (anni solari, rendimento oltre i contanti non positivo), giorno peggiore, giorni con posizione, 1.000 € reinvestiti ogni giorno (solo per leggere).
* **Criterio del proprietario (20-21 dicembre)**: candidata se (1) annuo sul conto **sopra quello dello SPY sugli stessi giorni**; (2) discesa massima **non peggiore** di quella dello SPY sugli stessi giorni
  (e comunque non oltre −34%); (3) almeno **500 giorni di borsa** e **200 giorni con posizione** (sotto: «non misurabile», come la 84). Conto sotto zero o giorno peggiore sotto −40%: la leva è scartata (come la 118).
* **Esame delle prove, accanto** (`stock/ricerca/prova_001/esame.py`, dichiarato in `stock/METODO.md` sezione 1): Sharpe oltre i contanti, t robusto da 3, ogni anno positivo, probabilità di battere lo SPY da 0,80. Si calcola per ogni
  candidata (la leva fissa non cambia il t né il segno degli anni: lo si scrive). Niente sconto per le prove nell'esame; lo sconto è nel controllo sotto.

## Controllo contro la fortuna (il massimo su tutte le serie e tutte le leve)
Con 98 serie × 3-4 leve (circa 330 combinazioni, più le varianti già viste dentro ogni prova) qualcuna supera lo SPY per caso. Metodo (White 2000):
1. Per ogni serie: regressione dei suoi rendimenti oltre i contanti sui rendimenti oltre i contanti dello SPY (2016-2024, stessi giorni): beta β e residuo ε.
2. **Serie nulla**: β × SPY + ε' dove ε' = ε senza la sua media, con il segno cambiato **per blocchi di 21 giorni** (segno a caso uguale per tutto il blocco; seme 119). Stessa volatilità, stessa esposizione al mercato, nessun vantaggio proprio.
3. Su ogni estrazione (1.000) si rifanno tutte le serie nulle (stesse leve, stessa contabilità, stesso criterio) e si prende il **massimo** dello scarto «annuo sul conto − annuo SPY» fra le combinazioni che rispettano il punto (2) del criterio.
4. **Probabilità non fortuna di una candidata** = 1 − (quota delle 1.000 estrazioni in cui il massimo nullo è almeno il suo scarto). Soglia **0,80** (come le altre prove). Accanto: la probabilità serie per serie con lo sconto di Šidák
   per M = serie × leve, e una seconda con M = somma delle varianti viste dentro le prove (più prudente: ogni serie è già la migliore di più varianti).
5. Limite dichiarato: le serie nulle sono indipendenti fra loro (le vere sono in parte correlate): il massimo nullo è un po' troppo alto, quindi il controllo è prudente.
Uscita: candidate che passano il criterio **e** il controllo (0,80) = «forti»; candidate che passano solo il criterio = «più dello SPY ma non distinguibili dalla fortuna». Le prime vanno al revisore delle prove.

## La tabella «dove hanno fallito» (accanto, una riga per serie, a leva 1)
Colonne: prova; motivo di `ELENCO_PROVE.md` (A costi, B nessun vantaggio, C protegge ma rende meno, D poco più della borsa, E anni negativi, F non misurabile); **costi** = annuo lordo meno netto se la prova lo ha salvato (`varianti.csv`), altrimenti vuoto;
**anni negativi** (elenco); **t robusto**; **sotto lo SPY**: annuo e Sharpe contro lo SPY sugli stessi giorni; **dati** = problemi noti scritti nella sua `VERIFICA.md` o `controllo_dati.md` (testo copiato, non letto a caso);
**cosa cambia la leva**: l'annuo a leva 1,5 e 2 (o 2-4) e se la discesa resta sotto quella dello SPY. Serve a vedere **dove** la leva aiuta (motivi C e D) e dove no (A e B: la leva moltiplica anche il costo).

## Controlli
1. Quadratura del passo 0: ogni serie a leva 1 deve dare lo Sharpe e l'annuo della riga di `ELENCO_PROVE.md` (scarto massimo 0,02 sullo Sharpe, 0,3 punti sull'annuo); le righe che non tornano si scrivono e si escludono, non si ritoccano.
2. Giorni mancanti di una serie dentro il suo periodo: rendimento zero e si conta.
3. Serie prima del 1° gennaio 2016 o dopo il 31 dicembre 2024: tagliate con `vault.taglia`; `controlla_serie` su ogni file scritto.
4. Per le serie già aperte: 2025-2026 solo riportato (stesso codice, non pulito, non entra nel criterio); si scrive nella tabella accanto.

## Cosa NON prova
Gli ordini veri su Alpaca (margine reale, chiamata di margine dentro il giorno, tasso del prestito che cambia, scarsità dei titoli da vendere con quantità doppie, costi d'asta con quantità maggiori); un conto da 1.000 € non permette quantità doppie su titoli costosi;
il minimo dentro la giornata del conto (si usa la chiusura). Le serie sono le migliori versioni di ogni prova (scelte dopo averle viste): le cifre sono più belle del vero; il controllo contro la fortuna lo dice solo in parte.

## Famiglia, varianti, consegna
Famiglia **nuova «leva su tutte le serie già fatte»** (vicine 108 e 118). Una «variante» è una combinazione serie × leva: circa 330 (98 serie × 3 o 4 leve), non scelte a mano ma decise dall'elenco e dalle leve scritte sopra; nessuna aggiunta dopo il calcolo.
Consegna: `RISULTATI.md` (al massimo 25 righe: elenco delle candidate forti e delle «solo più dello SPY», tabella «dove hanno fallito» in file a parte `dove_hanno_fallito.csv`), `risultati.csv` (una riga per serie × leva),
`VERIFICA.md` (passo 0: tipi, quadratura, lorda, giorni fermi), `prova.py` (importa la contabilità della 118; scrive solo in questa cartella), `varianti.csv`, `test_prova119.py`.
**Dati che servono**: tutti già in casa (serie salvate, SPY, contanti). Nessun costo, nessuna registrazione.
