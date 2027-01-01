# Prova 335: ambiguità chiuse prima di ogni rendimento

Scritte il 1° gennaio 2027 alle 09:40 (ora universale), prima di scaricare le aste e di calcolare qualunque rendimento. Lettura sempre la più ovvia.

## Dati e universo
1. Prezzi: `dati/barre_tutte.parquet` + `legame_tutte.parquet`, via i titoli di prova (CBX, IGZ, ZBZX, IBO fino al 2018) e le barre a volume zero; `correggi()` per colonna sulle serie con giorni sbagliati.
2. «Mediana degli scambi in dollari»: mediana dei giorni del mese che finisce (almeno 10 giorni di barre). Prezzo: chiusura non corretta dell'ultima barra del mese, almeno 5 $. Una serie per società (quella con la mediana più alta).
3. L'universo di un giorno di segnale è quello dell'ultima fine mese non successiva a quel giorno. Nei mesi senza fine mese precedente (gennaio 2016) non si opera.
4. Fondi: non hanno di norma una società legata; in più si tolgono le serie il cui nome è di un fondo E la cui società non ha mai depositato un comunicato 2.02.
5. Le società senza alcun 2.02 (per esempio estere) restano nell'universo e contano nel 5%, come scritto («con società legata»).
6. Rendimento a 12 mesi: chiusura corretta di oggi su quella di 252 sedute prima (buchi fino a 5 giorni riempiti). Nel 2016: dalla prima barra, con almeno 126 sedute. Dal 2017 servono 252 sedute (le quotate da meno restano fuori).
7. «5% più alto»: i primi `round(5% x quanti hanno il rendimento)` dell'universo quel giorno (10% nella V3).

## Annunci
8. «Più comunicati entro 40 giorni: conta il primo»: si tiene un comunicato se è ad almeno 40 giorni dall'ultimo tenuto (stessa società).
9. Giorni di borsa corti (chiusura alle 13:00): le soglie delle 16:00 e delle 15:45 diventano 13:00 e 12:45.
10. R per la data prevista (gamba prima): regola delle 16:00. R per la gamba dopo: soglia alle 15:45 (comunicato dalle 15:45 in poi: seduta seguente).
11. P = R di un anno prima + 364 giorni; se non è seduta, la seduta seguente. Ogni primo comunicato passato genera una sola data prevista. La parentesi «fra 320 e 410 giorni» è così rispettata senza guardare il futuro.
12. «Un 2.02 nei 45 giorni precedenti»: si guarda alle 15:45 del giorno dell'ordine (P−5), sui 45 giorni di calendario prima, con tutti i comunicati.
13. Uscita anticipata: primo 2.02 accettato dalle 15:45 di P−5 in poi; si esce alla prima asta di chiusura con almeno i 15 minuti di anticipo (stesso giorno se accettato prima delle 15:45), mai oltre P−1.
14. Regola 201: si salta se la chiusura di R−1 è sotto quella di R−2 del 10% o più, o se il prezzo delle 15:45 di R (ultima barra al minuto 15:30-15:44) è sotto la chiusura di R−1 del 10% o più. Senza barre al minuto si usa solo R−1.

## Ordini e conto
15. Aste chieste senza `asof` col simbolo della serie; se la chiusura d'asta manca o differisce dalla chiusura grezza della barra di oltre il 3%, si usa la chiusura della barra (contate). Senza barra quel giorno: niente entrata; un'uscita si fa all'ultimo prezzo noto.
16. Dividendi e frazionamenti: il prezzo d'asta si moltiplica per il rapporto chiusura corretta / chiusura grezza della barra dello stesso giorno. Così chi compra incassa e chi vende paga.
17. «10% del conto»: 10% del valore del conto al momento dell'entrata (1.000 $ all'inizio). Comprati in quote frazionate (le regole chiedono intere solo per i corti); corti in azioni intere (per difetto); chi costa più della quota si salta.
18. Tetto di 10 per gamba sulle posizioni aperte insieme; le uscite del giorno liberano il posto prima delle entrate; priorità al rendimento a 12 mesi più alto. Al massimo una posizione per società e per gamba.
19. Copertura SPY: si pareggia (venduto meno comprato) alle aste dei giorni con entrate o uscite di titoli; SPY venduto in quote intere (arrotondato), comprato anche frazionato. Con al massimo 10+10 posizioni del 10% il lordo all'entrata è al massimo 200%; si riporta il massimo raggiunto. Le posizioni non si ritoccano durante la tenuta (regole).
20. SPY: prezzo d'asta di chiusura di Alpaca moltiplicato per il rapporto «Adj Close»/«Close» di Yahoo (`dati/SPY.csv`), che porta dentro i dividendi (i tre che mancano ad Alpaca compresi). Confronto: SPY totale di Yahoo negli stessi giorni.
21. Il conto parte il 4 gennaio 2016 e finisce il 31 dicembre 2024; le prime operazioni possono arrivare solo a metà 2016 (126 sedute). Posizioni aperte alla fine: valutate alla chiusura.

## Dove sta ogni costo di `stock/README.md`
- Commissione Alpaca: 0 (niente da contare). Aste: scarto 0 più 0,0043 $ per azione per lato: `prova.py`, funzione `spese`.
- Tassa SEC 20,60 $ per milione e FINRA 0,000166 $ per azione (massimo 8,30 $) sulle vendite: `spese`.
- Scarto 0,02%/0,05%/0,10% fuori dalle aste: non serve (solo aste). Accanto, come informazione, 0,05% per lato.
- Prestito dei corti 3% l'anno sul valore vero, per giorno di calendario su 360 (anche sullo SPY venduto): `conto`. Accanto: 0, 15%, senza i titoli oggi non facili (`titoli_alpaca.csv`; chi non c'è è «non facile»).
- Dividendi: punto 16 e 20. Operazioni volontarie (100 $): nessuna adesione. Debito 6,75% su 360 sui comprati oltre il 100% (il ricavato dei corti non lo riduce): `conto`.
- Interessi sui contanti: tasso dei buoni a 3 mesi (`contanti.py`) sulla parte del conto non impegnata in acquisti, cioè max(0, conto − comprati); il ricavato dei corti non rende. Accanto, informazione: su max(0, conto − comprati − venduti).
- Margine: ogni giorno si controlla il minimo (25% lunghi, 30% SPY comprato, 30% o 5 $ a quota sui corti; sotto i 5 $ il 100% o 2,50 $); le violazioni si contano e si riportano.
- Tetto del 200% di notte: punto 19.

## Esame
22. Le due probabilità: (a) lo Sharpe sopra quello dello SPY (`probabilita_di_battere_lo_spy`), (b) la serie differenza strategia meno SPY con lo sconto per tre versioni. Riportate anche con i giorni efficaci tagliati ai giorni veri, e gli anni contati col guadagno composto.
23. Segnale rimescolato (V1): per ogni giorno e gamba, al posto dei vincenti lo stesso numero di società prese a caso fra quelle dell'universo con un caso quel giorno (vincenti compresi), con gli stessi filtri; priorità a caso; seme 335, 100 giri.
