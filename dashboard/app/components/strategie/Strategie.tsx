'use client';

import { useMemo } from 'react';
import { DEMO_VUOTO, STRATEGIE, giornoUtc, useAdesso, useSerie, useStrategie } from '../../lib/strategie';
import CurveA100, { type SerieCurva } from '../comuni/CurveA100';
import ConfrontoBreve from './ConfrontoBreve';
import ProvaPulsanti from './ProvaPulsanti';
import SchedaStrategia from './SchedaStrategia';

/**
 * La prima schermata (10 nov 2026; il bot vivo e gli allarmi del demo stanno sopra, in cima a ogni pagina Crypto): le strategie con ordini veri (G1 sul conto demo,
 * con i pulsanti «chiudi tutto» e «riparti», e il conto vero, spento, con la versione del codice da approvare e i suoi comandi:
 * components/strategie/ComandiContoVero.tsx) ben separate da quelle simulate nel paper (G1, G1 neutra, G11,
 * F5, Eventi); poi le curve messe a 100 alla stessa data e G1 demo contro G1 paper dalla partenza del demo, in breve (il giorno per
 * giorno sta in Dettagli). Tutto in diretta da Firebase.
 */
export default function Strategie() {
  const dati = useStrategie();
  const adesso = useAdesso();
  const serie = useSerie(dati.rami);
  const veri = STRATEGIE.filter((s) => s.tipo !== 'paper' && !s.finto);
  // dal 28 dicembre 2026 i paper sono conti da 1.000 USDT con lo stesso codice dei demo; quelli di prima restano in fondo, chiusi
  const paper = STRATEGIE.filter((s) => s.finto || (s.tipo === 'paper' && !s.vecchio));
  const vecchi = STRATEGIE.filter((s) => s.vecchio);
  const partiti = STRATEGIE.some((s) => s.finto && dati.rami[s.ramo]?.stato?.conto_ridotto != null);
  const aggiornatoPaper = dati.rami.paper_g1?.stato?.aggiornato;
  const curve = useMemo<SerieCurva[]>(
    () => STRATEGIE.filter((s) => s.tipo !== 'vero' && !(partiti ? s.vecchio : s.finto)).map((s) => ({ chiave: s.ramo, nome: s.nome, colore: s.colore, giorni: serie[s.ramo] ?? {} })),
    [serie, partiti],
  );

  return (
    <>
      <h2 className="cr-gruppo-titolo">Ordini veri <span>sul conto demo di Binance (soldi finti) e sul conto vero</span></h2>
      <ProvaPulsanti />
      <div className="cr-griglia-veri">
        {veri.map((s) => (
          <SchedaStrategia key={s.ramo} def={s} dati={dati.rami[s.ramo]} adesso={adesso}
            demo={s.tipo === 'demo' ? dati.demi[s.ramo] ?? DEMO_VUOTO : undefined} contoVero={s.tipo === 'vero' ? dati.contoVero : undefined} />
        ))}
      </div>

      <h2 className="cr-gruppo-titolo">Paper <span>simulate con i prezzi veri di Binance e le regole d&apos;ordine del conto demo, 1.000 USDT ciascuna, dal 28 dicembre</span></h2>
      <div className="cr-griglia">
        {paper.map((s) => (
          <SchedaStrategia key={s.ramo} def={s} dati={dati.rami[s.ramo]} adesso={adesso} demo={s.finto ? dati.demi[s.ramo] ?? DEMO_VUOTO : undefined} />
        ))}
      </div>

      <details className="cr-prima" open={dati.battitoArrivato && !partiti}>
        <summary className="cr-gruppo-titolo">Paper di prima <span>10.000 dollari virtuali ciascuna, spese stimate</span></summary>
        <div className="cr-griglia">
          {vecchi.map((s) => (
            <SchedaStrategia key={s.ramo} def={s} dati={dati.rami[s.ramo]} adesso={adesso} />
          ))}
        </div>
      </details>

      <CurveA100 curve={curve} oggi={aggiornatoPaper ? giornoUtc(aggiornatoPaper) : giornoUtc(adesso)} periodi />

      <ConfrontoBreve paper={dati.rami.paper_g1} demo={dati.rami.demo_binance} />

      <p className="cr-piede-pagina">
        «Oggi»: il giorno UTC in corso contro la chiusura di ieri · «Giorni in guadagno»: i giorni chiusi sopra il giorno prima
      </p>
    </>
  );
}
