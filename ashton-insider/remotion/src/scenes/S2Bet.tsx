// 48-237 "a $435 million bet on anthropic into $7.5 billion dollars": the reel's coloured page with a UI card in the
// middle and big type above and below it (2.1-4.5 s, "you can only ... connect them"), in mint and black. The card is
// the position: Anthropic, the money counting with the voice, the line climbing, then shooting up after "into".
import React, {useId} from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {E, mix, ramp, Up} from '../components/fx';
import {INTER_BASE} from '../components/Words';
import {INK, MINT, on, S, T, WHITE, XB} from '../theme';

const CX = 150; // the card's left edge, and the type's
const CY = 560;
const CW = 780;
const CH = 820;
const PAD = 48;
const GW = CW - 2 * PAD; // chart
const GH = 440;
const GTOP = 320;
const TURN = 0.55; // where the line turns up

// the price line, as a height 0..1 above the chart's floor, for x 0..1 (fixed wiggles, no data)
const curve = (x: number) => {
  const base = 0.1 + 0.16 * (Math.min(x, TURN) / TURN) + 0.018 * Math.sin(31 * x) + 0.012 * Math.sin(67 * x + 1.3);
  if (x <= TURN) return base;
  const u = (x - TURN) / (1 - TURN);
  return base + 0.66 * Math.pow(u, 2.2) + 0.012 * Math.sin(43 * x);
};

const word = (text: string, at: number, g: number, style: React.CSSProperties) => (
  <span style={{visibility: g >= at ? 'visible' : 'hidden', ...style}}>{text}</span>
);

export const Bet: React.FC = () => {
  const g = useCurrentFrame() + S.bet;
  const gradId = 'g' + useId().replace(/[^a-zA-Z0-9_-]/g, '');
  const part2 = g >= on(T.into);

  // camera: arrives from below (the card above left upwards), then a slow push
  const y = mix(700, 0, ramp(g, S.bet, S.bet + 9, E.outCubic));
  const push = mix(1, 1.035, ramp(g, S.bet, S.name, E.inOutSine));

  // the money: counts while it is said
  const v1 = 435e6 * ramp(g, on(T.four), on(T.million) + 4, E.outCubic);
  const v2 = 435e6 + (7.5e9 - 435e6) * ramp(g, on(T.seven), on(T.billion) + 5, E.inOutCubic);
  const step = part2 ? 5e6 : 1e6;
  const money = '$' + (Math.round((part2 ? v2 : v1) / step) * step).toLocaleString('en-US');

  // the line: a slow climb with "$435 million bet on anthropic", the jump with "into $7.5 billion"
  const p1 = ramp(g, on(T.four), on(T.bet), E.inOutSine);
  const p2 = ramp(g, on(T.into) + 3, on(T.billion) + 5, E.inCubic);
  const xEnd = p2 > 0 ? TURN + (1 - TURN) * p2 : TURN * p1;
  const n = Math.max(2, Math.ceil(xEnd * 160));
  const pts: [number, number][] = [];
  for (let i = 0; i <= n; i++) {
    const x = (xEnd * i) / n;
    pts.push([x * GW, GH * (1 - curve(x))]);
  }
  const line = 'M ' + pts.map(([px, py]) => `${px.toFixed(1)} ${py.toFixed(1)}`).join(' L ');
  const area = `${line} L ${(xEnd * GW).toFixed(1)} ${GH} L 0 ${GH} Z`;
  const [ex, ey] = pts[pts.length - 1];
  const badge = ramp(g, on(T.billion), on(T.billion) + 6, E.outBack);

  const small: React.CSSProperties = {fontFamily: XB, fontWeight: 800, fontSize: 56, letterSpacing: '-0.03em', lineHeight: 1, color: INK};
  const big: React.CSSProperties = {...small, fontSize: 180, letterSpacing: '-0.045em'};
  const unit: React.CSSProperties = {...small, fontSize: 80, marginLeft: 22};

  return (
    <AbsoluteFill style={{backgroundColor: MINT, transform: `translateY(${y}px) scale(${push})`}}>
      {/* above the card: "a / $435 million", then "into / $7.5 billion dollars" */}
      <div style={{position: 'absolute', left: CX, top: 330 - INTER_BASE * 56, whiteSpace: 'pre'}}>
        {part2 ? word('into', on(T.into), g, small) : word('a', on(T.a), g, small)}
      </div>
      <div style={{position: 'absolute', left: CX - 6, top: 500 - INTER_BASE * 180, display: 'flex', alignItems: 'baseline', whiteSpace: 'pre'}}>
        {part2 ? word('$7.5', on(T.seven), g, big) : word('$435', on(T.four), g, big)}
        {part2 ? word('billion', on(T.billion), g, unit) : word('million', on(T.million), g, unit)}
        {part2 ? word('dollars', on(T.dollars), g, unit) : null}
      </div>

      {/* the card */}
      <div
        style={{
          position: 'absolute',
          left: CX,
          top: CY,
          width: CW,
          height: CH,
          borderRadius: 34,
          backgroundColor: '#0B0B0B',
          boxShadow: '0 40px 90px rgba(8,8,8,0.28)',
          overflow: 'hidden',
        }}
      >
        <Img src={staticFile('img/anthropic_white.png')} style={{position: 'absolute', left: PAD, top: 54, height: 30}} />
        <div
          style={{
            position: 'absolute',
            right: PAD,
            top: 46,
            padding: '9px 18px',
            borderRadius: 999,
            border: '2px solid #2A2A2A',
            fontFamily: XB,
            fontWeight: 800,
            fontSize: 20,
            letterSpacing: '0.1em',
            color: '#8C8C8C',
          }}
        >
          POSITION
        </div>
        <div style={{position: 'absolute', left: PAD, right: PAD, top: 120, height: 2, backgroundColor: '#1E1E1E'}} />
        <div
          style={{
            position: 'absolute',
            left: PAD,
            top: 156,
            fontFamily: XB,
            fontWeight: 800,
            fontSize: 22,
            letterSpacing: '0.1em',
            color: part2 ? MINT : '#8C8C8C',
          }}
        >
          {part2 ? 'WORTH TODAY' : 'INVESTED'}
        </div>
        <div
          style={{
            position: 'absolute',
            left: PAD - 4,
            top: 196,
            fontFamily: XB,
            fontWeight: 800,
            fontSize: 80,
            lineHeight: 1,
            letterSpacing: '-0.035em',
            fontVariantNumeric: 'tabular-nums',
            color: WHITE,
          }}
        >
          {money}
        </div>
        <svg width={GW} height={GH} style={{position: 'absolute', left: PAD, top: GTOP, overflow: 'visible'}}>
          <defs>
            <linearGradient id={gradId} x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor={MINT} stopOpacity={0.34} />
              <stop offset="1" stopColor={MINT} stopOpacity={0} />
            </linearGradient>
          </defs>
          {[0.25, 0.5, 0.75, 1].map((k) => (
            <line key={k} x1={0} x2={GW} y1={GH * k} y2={GH * k} stroke="#1B1B1B" strokeWidth={2} />
          ))}
          <path d={area} fill={`url(#${gradId})`} />
          <path d={line} fill="none" stroke={MINT} strokeOpacity={0.18} strokeWidth={18} strokeLinecap="round" strokeLinejoin="round" />
          <path d={line} fill="none" stroke={MINT} strokeWidth={6} strokeLinecap="round" strokeLinejoin="round" />
          <circle cx={ex} cy={ey} r={24} fill={MINT} fillOpacity={0.22} />
          <circle cx={ex} cy={ey} r={10} fill={MINT} />
        </svg>
        {badge > 0 ? (
          <div
            style={{
              position: 'absolute',
              left: PAD,
              top: GTOP + 12,
              display: 'flex',
              alignItems: 'center',
              gap: 12,
              padding: '12px 22px',
              borderRadius: 999,
              backgroundColor: MINT,
              fontFamily: XB,
              fontWeight: 800,
              fontSize: 36,
              letterSpacing: '-0.02em',
              color: INK,
              transform: `scale(${mix(0.6, 1, badge)})`,
              transformOrigin: '0% 50%',
              opacity: Math.min(1, badge * 2),
            }}
          >
            <Up size={26} color={INK} />
            17.2×
          </div>
        ) : null}
      </div>

      {/* below the card: "bet on / anthropic", right-aligned to its edge */}
      <div style={{position: 'absolute', right: 1080 - (CX + CW), top: 1510 - INTER_BASE * 56, whiteSpace: 'pre', textAlign: 'right'}}>
        {word('bet', on(T.bet), g, small)}
        {word(' on', on(T.on), g, small)}
      </div>
      <div style={{position: 'absolute', right: 1080 - (CX + CW) - 4, top: 1660 - INTER_BASE * 150, whiteSpace: 'pre'}}>
        {word('anthropic', on(T.anthropic), g, {...small, fontSize: 150, letterSpacing: '-0.045em'})}
      </div>
    </AbsoluteFill>
  );
};
