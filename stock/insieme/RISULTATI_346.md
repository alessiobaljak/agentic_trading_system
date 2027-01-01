# Prova 346: calcolo fermo alla parità (1° gennaio 2027; solo fino al 31/12/2024)

**Nessuna versione è stata calcolata**: la parità della notte contro `serie_176.csv` non torna (0,984, serve 0,998). Dettaglio in `AMBIGUITA_346.md`, in fondo. Regole `REGOLE_346.md`, invariate. Nessun revisore. 2025-2026 non aperto.
Le altre parità tornano (conto224, vix, feste, notte contro `conto_finale.csv`).

Per ripartire serve una riga aggiunta alle regole, decisa dalla sessione: «la parità della notte si fa a frazioni, senza filtro di prezzo, sulla tavola com'è, con 0,01% per lato, contro `serie_176.csv`» (oggi dà 0,99994).
Il calcolo delle versioni userebbe poi, come già scritto, `pulita`, quote intere e commissione.

Codice: `calcolo_346.py` (per ora la notte e le parità). Mancano `varianti_346.csv` e le serie.
