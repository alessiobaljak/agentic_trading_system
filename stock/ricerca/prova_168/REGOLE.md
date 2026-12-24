# Prova 168: comprare all'asta d'apertura con ordini limite sotto il prezzo di prima (regole scritte prima del calcolo, 24/12/2026)

**Idea della sessione.** All'asta d'apertura arrivano insieme gli ordini della notte: ogni tanto un titolo apre di colpo sotto il prezzo a cui si scambiava un minuto prima. Chi ha lì un ordine limite compra a quel prezzo (o meglio)
e il prezzo torna su in pochi minuti. Si guadagna perché si offre liquidità a chi ha fretta, e all'asta non si paga lo scarto fra domanda e offerta. **Mai provata qui.**
**Pilota già visto (dichiarato)**: sui 225 giorni campione della prova 13, con il primo scambio al posto dell'asta: aperture fra −0,5% e −1% sotto il prezzo 9:25-9:29 risalgono in media di 0,20-0,23% entro le 9:31-9:35, fra −1% e −2% di
0,38%; quelle sopra non tornano giù (quindi niente vendite allo scoperto). Il primo scambio però non è il prezzo d'asta: può essere rumore. **Quei 225 giorni sono esclusi dal giudizio.**
**Dato nuovo**: prezzi ufficiali delle aste (`stock/ricerca/scarica_aste.py`), mai usati prima nell'area.

**Regole**: universo dei 500 (`universo_mensile(500)`). Riferimento P0 = prezzo medio pesato degli scambi 9:20-9:27 (almeno 2 barre), noto prima delle 9:28, ultima ora per gli ordini d'apertura. Ordine limite d'apertura a P0 × (1 − x).
Eseguito se il prezzo ufficiale dell'asta della borsa principale è sotto o uguale al limite; si paga il prezzo d'asta. Prezzi tutti non aggiustati, stesso giorno.
**Quali titoli**: gli ordini in attesa occupano la capacità di acquisto (4 volte il conto di giorno), quindi si scelgono i titoli con lo scarto medio assoluto fra asta e P0 più grande nelle 21 sedute prima. Conto da 10.000 $: 40 ordini da 1.000 $;
conto da 100.000 $: 400 ordini da 1.000 $ (gli altri numeri nella tabella del capitale).
**Uscita**: U1 = prezzo medio 9:31-9:35 meno il mezzo scarto misurato nella prova 30 per l'apertura (2,77 / 4,06 / 5,87 / 7,65 punti base per fascia di scambi 1-25, 26-100, 101-250, 251-500); U2 = asta ufficiale di chiusura, senza scarto.
**Versioni**: x = 0,3 0,5 1,0% × U1, U2 × 40, 400 ordini = 12. **V0 fissata: x = 0,5%, U1, 40 ordini.** Rendimento del giorno = somma dei guadagni diviso il conto; quote intere.
**Letture obbligate**: guadagno medio per operazione e mediana; per anno; senza le 10 giornate migliori; con uscita 0,05% peggiore; quota eseguita metà quando il prezzo d'asta è uguale al limite; controllo a caso (stessi titoli e giorni, comprati all'asta senza condizione).
**Lettura**: definizione di «vincente» in `stock/PROGRAMMA_OGNI_GIORNO.md`, esame con `n_versioni=12`. Periodo chiuso 2025-2026 una volta per V0 (e per la versione scelta con più giorni buoni e t almeno 3) se V0 ha guadagno netto positivo con t almeno 2.
**Limiti da dire**: sotto 25.000 $ la regola americana sulle operazioni in giornata può vietare più di 3 operazioni in 5 sedute; l'esecuzione parziale all'asta non si vede nei dati.
