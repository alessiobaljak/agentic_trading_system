# Verifica della prova 295 (regole 12d4f93), 23 dicembre 2026

**Eseguibile: sì, dopo aver scritto nelle regole le scelte qui sotto.** Nessun rendimento dopo il segnale è stato calcolato o guardato.
Registro delle varianti non scritto (nessuna variante eseguita). Script della verifica: `duecentonovantacinquesima_cancello0.py`
(36 secondi; usa le scelte proposte nei punti 1-6). Regole committate (12d4f93). `buchi_archivio` non lanciato, come da richiesta.

## Cancello 0 (almeno 40 giorni di segnale per variante): passato
Giorni di segnale con entrata possibile (segnale entro la candela delle 22:00), dal 4 gennaio 2021 al 29 dicembre 2024.

| Variante | 2021 | 2022 | 2023 | 2024 | Totale | Ora d'entrata media / mediana (UTC) | Segnali solo alle 23 (non si entra) |
|---|---|---|---|---|---|---|---|
| GF-A, giorni con almeno una delle due | 47 | 36 | 49 | 47 | 179 | 14,7 / 16 | 17 (eventi moneta-giorno) |
| di cui Bitcoin | 29 | 26 | 35 | 38 | 128 | 15,0 / 16 | 10 |
| di cui Ether | 28 | 30 | 38 | 24 | 120 | 14,5 / 16 | 7 |
| GF-B e GF-C | 20 | 28 | 34 | 36 | 118 | 15,1 / 16 | 11 |

GF-C: i 118 giorni di segnale diventano **108 posizioni distinte** (durata media 2,09 giorni di calendario, massima 4).

## Controllo dei dati
* Bitcoin ed Ether: nessuna ora mancante nei giorni della prova.
* Paniere: ogni giorno ci sono 20 monete scelte; 137 monete diverse in tutto; 89 monete-giorno senza la candela delle 00:00 in 59 giorni.
  Tre monete (FRONT, FTT, PERP) **non hanno nessuna candela a un'ora** (`ore_sviluppo` torna vuoto) pur avendo il prezzo giornaliero nel
  pannello: 53 monete-giorno su 89. Con le scelte sotto restano fuori dal paniere di quei giorni. Da segnalare: mancano i file, non sono
  stati scaricati né corretti.
* Quattro giorni con molte monete senza candela (26 e 27 febbraio 2022: 8 monete; 1 e 2 aprile 2022: 9 monete), anche se il pannello
  giornaliero non ha il prezzo per quelle monete-giorno (36 in tutto il periodo): è un buco dell'archivio. Sono i 4 giorni senza soglia del paniere.
* Funding: tutte le 137 monete ce l'hanno con il lettore del pannello (`seconda._regolamenti(simbolo, api=False)`, archivio).
  **Non** usare `motore5.funding`: legge un'altra cartella (100 monete) e per molte di queste 137 torna vuoto senza errore.
* I tempi dei regolamenti hanno fino a qualche decina di millesimi di secondo di scarto: si arrotondano al minuto. 47 monete hanno anche
  regolamenti fuori da 00:00, 08:00, 16:00 (ogni 4 ore): si pagano tutti.

## Punti ambigui: una scelta proposta ciascuno

### Il più importante
1. **Giorni a caso, «senza segnale».** Letto alla lettera (nessun segnale in tutto il giorno) il controllo guarda nel futuro: sceglie solo
   giorni in cui, dopo l'ora d'entrata, il prezzo non è mai salito fino alla soglia. La media dei giorni a caso viene più bassa e il
   controllo più facile. **Scelta:** giorno senza segnale **fino all'ora del segnale dell'evento compresa** (quello che si sa quando si
   entra); decide questa, e accanto si scrive la lettura alla lettera. È più severa. Cambia il senso letterale della frase: la sessione
   principale deve accettarla nelle regole prima del calcolo.

### Periodo e dati
2. **Periodo.** Dal lunedì 4 gennaio 2021 a domenica 29 dicembre 2024 (208 settimane, come le basi e la 224). Segnali solo in questi
   giorni; una posizione ancora aperta alle 00:00 del 30 dicembre si chiude lì per GF-A e GF-B, e alle 00:00 del 31 per GF-C (i segnali dopo il 29
   non contano). Così non serve mai il prezzo o il funding del 1° gennaio 2025.
3. **Paniere.** Le 100 monete di F5 della settimana (`universo_del_giorno`), fra queste le 20 con la media (non la mediana) del volume in
   dollari nei giorni da g-30 a g-1. Scelte alle 00:00 e ferme fino all'uscita.
4. **I 30 rendimenti precedenti del paniere.** Ogni giorno passato con il **suo** paniere di allora, non le 20 di oggi: le monete di oggi
   sono spesso quelle appena salite e alzerebbero la soglia guardando indietro. Servono almeno 25 giorni validi su 30; media e deviazione
   standard campionaria; «supera» vuol dire strettamente maggiore. Stessa regola per Bitcoin ed Ether.
5. **Ore mancanti nel segnale.** Una moneta entra nel paniere del giorno se ha l'apertura delle 00:00; una chiusura oraria mancante vale
   l'ultima vista; servono almeno 15 monete su 20, altrimenti il giorno non ha segnale. Il rendimento del giorno è l'ultima chiusura
   disponibile fino alle 23:00.
6. **Prima ora.** Vale la prima candela h (0-22) sopra la soglia: acquisto all'apertura dell'ora h+1. Se la prima è quella delle 23:00 il
   giorno non dà né entrata né (GF-C) spostamento dell'uscita, e non conta nel cancello 0.

### Esecuzione
7. **Entrata senza candela.** Una moneta senza apertura nell'ora d'entrata non si compra e il suo peso va in parti uguali sulle altre.
8. **Quantità.** Nozionale fissato all'entrata (100% del conto; per GF-A 50% del conto delle 00:00 per ciascuna moneta), pesi uguali nel
   paniere, nessun ribilancio finché si è dentro.
9. **Prezzo d'uscita.** L'apertura della candela delle 00:00; se manca, l'ultima chiusura prima. Commissione e scarto come costo sul
   valore scambiato (entrata e uscita).
10. **Funding delle 00:00, 08:00, 16:00.** Si pagano i regolamenti con orario **dopo** l'entrata e **fino all'uscita compresa**, come nel
    motore: entrando alle 08:00 o alle 16:00 esatte quel regolamento non si paga; le 00:00 di uscita si pagano; GF-C paga anche le 00:00
    intermedie. Importo: tasso per il valore della posizione a quell'ora (apertura dell'ora diviso prezzo d'entrata).
11. **GF-C con segnali uno dietro l'altro.** Entrata il giorno g, uscita alle 00:00 di g+2. Un segnale (entro le 22:00) in un giorno in cui
    si è ancora dentro sposta l'uscita alle 00:00 di quel giorno + 2: stesse monete, nessun costo nuovo. Un evento è la posizione intera.
    A uscita avvenuta, un segnale dello stesso giorno apre una posizione nuova con i suoi costi.

### Controlli
12. **Estrazione dei giorni a caso.** Stesso anno del segnale, giorno con soglia calcolabile e prezzo d'entrata, con rimpiazzo, stessa ora
    d'entrata e stessa durata in giorni; per il paniere il paniere di quel giorno; stessi costi e il funding di quel giorno. 1.000 medie su
    tutti gli eventi, generatore unico con seme 295; passa se la media vera sta sopra il 95° percentile.
13. **GF-A nei giorni a caso.** Un solo giorno estratto per ogni giorno di calendario con segnale, usato per tutte le monete che hanno
    segnalato (e senza segnale su nessuna delle due fino alle loro ore): estrazioni separate ignorerebbero che Bitcoin ed Ether si muovono
    insieme e stringerebbero la distribuzione. La media per evento è per posizione, non moltiplicata per 50%.

### Esame e compagne
14. **Rendimenti giornalieri.** Giornata dalle 00:00 alle 00:00; posizione ancora aperta valutata all'apertura delle 00:00; il funding
    delle 00:00 va al giorno che finisce; costo d'entrata nel giorno d'entrata, d'uscita nel giorno che finisce con l'uscita; senza
    posizione zero. Settimana = prodotto dei giorni da lunedì a domenica, indice il lunedì; le settimane a zero restano.
15. **Esame da sola.** Una chiamata sola di `asticella.esame` con le tre serie «295 GF-A», «295 GF-B», «295 GF-C»; «ogni anno positivo» e
    il t sono quelli di `in_vigore` (il rendimento composto per anno scritto accanto).
16. **Riporto al 20% ogni lunedì.** Miscela = 0,8 × settimana della base + 0,2 × settimana della variante, senza costo di ribilancio,
    anche quando la variante non ha posizioni (quel 20% è in contanti). Basi: colonna `rendimento` dei due file, portata a settimane
    composte (sono al 300%, la variante al 100%: si tengono come sono).
17. **Base + 20% Bitcoin.** La formula `riferimento_g1` della 224 (0,05% sullo spostamento del ribilancio), con il Bitcoin settimanale di
    `duecentocinquesima.quota(pannello di sviluppo, lunedì, False)`, sulla base F5 e su F5 con la tendenza.
18. **«Criteri della 224 senza modifiche».** I cinque criteri, 200 rimescolamenti, seme 224 (il 295 resta per i giorni a caso); 70/30 solo
    come sensibilità. Il verdetto di compagna si scrive **per base**, separato (compagna di F5; compagna di F5 con la tendenza). La conferma
    sul 2025-2026 non si fa: «passa la scelta, conferma da fare».
19. **Il 300% descrittivo.** Stesse entrate e uscite con nozionale 3 volte il conto (costi e funding 3 volte), senza stop; si scrive anche
    il punto più basso del conto ora per ora. Nessuna liquidazione simulata (va detto nel rapporto).
20. **Numeri da riportare.** Discesa sul conto segnato ora per ora (accanto quella giornaliera); «senza i 5 eventi migliori» = i 5 eventi
    con il netto più alto non presi, conto rifatto; settimane del Bitcoin = apertura di lunedì su apertura del lunedì dopo.

## Tempi
Caricamento dei dati e segnali: 36 secondi misurati. Calcolo completo: stima sotto i 5 minuti (il tempo di `asticella.esame` non è
misurato). Scrittura del programma, esecuzione e rapporto da parte mia: circa 10-20 minuti.

## Osservazione (non cambia le regole)
L'ora d'entrata mediana è le 16:00: per GF-A e GF-B metà delle posizioni dura al più 8 ore, e spesso l'unico funding pagato è quello delle 00:00.
