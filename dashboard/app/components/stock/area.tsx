'use client';

import type { Area } from '../aree';
import ContoDemo from './ContoDemo';
import SecondoDemo from './SecondoDemo';
import Strategie from './Strategie';

/**
 * L'area Azioni (sessione «trading stock», ripartita da zero l'11 dicembre 2026). La prima pagina è il conto demo di Alpaca, letto
 * dal servizio sulla macchina (stock/servizio/); la seconda, «Secondo demo», le cinque parti da 10.000 $ del secondo conto demo
 * (stock/demo2/, dati in demo2.json); la terza, «Strategie», tutte le prove (stock/ELENCO_PROVE.md).
 */
export const AREA_AZIONI: Area = {
  id: 'azioni',
  nome: 'Azioni',
  pagine: [
    { id: 'demo', nome: 'Conto demo', Contenuto: () => <ContoDemo /> },
    { id: 'demo2', nome: 'Secondo demo', Contenuto: () => <SecondoDemo /> },
    { id: 'strategie', nome: 'Strategie', Contenuto: () => <Strategie /> },
  ],
};
