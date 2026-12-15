# Prova 64: controllo dei dati (solo date, nessun rendimento)

Campione per nome: 300 simboli distinti (282 attivi, 18 usciti); elenco intero in `campione_elenco.csv`.
Scartati per motivo:
* TENUTO: 137
* senza prezzi fino al 31/12/2024 (nato dopo o senza barre): 92
* nato prima dei dati (primo giorno 2016-01-04): 46
* lancio dopo il 31/12/2023: 14
* simbolo riusato (attivo e uscito): 8
* senza prezzi fino al 31/12/2024 (fondo uscito): 2
* errore dei dati: salto di prezzo oltre 50 volte in un giorno: 1

Tenuti: 137 fondi (15 usciti dall'elenco, 122 attivi).
Lanci per anno: {2016: 9, 2017: 8, 2018: 13, 2019: 23, 2020: 18, 2021: 27, 2022: 25, 2023: 14}
Fondi usciti del campione per nome senza prezzi: 2 su 18
Simboli riusati (attivo e uscito), esclusi: ARVR, AT, BKCH, EMAG, GNMX, HECO, TCAI, THRO

Posizioni per variante (solo date):
* V1: tenute 120, senza entrata 0, saltate per posti pieni 17, massimo insieme 20, uscite per fondo uscito 6, troncate a fine 2024 4
* V2: tenute 120, senza entrata 0, saltate per posti pieni 17, massimo insieme 20, uscite per fondo uscito 6, troncate a fine 2024 4
* V3: tenute 137, senza entrata 0, saltate per posti pieni 0, massimo insieme 17, uscite per fondo uscito 6, troncate a fine 2024 0
* V4: tenute 75, senza entrata 0, saltate per posti pieni 62, massimo insieme 20, uscite per fondo uscito 5, troncate a fine 2024 8
* V5: tenute 120, senza entrata 0, saltate per posti pieni 17, massimo insieme 20, uscite per fondo uscito 6, troncate a fine 2024 4
* V6: tenute 121, senza entrata 0, saltate per posti pieni 16, massimo insieme 20, uscite per fondo uscito 7, troncate a fine 2024 4
