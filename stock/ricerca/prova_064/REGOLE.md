# Prova 64: i fondi tematici nuovi venduti allo scoperto, coperti con l'indice (regole scritte prima del calcolo, 15 dicembre 2026)

## Perché
I gestori lanciano fondi quotati su un tema (robot, nuvola, energia pulita, blockchain, genomica) quando il tema è al massimo dell'attenzione e dei prezzi; poi l'attenzione cala. Chi perde: chi compra il fondo appena lanciato. Fonte: Ben-David, Franzoni, Kim e Moussawi, «Competition for Attention in the ETF Space» (Review of Financial Studies, 2023; lavoro in circolazione dal 2021; non letto per intero, estremi da ricontrollare): i fondi tematici tengono titoli già saliti molto e con molta stampa, e nei cinque anni dopo il lancio rendono meno degli indici larghi di circa 3-4 punti l'anno, dopo i costi (dati 1993-2019, citati da ETF Stream e Financial Times). Il periodo giudicato qui (2016-2024) è **dopo** quello dello studio quasi tutto: il 2020-2021 (rialzo del tema) e il 2022 (calo) mettono alla prova la regola.
**Perché è diversa dalle prove già fatte**: 43 (fondi a leva in coppia) e 58 (volatilità negoziata) usano fondi a leva e a volatilità; la 7 vende allo scoperto **azioni** appena quotate. Qui: **paniere tematico nuovo**, evento unico per fondo, tenuta lunga (126-504 giorni): una sola entrata e una sola uscita per fondo, il guadagno atteso (decine di punti nel caso 2021-2022) è grande rispetto ai costi. **Dato mai usato**: l'elenco Alpaca dei fondi quotati (borsa ARCA/BATS) compresi quelli usciti.
**Guadagna anche quando la borsa scende?** Sì: corto del fondo e lungo dell'indice (QQQ o SPY) per lo stesso valore; se il tema perde più dell'indice si guadagna, nel 2018 e nel 2022 in particolare (ARKK e simili: forti cali). Rischio: rialzi violenti di tema (2020-2021), quando il corto perde.
Stima nostra: 4-8 punti l'anno sul capitale se regge, probabilità 0,2; guadagno atteso circa 1,2.

## Dato (verificato il 15 dicembre 2026, una richiesta per elenco, nessun rendimento calcolato)
`https://paper-api.alpaca.markets/v2/assets?status=active&asset_class=us_equity`: risposta 200, **14.488** titoli, di cui **2.810 su ARCA** e 1.722 su BATS; presenti ARKK, SPLV, SPHB, JETS. `status=inactive`: risposta 200, **19.128** titoli, di cui **472 su ARCA** e 138 su BATS (fondi usciti: attenuano la sopravvivenza). Il file `dati/titoli_alpaca.csv` della sessione ha solo NYSE, NASDAQ e AMEX: l'elenco va **riscaricato includendo ARCA e BATS**. Prezzi giornalieri Alpaca (aggiustati e non), QQQ e SPY da `dati/`; FRED `DFF`, `DTB3`. Da verificare nello scarico (scritto in `risultati/controllo_dati.md`): quanti dei fondi usciti hanno prezzi. Se i fondi del campione sono meno di 15, la prova si scrive «non misurabile» e non si giudica.
**Limiti scritti**: il lancio si legge dal primo giorno con prezzo in Alpaca (che parte dal 2015): si tengono solo i fondi il cui primo giorno è **dopo l'11 gennaio 2015** (gli altri sono nati prima, data non nota); i fondi usciti senza prezzi non ci sono (guadagno del corto sottostimato: prudente); il prestito dei fondi piccoli può mancare.

## Il campione (scelto da una regola meccanica, scritta ora)
Dall'elenco (attivi e usciti, ARCA, BATS, NYSE, NASDAQ, AMEX): nome che contiene una di queste parole (senza distinguere maiuscole): `robot`, `artificial`, `cloud`, `cyber`, `blockchain`, `genom`, `clean`, `solar`, `wind`, `lithium`, `battery`, `electric vehicle`, `autonomous`, `cannabis`, `marijuana`, `space`, `metaverse`, `gaming`, `esports`, `fintech`, `disruptive`, `innovation`, `internet`, `digital`, `hydrogen`, `5g`, `drone`, `3d`, `social`, `next gen`, `future`, `thematic`, `millennial`, `ai `, `big data`, `smart`, `sustainable`. Esclusi i nomi con `2x`, `3x`, `ultra`, `bull`, `bear`, `short`, `inverse`, `leveraged`, `daily`, `volatility`, `bitcoin strategy`, `futures`, `income`, `buffer`, `etn` (leva, inversi, volatilità, futures, reddito). Solo il primo giorno con prezzo dopo l'11 gennaio 2015 e prima del 31 dicembre 2023.

## Segnale e tempi
Per ogni fondo: **ordine di vendita allo scoperto all'apertura del giorno `S` dopo il primo giorno di prezzo** (`S` = 22 giorni di borsa nelle varianti 1-5; 63 nella 6), copertura **lunga** per lo stesso valore con QQQ (varianti 1, 3-6) o SPY (variante 2), chiusura **all'apertura del giorno `S + H`** (H secondo la variante) o all'ultimo prezzo se il fondo esce prima. Ogni posizione vale il **5% del capitale** per gamba (cioè fino a 20 posizioni insieme; oltre 20 si prendono i primi 20 per data di lancio e gli altri si saltano finché non c'è posto). Il resto del capitale in contanti a `DTB3`.

## Varianti (6, tutte e sole queste)
1. `H = 252`, copertura QQQ.
2. `H = 252`, copertura SPY.
3. `H = 126`, copertura QQQ.
4. `H = 504`, copertura QQQ.
5. `H = 252`, copertura QQQ per beta (beta del fondo su QQQ calcolato solo sui giorni prima dell'entrata, cioè i `S` giorni dal lancio, tagliato fra 0,5 e 2).
6. `H = 252`, copertura QQQ, entrata al giorno 63 (si salta il primo trimestre).
Perché 6: base (1), indice diverso (2), tenute diverse (3, 4), copertura per beta (5), entrata più tardi (6). Nessun'altra regola.

## Costi
Commissione 0,05% per lato su ogni fondo (anche chiusura); QQQ e SPY 0,01% per lato più tassa SEC sulle vendite; scarto 0,02% per lato sui fondi (fondi tematici piccoli: lo scarto vero va misurato con le quotazioni storiche se la prova 30 ha celle sufficienti, altrimenti si usa 0,10% e si scrive; colonna accanto con 0,20%). **Costo del prestito del corto: 3% l'anno** sul valore venduto, ogni giorno di calendario (fondi piccoli, più caro del normale); colonna accanto con 6%, senza giudicare. Dividendi dei fondi venduti pagati; nessun interesse sul ricavato.

## Confronto con il tenere lo stesso titolo
Base principale: **gli stessi fondi comprati e tenuti** (stessi pesi, stessi giorni, stesso `H`): la strategia deve batterli con probabilità almeno 0,80 (lo si scrive anche se ovvio per un corto). Secondo confronto: QQQ tenuto.

## L'esame (2016-2024)
`stock/ricerca/prova_001/esame.py`: Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto N scritto da `asticella` (famiglia nuova «fondi tematici nuovi»; N = 6 + famiglie già contate), ogni anno solare positivo, batte il paniere comprato con probabilità almeno 0,80. Il campione è piccolo e a eventi: si scrivono il numero di fondi per anno, le settimane efficaci e i quanti anni hanno almeno 3 posizioni; se un anno ha meno di 3 posizioni il test «ogni anno positivo» lo dice senza giudicarlo. Accanto: **2018, 2020, 2021 e 2022**, rendimento medio dei fondi nei 252 giorni, quota dei fondi usciti prima di `S + H`, quanti fondi senza prezzo.

## Cosa si consegna
`scarica.py` (elenco con ARCA e BATS, prezzi dei fondi), `prova.py`, `RISULTATI.md`, `varianti.csv` (6 righe), `risultati/controllo_dati.md` (elenco intero del campione con data di lancio e uscita), test (nessun fondo con primo prezzo prima dell'11 gennaio 2015; nomi esclusi non entrano; ordine all'apertura; massimo 20 posizioni; copertura per lo stesso valore; prestito sul valore venduto).
