# Prova 244: letture scelte

## Scritte il 2026-12-30 17:25 UTC, prima di scaricare i moduli e prima di ogni rendimento
1. Moduli: solo «NT 10-K» e «NT 10-Q». Fuori correzioni (/A), NT 10-D, NT 20-F, NT-NCEN e le varianti di periodo di transizione. «Primo avviso»: nessun altro NT 10-K o NT 10-Q della stessa società (numero SEC) nei 365 giorni prima, qualunque sia l'esito dei filtri; per il 2016 si leggono gli indici 2015.
2. Ora di accettazione e codice di settore: dall'intestazione del deposito (.txt della SEC, ora di New York, settore del giorno del deposito).
3. «Entro le 9:00»: accettato entro le 09:00:00 di una seduta = asta della stessa mattina; dopo, o in giorno senza borsa = seduta seguente.
4. «Ultima chiusura» = seduta prima dell'entrata (prezzo non corretto >= 5 $). Controvalore mediano = chiusura x volume non corretti delle 20 sedute che finiscono lì; una seduta senza scambi vale zero; serve la chiusura dell'ultima seduta.
5. Borse: conta avere barre di Alpaca con volume sopra zero (il mercato SIP non comprende il fuori listino). Solo simboli di azioni ordinarie (lettere, classi .A/.B). Fuori settore 6770, 6221, 6722, 6726 e nomi con ETF/ETN/Fund. Chi deposita NT 10-K/10-Q è per costruzione tenuto al 10-K/10-Q (gli esteri usano NT 20-F).
6. Società e prezzi: la serie si prende da legame.py (tabella usata da attacca(): numero SEC, serie, da, a) al giorno di entrata. Righe «forte/confermato»: serie con il nome di oggi; righe «simbolo» (nome di allora): richiesta ad Alpaca con asof = giorno di entrata; se una serie non ha barre, si riprova nell'altro modo. Società senza legame = caso non negoziabile (contato). Più classi: quella con più scambi.
7. Stesso mattino, posti finiti: in ordine di accettazione. I posti liberati dalle uscite di quella mattina sono usabili (stessa asta). Massimo 25 posizioni per numero.
8. Quantità: intero per difetto di 2% x conto della chiusura prima / ultima chiusura.
9. SPY al 100% del conto e IWM (V1, V3) pari al valore del cestino corto: aggiornati alla chiusura dell'ultima seduta di ogni settimana. Quote frazionarie ammesse sui comprati; sugli aggiustamenti dei due fondi si paga comunque lo scarto 0,02% (lettura prudente) più 0,0043 $ per azione. Conto di 10.000 $ e primo acquisto di SPY alla chiusura del 31/12/2015; la serie va dal 4/1/2016 al 31/12/2024.
10. Prezzi: aste ufficiali di Alpaca per entrate e uscite, portate al corretto con il rapporto corretto/grezzo dello stesso giorno (dividendi pagati dai corti e frazionamenti stanno così nel prezzo); se l'asta manca, apertura della barra (contata). Si applica rettifiche.correggi().
11. «Sospeso o uscito»: nessuno scambio nella seduta di uscita = chiusura all'ultimo prezzo trattato, alla data d'uscita prevista (nessuno sguardo avanti). Buco oltre 10 sedute dentro la finestra = la serie finisce lì (simbolo forse riusato). Caso prudente accanto: quel prezzo x 1,30.
12. Al 31/12/2024 le posizioni aperte restano valutate all'ultima chiusura.
13. Controllo a caso: per ogni caso dell'universo (anche quelli poi saltati per i posti) un titolo a caso dello stesso giorno, stessa fascia di prezzo (5-10-20-50-100-200+) e di scambi (1-3-10-30-100+ milioni), con società nota dal legame, non fondo né 6770, senza NT nei 365 giorni prima. 100 giri, semi 0-99. Per i titoli a caso si usa l'apertura della barra (le aste per 100 giri non si scaricano); accanto, V1 vera rifatta con l'apertura della barra, per confrontare alla pari.
14. Punto 2, i due numeri (README): (a) probabilita_di_battere_lo_spy di esame(); (b) esame() sulla serie differenza strategia meno SPY, con lo sconto per 3 versioni.
15. «Accanto, solo informazione»: debito compensato dal ricavato dei corti (README) e caso +30%: non sono versioni, non entrano nello sconto.

## Dove sta ogni costo di stock/README.md (in conto.py)
| Costo | Dove |
|---|---|
| Commissione 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | costo_vendita(): apertura dei corti e vendite di SPY/IWM; le ricoperture sono acquisti |
| Tassa FINRA 0,000166 $ per azione, max 8,30 $ | costo_vendita() |
| 0,0043 $ per azione per lato | costo_azioni(): ogni ordine, titoli e fondi |
| Scarto 0 nelle aste | prezzi d'asta per i titoli; 0,02% sugli aggiustamenti di SPY/IWM |
| Scarto 0,05%/0,10% | non si applica: nessun ordine in seduta o fuori seduta sui titoli (chiusure forzate in asta di chiusura) |
| Prestito 3% l'anno | ogni giorno, sul valore dei corti, giorni di calendario/360 |
| Dividendi | nel prezzo corretto (i corti li pagano, i comprati li incassano) |
| Debito 6,75%/360 | ogni giorno sui comprati oltre il 100% del conto, senza compensare col ricavato |
| Margine dei corti e chiusura forzata | controllo alla chiusura di ogni giorno (sotto 5 $: max 2,50 $ a quota e 100%; da 5 $: max 5 $ a quota e 30%; fondi comprati 30%) |
| Interessi sui contanti e sul ricavato dei corti | zero (prudente) |

## Annotate il 2026-12-30 18:56 UTC, DOPO i rendimenti (erano già nel codice prima del primo calcolo, ma non scritte sopra)
16. Scorciatoia di calcolo: l'intestazione SEC si scarica solo se in una seduta da 7 giorni prima a 6 dopo il deposito il prezzo è >= 4,5 $ e il controvalore mediano >= 0,8 milioni (più largo del filtro vero).
17. Chiusura forzata: prima il corto più grande; se non basta si riducono i fondi.
18. Operazione forzata o uscita per sospensione: 0,0043 $ per azione, nessuno scarto.
