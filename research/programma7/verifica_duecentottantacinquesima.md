# Verifica della prova 285 (modalità verifica, 20 dicembre 2026)

Regole: `research/programma7/DUECENTOTTANTACINQUESIMA.md`, committate in **e062426** (il 4d3679e del brief è il commit di unione subito dopo, stesso file).
Nessun risultato di rendimento calcolato. Fatti girare solo: il conteggio delle monete negli universi, il controllo del conteggio delle monete senza candele orarie e il
cancello zero del motore (che le regole prevedono come controllo). Script nella cartella temporanea della sessione, nessun file del repository toccato.

## Esito
**Eseguibile: sì, ma solo dopo aver chiuso i 9 punti sotto.** Il punto 1 è grave: negli universi A e B il 2021 e il primo trimestre 2022 non hanno monete, e il criterio
«ogni anno del 2021-2024 positivo» non può mai essere vero per A e B come è scritto.

## Controlli passati
* **Cancello zero:** con le prime 100, F5 senza filtro e F5T (T1_s) ridanno `base_F5_278.csv.gz` e `giorni_F5_T1_s.csv.gz` con differenza del capitale finale 0,0 (soglia 0,1%): passa.
* Motore e dati si caricano: `vault.pannello_sviluppo()` 1.827 giorni × 685 monete; `terza.pannello_settimane(pan, da=100, a=150 / 200)` funziona senza modifiche (l'universo è un parametro).
* Il tetto per moneta (`duecentottantaduesima.tetto`) e i periodi con minimo e massimo orari (`duecentottantaduesima.periodi`) si possono importare e prendono un universo qualunque.

## Punti ambigui e scelta proposta (una sola per punto)

1. **Il 2021 e il 2022 fino ad aprile non hanno universo A e B (misurato, solo conteggi).** Con la regola di `terza.universo_lunedi` (storia minima 200 giorni, volume mediano da 2 milioni)
   le monete con rango 101-150 e 101-200 sono 0 in tutto il 2021 e fino a marzo 2022; il primo lunedì con almeno 20 monete (minimo di `pesi_banda`, `MIN_MONETE`=20) è l'**11 aprile 2022**
   (21 monete): 142 settimane attive su 208. Prima, il portafoglio sta fermo (rendimento 0). Le prime 17 settimane attive hanno 20-24 monete valide, cioè 4 monete per lato: sotto le 5, il filtro non si applica (regola della 275, già scritta).
   Il rango 101-200 e 101-150 coincidono fino a fine 2023 (le monete non arrivano a 150 prima).
   **Scelta:** per A e B niente anni 2021 e 2022 pieno. Si misura dal primo lunedì attivo (11 aprile 2022) al 29 dicembre 2024; la serie giornaliera e settimanale per l'esame parte da lì (stessa finestra per il riferimento F5 senza filtro
   dello stesso universo). Il criterio (2) vale per gli anni attivi: 2022 (da aprile), 2023, 2024; il 2021 si scrive «non attivo, nessun universo». Il criterio (1) «2022-2024» è lo stesso periodo (da aprile) e «almeno 2 anni su 3» resta su 2022 parziale, 2023, 2024.
   Perché: l'alternativa (contare i giorni fermi) abbassa lo Sharpe e allunga i giorni efficaci con zeri che non sono una scelta della strategia, e rende il criterio (2) impossibile in partenza. La C (1-150) ha 27-150 monete dal 2021 e resta sul periodo pieno 2021-2024.
   Va scritto nel rapporto che A e B hanno 3 anni circa e non 4: per l'esame (N, V) la differenza si dice.
2. **«Universo mensile per volume come in `seconda.universo`» contro il codice usato dal motore.** F5 non usa `seconda.universo` (mensile, giornaliero) ma `terza.universo_lunedi`
   (ogni lunedì, volume mediano dei 30 giorni prima, solo dati fino alla domenica; è quello che usa il motore della 278 e la prova 51 con `da=100, a=150`). Le due regole differiscono (settimanale contro mensile, in `seconda.universo` n è un solo numero e non ha un `da`).
   **Scelta:** `terza.pannello_settimane(pan, da=100, a=150 | 200)` e `a=150` per C con `da=0` (universo del lunedì, senza sguardo avanti, esattamente come le prove 51, 275, 278 e 282). Non si riscrive `seconda.universo`.
3. **«Rango 101-150 senza guardare avanti».** Risolto dal punto 2: il rango si calcola ogni lunedì sul volume mediano dei 30 giorni fino alla domenica prima, con le stesse ammissioni (storia 200 giorni, volume 2 milioni, prezzo e volume del giorno prima). Nessun altro rango è usato.
4. **Quale motore e quale stop.** Le regole dicono «motore della 278» e «stop orario» e «come nella 282» per le monete senza candele orarie. **Scelta:** pesi F5 e F5T di `duecentosettantacinquesima.pesi_sm(...,"s")` (T1_s, regola dei 5 per lato già dentro),
   poi `tetto(W, 0.30)` della 282, periodi di `duecentottantaduesima.periodi` (riempie i giorni senza candele orarie col minimo e il massimo del giorno del pannello; la chiusura settimanale resta quella del pannello) e `simula_m(P, "ora")` (che ridà la `simula` della 257: controllo già nel codice della 282).
   Le serie di riferimento F5 senza filtro prendono anch'esse il tetto del 30% («vale in tutte le varianti») per confrontare come con come; il cancello zero resta senza tetto come scritto.
5. **Monete senza candele orarie nella settimana.** Misurato: A 854 giorni-moneta riempiti su 19.586 (4%), B 2.338 su 29.162 (8%); i rendimenti settimanali restano quelli del pannello, manca solo il percorso per lo stop. **Scelta:** come nella 282 (riempimento col pannello), si scrive il numero nel rapporto per A, B, C, e se per una variante supera il 10% dei giorni-moneta lo si segnala senza fermarsi.
6. **Minimi degli ordini di Binance sulle monete piccole (prova 283).** Le regole non prevedono nessun passo con i minimi tra «Cosa si scrive» e «Quando passa»; il listino dei minimi è quello del 6 novembre 2026, che per monete già tolte potrebbe mancare. **Scelta:** nessun minimo applicato nel calcolo; nel rapporto si scrive soltanto, per ogni variante, il peso più piccolo per moneta moltiplicato per 1.000 USDT e il numero di monete sotto 5 USDT di valore (solo un conteggio). Una variante che passa va poi alla stessa prova dei minimi della 283 prima del paper.
7. **Lato con meno di 5 monete nell'universo A.** Misurato: 17 delle 142 settimane attive hanno 20-24 monete valide (lato 4 sulla soglia del 20%). **Scelta:** vale la regola della 275 (filtro non applicato su quel lato), si scrive il numero di settimane per universo e per lato (dal campo `spento5`), e anche il numero di settimane con meno di 20 monete (portafoglio fermo, punto 1). Prima dell'11 aprile 2022 nessuna posizione.
8. **Scarto triplo (0,06% invece di 0,02%).** Sulle monete del 101 in poi lo scarto della 148 è 0,02% (non 0,01% come su BTC, ETH e SOL, che non sono in A e B). **Scelta:** costo di ogni moneta = commissione a mercato (0,05%) + 3 × lo scarto della moneta (`seconda.costi_moneta` con lo scarto moltiplicato per 3, calcolato nel file della prova senza toccare il motore), per A e B come scritto; per C non si fa (scritto «solo A e B»).
9. **Misure non definite.** (a) *Quota del guadagno nelle 5 settimane migliori* (criterio 5): la 282 l'ha misurata sul logaritmo della **differenza settimanale contro F5 senza filtro** (`audits/repro/prova282_2026-12-20.py` riga 665: 82%). **Scelta:** stessa misura (differenza contro F5 senza filtro dello stesso universo, 2022-2024, logaritmi), e accanto la quota delle 5 settimane migliori della serie sola (non entra nel criterio).
   (b) *Correlazione dei rendimenti settimanali con F5T e con F5* e *differenza contro F5T 1-100*: «F5T delle prime 100» è quella della 278 (T1_s, orario, senza tetto), come scritto; accanto, la stessa con il tetto 30% ricalcolata nel file (riferimento in più, non variante). Rendimenti settimanali semplici sulla finestra comune.
   (c) *Miscela a quote fisse*: 80/20, 70/30, 50/50 di F5T 1-100 con tetto più la variante, ribilanciata ogni lunedì senza costo aggiuntivo (le due parti hanno già i costi: `DUECENTOVENTIQUATTRESIMA.md` riga 28); «F5T + 20% Bitcoin» come nella 224 (80% F5T + 20% Bitcoin tenuto, ribilanciato il lunedì con lo 0,05% a mercato sullo spostamento). «Batte» = Sharpe più alto e discesa non più profonda, nessun anno peggiore, sul 2022-2024 (per A e B da aprile 2022).
   (d) *Esame in vigore:* `asticella.esame(nuove, candidate)` con `nuove` = le 3 serie F5T (A, B, C) e `candidate` = le stesse tre; i 3 riferimenti non entrano. Serie settimanali per A e B dall'11 aprile 2022.

## Altro da dire senza decidere
* Il commit scritto nel brief (4d3679e) è l'unione; il commit delle regole è e062426. Nei registri della prova si scrive il commit del lancio, come sempre.
* Nel «Perché» le regole dicono «prove 7 e 51» sulle 101-150 e 101-200; la 51 è sulle 101-150 con ordini limite (verificato in `cinquantunesima.py`): il riferimento F5 senza filtro di questa prova è a mercato come il motore della 278, perciò il confronto con il numero della 51 non è diretto.
* L'atteso di 8 USDT l'anno è calcolato nelle regole su +10 punti l'anno come compagna; con A e B che partono ad aprile 2022 il periodo di prova è circa 2,7 anni, e il «ogni anno positivo» ha tre soli anni.

## Tempi di calcolo stimati (misurati sul cancello zero)
* Caricamento del contesto: circa 3 secondi; lettura delle candele orarie (una volta per processo): circa 2 minuti per le prime 100 monete, circa 3 minuti per le 200 monete dell'insieme B.
* Per universo: pesi e periodi 1-3 minuti, ogni simulazione orario pochi secondi. Totale: 3 universi × (F5, F5T) più 2 serie con scarto triplo per A e B (4 serie) più 2 riferimenti con tetto: circa 12-14 simulazioni e 3 insiemi di periodi.
* **Stima totale 10-15 minuti**, senza scaricare nulla (nessun minuto del mark: lo stop è orario).
