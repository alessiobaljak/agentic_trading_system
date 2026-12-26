# Prova 191: punti non chiari e scelta fatta (scritti il 26/12/2026, prima di ogni rendimento)

Criterio: la lettura più prudente. Nessun punto cambia il senso della prova, quindi si procede.

## Documenti ed estrazione
1. **Quali documenti**: ogni file trovato dalla ricerca a testo pieno con `forms=8-K` (8-K, 8-K/A e allegati), frasi «PDUFA» e «target action date», depositati dal 1/1/2015 al 31/12/2024.
2. **Ora di conoscenza**: ora di accettazione (`dati/p184/depositi.parquet`; per le società che non ci sono, `data.sec.gov/submissions`). Un annuncio accettato prima delle 15:30 di New York di una seduta vale per la chiusura di quel giorno, altrimenti per la seduta dopo. Un comunicato uscito prima del deposito non si anticipa.
3. **Data estratta**: serve il giorno con mese e anno scritti per esteso (o numerici). Date senza anno, mesi o trimestri soli («PDUFA in marzo 2019») si ignorano. La data deve essere futura rispetto al deposito ed entro 14 mesi (425 giorni), e stare vicino alla frase (PDUFA, target action date, goal date).
4. **Estrattore**: un programma con regole di testo (riproducibile), non una lettura a mano. È messo a punto su documenti a caso diversi da quelli del controllo delle 50 date; dopo il controllo non si tocca.
5. **Che cos'è una decisione**: società (CIK) + data. Due annunci della stessa società con la stessa data sono una sola decisione. Una data nuova sostituisce la vecchia (rinvio o anticipo) se il farmaco è riconosciuto lo stesso, o se il testo parla di estensione o rinvio e la società ha una sola data aperta circa 3 mesi prima. Senza questi segni sono due decisioni.
6. **Rinvio con la posizione aperta**: la posizione resta e l'uscita si sposta a 2 sedute prima dell'ultima data nota («vale l'ultima data annunciata»). Se non si è ancora entrati, l'entrata si conta dalla data nuova.
7. **Decisione uscita prima**: la ricerca a testo pieno non trova per forza l'annuncio dell'esito, quindi si leggono gli 8-K della società (voci 1.01, 2.02, 7.01, 8.01) depositati mentre la posizione sarebbe aperta; l'esito è noto se il testo annuncia approvazione FDA o lettera di rifiuto («complete response letter») del farmaco. Un esito dato solo con un comunicato non depositato non si vede (limite).
8. **Date di decisione altrui**: una società che cita la data di un farmaco non suo (partner, royalty) vale come le altre: il programma non distingue.

## Simboli e prezzi
9. **Simbolo**: come le prove 184 e 70 bis (ultimo modulo 3/4/5 depositato prima dell'annuncio, non più vecchio di 540 giorni). I prezzi si chiedono ad Alpaca con `asof` alla data dell'annuncio, così un simbolo cambiato o riusato resta della società giusta.
10. **Prezzi**: rendimenti dalle barre `all` (frazionamenti e dividendi dentro, anche quelli pagati dal venduto su XBI), corrette con `rettifiche.correggi` dove il simbolo è nell'elenco; prezzo minimo, controvalore e numero di quote dalle barre `raw`.
11. **Filtri**: chiusura grezza della seduta prima dell'entrata almeno 5 $; mediana del controvalore sulle 20 sedute fino a quella prima almeno 2 milioni (V3: sotto 20). Servono 20 sedute di prezzi.
12. **Uscita senza barra** (sospensione): prima chiusura disponibile dopo; se non ce ne sono più, ultima chiusura.

## Conto
13. **Capitale**: 10.000 $ all'inizio; quote intere per i titoli (per difetto) e per XBI (la più vicina allo stesso valore). Lo SPY in frazioni.
14. **SPY 100%**: riportato al 100% del conto alla prima seduta di ogni mese (spese 0,02%).
15. **3%**: del conto alla chiusura della seduta prima; il peso non si ritocca fino all'uscita.
16. **Più di 10 candidati**: entra chi ha l'annuncio noto da più tempo, poi ordine alfabetico. Chi non trova posto nel giorno di entrata è perso. Un solo posto per società alla volta.
17. **Spese**: per lato 0,05% o 0,15% (secondo il controvalore mediano all'entrata), XBI e SPY 0,02%, più la tassa SEC di 20,60 $ per milione su ogni vendita (anche la vendita allo scoperto). «Spese doppie»: raddoppiati scarto e tassa; debito e prestito uguali.
18. **Debito e prestito**: 6,75% su max(0, titoli comprati − valore del conto) e 3% sul valore di XBI corto, per giorni di calendario su 360. Margine: 25% sui lunghi, 30% (almeno 5 $ a quota) su XBI; si controlla ogni giorno.
19. **Fine del periodo**: posizioni ancora aperte chiuse il 31/12/2024. Calcolo dal 4/1/2016 al 31/12/2024 (2016: poche entrate all'inizio perché servono 20 sedute di prezzi).

## Esame e controlli
20. **Condizione 3**: i due numeri come in `README.md` e nelle prove 184 e 70 bis (Sharpe: `probabilita_di_battere_lo_spy`; serie differenza: con lo sconto per 4 versioni). Accanto si riporta la versione più dura (Sharpe sopra SPY più la soglia dello sconto).
21. **Condizione 2**: somma per anno del contributo giornaliero di titoli meno XBI, spese e debito. **Condizione 5**: somma totale meno le 5 operazioni con il contributo netto più alto.
22. **Copertura**: «decisioni l'anno» = decisioni nell'universo (superano prezzo e controvalore), per anno della data di decisione 2016-2024, almeno 40 in ogni anno; «85% con prezzo» = decisioni con barre Alpaca intorno all'entrata, su tutte le decisioni estratte (anche quelle senza simbolo), sul totale 2016-2024.
23. **Controllo delle 50 date**: estratte a caso (seme 191) dalle decisioni con simbolo, lette sul testo del documento; giusta = società, farmaco e data tutti giusti, e la data è davvero una data di decisione FDA.
24. **Rimescolati** (20, semi 1001-1020): per ogni anno, stesse società e stesso numero di operazioni della versione; data finta a caso nello stesso anno di entrata, senza date vere della società entro 90 giorni, con gli stessi filtri (se non li passa si ripesca), annunciata in tempo. Niente uscite anticipate.

## Aggiunte durante il lavoro (nessun rendimento è stato calcolato)
25. **Campione del controllo 1**: 50 decisioni con simbolo e data dal 2016 in poi (anche date nel 2025 annunciate entro il 2024); si giudica la data finale della decisione, sul documento che la annuncia.
26. **Documenti visti mettendo a punto l'estrattore** (semi 1, 7, 8, 9: circa 120 su 3.201): non sono stati tolti dal campione di controllo; possono coincidere con alcuni dei 50 (effetto a favore dell'estrattore).
27. **Copertura «40 l'anno»**: letta anno per anno (la più prudente), non come media dei nove anni.
