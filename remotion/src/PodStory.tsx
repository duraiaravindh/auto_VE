import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Doodle} from './Styles';

// Podcast-style caption Reel after references/ashtag.mp4 (without its title bar): Tanglish words around the
// speaker. Each line has a top group (white lead words, a big condensed yellow word that sits BEHIND the head,
// white trailing words) and a bottom group in front of the chest. Big words pop in on their own frame; small
// words appear as they are said; red marks the punch words. Data comes from <seq>.json (engine/mensday_build.py).
const FPS = 30;
const YELLOW = '#FFE21A';
const RED = '#F2261B';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const pad = (n: number) => String(n).padStart(5, '0');
const ease = (x: number) => 1 - Math.pow(1 - x, 3);

const fonts: [string, string, FontFaceDescriptors?][] = [
	['Anton', 'fonts/Anton-Regular.ttf'],
	['PoppinsB', 'fonts/Poppins-Bold.ttf', {weight: '700'}],
];
const useFonts = () => {
	const [handle] = useState(() => delayRender('fonts'));
	const [ready, setReady] = useState(false);
	useEffect(() => {
		Promise.all(fonts.map(([family, file, o]) => new FontFace(family, `url(${staticFile(file)})`, o).load().then((f) => document.fonts.add(f))))
			.then(() => setReady(true))
			.catch((e) => cancelRender(e));
	}, []);
	useEffect(() => {
		if (ready) continueRender(handle);
	}, [ready, handle]);
	return ready;
};
const fit = (text: string, max: number, width: number) => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = `400 100px Anton`;
	return Math.min(max, (width / ctx.measureText(text).width) * 100);
};

type W = {text: string; at: number};
type Group = {lead?: W[]; big?: W & {red?: boolean}; trail?: W[]};
type Shot = {from: number; to: number; zoom: number; in?: string};
export type PodData = {total: number; frames: number; seq: string; shots: Shot[]; beats: any[]};

const SMALL = 42;
const Small: React.FC<{words?: W[]; t: number; align: 'flex-start' | 'flex-end'}> = ({words, t, align}) => (
	<div style={{display: 'flex', gap: 14, justifyContent: align, minHeight: SMALL * 1.2}}>
		{(words ?? []).filter((w) => t >= w.at).map((w, i) => {
			const f = (t - w.at) * FPS;
			return (
				<span key={i} style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: SMALL, lineHeight: 1.2, color: 'white', whiteSpace: 'nowrap',
					textShadow: '0 2px 4px rgba(0,0,0,.8), 0 0 14px rgba(0,0,0,.45)', opacity: interpolate(f, [0, 2], [0, 1], clamp),
					transform: `translateY(${interpolate(f, [0, 3], [8, 0], {...clamp, easing: ease})}px)`}}>
					{w.text}
				</span>
			);
		})}
	</div>
);

const measure = (text: string, font: string) => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = font;
	return ctx.measureText(text).width;
};
const wordsWidth = (ws?: W[]) => (ws ?? []).reduce((a, w) => a + measure(w.text, `700 ${SMALL}px PoppinsB`), 0) + Math.max(0, (ws?.length ?? 0) - 1) * 14;

// one group: lead words above the big word's left edge, the big word, trailing words below its right edge.
// layer 'big' draws only the big word (it goes behind the head), 'small' only the white words (in front).
// With trailOut the trailing words start inside the big word and run out to the right, clear of the head.
// scale lays the group out as if zoomed (the small words are drawn outside the zoom, at their normal size);
// trailing words are nudged left so they never run off the frame.
const CapGroup: React.FC<{g: Group; t: number; y: number; max: number; width: number; layer?: 'big' | 'small'; trailOut?: boolean; scale?: number}> = ({g, t, y, max, width, layer, trailOut, scale = 1}) => {
	const big = g.big;
	const size = big ? fit(big.text, max, width) : 0;
	const box = size * scale;
	const f = big ? (t - big.at) * FPS : -1;
	const shadow = Math.max(4, size * 0.045);
	const bigW = big ? measure(big.text, `400 ${box}px Anton`) : 0;
	const W = Math.max(bigW, wordsWidth(g.lead), trailOut ? 0 : wordsWidth(g.trail));
	const left0 = 540 - W / 2;
	const top = y - SMALL * 1.2 - box * 0.62;
	const rowBig = top + SMALL * 1.2;
	const rowTrail = rowBig + box * 1.12;
	const trailW = wordsWidth(g.trail);
	const trailLeft = trailOut ? Math.min(left0 + 0.62 * W, 1050 - trailW) : Math.max(16, left0 + W - trailW);
	return (
		<>
			{layer !== 'big' ? (
				<div style={{position: 'absolute', left: Math.max(16, left0), top}}><Small words={g.lead} t={t} align="flex-start" /></div>
			) : null}
			{layer !== 'small' && big && f >= 0 ? (
				<div style={{position: 'absolute', left: 0, width: 1080, top: rowBig, height: box * 1.12, display: 'flex', justifyContent: 'center', alignItems: 'center'}}>
					<div style={{fontFamily: 'Anton', fontSize: size, lineHeight: 1.1, whiteSpace: 'nowrap', letterSpacing: '0.005em', color: big.red ? RED : YELLOW,
						textShadow: `${shadow}px ${shadow}px 0 #000, 0 0 18px rgba(0,0,0,.35)`, transform: `scale(${interpolate(f, [0, 2, 5], [1.32, 0.96, 1], clamp)})`}}>
						{big.text}
					</div>
				</div>
			) : null}
			{layer !== 'big' ? (
				<div style={{position: 'absolute', left: trailLeft, top: rowTrail - (trailOut ? SMALL * 0.35 : 0)}}><Small words={g.trail} t={t} align="flex-start" /></div>
			) : null}
		</>
	);
};

export const PodStory: React.FC<{data: PodData}> = ({data}) => {
	const frame = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = frame / FPS;
	const shots = data.shots;
	const si = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to));
	const shot = shots[si];
	const local = frame - shot.from;
	const punch = interpolate(local, [0, 5], [1.06, 1], {...clamp, easing: ease});
	const settle = interpolate(frame, [0, 7], [1.12, 1], {...clamp, easing: ease});
	const creep = 1 + (0.03 * local) / Math.max(shot.to - shot.from, 1);
	const zoom = shot.zoom * (shot.from ? punch : settle) * creep;
	const whipAt = [shot, shots[si + 1]].find((s) => s && s.in === 'whip' && Math.abs(frame + 0.5 - s.from) < 4);
	const w = whipAt ? Math.max(0, 1 - Math.abs(frame + 0.5 - whipAt.from) / 4) : 0;
	const slide = whipAt ? (frame < whipAt.from ? -1 : 1) * w * 150 : 0;
	const onFrame = (a: number, b: number) => frame >= Math.round(a * FPS) && frame < Math.round(b * FPS);
	const caps = data.beats.filter((b) => b.type === 'cap' && onFrame(b.start, b.end));
	const behind = caps.some((b) => b.behind);
	return (
		<AbsoluteFill style={{background: 'black', overflow: 'hidden'}}>
			<svg width={0} height={0} style={{position: 'absolute'}}>
				<filter id="whip" x="-20%" y="0" width="140%" height="100%">
					<feGaussianBlur in="SourceGraphic" stdDeviation={`${w * 46} 0`} result="bl" />
					<feColorMatrix in="bl" type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" result="r" />
					<feOffset in="r" dx={w * 34} result="ro" />
					<feColorMatrix in="bl" type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 1 0" result="gb" />
					<feOffset in="gb" dx={-w * 34} result="gbo" />
					<feBlend in="ro" in2="gbo" mode="screen" />
				</filter>
			</svg>
			<div style={{position: 'absolute', inset: 0, transformOrigin: '540px 900px', transform: `translateX(${slide}px) scale(${zoom})`, filter: w > 0 ? `url(#whip) brightness(${1 + 0.2 * w})` : undefined}}>
				<Img src={staticFile(`seq/${data.seq}/${pad(frame)}.jpg`)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920}} />
				{caps.map((b, i) => (b.top ? <CapGroup key={i} g={b.top} t={t} y={b.topY ?? 600} max={b.topMax ?? 200} width={800} layer={behind ? 'big' : undefined} trailOut /> : null))}
				{behind ? <Img src={staticFile(`seq/${data.seq}_cut/${pad(frame)}.png`)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1080}} /> : null}
			</div>
			{behind ? (
				<div style={{position: 'absolute', inset: 0, transform: `translateX(${slide}px)`, filter: w > 0 ? 'url(#whip)' : undefined}}>
					{caps.map((b, i) => (b.top ? <CapGroup key={`s${i}`} g={b.top} t={t} y={900 + ((b.topY ?? 600) - 900) * zoom} max={b.topMax ?? 200} width={800} layer="small" trailOut scale={zoom} /> : null))}
				</div>
			) : null}
			{caps.map((b, i) => (b.bottom ? <CapGroup key={i} g={b.bottom} t={t} y={b.bottomY ?? 1400} max={b.bottomMax ?? 170} width={900} /> : null))}
			{caps.map((b, i) => (b.icon && b.bottom?.big && t >= b.bottom.big.at ? <Doodle key={`d${i}`} name={b.icon} f={(t - b.bottom.big.at) * FPS} y={1640} scale={0.9} accent={YELLOW} /> : null))}
		</AbsoluteFill>
	);
};
