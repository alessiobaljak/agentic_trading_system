'use client';

import type { ReactNode } from 'react';
import type { Area } from '../aree';
import ContoDemo from './ContoDemo';
import SecondoDemo from './SecondoDemo';
import StatoAzioni from './Stato';
import Strategie from './Strategie';

/**
 * L'area Azioni (sessione «trading stock», ripartita da zero l'11 dicembre 2026). La prima pagina è il conto demo di Alpaca, letto
 * dal servizio sulla macchina (stock/servizio/); la seconda, «Secondo demo», le parti da 10.000 $ del secondo conto demo
 * (stock/demo2/, dati in demo2.json); la terza, «Strategie», tutte le prove (stock/ELENCO_PROVE.md). Dal 24 dicembre 2026 ha lo stesso
 * aspetto dell'area Crypto (richiesta del proprietario): stessi mattoni (components/comuni), stesse classi `cr-`, icone nel menu e la
 * riga di stato in cima a ogni pagina.
 */
const icona = (d: ReactNode) => (
  <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round"
    strokeLinejoin="round" aria-hidden="true">{d}</svg>
);

export const AREA_AZIONI: Area = {
  id: 'azioni',
  nome: 'Azioni',
  Testata: StatoAzioni,
  pagine: [
    { id: 'demo', nome: 'Conto demo', icona: icona(<path d="M3 17l5-6 4 3 5-7 4 4" />), Contenuto: () => <ContoDemo /> },
    { id: 'demo2', nome: 'Secondo demo', icona: icona(<><path d="M4 20V10M10 20V4M16 20v-7M22 20H2" /></>), Contenuto: () => <SecondoDemo /> },
    { id: 'strategie', nome: 'Strategie', icona: icona(<path d="M8 6h13M8 12h13M8 18h13M3.5 6h.01M3.5 12h.01M3.5 18h.01" />), Contenuto: () => <Strategie /> },
  ],
};
