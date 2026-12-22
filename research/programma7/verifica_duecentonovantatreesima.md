# Verifica della prova 293 (inclinare i due lati di F5 con il clima del mercato)

Modalità verifica del 22 dicembre 2026. Regole: `DUECENTONOVANTATREESIMA.md`, committate (87ea66f, 20:23 UTC). Solo periodo di sviluppo.
Nessun rendimento calcolato per le varianti, registro delle varianti non scritto, motori, caricatori e bot non toccati.

## Esito
**Eseguibile**, se la sessione principale conferma (e scrive nelle regole) le scelte qui sotto.

## Cancello di partenza (superato)
Il motore senza inclinazione ridà i file salvati sugli stessi giorni (1456, fino al 29 dicembre 2024):
* F5: differenza del capitale finale 0, massima giornaliera 4·10^-16;
* F5 con la tendenza: differenza del capitale finale 0, massima giornaliera 2·10^-16.

## Cancello 0 (superato da tutte e tre; soglia: 30 punti di esposizione netta media)

| | netta media 2021-2024 | netta media 2022-2024 | quota comprata media (21-24 / 22-24) | settimane più comprate / più vendute / pari (su 208) | al limite 25% / 75% | peso massimo di una moneta (base) |
|---|---|---|---|---|---|---|
| IL-A | 129 punti | 130 punti | 0,482 / 0,461 | 97 / 111 / 0 | 78 / 68 | 97% (66%) |
| IL-B | 100 punti | 100 punti | 0,514 / 0,498 | 113 / 95 / 0 | per costruzione 1/3 o 2/3 | 87% (66%) |
| IL-C | 62 punti | 67 punti | 0,482 / 0,471 | 88 / 110 / 10 | 20 / 14 (32 oltre i limiti prima del taglio) | 69% (77%) |

La somma dei pesi è 300% in ogni settimana. Quota non calcolabile: 0 settimane per tutte. In IL-C la regola dei 5 spegne il filtro in
52 settimane sul lato comprato e 58 sul venduto; monete per lato mediane 20 e 21, minime 5 e 5. IL-B passa il cancello 0 per costruzione.

## Punti ambigui, con la scelta proposta

1. **Universo del giorno per l'ampiezza (IL-A).** Scelta: `ps["U"]` della settimana, cioè tutte le monete dell'universo (non solo quelle
   comprate o vendute), chiusure fino alla domenica. Perché: è «l'universo del giorno» dei motori e usa solo dati prima del lunedì.
2. **Monete senza 20 chiusure.** Scelta: fuori da numeratore e denominatore (servono 20 chiusure presenti); «sopra» è strettamente sopra.
   Perché: è la stessa definizione della tendenza T1 (20 valori su 20). Sono 185 monete-settimana sul 2021-2024, quasi tutte in 5 lunedì
   del 2022 (vedi Anomalie).
3. **Indice del mercato (IL-B).** Scelta: la funzione della prova 289 (`rapporti_relativi`): media ogni giorno dei rendimenti presenti
   delle monete dell'universo di quella settimana, prodotto cumulato; si confronta l'indice di domenica con la media dei suoi 20 giorni
   (domenica compresa); pari = 1/3; meno di 20 giorni di indice = 0,5. Perché: è già scritta e l'indice parte il 20 luglio 2020, quindi
   dal 2021 è sempre calcolabile.
4. **Limiti di q in IL-B.** Scelta: 2/3 e 1/3 come scritti; i limiti 25%-75% non li toccano. Perché: stanno dentro i limiti.
5. **nC e nV (IL-C).** Scelta: monete con peso diverso da zero dopo il filtro T1_s; quando la regola dei 5 spegne il filtro su un lato,
   contano tutte le monete di quel lato. Lato vuoto = 0,5. Perché: sono le monete davvero tenute («così ogni moneta pesa più o meno uguale»).
6. **Pesi quando q è diverso da 0,5.** Scelta: lato comprato = pesi della base × 2q, venduto × 2(1−q), poi × 1,5 del motore; su tutte le
   260 righe (anche il riscaldamento del 2020, come il filtro T1_s). Somma sempre 300%: rispetta il tetto del conto vero di 3,0.
   Perché: con q = 0,5 ridà esattamente la base.
7. **Tetto del 90% per moneta.** Le regole non ne parlano. IL-A arriva al 97% in 1 settimana. Scelta: nessun taglio (come il motore della
   base), si riportano peso massimo e settimane sopra il 90%. Perché: un taglio sarebbe una regola nuova. Attenzione: con un peso sopra
   il 90% il bot del conto vero rifiuta tutto l'insieme dei pesi; se IL-A passasse, andrebbe deciso prima di ogni uso.
8. **Ribilancio dei lati e spese quando cambia q.** Scelta: si passano al motore i pesi già inclinati; il giro dovuto al cambio di q
   entra da solo nelle spese del lunedì (ordine limite, pesi che derivano col prezzo), e la riapertura dopo lo stop usa i pesi inclinati.
   Nessun ribilancio dentro la settimana. Perché: è quello che fa il motore.
9. **Motore «copiato nel file».** Scelta: importarlo dalle prove 257 e 275 (`periodi_F5`, `simula`, `metriche`) senza modificarlo, come
   le prove 278 e 289. Perché: stesso codice, e il cancello di partenza qui sopra è già passato così.
10. **Se il cancello 0 non passasse.** Scelta: la variante si calcola e si registra ma non può essere «promettente». (Oggi non succede.)
11. **Inclinazione ferma.** Scelta: q costante = media del q della variante sulle 156 settimane 2022-2024, applicata a tutte le righe con
    il motore vero (stop compreso); per IL-C applicata ai pesi di F5 con la tendenza. Si confronta il composto 2022-2024. Perché: stesso
    lato medio proprio nel periodo che si giudica.
12. **Settimane spostate.** Scelta: la serie di q delle 156 settimane 2022-2024 ruotata di s = 4 ... 152 (149 spostamenti). Per ogni
    settimana: netto = prezzo − spese − funding, senza stop, pesi × 1,5; spese con ordine limite identiche al motore (costo per unità di
    ogni moneta, settimana e verso calcolato una volta), sui pesi che derivano col prezzo; composto = prodotto di (1 + netto). Perché:
    ruotando dentro il periodo giudicato l'inclinazione media resta la stessa e cambia solo il quando.
13. **Punto 6 dell'esame.** Scelta: il «rendimento vero» che si confronta con le settimane spostate è quello della variante vera
    ricalcolata **nello stesso modo semplice** (senza stop), strettamente sopra il 90-esimo percentile; contro l'inclinazione ferma si
    confronta invece il composto del motore (con stop) di tutte e due. Perché: si confrontano solo numeri calcolati allo stesso modo.
14. **Punti 1-5 dell'esame.** Scelta: come nella prova 289: punti 1-3 sul 2022-2024 (nei 3 anni, almeno 2 con composto più alto), punto 4
    sul 2021-2024, punto 5 con le settimane 2021-2024, una sola chiamata con le 3 candidate, «nessun anno negativo» sui 4 anni.
15. **Correlazioni del cancello 0.** Scelta: correlazione fra (variante − base della variante) e F5 senza filtro, sulle settimane del
    motore; correlazione per rango di 2q−1 con il rendimento di F5 della settimana **che quel q governa** (lunedì-lunedì). Entrambe
    2022-2024, con 2021-2024 accanto. Perché: q deciso il lunedì vale per quella settimana.
16. **Misure da riportare.** Scelta: settimane del Bitcoin oltre +5% / sotto −5% = rendimento del Bitcoin nella stessa settimana
    lunedì-lunedì; «senza le 5 settimane migliori» = a ciascuna serie (variante e base) si tolgono le sue 5 migliori; peso massimo = peso
    deciso il lunedì. Perché: letture più semplici.

## Anomalie
* Nel pannello mancano le chiusure del 26-28 febbraio 2022 e del 1-2 aprile 2022 per 38 monete dell'universo. È già noto
  (`docs/backlog.md`, righe 1130 e 1312). Non si corregge qui; tocca IL-A in 5 lunedì (62-64 monete invece di 100) e, come sempre, il
  filtro T1_s (moneta senza 20 chiusure = non filtrata).
* Durante la verifica ho avviato il controllo dei buchi dell'archivio (`programma6/buchi_archivio.py`) e l'ho fermato: **scarica** candele
  da Binance per i giorni dal 1° settembre 2026 in `research/data/`, fuori dal periodo di sviluppo e inutile qui. Non so se prima di
  fermarlo abbia scritto file (la cartella non si può leggere); `git status` non mostra modifiche.
* Per i tempi ho letto la coda di `risultati_duecentottantanovesima/log.txt`, che contiene anche risultati della prova 289. Nessuna scelta
  qui sopra ne dipende.

## Tempi (misurati)
Caricamento 4 secondi; primo giro del motore 99 secondi (legge le ore), i successivi circa 3; tutta questa verifica 107 secondi. La prova
289 (stesso motore, con l'esame) è durata 361 secondi. Stima per la prova 293: circa 6-10 minuti di calcolo.
