# Prova 381 (TL): F5 con un freno alla leva che cresce da sola dentro la settimana

Regole di strategy-improver, 2 gennaio 2027 (giro delle 08:20), **scritte prima di ogni calcolo di queste versioni**. La riga nel registro e il salvataggio li fa la sessione principale.

## Il problema (numeri già misurati)
Le quantità restano ferme dal lunedì al lunedì (`bot/portafoglio/f5.py`, `ribilancia`). Quando il conto scende, le posizioni valgono più volte il conto.
Fra il 4 gennaio 2021 e il 13 dicembre 2026 (`audits/repro/lordo_soglie_2027-01-01.txt`): F5 al 300% massimo 7,19 volte il conto (14 febbraio 2021), 259 ore oltre 4 volte, 53 oltre 5;
al 200% massimo 4,17, 5 ore oltre 4 volte, nessuna oltre 5. F5 con la tendenza e il tetto al 50% (chiamata F5TB): nel file c'è solo il 200%, massimo 4,17.
Con leva 5 sulla borsa, oltre 5 volte Binance rifiuta gli ordini che aumentano una posizione (revisione della 357).

## La prova non è vergine (va detto in ogni risultato)
1. I momenti peggiori (quando, quante ore) sono stati misurati **prima** di scrivere la soglia; stanno quasi certamente in pochi episodi, soprattutto febbraio 2021.
2. Revisione della 357 (`audits/reports/2027-01-01-PROVA_357.md`): F5 con la tendenza solo sulle comprate (F5TL), riportata ogni notte ai pesi del lunedì, contro ferma nella settimana, al 300%:
   234% contro 230% l'anno, discesa −33,3% contro −36,8%, stop 0 contro 1.
3. Prova 287 (F5 con la tendenza e il tetto al 30%): riportare ogni giorno i pesi di ogni moneta, in su e in giù, al 300%: conto composto 0,886 volte il riferimento, voto 2,27 contro 2,29, non passata.
4. Parenti senza questa regola: 61 e 187 (tetto per moneta al lunedì), 183 (stop solo a fine settimana), 188 (F5 divisa in sette giorni). Nel registro (cercato `lordo`, `leva`, `ribilancio`)
   **non c'è nessuna prova con un limite sul lordo di F5 da sola, né con una riduzione solo in giù**.

## Basi e leve
* Basi: **F5** e **F5TB**, con i pesi di `research/insieme/prova_323.carica` (`sett["F5"]`, `sett["F5TB"]`). Leve: **300%** (dove c'è il problema) e **200%**.
* Ogni versione ha quindi quattro serie, più le quattro dell'originale rifatte con lo stesso motore.

## Le tre versioni (fisse; le monete scelte il lunedì non cambiano, non si aggiunge mai nulla)
"Lordo" = somma dei valori assoluti di tutte le posizioni al prezzo del momento, divisa per il valore del conto (funding già pagato compreso). "Nominale" = la leva scelta (3,0 o 2,0).

* **A, principale: limite sul lordo, tutto in proporzione.** Alla chiusura di ogni ora, se il lordo è sopra **4/3 del nominale** (4,0 volte al 300%; 2,67 al 200%), all'apertura dell'ora dopo
  tutte le posizioni si riducono della stessa quota fino a riportare il lordo al nominale.
* **B: stesso limite, prima il lato più grosso.** Stesso momento. Si riducono in proporzione solo le posizioni del lato (comprato o venduto) che vale di più, finché il lordo è al nominale o i due
  lati sono pari; se è ancora sopra il nominale, si riducono i due lati in proporzione.
* **C: ogni giorno, solo in giù.** Alle 00:00 UTC, dal martedì alla domenica, se il lordo è sopra il nominale tutte le posizioni si riducono in proporzione fino al nominale. Sotto il nominale non si fa niente.

### Perché questi numeri (scelti senza guardare rendimenti)
* **4/3**: è il lordo che si ha, con posizioni ferme, quando il conto ha perso un quarto dal lunedì. Al 300% dà 4 volte: con leva 5 resta libero un quinto del margine, prima che la borsa rifiuti ordini.
  Lo stesso rapporto al 200%, senza un secondo numero.
* **Ritorno al nominale**, non al limite: è la leva scelta, e così non si ritocca a ogni ora attorno alla soglia.
* **00:00 UTC** in C: è l'ora delle decisioni giornaliere del bot (ordini alle 00:05).
* **Solo in giù**: rimettere le posizioni vorrebbe dire ricomprare ciò che è sceso; dopo una riduzione la quota resta ridotta fino al lunedì, dove F5 decide come sempre.

## Motore, spese, stop
* Motore orario a quantità, sul modello di `research/programma7/duecentottantasettesima.py` (`simula_r`): ritocco senza chiudere la posizione. Dal 4 gennaio 2021 al 29 dicembre 2024, 208 settimane. Il 2025-2026 non si legge.
* **Cancello zero**: a versione spenta, e con la stessa lettura del funding dell'originale, deve ridare il conto del motore da cui vengono i pesi, con lo stesso stop e la stessa ripartenza, entro lo 0,1% sul capitale finale. Se non torna, ci si ferma. Poi originale e versioni girano con le scelte scritte qui sotto.
* Cambio del lunedì: spese come l'originale. **Ogni ritocco**: a mercato, commissione 0,05% più scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, sul valore scambiato.
  Quantità arrotondate al passo; ritocco di una moneta sotto il minimo di Binance: saltato e contato (conto da 1.000 USDT, `METODO_PROVE.md` parte 2, punti 22-27).
* **Funding** vero, a ogni regolamento, sulle quantità che si hanno in quel momento (anche nell'originale), tolto dal conto quando è pagato.
* Moneta senza candela in quell'ora: non si ritocca, si conta.
* **Stop del conto −35% dal massimo, segnato ogni ora**, con ripartenza il lunedì dopo e pavimento al 65% del capitale, come il codice dei demo.
  **Al minuto**: nelle ore in cui il conto ai prezzi peggiori dell'ora arriva a −33% dal massimo o il lordo supera il limite, si rilegge sul prezzo mark a 1 minuto (metodo di `audits/repro/prova357_2027-01-01.py`).
  Minuti mancanti: si contano e si dice.
* Nessuna liquidazione simulata: si riporta di quanto devono muoversi contro tutte le posizioni, nell'ora peggiore, per restare solo il mantenimento (2,5%).

## Cosa si scrive (per base, leva, originale e versioni)
Per anno e in tutto: rendimento composto, spese, funding; mesi e anni in guadagno; discesa (a ore e al minuto); stop con giorno e ora; **lordo massimo, ore oltre 4 e oltre 5 volte**; ritocchi, saltati sotto il minimo,
spese dei ritocchi; **numero di episodi** (settimane con almeno un ritocco) e quanto del risultato viene dal più grande; tutto anche **senza il 2021**.
Controlli che informano e non decidono: esecuzione un'ora più tardi; spese dei ritocchi triple; ripartenza della prova 275 (almeno 3 giorni, poi lunedì).

## Quando passa (scritto prima)
Si giudica ogni versione su ogni base, contro il suo originale con lo stesso motore. **Serve tutto:**
1. l'esame in vigore sulla serie della versione (`METODO_PROVE.md` parte 1, punti 4-5), **al 300% e al 200%**;
2. rendimento composto l'anno almeno il **95%** di quello dell'originale, al 300% e al 200%;
3. discesa più grande non peggiore (tolleranza 0,5 punti) e stop non più numerosi, alle due leve;
4. mesi in guadagno non meno dell'originale, alle due leve; anni tutti in guadagno;
5. al 300%: lordo massimo almeno un quarto più basso dell'originale e **nessuna ora oltre 5 volte**;
6. al 300%, senza il 2021: rendimento almeno il 95% e discesa non peggiore.

Il punto 5 per A e B è quasi vero per costruzione: il giudizio sta nei punti 2, 3, 4 e 6, cioè **quanto costa il freno**. Passando si dice "stessa cosa con meno rischio", non "guadagna di più".
Se passano più versioni: A; se A non passa, quella con il rendimento più alto al 300%. Una versione può passare su una base sola: entra solo lì. Poi revisione di backtest-auditor, poi, con PASS, il 2025-2026 una volta sola
(stessi punti 2-5, con il conto composto positivo al posto dell'esame), poi paper **accanto** all'originale. Nessuna strategia in corso cambia o si spegne.

## Che cosa servirebbe nel bot (da fare solo se passa; non si tocca ora)
* `bot/portafoglio/f5.py`: nella valutazione periodica calcolare il lordo e, sopra il limite, ridurre le quantità fuori dal lunedì, con costi e funding sulle quantità nuove; registro del ritocco.
* `demo_binance.py` e conto vero: controllo del lordo sulle posizioni vere insieme allo stop (ogni minuto; qui la ricerca guarda ogni ora, la differenza va misurata o il bot deve guardare a ore), ordini a mercato
  di **sola riduzione**, senza che il giro dopo rimetta le quantità del lunedì; ripresa corretta dopo un riavvio; ordini rifiutati o parziali.
* Per C basta un passo giornaliero in più, con le stesse cautele. Un conto paper nuovo accanto. Tutto passa da live-path-reviewer e il riavvio dal proprietario.

## Dopo la revisione (sessione principale, 2 gennaio 2027, ore 09:15 UTC; `audits/reports/2027-01-02-PROVA_381.md`; il 2025-2026 non è stato letto)
1. **Ferma finché il proprietario non risponde** (domanda `freno-leva`): le regole citano numeri della stessa famiglia, e un conteggio di ore che arriva al dicembre 2026. Per una strategia nuova è vietato; per la variante di una strategia in corso non c'è una riga che lo permetta. Decide lui.
2. **Criterio nuovo per il 2025-2026, scritto prima di aprire** (quello di prima chiedeva un lordo più basso di un quarto, impossibile se l'originale non supera mai 5,3 volte). Solo **A**, solo **al 300%**, su F5 e su F5 con la tendenza e il tetto, contro il suo originale con lo stesso motore, letto come il bot:
   * conto composto positivo e almeno il 95% del guadagno dell'originale;
   * discesa non peggiore (tolleranza 0,5 punti) e stop non di più;
   * nessuna ora oltre 5 volte il conto e lordo massimo a fine ora non oltre 4,5.
   Se il freno non scatta mai, le due serie sono uguali: si scrive «non misurato», non «passa».
   Se scatta in meno di tre settimane si scrive «pochi casi» accanto all'esito.
3. **Al 200% non si porta avanti**: lì lo stop non scatta mai e su F5 il freno costa 2 punti l'anno.
4. Se passa: conto paper accanto agli originali, mai al posto loro; nel codice dei demo, non in `f5.py`; dopo il freno si aggiornano gli obiettivi, altrimenti il bot rimette le quantità del lunedì; se freno e stop cadono nello stesso minuto vale solo lo stop.
