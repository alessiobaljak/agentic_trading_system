# Prova 253: ambiguità chiuse prima di ogni rendimento

## 30 dicembre 2026, 20:42 UTC (nessun rendimento calcolato)

1. **Azioni in circolazione.** Fra i depositi SEC accettati prima delle 16:00 (ora di New York) del giorno di classifica si prende il più recente con un numero di azioni. Nello stesso deposito: `EntityCommonStockSharesOutstanding`, poi `CommonStockSharesOutstanding` (ultima data), poi la media ponderata base, poi base e diluita, poi diluita. Se il numero puntuale differisce dalla media ponderata dello stesso deposito più di 20 volte, vale la media. Valori sotto 100.000 azioni non valgono.
2. **Frazionamenti «dopo quel valore».** Si applicano quelli con data di stacco dopo l'accettazione del deposito e fino al giorno di classifica (i bilanci depositati dopo un frazionamento riportano già i numeri corretti). Fonte: operazioni societarie di Alpaca.
3. **Una società una volta sola.** L'unità è il numero SEC (`legame.attacca()`). Fra più simboli della stessa società vale quello con più scambi nei 20 giorni. Serie senza numero SEC o senza azioni non si possono classificare.
4. **Simboli.** Prima i prezzi con il simbolo di oggi; per i simboli senza barre nel giorno, di nuovo con `asof` = giorno di classifica.
5. **Fuori.** Fondi (borse ARCA e BATS e nomi di fondi, elenco nel codice), ADR ed emittenti esteri (depositanti 20-F, 40-F, 6-K), privilegiati, diritti, warrant, unità, obbligazioni, società di persone (nome), società veicolo (codice SIC 6770 o nome «Acquisition»). Le BDC non si riconoscono in modo sicuro e restano.
6. **Entrante e «non quotata».** Quotata l'anno prima = la serie o la società ha una chiusura grezza quel giorno. Quotata ma senza azioni note: posizione ignota, **non** è un'entrante. Quotata sotto 1 $: non era nelle prime 3000, quindi è un'entrante.
7. **Classifica 2015.** Alpaca non ha prezzi del 2015. Si prova Yahoo sui candidati del 2016; regola fissata prima di guardare la copertura: se Yahoo copre meno del 90% delle società classificate 1-3000 del 2016 che avevano già un deposito nel 2015, «non si può» e gli eventi partono dal 2017 (nel 2016 il conto tiene solo lo SPY).
8. **Scambio medio di 20 giorni.** Media di chiusura grezza per volume sulle ultime 20 sedute fino al giorno di classifica compreso; per le quotate da meno, sulle sedute che ci sono.
9. **Entrata.** Seconda seduta dopo il giorno di classifica = classifica + 2 sedute. V3: la decima seduta prima del giorno di ricostituzione (R - 10).
10. **Pesi.** All'entrata 30% del conto in parti uguali fra le entranti che hanno un prezzo quel giorno; IWM venduto per lo stesso valore, in azioni intere arrotondate per difetto. Poi le quote non si toccano fino all'uscita. Chi smette di scambiare prima dell'uscita si chiude all'ultima chiusura e il ricavato resta fermo.
11. **SPY.** Intero valore del conto, riportato al peso pieno all'entrata e all'uscita (V2: 70% all'entrata, di nuovo 100% all'uscita). Fra una finestra e l'altra non ci sono scambi.
12. **Scarto.** Tutti gli ordini sono in asta: scarto 0 più 0,0043 $ per azione per lato. Lo 0,05% (entranti) e lo 0,02% (IWM, SPY) si applicano solo dove manca il prezzo d'asta e si usa la barra. Accanto, solo come informazione, V1 con lo scarto anche in asta.
13. **Interessi.** 6,75% su 360 sui lunghi (SPY più entranti) oltre il valore del conto, per giorni di calendario; il ricavato dei corti non riduce il debito. Prestito di IWM 3% (accanto zero). Cassa positiva senza interessi.
14. **Confronto e contanti.** SPY comprato e tenuto, rendimento totale di Yahoo (`dati/SPY.csv`); contanti da `contanti.py`. IWM: Yahoo con dividendi.
15. **Criterio 1.** Rendimento composto e discesa più grande del conto e dello SPY sugli stessi giorni, dal 4 gennaio 2016 al 31 dicembre 2024.
16. **Rimescolamento.** Seme 253, 100 giri. Sorteggio fra le società 1001-3000 dello stesso anno che l'anno prima erano già nelle prime 3000, con lo stesso scambio minimo; stesso numero delle entranti di quell'anno.
17. **Elenco ufficiale.** Quello di FTSE Russell per il 2016-2024 non si è trovato in rete (l'archivio web è bloccato dalle regole di uscita dell'ambiente; non si è cercato di aggirarlo). Il confronto, se possibile, usa i portafogli depositati alla SEC dal fondo iShares Russell 2000, ed è dichiarato come sostituto.

## Dove sta ogni costo di `stock/README.md`
| Voce | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna riga (zero) |
| Tassa SEC 20,60 $ per milione venduto | `prova.py`, funzione `costo` (ogni vendita) |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ per ordine | `prova.py`, funzione `costo` |
| 0,0043 $ per azione per lato in asta | `prova.py`, funzione `costo` |
| Scarto 0,05% / 0,02% | `prova.py`, funzione `costo` (quando il prezzo è di barra) |
| Scarto fuori seduta 0,10% | non si applica: nessun ordine fuori seduta |
| Prestito 3% | `prova.py`, conto giornaliero sul valore di IWM corto |
| Dividendi | prezzi con dividendi reinvestiti (lungo li incassa, corto li paga) |
| Debito 6,75% | `prova.py`, conto giornaliero |
| Margine dei corti e dei lunghi | `prova.py`, controllo giornaliero del margine minimo |

## 30 dicembre 2026, 21:28 UTC (correzione dopo il primo calcolo)

18. **Serie doppie.** Dopo il primo calcolo, il controllo dei dati ha trovato in ogni anno 4-8 società presenti due volte nella classifica con la stessa serie di prezzi sotto due simboli (per esempio CBIO e GLYC, entrambe comprate nel 2024). Il punto 3 non bastava perché i due simboli hanno numeri SEC diversi. Ora serie con le stesse ultime 15 barre contano una volta sola (resta quella con il deposito più recente). Il primo calcolo resta in `varianti.csv`, `riassunto_primo_giro.json` ed `entranti_primo_giro.csv`: nessun parametro delle versioni è cambiato.
19. **README cambiato durante la prova** (21:24 UTC): nuova riga sui 100 $ per adesione a operazioni volontarie. Non si applica: la prova non aderisce a nessuna operazione.
