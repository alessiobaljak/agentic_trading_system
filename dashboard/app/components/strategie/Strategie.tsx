'use client';

import { DEMO_VUOTO, STRATEGIE, useAdesso, useStrategie } from '../../lib/strategie';
import QuadroCrypto from '../quadro/QuadroCrypto';
import ProvaPulsanti from './ProvaPulsanti';
import SchedaStrategia from './SchedaStrategia';

/**
 * La prima schermata: come vanno tutte, adesso (30 dicembre 2026, il proprietario: «ogni sezione abbia la propria dignità senza ripetizione di informazioni»).
 * In cima il quadro con i numeri di tutte (quadro/Quadro.tsx), sotto i conti con ordini veri con quello che la classifica non dice: quanto manca allo stop,
 * l'ultimo cambio, i pulsanti «chiudi tutto» e «riparti», il conto vero spento con la versione da approvare (ComandiContoVero.tsx). Le schede dei paper, il
 * grafico di tutte a confronto e G1 demo contro paper non sono più qui: ogni strategia si racconta in Dettagli, che comincia dal confronto.
 */
export default function Strategie() {
  const dati = useStrategie();
  const adesso = useAdesso();
  const veri = STRATEGIE.filter((s) => s.tipo !== 'paper' && !s.finto);

  return (
    <>
      <QuadroCrypto dati={dati} adesso={adesso} />

      <h2 className="cr-gruppo-titolo">La prova degli ordini <span>i due demo di Binance dicono se gli ordini partono bene, non quanto si guadagna; accanto, il conto vero</span></h2>
      <div className="q-conti">
        <div>
          {veri.filter((s) => s.tipo === 'demo').map((s) => (
            <SchedaStrategia key={s.ramo} def={s} dati={dati.rami[s.ramo]} adesso={adesso} demo={dati.demi[s.ramo] ?? DEMO_VUOTO} />
          ))}
          <ProvaPulsanti />
        </div>
        {veri.filter((s) => s.tipo === 'vero').map((s) => (
          <SchedaStrategia key={s.ramo} def={s} dati={dati.rami[s.ramo]} adesso={adesso} contoVero={dati.contoVero} />
        ))}
      </div>
    </>
  );
}
