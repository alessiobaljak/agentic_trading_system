'use client';

import { allarmiAccesi, nomeMoneta, oraItaliana, useAdesso, useStatoCrypto } from '../../lib/strategie';
import RigaStatoBase, { type AvvisoStato } from '../comuni/RigaStato';

/**
 * La riga in cima a tutte le pagine dell'area Crypto: il bot è vivo? (l'ultimo battito del ciclo, /bot_status/heartbeat, scritto a
 * ogni giro da bot/main.py; la soglia di sempre, 900 s, era in TopVitals) e gli allarmi del demo, ben visibili: /demo_binance/allarme
 * (conto non vuoto da fermo), /demo_binance/allarmi/<tipo> (uno per tipo), il demo fermo (/demo_binance/fermo); con loro quelli del
 * conto vero e il conto vero fermo (/conto_vero/fermo, 12 nov 2026); dal 20 dicembre 2026 anche quelli del secondo conto demo
 * (/demo_binance_2/allarme, /demo_binance_2/allarmi/<tipo>, /demo_binance_2/fermo). Il disegno è quello comune (components/comuni/RigaStato.tsx).
 */
export default function RigaStato() {
  const { battito, battitoArrivato, aggiornato, demo, demo2, contoVero } = useStatoCrypto();
  const adesso = useAdesso();
  const avvisi: AvvisoStato[] = [];
  if (demo.fermo) {
    avvisi.push({
      chiave: 'demo-fermo', titolo: 'Demo fermo',
      dettaglio: <>dal {oraItaliana(demo.fermo.ora)}: {demo.fermo.motivo}
        {demo.fermo.chiuse != null ? ` (${demo.fermo.chiuse} posizioni chiuse)` : ''}. Per farlo ripartire: «Riparti» nella scheda
        del demo, nella pagina Strategie.</>,
    });
  }
  if (demo2.fermo) {
    avvisi.push({
      chiave: 'demo2-fermo', titolo: 'Secondo demo fermo',
      dettaglio: <>dal {oraItaliana(demo2.fermo.ora)}: {demo2.fermo.motivo}
        {demo2.fermo.chiuse != null ? ` (${demo2.fermo.chiuse} posizioni chiuse)` : ''}.
        {String(demo2.fermo.motivo ?? '').startsWith('stop sul conto') ? ' Riparte da solo il lunedì dopo.' : ' Per farlo ripartire serve il «riparti».'}</>,
    });
  }
  if (contoVero.fermo) {
    avvisi.push({
      chiave: 'conto-vero-fermo', titolo: 'Conto vero fermo',
      dettaglio: <>dal {oraItaliana(contoVero.fermo.ora)}: {contoVero.fermo.motivo}
        {contoVero.fermo.chiuse != null ? ` (${contoVero.fermo.chiuse} posizioni chiuse)` : ''}. Per farlo ripartire: «Riparti» in due
        passi nella scheda del conto vero, nella pagina Strategie.</>,
    });
  }
  allarmiAccesi(demo, contoVero, demo2).forEach((a, i) => avvisi.push({
    chiave: `${a.dove}-${a.tipo}-${i}`, titolo: `Allarme del ${a.dove}`,
    dettaglio: <>({a.tipo.replace(/_/g, ' ')}, {oraItaliana(a.ora)}): {a.testo}
      {a.monete.length ? ` (${a.monete.map(nomeMoneta).join(', ')})` : ''}</>,
  }));
  return (
    <RigaStatoBase battito={battito} arrivato={battitoArrivato} adesso={adesso} aggiornato={aggiornato} avvisi={avvisi}
      nessunAvviso="Nessun allarme sui conti demo." />
  );
}
