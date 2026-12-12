# Prova 21: verifica delle regole (scritta prima del calcolo, 12 dicembre 2026)

Ambiguità trovate e come le chiudo (sempre la scelta più prudente, o la lettura alla lettera quando non c'è una scelta più prudente).
Controllato prima del calcolo: `griglia.py` dà 21 segnali, 252 varianti, 13 famiglie, nomi distinti (uguale alle regole); l'universo dalla 501ª alla 2000ª dà
1.500 azioni al mese, 160.500 coppie, 4.130 azioni, 1.218 già nel file delle 500, 2.912 da scaricare (uguale alle regole, `universo.py`).
Il comando `git log` sulla storia non è consentito all'agente (blocco dell'area): la data delle regole (commit e665a82) è quella scritta nel brief.

**Nessuna ambiguità che cambi il verdetto prima del calcolo è nota; due scelte possono cambiarlo (punti 1 e 2): le calcolo entrambe e le riporto.**

1. **Quale sconto è «ufficiale».** Le regole dicono «N = 252 varianti, le famiglie per correlazione con `gruppi`, V simmetrica senza le bocciate» e la candidata
   «passa con lo sconto». Le due letture (N = 252 con la dispersione V di tutte le 252 varianti, come la prova 18; oppure N = numero di famiglie con V simmetrica)
   possono dare risultati diversi. Scelta prudente: la probabilità con sconto che decide è la **più bassa delle due**; scrivo tutte e due, e quante candidate
   passerebbero con ciascuna. Non ufficiale accanto: N = 252 + 111 con V di tutte (come scritto).
2. **Salti oltre +100% in un giorno.** Le regole non dicono cosa farne (le regole della prova 18 nemmeno). Scelta: i dati non si cambiano (come prova 18, punto 21);
   la serie ufficiale li tiene, e accanto calcolo la serie «senza salti» (un titolo con |rendimento| sopra 100% in un giorno guadagna zero quel giorno, solo informativa).
   Fra le azioni piccole i salti sono più numerosi: ogni candidata dove lo Sharpe senza salti è molto più basso (o negativo) è segnalata. Conto quanti salti ci sono.
3. **Ammessi con segnale sotto 300**: in quel giorno la cohorte non si forma (nessuna posizione), come nella prova 18 con 50. Il numero di giorni senza operare per ogni segnale è nei risultati.
4. **Finestre rigide** (servono tutti i valori, come prova 18 punto 3). Fra le azioni piccole i giorni senza scambi (nessuna barra) sono più frequenti: un titolo con un buco
   nella finestra non ha il segnale in quel giorno (per volume e illiquidità vale lo stesso). Misuro quanti ammessi restano per segnale.
5. **Illiquidità**: media su 63 giorni di |r(t)| / dollari(t) (dollari = volume × prezzo medio); un giorno con dollari = 0 rende il segnale non disponibile (finestra rigida).
   Più alto = meno liquida = comprata. **Dimensione (PICCOLE)**: meno la media su 63 giorni dei dollari: comprate le meno scambiate.
6. **Fascia dei costi**: rango del titolo nella lista del mese di t (`universo_mensile(2000)`, posto 0 = la più scambiata): ranghi 501-1000 → 0,10%, 1001-1500 → 0,15%, 1501-2000 → 0,20% per lato.
   Un titolo che il giorno dello scambio non è nei primi 2000 (uscito dall'universo) paga 0,20%; uno nei primi 500 paga 0,10%. SPY 0,01%. Costo sul valore cambiato (stesse compensazioni
   della prova 18 punto 12). Tassa SEC 0,00206% sul valore venduto, anche sulle vendite di SPY della copertura «spy».
7. **Copertura «spy»**: SPY venduto per metà del capitale, ogni giorno di formazione (stessa tenuta H dei titoli), nessun costo di prestito di SPY (dichiarato); la metà lunga è identica a «pari».
   La «beta residua» è la beta della serie netta (azioni più SPY venduto) sullo SPY.
8. **Prestito (solo «pari»)**: sul valore di mercato dei corti di ieri per titolo, giorni di calendario / 365; 3% se il titolo è «attivo» e con «facile da prendere in prestito» sì,
   10% per tutti gli altri (anche inattivi con il campo a sì: scelta prudente).
9. **Quota non prestabile**: per ogni (simbolo, mese) un numero uniforme in [0,1) da md5 di «21|simbolo|AAAA-MM»; il titolo è non prestabile se il numero è sotto 0,30 (sensibilità: 0,50;
   gli insiemi sono annidati). I non prestabili non possono entrare nel lato corto: il corto è fatto dai k più bassi fra i prestabili (k = quota × ammessi con segnale, uguale al lungo).
   Le cohorte già formate non cambiano. Vale tutto il mese (lettura di «(simbolo, mese)»); in media il 30% dei titoli scelti è saltato ogni giorno, come le regole.
10. **Sensibilità**: scarti +0,05 punti per fascia (0,15/0,20/0,25%; SPY invariato) e quota non prestabile 0% e 50%, calcolate solo per le candidate prima delle sensibilità (stesse serie,
    non contate come varianti). «Sharpe netto positivo nelle sensibilità» = positivo con gli scarti più alti e con il 50% (come scritto); lo 0% è solo informativo.
11. **Stagione**: come prova 18 punto 5 (stesso mese di calendario degli anni prima, almeno 2 anni con 10 giorni validi): le varianti partono dal 2018. Distanza dal massimo,
    beta basso, volatilità, lotteria, asimmetria, combinazione: come prova 18 (punti 2-8). Combinazione: rango percentuale fra i soli ammessi del giorno.
12. **Universo e dati**: colonne = le 4.130 azioni dell'universo piccolo (anche se in certi mesi sono fra le prime 500, nel qual caso non sono ammesse quel mese: ammessa = nel
    rango 501-2000 del mese e almeno 63 chiusure valide prima di t). Barre del file delle 500 (già in casa) e del nuovo scaricamento (`scarica.py`, gruppi da 50). Seme 21 per le parità.
13. **Esame**: `prova_001/esame.py` non modificato, serie giornaliera netta contro lo SPY sugli stessi giorni. Candidata = nessun motivo dell'esame (netto positivo, ogni anno positivo,
    t robusto ≥ 3, probabilità ≥ 0,80), probabilità con sconto ≥ 0,80, beta in [−0,3; +0,3], Sharpe più alto dello SPY e probabilità di battere lo SPY ≥ 0,80, Sharpe netto positivo nelle sensibilità.
14. **Il motore**: copia adattata di `prova_018/fabbrica.py` in `prova_021/motore.py` (costi per fascia, prestito per titolo, gamba SPY, minimo 300); i file della prova 18 non sono toccati.
