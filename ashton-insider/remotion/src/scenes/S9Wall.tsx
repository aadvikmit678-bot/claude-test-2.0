// 648-774 "skype, spotify, uber, airbnb": the brief's camera through a wall of tilted polaroids (scene.js, the same
// numbers that matched the reel), on black. The trading floor is the card in the middle it pulled back from; the camera
// then swoops onto each company's polaroid as it is named, its name set under it in mint.
import React from 'react';
import {AbsoluteFill, Img, staticFile, useCurrentFrame} from 'remotion';
import {CARD, css, POLAROID, sampleAt, TextLayer} from '../lib/scene.js';
import text from '../lib/text.json';
import {INK, MINT, on, S, T, XB} from '../theme';

const OFFSET = 533.4; // film frame of the brief's frame 0 (the voice file at 17.78 s)

const PHOTO: Record<string, string> = {
  pTL: 'img/wall_boards.jpg',
  pTR: 'img/wall_tc50.jpg',
  pR: 'img/wall_bill.jpg',
  pBR: 'img/wall_office.jpg',
  skype: 'img/tile_skype.png',
  spotify: 'img/tile_spotify.png',
  uber: 'img/tile_uber.png',
  airbnb: 'img/tile_airbnb.png',
  pass1: 'img/tile_sv.png',
  pass2: 'img/wall_battlefield.jpg',
  pass3: 'img/wall_oseary.jpg',
};
const BRANDS = ['skype', 'spotify', 'uber', 'airbnb'] as const;
const LABEL_AT: Record<string, number> = {
  skype: on(T.skype),
  spotify: on(T.spotify),
  uber: on(T.uber),
  airbnb: on(T.airbnb),
};
// each brand's label layer: its local rect under the polaroid, and the type set in it (text.json, HarfBuzz metrics)
const LABEL_LAYERS: Record<string, TextLayer[]> = Object.fromEntries(
  BRANDS.map((b) => [b, text.layers[b].filter((l) => l.key === 'label').map(({key, rect}) => ({key, rect}))]),
);
const LABEL_ITEM = Object.fromEntries(text.items.filter((it) => it.id.startsWith('label_')).map((it) => [it.plane, it]));

// one flat layer of a plane, placed by its homography
const Layer: React.FC<{m: number[]; w: number; h: number; children: React.ReactNode}> = ({m, w, h, children}) => (
  <div style={{position: 'absolute', left: 0, top: 0, width: w, height: h, transformOrigin: '0 0', transform: css(m)}}>{children}</div>
);

const fill: React.CSSProperties = {width: '100%', height: '100%', display: 'block'};

export const Wall: React.FC = () => {
  const g = useCurrentFrame() + S.wall;
  const {objs, order} = sampleAt(g - OFFSET, LABEL_LAYERS);
  const byId = Object.fromEntries(objs.map((o) => [o.id, o]));
  return (
    <AbsoluteFill style={{backgroundColor: INK, overflow: 'hidden'}}>
      {order.map((id) => {
        const o = byId[id];
        if (!o.visible) return null;
        if (id === 'card') {
          return (
            <Layer key={id} m={o.layers.card} w={CARD.rect[2]} h={CARD.rect[3]}>
              <div style={{...fill, borderRadius: CARD.radius, overflow: 'hidden'}}>
                <Img src={staticFile('img/nyse_mint.jpg')} style={{...fill, objectFit: 'cover'}} />
              </div>
            </Layer>
          );
        }
        const label = LABEL_ITEM[id];
        const lrect = o.layers.label ? LABEL_LAYERS[id][0].rect : null;
        return (
          <React.Fragment key={id}>
            <Layer m={o.layers.photo} w={POLAROID.photo[2]} h={POLAROID.photo[3]}>
              <Img src={staticFile(PHOTO[id])} style={{...fill, objectFit: 'cover'}} />
            </Layer>
            <Layer m={o.layers.frame} w={POLAROID.frame[2]} h={POLAROID.frame[3]}>
              <Img src={staticFile('img/polaroid_frame.png')} style={fill} />
            </Layer>
            <Layer m={o.layers.clover} w={POLAROID.clover[2]} h={POLAROID.clover[3]}>
              <Img src={staticFile('img/clover.png')} style={fill} />
            </Layer>
            {label && lrect && g >= LABEL_AT[id] ? (
              <Layer m={o.layers.label} w={lrect[2]} h={lrect[3]}>
                <svg width={lrect[2]} height={lrect[3]} viewBox={lrect.join(' ')} style={{display: 'block', overflow: 'visible'}}>
                  <text x={label.x} y={label.y} fontFamily={XB} fontWeight={800} fontSize={label.size} letterSpacing={label.ls} fill={MINT}>
                    {label.text}
                  </text>
                </svg>
              </Layer>
            ) : null}
          </React.Fragment>
        );
      })}
    </AbsoluteFill>
  );
};
