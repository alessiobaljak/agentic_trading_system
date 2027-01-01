# Prova 342: il consigliere che se ne va all'improvviso a metà mandato
Scritta il 1° gennaio 2027, prima di ogni calcolo. Scout delle azioni. Nessun rendimento guardato: solo conteggi dei casi.

## Perché dovrebbe funzionare
Chi siede in consiglio vede i guai prima del mercato. Un consigliere che si dimette di colpo, fuori dall'assemblea e senza andare in pensione, spesso lascia prima che i guai si vedano, per non legare il suo nome a quello che viene. Chi perde: chi legge il comunicato come una notizia di personale e continua a tenere il titolo.

Fonte: Fahlenbrach, Low e Stulz, «Do Independent Director Departures Predict Future Bad Events?», The Review of Financial Studies, 2017 (versioni di lavoro su SSRN ed ECGI). Dopo un'uscita a sorpresa le società vanno peggio per 12 mesi, rifanno più spesso i bilanci e hanno più cause. Il numero di 38 punti base al mese (32 a pesi uguali) contro le società senza uscite l'ho letto nel riassunto di una ricerca web di una versione di lavoro, non nella tabella dello studio: **da ricontrollare**. Lo studio usa dati 1999-2010 e definisce la sorpresa con un modello sull'età del consigliere, che qui non abbiamo: la nostra è un'approssimazione sul testo del comunicato.

Dato mai usato nella ricerca: la voce 5.02 dei comunicati 8-K (cercata per parola, autore e numero della voce).

## Parenti
Prove 24 e 128 (acquisti dei dirigenti), 294 (consiglieri in comune), 27 (allarmi nei comunicati 8-K, altre voci). Domanda diversa: che cosa succede al titolo quando un consigliere se ne va di colpo.

## Dati e disponibilità (controllati il 1° gennaio 2027)
* Ricerca a testo pieno della SEC (`https://efts.sec.gov/LATEST/search-index`), gratuita, risponde per il 2016-2024. Al massimo 1 richiesta ogni 2 secondi, User-Agent `ricerca-azioni contatto@example.com`. Errori 500 saltuari: si riprova dopo una pausa; una frase non scaricata per intero ferma la prova.
* Testo del comunicato e ora di accettazione dagli archivi della SEC (`sec.gov/Archives`, o `submissions.zip` per l'ora).
* Prezzi e società: `dati/barre_tutte.parquet`, `dati/legame_tutte.parquet`, `attacca_serie()` di `serie_complete.py`, `correggi()` di `rettifiche.py`; IWM e SPY da Alpaca (rendimento totale dello SPY da Yahoo, `stock/README.md`).
* Conteggio (`dati/p342/tmp/conta.py`, casi in `dati/p342/`), prima del filtro sul testo: comunicati con voce 5.02 senza voci 1.01, 2.01, 5.01, 5.07 su titoli sopra 5 $ e 5 milioni al giorno: **64 nel 2019, 77 nel 2022** (solo le quattro frasi sotto, parte consiglieri). Aggiunta dei direttori finanziari: circa 37 l'anno.

## Casi (regole del filtro)
Comunicati 8-K (non le correzioni 8-K/A) trovati con una di queste frasi, virgolette comprese:
1. `"resigned from the board" "effective immediately"`
2. `"resigned as a director" "effective immediately"`
3. `"resign from the board" "effective immediately"`
4. `"resignation from the board" "effective immediately"`

Si tiene il comunicato se: ha la voce 5.02 e non ha 1.01, 2.01, 5.01, 5.07; e il pezzo della voce 5.02 (dal titolo «Item 5.02» alla voce dopo o a «SIGNATURE») non contiene, senza badare alle maiuscole: `retire`, `age limit`, `stand for re-election`, `merger`, `consummation`, `closing of`, `pursuant to the terms of`, `cooperation agreement`, `investor rights`, `nomination agreement`, `stockholders agreement`, `shareholders agreement`; e nella frase con «resign» non compaiono «Chief Executive», «President», «Chief Financial», «Chief Operating». Il filtro non si tocca dopo aver visto i rendimenti. Il ricercatore legge a mano 40 comunicati presi a caso **prima** dei rendimenti e scrive quanti sono davvero uscite di consiglieri non dirigenti: sotto 2 su 3 si ferma.

Stessa società: un secondo caso entro la tenuta non riapre e non allunga.

Solo per la versione 2, in più: frase `"resigned" "effective immediately" "Chief Financial Officer"`, stesse voci, stesso filtro sulle parole `retire`, `merger`, `consummation`, `closing of`, e nella frase con «resign» deve comparire «Chief Financial» o «CFO».

## Universo
Società con 8-K legate a una serie di prezzi; prezzo grezzo alla chiusura prima dell'entrata almeno 5 $; mediana dei dollari scambiati nelle 63 sedute prima almeno 5 milioni. Esclusi fondi, titoli di prova della borsa, titoli che Alpaca segna non facili da prestare (il segno di oggi: si riporta anche il conto senza questo filtro).

## Segnale e ora
Noto all'ora di accettazione del comunicato sulla SEC. Entrata all'asta d'apertura della prima seduta che comincia almeno 30 minuti dopo quell'ora. Se il titolo quel giorno è sotto il divieto della regola 201 (caduto del 10% il giorno prima o prima dell'ordine) la vendita si salta.

## Entrata, uscita, quote, spese
* Versione fissata (1): vendita allo scoperto di ogni caso, 4% del conto l'uno, al massimo 25 posti (100% venduto); a posti pieni i casi nuovi si saltano, in ordine di ora di accettazione. Uscita all'asta di chiusura della **126ª seduta**. Contro, IWM comprato per lo stesso valore della gamba venduta. Le due gambe si riportano al peso scritto il primo giorno di ogni mese; comprato più venduto mai oltre il 200%.
* Quote intere per la gamba venduta: chi costa più di 400 $ (o della quota del momento) non si apre; si riporta quante volte succede e quanto è venduta davvero la gamba.
* Fine dati: posizioni aperte valutate e chiuse al 31/12/2024. Titolo che sparisce: ultimo prezzo disponibile, e accanto la lettura con -30% e +30% sugli spariti.
* Spese (`stock/README.md`): prestito 3% l'anno sul valore vero (accanto, per informazione: zero, 15%, senza i titoli oggi non facili); aste senza scarto, più 0,0043 $ per azione per lato; tasse SEC e FINRA sulle vendite; dividendi pagati sui venduti e incassati su IWM; ribilanciamenti a 0,02% per lato su IWM e 0,05% sui titoli; debito 6,75% se serve; margine dei corti come in `stock/README.md`. Conto di partenza 10.000 $.

## Versioni (3, tutte in `varianti.csv`)
1. **Fissata**: consiglieri, 126 sedute, vendute contro IWM, senza borsa sotto.
2. Come la 1, con in più i direttori finanziari usciti di colpo (idea mia: chi firma i conti che se ne va di colpo).
3. SPY al 100% sempre, e sopra la versione 1 a metà peso (50% venduto, 50% IWM, 2% per caso).

## Come la fissata può guadagnare un anno di borsa in forte calo
Non ha borsa sotto: guadagna se i titoli venduti scendono più dell'IWM, e le società con guai in arrivo di solito cadono di più quando il mercato cade.

## Il conto a mente
Circa 60-70 casi l'anno dopo il filtro (stima mia dai conteggi sopra), circa 30 aperti insieme: i 25 posti si riempiono. Con il numero dello studio (circa 4,5% l'anno per dollaro venduto), meno 3% di prestito e circa 0,2% di spese, resta **circa 1,3% l'anno** sul conto. **Non arriva a battere lo SPY in un anno medio**, se l'effetto non è molto più grande nei primi sei mesi o nei titoli presi qui. Va in fondo alla fila. La versione 3 arriva a poco più dello SPY (circa mezzo punto) ma non può reggere un anno di borsa in forte calo.

## La lettura scritta prima (sul 2016-2024)
Passa la versione fissata se tutte queste sono vere:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con una discesa peggiore non superiore;
2. le due probabilità di battere lo SPY almeno 0,80, con `prova_001/esame.py` (`contanti=`, `sharpe_versioni=` e `n_versioni=3`, solo queste tre);
3. segnale rimescolato: 100 giri in cui ogni caso è sostituito, allo stesso giorno, da un titolo a caso dell'universo nello stesso quinto per scambi; il criterio del punto 1 passa al massimo in 5 giri.

**Esame intero, obbligatorio** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita, contato oltre gli interessi sui contanti; t robusto da 3; probabilità da 0,80. Si riportano anche i giorni efficaci mai sopra i giorni veri e gli anni col guadagno composto.

## Il 2025-2026
Si apre solo se passano lettura, esame e revisione. Stesso codice. Passa se la versione fissata rende più dello SPY degli stessi giorni con una discesa non superiore.

## Cosa la farebbe fallire
L'effetto dello studio (1999-2010) sparito; la nostra sorpresa approssimata dal testo troppo sporca; la notizia già tutta nel prezzo all'apertura; il prestito che si mangia il guadagno; i rimbalzi violenti dei titoli venduti (2020, 2021).

## Quante posizioni non si aprirebbero con 10.000 $
Quelle sui titoli sopra 400 $ (pochi per cento, da contare) e quelle oltre i 25 posti.
