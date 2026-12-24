# Prova 167: la notte fra 1.500 azioni invece di 500 (regole scritte prima del calcolo, 24/12/2026)

**Perché dovrebbe rendere**: la 13 (chi è salito di più di notte continua a salire di notte) è la fonte neutrale migliore trovata; gli studi (Lou, Polk e Skouras 2019) trovano l'effetto più
forte fra le azioni meno grandi, e più titoli insieme tolgono oscillazione. **Rischio principale**: nelle azioni meno scambiate l'asta costa di più. **Famiglia**: notte fra azioni (6, 12, 13, 117, 122, 140,
162): segnale già visto su 500 azioni; nuovi sono i titoli dal 501 al 1.500.
**Universo**: come la 13 ma n = 1.500 (`dati_comuni.universo_mensile(1500)`, `giornalieri_universo(1500)`), prezzo minimo 5 $; stesso segnale (media delle notti, 252 sedute, minimo 90%), stesse entrate (asta di
chiusura) e uscite (asta d'apertura), stesso prestito 3% e tassa.
**Parte A, i costi**: come la parte A della 13 (stessi 225 giorni, stesse finestre), per il gruppo nuovo «501-1500»: C_posizioni e C_assoluto. Accanto, per lo stesso gruppo, il mezzo scarto fra domanda e offerta nelle
barre vicine se le quote sono disponibili (altrimenti si scrive che manca). C_posizioni negativo vale 0.
**Parte B, versioni** (nette con C_posizioni; seconda lettura +0,02% per lato, terza +0,05% per lato; si scrive lo scarto per lato che azzera il guadagno):
1. V1: 50 al rialzo e 50 al ribasso su 1.500.  2. V2: 100 e 100.  3. V3: 150 e 150.  4. V4: solo i titoli dal 501 al 1.500, 100 e 100.  5. V5: 50 al rialzo su 1.500 e SPY al ribasso per la stessa somma (niente prestito di
azioni piccole; costo SPY 0,01% per lato).  6. V6: come V5 sui 500 più scambiati.  Riferimento: la 13. **V0 fissata prima: V2.**
**Parte C, il capitale** (domanda del proprietario): per V0, V5 e la 13, il rendimento con azioni intere (le aste non accettano frazioni su Alpaca) con 10.000, 25.000, 50.000 e 100.000 $, prezzi non aggiustati, quote
arrotondate per difetto, titoli che costano più della loro parte saltati.
**Esame**: `prova_001/esame.py` con `n_versioni=6`, definizione di «vincente» in `stock/PROGRAMMA_OGNI_GIORNO.md`, giorni, settimane e mesi in guadagno. Sviluppo fino al 31/12/2024; il periodo chiuso lo apre la sessione principale.
