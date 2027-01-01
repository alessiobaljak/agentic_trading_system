# Prova 320: letture scelte prima di ogni rendimento

Scritte il 1 gennaio 2027 alle 00:46 UTC. Nessun rendimento calcolato; visti solo conteggi di casi, prezzi per i filtri e date.

1. **Buco dei dati.** In `barre_tutte.parquet` mancano molte società fallite (361 primi comunicati su 592 senza serie, fra cui società che non hanno mai avuto titoli). Per questi casi si prende il simbolo dai moduli degli amministratori e le barre da Alpaca con `asof` (`buchi.py`, solo lettura). Senza, l'universo sarebbe deciso da chi è rimasto nei file. La domanda non cambia. Chi resta senza simbolo o senza barre si conta nel rapporto.
2. **Comunicato.** Primo 8-K con voce 1.03 in 24 mesi (i comunicati dal 2014; finti della SEC tolti). Si legge il documento: si tiene se annuncia una domanda presentata; si scarta se annuncia una conferma del piano o un'uscita già avvenute. La sola presenza delle parole «effective date» o «confirmed» riferite al futuro non scarta (le domande con piano già concordato le contengono quasi sempre). Quanti casi toglierebbe la lettura alla lettera si riporta come conteggio, senza calcolarla.
3. **Terza seduta**: la terza seduta con data successiva al giorno di New York di `acceptanceDateTime`.
4. **Regola 201**: attiva nel giorno t se il minimo di t o della seduta prima è almeno il 10% sotto la chiusura precedente (minimi giornalieri chiesti ad Alpaca). Si rimanda fino a cinque sedute dopo la terza, poi si salta. Giorno senza barra = rimandato. Per i titoli presi a caso, senza minimi: si usano le chiusure.
5. **Prezzo e scambi**: alla vigilia della seduta in cui si entra davvero; prezzo grezzo di chiusura almeno 3 $; mediana degli scambi delle ultime 20 sedute del titolo (servono tutte e 20) almeno 1 milione. Barre a volume zero tolte.
6. **Quote**: 3% del valore del conto della sera prima (300 $ all'inizio), quote intere sul prezzo grezzo; al massimo 20; se due cadono lo stesso giorno prima la più scambiata.
7. **Copertura**: IWM comprato alla stessa asta in cui si vende il titolo, ridotto quando si ricompra, e riportato al valore venduto l'ultima seduta di ogni settimana. IWM con i dividendi (serie corretta di Alpaca).
8. **Riporto mensile** (`stock/README.md`, nelle regole manca): l'ultima seduta di ogni mese ogni corto torna al 3% del conto e IWM al valore venduto. Se la regola 201 è attiva non si aumenta il corto.
9. **Uscite**: chiusura della 63a seduta dopo l'entrata (V3: 21a). Doppio: chiusura corretta sopra il doppio del prezzo di vendita corretto, si ricompra all'apertura corretta dopo con scarto 0,10%. Titolo senza altre chiusure: ultima chiusura, con scarto 0,10% (prudente: nella realtà si ricompra fuori listino). Se le vecchie azioni sono cancellate e la serie continua con azioni nuove, l'ultima chiusura è quella prima del cambio: i salti di prezzo oltre il doppio o sotto la metà e i buchi di oltre 5 sedute durante la tenuta si controllano sui comunicati, e i cambi si scrivono in `cambi.csv` prima dei rendimenti. Posizioni aperte il 31/12/2024: chiuse lì.
10. **Segnale rimescolato**: 200 giri, seme 320. Stesse date di entrata della V1; titolo a caso, legato a una società, non fondo, nella stessa fascia di prezzo (3-5, 5-10, 10-20, oltre 20 $) e di scambi (1-3, 3-10, 10-30, oltre 30 milioni), senza calo del 10% quel giorno o il prima. Stesse uscite.
11. **SPY**: rendimento totale da `dati/SPY.csv` (Yahoo), 2016-2024. Serie della strategia dal 4 gennaio 2016.
12. **Due probabilità**: Sharpe sopra lo SPY = `confronto_spy` di `esame`; serie differenza = `esame` di strategia meno SPY con gli Sharpe differenza delle tre versioni.

## Dove sta ogni costo di `stock/README.md` (in `conto.py`)
| Costo | Dove |
|---|---|
| Commissione 0 | nessuna riga |
| Tassa SEC 20,60 $ per milione venduto | sulle vendite allo scoperto e sulle vendite di IWM |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 | stesse vendite |
| Aste 0,0043 $ per azione per lato | ogni operazione in chiusura, titoli e IWM |
| Scarto | 0 in asta; 0,10% nella ricompra all'apertura o forzata |
| Prestito 3% l'anno (informazione: 0, 15%, 50%) | sul valore venduto di ogni sera, giorni di calendario su 360 |
| Dividendi | prezzi corretti: chi è venduto li paga, chi ha IWM li incassa |
| Interessi sui contanti | buoni del Tesoro sul valore del conto meno IWM comprato; il ricavato dei corti non rende |
| Debito 6,75% | sugli acquisti oltre il 100% del conto (non compensato dal ricavato) |
| Margine e tetto 200% | controllo ogni sera; chiusura forzata |
| Adesioni 100 $ | non ci sono operazioni volontarie |

## Aggiunte del 01/01/2027 01:09 UTC, sempre prima di ogni rendimento
13. **Il comunicato che conta** è il primo 8-K con voce 1.03 che riferisce una domanda **già presentata**. PG&E: quello del 14/1/2019 è un preavviso, vale quello del 29/1. Luna, Barings, Ping: la voce 1.03 è segnata per errore (nel testo non c'è fallimento), si scartano.
14. **Controllata principale**: si tiene salvo che il comunicato la chiami non operativa (tenuti GenOn/NRG, FES/FirstEnergy, Illinois Power Generating/Dynegy; scartato Home Loan Center/LendingTree).
15. **Serie sbagliata**: «AirXpanders» era stata legata al simbolo AXP (American Express): scartata (la società era quotata in Australia).
16. **IWM** in valore (sui comprati Alpaca ammette le frazioni); il numero di quote per le tasse si stima col prezzo corretto.
17. La variante «ricompra a una volta e mezzo» si applica alle uscite per sospensione, non alle fusioni (HighPoint) né al cambio di azioni (Stone).
