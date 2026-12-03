# Verifica della prova 171 (SR), regole in `CENTONONA.md` (commit ada5b2e; il brief cita 84ee6a2)
Fatta il 3 dicembre 2026 da strategy-researcher, modalità verifica: nessun segnale, rendimento o Sharpe calcolato.

## Esito
Eseguibile **solo dopo** aver chiuso le ambiguità qui sotto (le regole non sono ricommittate con le chiusure). Dati completi.

## Dati (letti con `esecuzione.ore_di` e `seconda.pannello`/`universo`)
* Pannello: 685 monete, dal 2020-01-01 al 2026-12-01. Con 30 monete per mese (regola del pannello) entrano 162 monete diverse nel periodo
  (56 nel 2021, 66 nel 2022, 67 nel 2023, 64 nel 2024, 59 nel 2025, 60 nel 2026).
* Candele a 1 ora di tutte le 162: **nessun buco** fra la prima e l'ultima ora (0 ore mancanti). Per 10 monete le ore finiscono prima del
  31 ottobre 2026 (DODO, EOS, HNT, LIT_prima_del_2025-12-23, LUNA, MATIC, RNDR, SRM, SXP, TOMO: delisting, cambi di nome, rilanci).
* Il pannello 2021 ha in media 24,3 monete al giorno con i criteri di `seconda.universo` (non 30): vedi punto A.
* Tempo: lettura delle 162 monete circa 41 secondi; con codice veloce (numba) stimo 5-15 minuti per variante, in tutto circa 1 ora
  con il controllo a caso (4 varianti x 20 estrazioni), senza i test di sensibilità.

## Ambiguità e proposte di chiusura
1. **4 ore da 1 ora.** I buchi non esistono (0 ore mancanti), quindi il caso non si presenta. Proposta: barra a 4 ore = 4 ore piene che
   iniziano alle 00,04,...,20 UTC; se ne manca una la barra non esiste, i livelli la saltano, il segnale in quella barra non c'è, ATR e
   massimi/minimi usano le 14/11 barre esistenti precedenti (si contano barre esistenti, non tempo). Funding: dai regolamenti veri.
2. **Prezzi uguali.** «Strettamente» resta; i prezzi uguali tolgono pochi punti (a 1 giorno i massimi coincidenti esatti sono rari).
   Da misurare con un conteggio, non da cambiare: riportare nel risultato quanti punti a 4 ore e a 1 giorno scartati per uguaglianza.
3. **Volume a 90 giorni.** Proposta: colonna `quote_volume` del pannello, **media** delle 90 giornate prima del primo del mese
   (il testo dice «medio»). Attenzione: `seconda.universo` NON si può usare così com'è: usa la **mediana a 30 giorni**, storia minima
   **365 giorni** e volume minimo 2 milioni (`GIORNI_VOLUME=30`, `STORIA_MIN=365`, `VOLUME_MIN=2e6`). La regola dice 90 giorni, media,
   60 giorni di storia, nessun minimo. Serve una funzione nuova nel codice della prova (non si toccano i caricatori): proposta di
   scriverla con quelle tre scelte e con le esclusioni di `non_monete`. Con 60 giorni di storia e senza minimo il 2021 avrà più di 24
   monete: confermare. Le monete con meno di 90 giorni di dati: media sui giorni disponibili (almeno 60, per la regola della storia).
4. **Funding a 1 giorno.** Proposta: sempre i regolamenti veri (00, 08, 16 UTC) per tutte le varianti, anche a 1 giorno: `fonti_funding`
   dà somme per giorno di tenuta, non per regolamento; per le posizioni intragiornaliere a 4 ore servono i `ts` veri
   (`_regolamenti`). Il funding giornaliero del pannello basta solo se la posizione dura giorni interi (1 giorno: entrata e uscita
   all'apertura 00:00, quindi i tre regolamenti del giorno si sommano esatti). Proposta: pannello per 1 giorno, regolamenti veri per 4 ore.
5. **Tetto di 10 posizioni.** Proposta: segnali dello stesso momento ordinati per punti della zona (più alti prima), poi volume medio a 90 giorni
   (quello della punto 3, del mese) più alto, poi simbolo in ordine alfabetico; i posti liberi si contano all'apertura della barra di
   entrata, dopo le uscite di quella barra. I saltati non entrano mai più (non si ritarda l'entrata) e si contano; il quorum «un terzo»
   si misura come saltati / (entrati + saltati) per variante.
6. **Ordine di entrata**: coperto dal punto 5; stessi tempi per RT (barra t+2). Proposta: i segnali per RT valgono alla barra t+1 (conferma), gli
   ordini all'apertura di t+2; il posto si controlla a t+2.
7. **Prezzo di entrata e uscita.** Entrata = apertura della barra, più scarto e commissione a mercato (lungo paga sopra, corto sotto).
   Stop a mercato = prezzo dello stop con scarto; obiettivo = prezzo dell'obiettivo (limite). Proposta: la distanza dello stop e
   dell'obiettivo si misura dal **prezzo di entrata reale** (apertura di t+1), non dalla chiusura del segnale. Questo conta per il
   «meno di 1 x la distanza dello stop» e per il «più di 4 x ATR».
8. **Stop e obiettivo nella stessa barra:** il testo dice «vale lo stop». Proposta: vale anche per RT e per la barra di entrata
   (stop/obiettivo valutati già nella barra di entrata, con massimo e minimo di quella barra).
9. **Obiettivo «supera di un tick».** Il tick non è nei dati. Proposta: massimo > obiettivo (strettamente), senza tick, come già scritto
   fra parentesi. Il fill avviene al prezzo dell'obiettivo.
10. **RB: «zona opposta più vicina».** Proposta: fra le zone valide alla chiusura di t (la barra del segnale), la più vicina dopo il bordo
    alto (lungo) sopra la chiusura; si usa il suo bordo basso (bordo vicino). Una zona in cui sta la chiusura non conta. Le zone si
    ricalcolano a ogni barra, ma stop e obiettivo restano quelli fissati al segnale (non si spostano).
11. **Condizione RB «la zona è un supporto alla chiusura di t−1»**: e la zona di t−1 si calcola con i punti noti a t−1 (non a t).
    Proposta: stessa zona di t−1; il livello si confronta alla chiusura/minimo di t con le zone di t−1.
12. **Zone: i «punti distanti almeno 5 barre».** I punti locali sono già a più di 5 barre se dello stesso tipo; fra un massimo e un minimo
    no. Proposta: ordine dal prezzo più basso; se un punto è a meno di 5 barre da uno già nella zona, si scarta quello con indice
    più recente (resta il primo in ordine di tempo, non di prezzo: «resta il primo» è ambiguo, chiudere). Lo scarto non toglie
    il punto dal calcolo della zona seguente.
13. **ATR della zona** è quello alla barra t (cambia a ogni barra, le zone cambiano): confermare. ATR della barra del segnale = ATR a t.
14. **Uscita a tempo «dopo 20 barre dall'entrata»**: proposta: conto delle barre dall'apertura dell'entrata, uscita all'apertura della
    21ª barra (cioè dopo che 20 barre sono chiuse). Per RT la «chiusura che torna dentro» si controlla dalla barra di entrata.
15. **Una posizione per moneta, «dopo l'uscita almeno una barra».** Proposta: nessun nuovo ingresso nella barra in cui si esce e in quella dopo.
16. **Monete che escono dall'universo o dal listino con posizione aperta.** Proposta: la posizione continua; se i dati finiscono (delisting:
    10 monete, per esempio TOMO, LUNA) si chiude all'ultima apertura disponibile con costi a mercato e si segnala in un conteggio. Se la
    moneta rientra nell'universo, non c'è doppia posizione (una sola per moneta).
17. **Cambio di nome.** `ore_di` usa `<SIMBOLO>_prima_del_<giorno>` per i 10 rilanci (AIA, BNX, CTK, CVC, CVX, LIT, MAVIA, PUMP, SLP,
    TLM): sono monete separate nel pannello; i livelli non si uniscono (storia separata: la moneta nuova con meno di 60 giorni di
    storia non entra). Proposta: trattarle come due simboli, senza posizioni a cavallo; coerente con il pannello (`rilanci`).
18. **Periodo e anni.** Barre prima del 2021 solo per i livelli; i segnali dall'1 gennaio 2021 00:00 UTC al 31 ottobre 2026 23:59 UTC;
    posizioni aperte al 31 ottobre: chiudere all'ultima barra (costo a mercato). Proposta da confermare.
19. **Controllo a caso.** Estrazione: «barre scelte a caso» per moneta e mese, con lo stesso numero di operazioni; barre libere (posizione
    non aperta). Seme fisso 20261203, un generatore per variante. Lunghi/corti: stesso verso delle vere. Confermare che il tetto di 10
    vale anche nel caso.
20. **Punti più alti per zona e peso: «zone con più punti» prima**: a parità, volume, poi alfabetico (punto 5).
21. **Rendimento «somma barra per barra»**: proposta: PnL di ogni posizione su capitale iniziale fisso (10% di 1, non composto), somma
    giornaliera, settimane da lunedì 00:00 UTC; costi a mercato in barra di entrata e uscita.

## Cose non da cambiare
Parametri (5, 250, 14, 1,0, 3, 0,5, 0,25, 2, 20, 8, 4, tetto 10): fissi come scritto. Il numero di varianti resta 4.
