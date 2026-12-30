# Prova 229: ambiguità chiuse prima di ogni rendimento

## Scritte il 2026-12-30 11:58 UTC (nessun prezzo di evento letto, nessun rendimento calcolato)
1. Frasi: le regole dicono «le stesse cinque forme» con «analyst and investor day», ma le forme sono sei (will host an, will host its, announces, will hold an, to host, will be held). Si usano tutte e sei; in tutto 13 frasi. Moduli 8-K con allegati, 2016-2024.
2. Ora: ora di accettazione SEC (`dati/p184/depositi.parquet`, se manca la pagina indice del deposito), in ora di New York. Entrata all'apertura della prima seduta con le 09:30 dopo quell'ora.
3. Data dell'evento: solo date complete (mese e giorno; anno scritto oppure il primo che cade dopo il deposito) accanto a «investor day»/«analyst day»; la regola di codice è in `eventi.py`, fissata e controllata a mano su 50 casi prima dei prezzi.
4. «Fra 5 e 120 sedute»: sedute dopo quella di entrata fino al giorno dell'evento compreso (per date nel 2025 si conta sul calendario, senza prezzi).
5. Primo annuncio: il primo deposito della società con un giorno preciso e futuro decide (se è fuori da 5-120 sedute la giornata non si fa). Altri depositi sulla stessa data (scarto fino a 3 giorni) non contano. Una data diversa mentre la prima è ancora da venire, o un deposito che dice rinviata o annullata: si esce all'apertura dopo quel deposito e non si rientra. Rinvii e annulli si cercano negli 8-K della società che nominano la giornata fra annuncio ed evento (quelli detti solo con comunicati non depositati si perdono).
6. Universo: prezzo = chiusura non corretta della seduta prima; dollari = mediana di chiusura non corretta per volume nelle 20 sedute prima (servono 20 barre). Società di una serie solo da `legame.py`. Codice di settore: dalla ricerca SEC per gli eventi, dai bilanci (`dati/conti`, `sec_sic.csv`) per l'universo a caso; senza codice non entra nell'universo a caso. Borsa: l'elenco di Alpaca ha solo NYSE, Nasdaq, American; i simboli che non ci sono (società uscite) si tengono. Fondi e certificati esteri fuori per nome.
7. Prezzi: apertura e chiusura delle barre giornaliere (non le aste), senza volume zero, con `rettifiche.correggi`.
8. Quota: 1/8 del valore del conto al momento dell'entrata (tutto valutato all'apertura), al più il contante libero (nessun debito). Stesso giorno: prima i più scambiati. Le uscite alla chiusura liberano il posto solo dal giorno dopo. Una società già in portafoglio non si ricompra.
9. SPY corto (V1, V2): quote = valore dei titoli tenuti diviso il prezzo vero dello SPY, per difetto; rifatto all'apertura dei giorni con entrate o uscite all'apertura e alla chiusura dei giorni con uscite alla chiusura. Dividendi pagati il giorno di stacco.
10. V3: tutto in SPY totale (quote frazionate); ogni posizione prende 1/8 del conto dallo SPY e lo restituisce all'uscita.
11. Posizioni ancora aperte al 31/12/2024: valutate all'ultima chiusura.
12. Lo SPY di confronto è il rendimento totale di `dati/SPY.csv` (Adj Close), senza costi, dal 4/1/2016.
13. Segnale rimescolato: 100 giri, seme 229; si sostituisce ogni evento ammissibile (prima del salto a conto pieno), stessi giorni e stesso ordine di precedenza, titolo a caso nello stesso quinto dei dollari scambiati dell'universo di quel giorno, società dell'evento esclusa.
14. Anni col guadagno composto: anno in perdita se il prodotto di (1+rendimento) non supera il prodotto di (1+contanti).

## Dove sta ogni costo di `stock/README.md` (codice: `prova.py`)
| Voce | Dove |
|---|---|
| Commissione 0 | nessun addebito |
| Tassa SEC 20,60 $ per milione venduto | ogni vendita di titoli e di SPY (anche l'apertura del corto) |
| Tassa FINRA 0,000166 $ per azione, al massimo 8,30 $ per ordine | ogni vendita |
| Scarto 0,02% (SPY e 100 più scambiate del giorno) e 0,05% (altre) | ogni compravendita, per lato |
| Scarto 0,10% fuori seduta | non serve: tutto in seduta |
| Aste 0,0043 $ per azione | non si usano le aste; per prudenza si addebita lo stesso su ogni operazione alla chiusura, oltre allo scarto |
| Prestito 3% l'anno | sul valore dello SPY corto, ogni seduta (1/252) |
| Dividendi | sui titoli dentro le barre corrette; sullo SPY corto li paga il conto |
| Debito 6,75% l'anno su 360 giorni, ricavato dei corti che non riduce il debito | sui titoli oltre il 100% del conto, per giorni di calendario |
| Margine dei corti e dei lunghi | controllato ogni chiusura (30% o 5 $ per quota sul corto, 25% sui lunghi, 30% sui fondi quotati in V3) |
| Contanti fermi ai buoni del Tesoro | `contanti.py`, sul conto meno i titoli (il ricavato del corto non rende) |
| Conto 10.000 $ | partenza di tutte le versioni e di ogni giro a caso |
| Quote intere allo scoperto | SPY per difetto; si riporta lo scoperto medio |
| Corti su società e fondi | non serve: si vende allo scoperto solo lo SPY |
| Società sparite, volume zero, scorpori sbagliati, legame | punti 6 e 7 |

## Aggiunta del 2026-12-30 13:39 UTC (nessun rendimento calcolato)
15. Criteo (CRTO): nel periodo era quotata con certificati di deposito esteri (l'elenco di Alpaca oggi la chiama «Ordinary Shares», quindi il filtro per nome non la vede). Si toglie a mano, come dicono le regole.
16. Rinvii e annulli trovati dal codice: si leggono uno per uno e restano solo quelli che riguardano la giornata dell'evento.
17. La lettura della storia di git è vietata dall'incarico: non si è controllato che `REGOLE.md` sia salvato in git (nota nel rapporto).

## Correzione del 2026-12-30 14:20 UTC (DOPO il primo calcolo)
18. Travelport: il deposito del 9/5/2017 (0001571049-17-004690) ripete la giornata del 23/5; il codice aveva preso la data di registrazione di un dividendo (1/6) e l'aveva letta come cambio di data, con uscita anticipata. È un errore di lettura, non una scelta: si toglie quella riga. È l'unico dei 6 cambi sbagliato (gli altri 5 letti sul testo). I numeri prima della correzione restano in `risultati/riassunto_prima_della_correzione.json` e in `varianti.csv`.
