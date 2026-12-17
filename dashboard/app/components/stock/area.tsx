'use client';

import type { Area } from '../aree';
import ContoDemo from './ContoDemo';
import Strategie from './Strategie';

/**
 * L'area Azioni (sessione «trading stock», ripartita da zero l'11 dicembre 2026). La prima pagina è il conto demo di Alpaca, letto
 * dal servizio sulla macchina (stock/servizio/); la seconda, «Strategie», è la tabella di tutte le prove (stock/ELENCO_PROVE.md).
 */
export const AREA_AZIONI: Area = {
  id: 'azioni',
  nome: 'Azioni',
  pagine: [
    { id: 'demo', nome: 'Conto demo', Contenuto: () => <ContoDemo /> },
    { id: 'strategie', nome: 'Strategie', Contenuto: () => <Strategie /> },
  ],
};
