# Prova 313: letture chiuse prima di ogni rendimento

Ora: 31 dicembre 2026, 21:35 UTC. Scritte prima di calcolare qualunque rendimento.

## Letture delle regole (la più ovvia)
1. Mediana dei dollari: 63 sedute fino all'ultima del mese, seduta senza scambi = 0; nei primi mesi del 2016 sulle sedute che esistono. Il titolo deve avere scambi nell'ultima seduta del mese, chiusura grezza di almeno 5 $ e società nel legame valido quel giorno. Una serie per società: la più alta mediana.
2. "Senza fondi": fuori le serie il cui nome è di un fondo (stessa regola sui nomi usata nel codice comune: ETF, ETN, Fund, iShares, SPDR, ProShares, Direxion, ecc., più i simboli noti di prodotti) e le società con codice di settore 6221, 6722, 6726. Le società di gestione (nome con "Invesco", "WisdomTree" e simili come società) restano.
3. Quinto: 20% dei titoli dell'universo che hanno il dato di quella lista; a parità di valore, prima chi ha più dollari. Chi non ha il dato vale 0.
4. Cambio: SEGNALE = somma, sulle liste che esistono sia questo mese sia il mese prima, del voto di ora meno il voto di prima. Una società che il mese prima non era nell'universo non stava in nessuna lista (voto di prima 0). Confronto per società (numero SEC), non per simbolo.
5. Liste con un anno di prezzi (7 e 10): primo mese gennaio 2017. Lista 9: almeno 15 sedute nelle ultime 21.
6. Bilanci: valgono i depositi con giorno di accettazione prima dell'ultima seduta del mese. Ultimi 12 mesi = ultimo anno intero + mesi dell'anno in corso - stessi mesi dell'anno prima; se non si può calcolare, l'ultimo anno intero. Dato scaduto se si riferisce a oltre 500 giorni prima. Solo importi in dollari. Utile lordo: GrossProfit, altrimenti ricavi meno costo del venduto. Attività e patrimonio: ultimo bilancio; "un anno prima": stesso dato di 12 mesi prima (tolleranza 45 giorni).
7. Numero di azioni: frontespizio (dopo il deposito; senza data di deposito, 75 giorni dopo la data del dato), dove manca le voci dei bilanci (azioni in circolazione, poi media ponderata di base). Sotto 1 milione non vale; scaduto oltre 500 giorni. Il numero è riportato a oggi con i frazionamenti dell'elenco di Alpaca (operazioni societarie, scaricato in dati/p313). Valore di borsa = numero x chiusura grezza. Chi ha più classi senza un numero unico resta senza il dato.
8. Entrata: quantità decisa la sera prima (quota = 4% del conto a quella sera, divisa per la chiusura grezza del mese prima), eseguita al prezzo dell'asta di apertura. Nella gamba venduta un titolo con chiusura sopra la quota si salta e si passa al successivo; nella gamba comprata no (la regola non lo dice): compra 0 azioni, i soldi restano fermi. Un titolo senza scambi il giorno d'entrata si salta e si prende il successivo.
9. Prezzi d'asta: Alpaca /v2/stocks/auctions (lo scambio più grande fra quelli d'asta), portati ai prezzi corretti con il rapporto corretto/grezzo dello stesso giorno. Dove l'asta manca o dista oltre il 25% dalla barra del giorno si usa la barra, e si conta.
10. Titolo che smette di scambiare prima dell'uscita: esce all'ultima chiusura disponibile.
11. Interessi sui contanti: il tasso di ogni giorno sulla parte del conto non impegnata in azioni comprate la sera prima; nei giorni di tenuta con il lato comprato al 100% non c'è interesse.
12. SPY "degli stessi giorni": rendimento totale di Yahoo (dati/SPY.csv) su tutte le sedute dalla prima entrata (1 marzo 2016) al 31 dicembre 2024, giorni in contanti compresi, come il conto.
13. Segnale rimescolato: in ogni mese il SEGNALE è permutato a caso fra le società dell'universo di quel mese; seme 313.
14. NETTO al posto del SEGNALE: solo informazione, stessa costruzione.
15. "Cinque volte più caro": prestito 15%. "Senza i titoli non facili": nella gamba venduta si saltano i titoli segnati oggi non facili da prestare.

## Dove sta ogni costo di stock/README.md (tutto in prova.py, funzione gira)
* Commissione Alpaca 0; 0,0043 $ per azione per lato (aste): spese().
* Tassa SEC 20,60 $ per milione sulle vendite; FINRA 0,000166 $ per azione (massimo 8,30 $) sulle vendite; 0,000003 $ per azione sui due lati: spese().
* Scarto 0 nelle aste (accanto, come informazione, 0,05% per lato).
* Prestito dei corti 3% l'anno sul valore della sera prima, giorni di calendario su 365.
* Dividendi e frazionamenti: prezzi corretti (chi compra incassa, chi vende paga).
* Debito sui comprati oltre il 100% del conto: 6,75% su 360 giorni, senza compenso del ricavato (accanto, come informazione, compensato).
* Margine: controllo a ogni chiusura (comprati 25%; corti da 5 $: il più alto fra 5 $ ad azione e 30%; sotto 5 $: fra 2,50 $ e 100%); sotto il minimo chiusura forzata.
* Esposizione di notte al massimo 200%: 25 + 25 titoli al 4%.
* Adesioni volontarie da 100 $: non succedono (nessuna adesione decisa dalla regola).
