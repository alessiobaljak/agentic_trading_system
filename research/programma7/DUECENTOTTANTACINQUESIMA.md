# Prova 285 (FW): F5 con la tendenza sulle monete 101-150 e 101-200, e sulle prime 150

Regole di strategy-scout del 20 dicembre 2026 (giro delle 20:17), **scritte prima di ogni calcolo** (nessun risultato di F5T fuori dalle prime 100 monete è
stato visto). Idea 289 (nuova). Il numero 285 l'ha dato la sessione principale (20 dicembre, 20:40 UTC); l'idea 285 della coda («funding × interesse aperto») prenderà il
primo numero libero dopo.

## Da dove viene (il perché forte)
* **Motivo nuovo per riprovare un'idea vecchia.** F5 sulle monete 101-150 e 101-200 è stata provata senza filtro (prove 7 e 51: Sharpe 0,18 e 0,42, circa
  +17% l'anno, 2026 negativo, spese 12% l'anno a mercato) e bocciata. Allora il filtro della tendenza a 20 giorni non c'era per F5: la prova 45 l'aveva
  peggiorata, ma le prove 275, 278 e 282 (19-20 dicembre) lo hanno rimesso nel modo giusto (T1_s: le monete contro la tendenza escono sempre) e F5T ha
  reso +3.414% contro +243% di F5 sul 2025-2026, +709% contro +311% su G11. Non si sa se il filtro fa lo stesso fuori dalle prime 100 monete.
* **Chi perde dall'altra parte e perché ci si aspetta di più qui.** Il lato venduto di F5 perde quando una moneta con il funding alto sale ancora: i
  compratori forzati spingono il prezzo (Brunnermeier e Pedersen 2009) e lo stop di chi è corto lo alimenta. Questo succede di più nelle monete piccole
  (libro più sottile, più compratori con leva, rialzi di 30-100% in pochi giorni). Il filtro toglie proprio le vendite delle monete che salgono: se il
  vantaggio del filtro viene da lì, deve valere di più sulle 101-200 che sulle prime 100. Il motivo opposto, scritto subito: nelle monete piccole il
  funding alto spesso è un avviso giusto (la moneta sta per essere rialzata da chi la compra), e le spese vere sono più alte di quelle assunte.
* **Il problema che risolve.** La revisione della 282 ha trovato che l'82% del vantaggio di F5T sta in 5 settimane e che una moneta arriva all'83% del
  capitale. F5T su un universo più largo (o una seconda F5T su monete diverse) divide il rischio fra più monete e più settimane. Un'altra F5T su monete
  diverse è una compagna naturale (regola del 15 dicembre, prova 224).
* **Registro** (`--cerca` su «101-200», «universo», «F5T», «monete piccole»; prove 7, 22, 51, 275-284; idee 7, 22, 51): il filtro non è mai stato provato
  fuori dalle prime 100; lo scout delle 08:17 lo aveva scartato perché F5 senza filtro perde lì, ma è proprio il filtro la novità. Non è la 22 (altro
  segnale) né la 51 (senza filtro, a ordine limite).
* **Stima del guadagno** (su 1.000 USDT al 300%): se riesce (F5T su 101-150 con Sharpe sopra 0,8 e ogni anno positivo) vale circa +10 punti l'anno come
  compagna a quota fissa del 30% di F5T; probabilità circa 0,25 (le spese e gli stop nelle monete piccole sono il rischio). **Atteso circa 8 USDT l'anno.**

## Dati
Pannello giornaliero e candele a 1 ora già nostre (`vault.pannello_sviluppo`, `vault.ore_sviluppo`), solo fino al 31 dicembre 2024. Funding vero. Nessun
dato nuovo da scaricare.

## Strategie e motore
Motore orario della prova 278 (`research/programma7/duecentosettantottesima.py`: F5 al 300%, lunedì, stop del conto vero, filtro T1_s con la regola dei 5
monete per lato), copiato nel file della prova. **Cancello zero sul motore**: con l'universo delle prime 100 deve ridare `risultati_duecentosettantottesima/
giorni_F5_T1_s.csv.gz` e la base F5 (capitale finale entro lo 0,1%). Il tetto per moneta del 30% (prova 282, variante C) vale in tutte le varianti; lo stop
è quello orario (lo stop al minuto non si misura qui).

## Gli universi (fissati qui; l'universo mensile per volume come in `seconda.universo`, dal mese prima)
* **A**: monete con rango 101-150 per volume dei 30 giorni prima (come la prova 51);
* **B**: rango 101-200;
* **C**: rango 1-150 (F5T su un universo allargato di metà).
Per ogni universo F5 senza filtro (riferimento, non è variante) e F5T con T1_s. 3 varianti. Dove il lato ha meno di 5 monete la regola della 275 non applica
il filtro (quel lato).

## Cosa si scrive per ogni variante (2021-2024 e 2022-2024)
Rendimento di ogni anno, composto, Sharpe dei giorni, discesa più grande, stop, monete tenute per lato e settimana, peso massimo di una moneta, spese
l'anno, quota del guadagno nelle 5 settimane migliori, differenza contro F5 senza filtro **sullo stesso universo**. Prova di stress sulle spese: le stesse
serie con scarto di prezzo triplo (0,06% invece di 0,02%) per A e B, perché nelle monete piccole lo scarto vero è più alto.

## Il cancello zero contro F5 e G1 (sullo stesso lato)
Per A e B: quota di monete in comune **sullo stesso lato** con F5T delle prime 100 (a caso circa 25%; per costruzione quasi 0 perché gli universi non si
toccano) e correlazione dei rendimenti settimanali con F5T e con F5. Una variante con correlazione sopra 0,8 con F5T non è una compagna. La C contiene F5T
delle prime 100: il suo cancello è la correlazione dei rendimenti e la differenza contro F5T 1-100 (278).

## Quando passa
Una variante passa come strategia a sé se: (1) sul 2022-2024 composto più alto di F5 senza filtro sullo stesso universo e più alto in almeno 2 anni su 3;
(2) ogni anno del 2021-2024 positivo; (3) Sharpe corretto da 0,80, t robusto da 3 con settimane efficaci e V simmetrica (`asticella.esame(nuove, candidate)
["candidate"][nome]["in_vigore"]`, con le 3 varianti nel conto); (4) con scarto triplo composto ancora positivo in ogni anno (solo A e B); (5) quota nelle 5
settimane migliori sotto il 60% (per non ripetere il difetto della 282). Passa come compagna se, in una miscela a quote fisse (F5T 1-100 più la variante a
20%, 30%, 50%), batte F5T da sola e F5T + 20% Bitcoin su Sharpe e discesa senza peggiorare nessun anno, sul 2022-2024 (regola del 15 dicembre). Se A e B
perdono ma C vince, il risultato è «un universo più largo aiuta», da confermare con il tetto per moneta.

## Il periodo chiuso
Solo fino al 31 dicembre 2024 (`research/VAULT.md`). Una variante che passa va dal revisore; il periodo chiuso si apre una volta sola, per decisione del
proprietario, con lo stesso codice.

## Cosa si consegna
`research/programma7/duecentottantacinquesima.py`, `RISULTATI_DUECENTOTTANTACINQUESIMA.md`, `risultati_duecentottantacinquesima/` con
`giorni_<universo>_<F5|F5T>.csv.gz` e `research/trials/duecentottantacinquesima.csv`. A schermo al massimo 20 righe.

## Conto delle prove
3 varianti (più 3 riferimenti senza filtro che non entrano nell'esame). Una famiglia: «F5 con la tendenza fuori dalle prime 100 monete», accanto alle prove
7, 22, 51 e 275-284.

## Da chiudere in modalità verifica (strategy-researcher, prima del calcolo)
Come si prende il rango 101-150 senza guardare avanti (universo del mese prima); monete senza candele orarie nella settimana (come nella 282); minimi degli
ordini di Binance sulle monete piccole (prova 283); se il lato ha meno di 5 monete nell'universo A in certe settimane (si scrive quante).
