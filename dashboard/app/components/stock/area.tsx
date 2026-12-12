'use client';

import type { Area } from '../aree';
import ContoDemo from './ContoDemo';

/**
 * L'area Azioni (sessione «trading stock», ripartita da zero l'11 dicembre 2026). La prima pagina è il conto demo di Alpaca, letto
 * dal servizio sulla macchina (stock/servizio/). Le pagine delle strategie arriveranno con la prima che passa esame e revisione.
 */
export const AREA_AZIONI: Area = {
  id: 'azioni',
  nome: 'Azioni',
  pagine: [{ id: 'demo', nome: 'Conto demo', Contenuto: () => <ContoDemo /> }],
};
