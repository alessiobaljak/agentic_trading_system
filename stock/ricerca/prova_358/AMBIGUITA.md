# Prova 358. Ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 alle 02:42 UTC. Nessun rendimento era stato calcolato.

## Il segnale
1. **«distribut», «partners» o «members».** Il codice del conteggio, che le regole indicano come quello che dà i casi, chiede «distribut» E (partners oppure members). Letto alla lettera sarebbe «uno dei tre». Si segue il codice (è la consegna ai soci, la domanda della prova); quanti casi darebbe l'altra lettura si conta, senza rendimenti.
2. **«Nessuna di quelle note contiene charit...».** Il codice di chi ha scritto le regole scarta la sola nota e tiene il modulo se un'altra nota passa. Il testo dice che nessuna delle note che fanno passare il modulo può contenere quelle parole: si segue il testo (il modulo esce). La differenza si conta.
3. **Righe uguali in moduli diversi.** Contano una volta: fra moduli diversi si tiene il numero di volte del modulo che ripete di più la riga; due righe uguali dentro lo stesso modulo restano due. Fra giorni di deposito diversi vale il primo deposito (i moduli si ordinano per data di deposito: il codice del conteggio non lo faceva e poteva tenere il deposito più tardo).
4. **Uscite meno entrate:** sulle righe J dei moduli che passano i punti 1-3, con lo stesso giorno di deposito.
5. **Un caso ogni 7 giorni:** applicato prima dei filtri 6-8, nell'ordine delle regole (il primo vale anche se poi non passa i filtri). Serve un distacco di più di 7 giorni dall'ultimo caso tenuto.
6. **Fondi.** `stock/README.md` chiede di escludere i fondi quotati (a leva, inversi, chiusi) dai venduti: si escludono le serie il cui nome è di un fondo. L'elenco degli esclusi si scrive nel rapporto.
7. **Soglie:** giorni di calendario per «10 giorni»; la serie più scambiata è quella con la mediana dei dollari più alta.

## Entrata, uscita, conto
8. Entrata all'apertura della prima seduta dopo F (calendario dello SPY). Se il titolo quel giorno non ha barre, il caso si salta.
9. Regola SEC 201 come scritta: «l'ultima seduta» è l'ultima prima dell'entrata (chiusura corretta, calo di almeno il 10% sulla precedente).
10. Uscita alla chiusura della seduta numero 20 o 63 (quella di entrata è la 1). Se manca la barra o la serie finisce, si chiude all'ultimo prezzo disponibile.
11. Posti: ordine per giorno di entrata, poi per rapporto più alto. Un posto si libera dopo la chiusura dell'uscita.
12. Peso: la quota scritta per il valore del conto alla chiusura di F, divisa per la chiusura grezza di F, quote intere per difetto. Il prezzo d'entrata è l'apertura.
13. Un nuovo venduto si apre solo se dopo l'apertura comprato più venduto restano entro il 200% del conto (tolleranza 1%); altrimenti si salta e si conta quante volte.
14. Copertura: IWM comprato all'apertura per il valore del venduto nuovo, venduto alla chiusura per il valore del venduto che si chiude, riportato al valore dei venduti alla chiusura dell'ultima seduta di ogni settimana. Alla chiusura della prima seduta di ogni mese ogni venduto torna al peso scritto, IWM alla somma, e nella C lo SPY al 100%. Un venduto non si aumenta se la seduta prima è scesa di almeno il 10%. Le quote di IWM e SPY possono essere frazionarie.
15. SPY e IWM: prezzi Yahoo (`yahoo_SPY.csv`, `yahoo_IWM.csv`) con i dividendi. La C compra lo SPY alla prima apertura del 2016. Il confronto è lo SPY dalla chiusura del primo giorno del 2016 (stesse sedute).
16. I prezzi corretti di Alpaca (tipo «all») comprendono i dividendi: il venduto li paga dentro il rendimento (controllo in RISULTATI). `o_a` e `c_a` passano da `correggi()`.
17. Conto dal 4 gennaio 2016 al 31 dicembre 2024; le posizioni aperte a fine periodo si valutano alla chiusura.

## Dove sta ogni costo di `stock/README.md` (tutti in `codice.py`)
| Costo | Come |
|---|---|
| Commissione Alpaca | 0 |
| Tassa SEC sulle vendite | 20,60 $ per milione su ogni vendita (valore di oggi per tutti gli anni) |
| Tassa FINRA | 0,000166 $ per azione venduta, massimo 8,30 $ per ordine |
| Registro degli scambi e aste | 0,0043 $ per azione per lato, anche se entrata e uscita non sono per forza in asta (prudente) |
| Scarto e slittamento | 0,02% per lato su IWM, SPY e le 100 serie con la mediana dei dollari (60 sedute) più alta del mese prima; 0,05% sulle altre |
| Prestito | 3% l'anno sul valore del venduto alla chiusura, per i giorni di calendario fino alla seduta dopo, su 360 |
| Dividendi | dentro i prezzi corretti |
| Debito oltre il 100% | 6,75% su 360 giorni sui comprati oltre il valore del conto; il ricavato dei venduti non lo riduce (accanto, come informazione, la versione col debito compensato) |
| Interessi sui contanti | buoni a 3 mesi (`contanti.py`) sulla parte del conto non comprata (conto meno IWM e SPY); niente sul ricavato dei venduti |
| Margine | ogni chiusura: 30% su venduti da 5 $ in su (o 5 $ a quota), più alto sotto 5 $; 30% sui fondi comprati; sotto il minimo si chiudono tutti i venduti e la copertura |
| Adesioni volontarie | non ce ne sono |

## Aggiunta dopo il conteggio dei casi, prima di ogni rendimento (02:45 UTC)
23. Il filtro sui nomi non trova fondi; letti tutti i nomi, **Bain Capital Specialty Finance (BCSF)** è una società d'investimento chiusa quotata: si esclude (2 casi), come i fondi chiusi del punto 6. Banche immobiliari (ABR, TRTX) e gestori di fondi (OWL, VCTR, APO) sono società e restano.

## Segnale rimescolato
18. Solo sulla A. «Nel 2016-2020 la prima barra del 2016 non conta come quotazione»: se la prima barra della società cade nei primi 10 giorni dei dati, la data di quotazione è quella del suo primo 424B4 (indici della SEC dal 1993); se non c'è, la società resta fuori. Altrimenti vale la prima barra. La prima barra è la più vecchia fra le serie della stessa società.
19. La data del 424B4 serve solo al sorteggio. Si sorteggiano società diverse da quelle già vendute in quel momento, con i filtri 6 e 7 e senza fondi; il caso sostituito tiene il suo rapporto per l'ordine.
20. «Passa al massimo in 5 giri su 100»: al massimo 10 giri su 200 con rendimento sopra lo SPY e discesa non peggiore. Seme 358.

## Esame
21. Prima probabilità: `probabilita_di_battere_lo_spy` di `esame()`. Seconda: `esame()` sulla serie differenza (A meno SPY) con gli Sharpe delle differenze delle tre versioni. Terza: la probabilità con lo sconto di `esame()` oltre i contanti.
22. Prestito 0% e 15%, senza i titoli oggi non facili da prestare, e debito compensato: solo informazione, non versioni.
