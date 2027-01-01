# Prova 342: letture scelte prima di ogni rendimento
Scritto il 1 gennaio 2027 alle 12:28 (ora UTC), prima di scaricare i testi e prima di ogni rendimento.

## Casi
1. Ricerca a testo pieno per anno di deposito 2016-2024, solo forma «8-K» (le «8-K/A» fuori). Un deposito conta una volta. La società è il primo numero SEC dato dalla ricerca.
2. Testo e ora: file intero del deposito (`.txt` degli archivi SEC); ora = `ACCEPTANCE-DATETIME` (ora di New York). Il testo letto è il documento principale di tipo 8-K, non gli allegati.
3. Voce 5.02: dal titolo «Item 5.02» alla prima voce con un altro numero o a «SIGNATURE»/«Signatures»; se il titolo compare più volte vale il pezzo più lungo. Senza quel titolo il caso è scartato (e contato).
4. Le parole escluse si cercano come pezzi di testo, senza badare alle maiuscole. «La frase con resign» = ogni frase del pezzo che contiene «resign»: se una sola ha un titolo vietato, il caso esce. Anche «Vice President» contiene «President».
5. Se il pezzo della voce 5.02 non ha nessuna frase con «resign», la condizione sui titoli è vera (lettura alla lettera); si conta quanti sono. Versione 2, direttori finanziari: almeno una frase con «resign» deve contenere «Chief Financial» o «CFO».
6. Un deposito trovato sia come consigliere sia come direttore finanziario: nella versione 2 conta una volta.

## Universo e prezzi
7. Serie e società da `legame_tutte.parquet` nel giorno della seduta prima dell'entrata; se la società ha più serie, la più scambiata. Barre a scambi zero buttate.
8. Mediana dei dollari sulle 63 sedute prima dell'entrata; a inizio 2016 bastano 20 sedute (`barre_tutte` parte dal 2016).
9. «Non facili da prestare»: il segno di oggi vale solo per i titoli ancora attivi. Alpaca segna «non facile» tutti i 2.125 titoli non più attivi: escluderli butterebbe le società uscite dalla borsa. Quindi si esclude solo l'attivo con segno «no»; chi non è attivo o non è in elenco resta. Accanto: il conto senza questo filtro.
10. Fondi: fuori le serie il cui nome in `titoli_alpaca.csv` dice ETF, ETN o fondo, controllate a mano; fuori i titoli di prova della borsa (CBX, IGZ, ZBZX, IBO fino al 2018).
11. Prezzi corretti (dividendi compresi, quindi il venduto li paga) passati da `correggi()`. Entrata e uscita al prezzo d'asta ufficiale di Alpaca; se manca o dista oltre il 5% dalla barra, la barra giornaliera (contati).

## Conto
12. Prima seduta che apre almeno 30 minuti dopo l'accettazione: accettato entro le 9:00 di un giorno di borsa = quel giorno, altrimenti il giorno di borsa dopo. Entrano solo entrate dal 2016 al 31/12/2024.
13. Uscita: la seduta di entrata è la prima, si esce alla chiusura della 126ª.
14. Regola 201: si salta se il giorno prima il minimo grezzo è sceso almeno del 10% sulla chiusura di due giorni prima. Il prima dell'apertura non si guarda.
15. «Entro la tenuta»: un secondo caso è ignorato solo se la società ha già una posizione aperta.
16. Quota = 4% (2% nella versione 3) del valore del conto alla chiusura del giorno prima, divisa per la chiusura grezza del giorno prima, arrotondata in giù. Zero quote = non si apre.
17. A posti pieni i casi si saltano (ordine di ora di accettazione). Le uscite in chiusura liberano il posto dal giorno dopo, perché l'entrata è in apertura.
18. Tetto del 200%: si controlla quando si apre (è la regola di `stock/README.md`); se la quota intera non ci sta si riduce al numero di quote che ci sta, se zero si salta. Fra un mese e l'altro può salire oltre: si riporta il massimo.
19. IWM: quote intere, totale pari al valore della gamba venduta; si compra all'asta d'apertura insieme al titolo e si vende in chiusura la parte del titolo chiuso. Il primo giorno di borsa di ogni mese (chiusura) ogni posizione torna al peso scritto e IWM al valore dei venduti (scarto 0,05% sui titoli, 0,02% su IWM). L'aggiunta di venduto sotto regola 201 si salta.
20. Versione 3: SPY al 100% (quote intere, rendimento totale di Yahoo), riportato al 100% lo stesso giorno del mese; il debito oltre il 100% di comprato paga il 6,75%; il ricavato dei venduti non lo riduce.
21. Contanti: il capitale non comprato frutta il tasso dei buoni del Tesoro del giorno prima, come nelle altre prove.
22. Giorni dei rimescolati: stessi casi e stessi giorni, titolo a caso dello stesso quinto per scambi dell'universo di quel giorno; prezzi di barra (apertura, chiusura), senza aste; seme 342.

## Dove sta ogni costo di `stock/README.md` (in `conto.py`, funzioni `spese` e `simula`)
* Commissione 0: nessuna voce. Tassa SEC 20,60 per milione e FINRA 0,000166 per azione (tetto 8,30) sulle vendite: `spese`. 0,0043 e 0,000003 per azione per lato: `spese`.
* Scarto: 0 nelle aste; 0,05% sui titoli e 0,02% su IWM e SPY nei ribilanciamenti: `spese`.
* Prestito 3% sul valore vero, giorni di calendario su 360: `simula`. Debito 6,75% su 360: `simula`. Dividendi: dentro i prezzi corretti.
* Margine dei corti e dei lunghi (30% sui fondi) con chiusura forzata: `simula`. Nessuna adesione a operazioni volontarie (100 dollari): la strategia non aderisce.

## Lettura a mano (ore 13:09, prima di ogni rendimento e delle barre successive)
23. 40 comunicati presi a caso (seme 342) fra i 402 dei consiglieri: 36 sono uscite di consiglieri non dirigenti (soglia 27). Elenco in `letti_a_mano.csv`. La prova va avanti.
24. Ora: `ACCEPTANCE-DATETIME` del deposito contro `p184/depositi.parquet`: 442 su 442 uguali.
