import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, Sequence, cancelRender, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// Comic-book graphics for Vibe with DEE! long-form vlogs (16:9, drawn at 1920x1080). Styled on the user's pop-art
// channel intro: Bangers lettering, thick black outlines, offset shadows, halftone dots, starbursts, and its
// cream / orange / teal / yellow colours. Every graphic sits in a corner (side: "left" | "right") so it never covers
// faces. No emojis anywhere (the user's rule); stars and shapes are drawn as SVG.
// Same reel format as LunchGfx: items rendered back to back on transparency, laid over the edit by engine/longform.py.

export const CREAM = '#F6EBD0';
export const ORANGE = '#E8742C';
export const TEAL = '#2E9C9A';
export const YELLOW = '#FFD23F';
export const RED = '#E0412F';
const INK = '#141414';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const OUTLINE = `6px solid ${INK}`;
const SHADOW = `10px 10px 0 ${INK}`;
const dots = (c = 'rgba(0,0,0,.16)', s = 14) => ({backgroundImage: `radial-gradient(circle, ${c} 24%, transparent 27%)`, backgroundSize: `${s}px ${s}px`});

const useFonts = () => {
	const [handle] = useState(() => delayRender('fonts'));
	const [ready, setReady] = useState(false);
	useEffect(() => {
		const faces: [string, string, FontFaceDescriptors?][] = [
			['Bangers', 'fonts/Bangers-Regular.ttf'],
			['PoppinsB', 'fonts/Poppins-Bold.ttf', {weight: '700'}],
			['PoppinsBlack', 'fonts/Poppins-Black.ttf', {weight: '900'}],
		];
		Promise.all(faces.map(([f, file, o]) => new FontFace(f, `url(${staticFile(file)})`, o).load().then((x) => document.fonts.add(x))))
			.then(() => setReady(true))
			.catch((e) => cancelRender(e));
	}, []);
	useEffect(() => {
		if (ready) continueRender(handle);
	}, [ready, handle]);
	return ready;
};

const useLife = (dur: number) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const pop = spring({frame: f, fps, config: {damping: 11, stiffness: 200, mass: 0.6}});
	const out = interpolate(f, [dur - 6, dur], [1, 0], clamp);
	return {f, fps, pop, out};
};

// corner placement: left/right edge, given top (px)
const corner = (p: any, top: number, edge = 50): React.CSSProperties => (p.side === 'right' ? {right: edge, top} : {left: edge, top});

// starburst polygon as an SVG path (n spikes)
const burstPath = (w: number, h: number, n = 14, inner = 0.72, seed = 1) => {
	const pts: string[] = [];
	for (let i = 0; i < n * 2; i++) {
		const a = (Math.PI * i) / n - Math.PI / 2;
		const j = 1 + 0.06 * Math.sin(i * 2.7 + seed);
		const r = (i % 2 === 0 ? 1 : inner) * j;
		pts.push(`${(w / 2 + (Math.cos(a) * w) / 2 * r).toFixed(1)},${(h / 2 + (Math.sin(a) * h) / 2 * r).toFixed(1)}`);
	}
	return `M${pts.join('L')}Z`;
};

const Star: React.FC<{x: number; y: number; s: number; c?: string; rot?: number}> = ({x, y, s, c = YELLOW, rot = 0}) => {
	const pts = Array.from({length: 10}, (_, i) => {
		const a = (Math.PI * i) / 5 - Math.PI / 2;
		const r = i % 2 === 0 ? s : s * 0.45;
		return `${(Math.cos(a) * r).toFixed(1)},${(Math.sin(a) * r).toFixed(1)}`;
	}).join(' ');
	return (
		<svg style={{position: 'absolute', left: x - s, top: y - s, overflow: 'visible'}} width={s * 2} height={s * 2}>
			<polygon points={pts} transform={`translate(${s},${s}) rotate(${rot})`} fill={c} stroke={INK} strokeWidth={4} strokeLinejoin="round" />
		</svg>
	);
};

// BURST: a comic starburst with a shout ("SURPRISE!", "BOOM!") that slams in and shakes, in a top corner
const Burst: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	const w = p.w ?? 560;
	const h = p.h ?? 340;
	const shake = f > 2 && f < 12 ? Math.sin(f * 2.9) * (12 - f) * 1.3 : 0;
	const s = interpolate(pop, [0, 1], [0.2, 1]);
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 40, 40), width: w, height: h, opacity: out,
			transform: `translate(${shake}px, ${shake * 0.5}px) scale(${s}) rotate(${p.tilt ?? -6}deg)`, transformOrigin: p.side === 'right' ? 'right top' : 'left top'}}>
			<svg width={w} height={h} style={{position: 'absolute', left: 0, top: 0, overflow: 'visible'}}>
				<path d={burstPath(w, h, 16, 0.74, 2)} fill={INK} transform="translate(10,10)" />
				<path d={burstPath(w, h, 16, 0.74, 2)} fill={p.color ?? YELLOW} stroke={INK} strokeWidth={6} strokeLinejoin="round" />
				<path d={burstPath(w * 0.8, h * 0.8, 16, 0.78, 5)} transform={`translate(${w * 0.1},${h * 0.1})`} fill={p.inner ?? ORANGE} opacity={0.35} />
			</svg>
			<div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center'}}>
				<div style={{fontFamily: 'Bangers', fontSize: p.size ?? 96, lineHeight: 0.95, color: p.ink ?? RED, letterSpacing: 2,
					WebkitTextStroke: `4px ${INK}`, paintOrder: 'stroke fill', textShadow: `5px 5px 0 ${INK}`, padding: '0 40px'}}>{p.text}</div>
				{p.sub ? <div style={{fontFamily: 'PoppinsBlack', fontSize: 30, color: INK, marginTop: 6}}>{p.sub}</div> : null}
			</div>
		</div>
	);
};

// CHAPTER: a comic panel in the top-left corner: orange tab "CHAPTER 1", teal halftone panel with the title
const Chapter: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {pop, out} = useLife(dur);
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 44), opacity: out, transform: `translateX(${interpolate(pop, [0, 1], [p.side === 'right' ? 900 : -900, 0])}px) rotate(-1.5deg)`}}>
			<div style={{display: 'inline-block', fontFamily: 'Bangers', fontSize: 34, letterSpacing: 3, color: INK, background: YELLOW, border: OUTLINE, padding: '2px 16px',
				marginLeft: 18, position: 'relative', top: 6, zIndex: 2}}>{p.n ?? 'CHAPTER'}</div>
			<div style={{fontFamily: 'Bangers', fontSize: p.size ?? 70, letterSpacing: 2, color: CREAM, background: TEAL, ...dots('rgba(0,0,0,.18)', 12), border: OUTLINE,
				boxShadow: SHADOW, padding: '10px 30px 4px', WebkitTextStroke: `3px ${INK}`, paintOrder: 'stroke fill', textShadow: `4px 4px 0 ${INK}`, whiteSpace: 'nowrap'}}>{p.title}</div>
		</div>
	);
};

// MEANWHILE: the classic yellow narration box, top corner ("MEANWHILE... IN THE DARK")
const Meanwhile: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, out} = useLife(dur);
	const typed = Math.floor(interpolate(f, [3, 3 + (p.text?.length ?? 10) * 1.2], [0, p.text?.length ?? 0], clamp));
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 44), opacity: out, maxWidth: 900, background: YELLOW, border: OUTLINE, boxShadow: SHADOW, padding: '12px 26px 8px',
			fontFamily: 'Bangers', fontSize: p.size ?? 52, letterSpacing: 2, color: INK, transform: `rotate(${p.tilt ?? -1}deg)`}}>
			{(p.text ?? '').slice(0, typed)}
			<span style={{opacity: 0}}>{(p.text ?? '').slice(typed)}</span>
		</div>
	);
};

// BUBBLE: a speech bubble in a top corner, tail pointing down toward the speaker's side; optional small lead line
const Bubble: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {pop, out} = useLife(dur);
	const right = p.side === 'right';
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 50), opacity: out, transform: `scale(${interpolate(pop, [0, 1], [0.4, 1])}) rotate(${p.tilt ?? (right ? 2 : -2)}deg)`,
			transformOrigin: right ? 'right bottom' : 'left bottom', maxWidth: 820}}>
			<div style={{position: 'relative', background: 'white', border: OUTLINE, borderRadius: 60, boxShadow: SHADOW, padding: '18px 40px 14px', textAlign: 'center'}}>
				{p.lead ? <div style={{fontFamily: 'PoppinsB', fontSize: 28, color: '#555'}}>{p.lead}</div> : null}
				<div style={{fontFamily: 'Bangers', fontSize: p.size ?? 64, letterSpacing: 1.5, color: p.color ?? INK, lineHeight: 1.05}}>{p.text}</div>
				<svg width="90" height="70" style={{position: 'absolute', bottom: -62, [right ? 'right' : 'left']: 70, overflow: 'visible'}}>
					<path d={right ? 'M10,0 L80,0 L70,62 Z' : 'M10,0 L80,0 L20,62 Z'} fill="white" stroke={INK} strokeWidth={6} strokeLinejoin="round" />
					<rect x={14} y={-8} width={60} height={14} fill="white" />
				</svg>
			</div>
		</div>
	);
};

// CHAR: character card in a bottom corner: name on an orange plate, a fun title on cream, a star stamp
const Char: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, pop, out} = useLife(dur);
	const right = p.side === 'right';
	const t = spring({frame: f - 6, fps, config: {damping: 12}});
	return (
		<div style={{position: 'absolute', [right ? 'right' : 'left']: 50, top: p.y ?? 770, opacity: out, display: 'flex', flexDirection: 'column', alignItems: right ? 'flex-end' : 'flex-start',
			transform: `translateX(${interpolate(pop, [0, 1], [right ? 700 : -700, 0])}px)`}}>
			<div style={{position: 'relative', fontFamily: 'Bangers', fontSize: 72, letterSpacing: 2, color: CREAM, background: ORANGE, ...dots('rgba(0,0,0,.15)', 12),
				border: OUTLINE, boxShadow: SHADOW, padding: '2px 26px 0', WebkitTextStroke: `3px ${INK}`, paintOrder: 'stroke fill', textShadow: `4px 4px 0 ${INK}`}}>
				{p.name}
				<Star x={right ? -10 : 0} y={-6} s={26} rot={f * 2} />
			</div>
			{p.title ? (
				<div style={{fontFamily: 'PoppinsBlack', fontSize: 30, color: INK, background: CREAM, border: `5px solid ${INK}`, padding: '4px 16px', marginTop: -2,
					[right ? 'marginRight' : 'marginLeft']: 24, transform: `scaleX(${t})`, transformOrigin: right ? 'right' : 'left'}}>{p.title}</div>
			) : null}
		</div>
	);
};

// full-screen comic card behind big type: cream halftone, radiating rays, a burst, stars (title, send-off, bloopers)
const RayCard: React.FC<{p: any; dur: number; children: React.ReactNode; bg?: string; ray?: string}> = ({p, dur, children, bg = CREAM, ray = 'rgba(232,116,44,.22)'}) => {
	const f = useCurrentFrame();
	const fade = interpolate(f, [0, 5, dur - 6, dur], [0, 1, 1, 0], clamp);
	return (
		<AbsoluteFill style={{opacity: p.overlay ? fade * 0.94 : fade, background: bg, overflow: 'hidden'}}>
			<div style={{position: 'absolute', inset: -600, background: `repeating-conic-gradient(from 0deg at 50% 50%, ${ray} 0deg 9deg, transparent 9deg 18deg)`, transform: `rotate(${f * 0.4}deg)`}} />
			<AbsoluteFill style={dots('rgba(0,0,0,.10)', 16)} />
			{children}
		</AbsoluteFill>
	);
};

const BigBurst: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const s = spring({frame: f - 2, fps, config: {damping: 9, stiffness: 150}});
	const w = 1240, h = 700;
	return (
		<div style={{position: 'absolute', left: (1920 - w) / 2, top: (1080 - h) / 2 - 20, width: w, height: h, transform: `scale(${s}) rotate(-3deg)`}}>
			<svg width={w} height={h} style={{position: 'absolute', overflow: 'visible'}}>
				<path d={burstPath(w, h, 18, 0.8, 3)} fill={INK} transform="translate(14,14)" />
				<path d={burstPath(w, h, 18, 0.8, 3)} fill={p.color ?? YELLOW} stroke={INK} strokeWidth={8} strokeLinejoin="round" />
			</svg>
			<div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center'}}>
				{p.kicker ? <div style={{fontFamily: 'Bangers', fontSize: 52, letterSpacing: 3, color: CREAM, background: TEAL, border: OUTLINE, padding: '0 22px', marginBottom: 10}}>{p.kicker}</div> : null}
				<div style={{fontFamily: 'Bangers', fontSize: p.size ?? 150, lineHeight: 0.95, letterSpacing: 3, color: p.ink ?? RED, WebkitTextStroke: `6px ${INK}`, paintOrder: 'stroke fill',
					textShadow: `8px 8px 0 ${INK}`, padding: '0 90px'}}>{p.text}</div>
				{p.sub ? <div style={{fontFamily: 'PoppinsBlack', fontSize: 40, color: INK, marginTop: 14, opacity: interpolate(f, [14, 22], [0, 1], clamp)}}>{p.sub}</div> : null}
			</div>
			{[[-40, 60, 44, 0], [w + 30, 120, 36, 20], [60, h - 20, 30, 10], [w - 70, h + 10, 48, 30]].map(([x, y, sz, d], i) => (
				<div key={i} style={{opacity: interpolate(f, [8 + d / 3, 14 + d / 3], [0, 1], clamp)}}><Star x={x} y={y} s={sz} rot={f * (i % 2 ? -3 : 3)} c={i % 2 ? ORANGE : YELLOW} /></div>
			))}
		</div>
	);
};

// TITLE / SENDOFF / LATER: full-screen comic cards (title of the episode, "ALL THE BEST ...!", "BLOOPERS")
const Title: React.FC<{p: any; dur: number}> = ({p, dur}) => (
	<RayCard p={p} dur={dur}>
		<BigBurst p={p} dur={dur} />
	</RayCard>
);
const Later: React.FC<{p: any; dur: number}> = ({p, dur}) => (
	<RayCard p={p} dur={dur} bg={p.bg ?? RED} ray="rgba(255,255,255,.10)">
		<BigBurst p={{...p, size: p.size ?? 170, color: YELLOW, ink: INK}} dur={dur} />
	</RayCard>
);

// small corner badge ("BLOOPERS", "2x")
const Badge: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {out} = useLife(dur);
	return (
		<div style={{position: 'absolute', ...corner({side: p.side ?? 'right'}, 44), opacity: out, fontFamily: 'Bangers', fontSize: 40, letterSpacing: 2, color: INK, background: YELLOW,
			border: `5px solid ${INK}`, boxShadow: `6px 6px 0 ${INK}`, padding: '0 16px', transform: 'rotate(2deg)'}}>{p.text}</div>
	);
};

// END: end screen; leaves room for YouTube's elements (video box left, subscribe circle right)
const End: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const s = spring({frame: f, fps, config: {damping: 10}});
	return (
		<AbsoluteFill style={{background: 'rgba(20,20,20,0.55)'}}>
			<div style={{position: 'absolute', top: 70, left: 0, right: 0, display: 'flex', justifyContent: 'center'}}>
				<div style={{fontFamily: 'Bangers', fontSize: 120, letterSpacing: 4, color: YELLOW, WebkitTextStroke: `6px ${INK}`, paintOrder: 'stroke fill', textShadow: `8px 8px 0 ${INK}`,
					transform: `scale(${s}) rotate(-2deg)`}}>{p.title ?? 'VIBE WITH DEE!'}</div>
			</div>
			<div style={{position: 'absolute', left: 150, top: 330, width: 900, height: 506, border: `10px solid ${YELLOW}`, borderRadius: 8, boxShadow: SHADOW}} />
			<div style={{position: 'absolute', right: 230, top: 380, width: 400, height: 400, borderRadius: 200, border: `10px solid ${CREAM}`, boxShadow: SHADOW}} />
			<div style={{position: 'absolute', left: 150, top: 862, width: 900, textAlign: 'center', fontFamily: 'Bangers', fontSize: 54, letterSpacing: 2, color: CREAM,
				textShadow: `4px 4px 0 ${INK}`, opacity: interpolate(f, [15, 25], [0, 1], clamp)}}>{p.left ?? 'WATCH MORE VLOGS'}</div>
			<div style={{position: 'absolute', right: 230, top: 810, width: 400, textAlign: 'center', fontFamily: 'Bangers', fontSize: 54, letterSpacing: 2, color: CREAM,
				textShadow: `4px 4px 0 ${INK}`, opacity: interpolate(f, [15, 25], [0, 1], clamp)}}>{p.right ?? 'SUBSCRIBE'}</div>
		</AbsoluteFill>
	);
};

// NOTE: small italic-free comic caption box at the top-left (a place or time line)
const Note: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const o = interpolate(f, [0, 8, dur - 8, dur], [0, 1, 1, 0], clamp);
	return (
		<div style={{position: 'absolute', ...corner(p, 44), opacity: o, fontFamily: 'Bangers', fontSize: 46, letterSpacing: 2, color: INK, background: CREAM, border: `5px solid ${INK}`,
			boxShadow: `7px 7px 0 ${INK}`, padding: '6px 22px 2px'}}>{p.text}</div>
	);
};

// ================= emotion pack (2026-11-29: "collect all kind of emotions, try different comic graphics") =================
const PINKC = '#F28DB2';
const BLUE = '#5BA8E0';
const MOODS: Record<string, {c: string; label: string}> = {
	funny: {c: YELLOW, label: 'FUNNY'}, tease: {c: ORANGE, label: 'TEASING'}, sneaky: {c: '#8E7CC3', label: 'SNEAKY'},
	surprise: {c: RED, label: 'SURPRISE'}, awkward: {c: '#9CC7A4', label: 'AWKWARD'}, nostalgic: {c: '#E9C46A', label: 'NOSTALGIC'},
	emotional: {c: BLUE, label: 'EMOTIONAL'}, proud: {c: TEAL, label: 'PROUD'}, happy: {c: PINKC, label: 'HAPPY'}, sad: {c: '#7A8CA8', label: 'SAD'},
};

// a comic face (SVG, never an emoji): laugh, cry, shock, smug, love, awkward, sad, proud
const CFace: React.FC<{mood: string; s: number; f: number; c?: string}> = ({mood, s, f, c = YELLOW}) => {
	const st = {stroke: INK, strokeWidth: 5, strokeLinecap: 'round', strokeLinejoin: 'round', fill: 'none'} as const;
	const tear = (x: number) => <path d={`M${x},2 q-6,12 0,16 q6,-4 0,-16`} fill={BLUE} stroke={INK} strokeWidth={2.5} transform={`translate(0 ${(f % 24) * 0.6})`} />;
	const P: Record<string, React.ReactNode> = {
		laugh: (<><path d="M-18,-8 q6,-7 12,0 M6,-8 q6,-7 12,0" {...st} /><path d="M-18,6 q18,24 36,0 z" fill={INK} /><path d="M-10,14 q10,6 20,0" stroke={RED} strokeWidth={5} fill="none" />{tear(-26)}</>),
		cry: (<><path d="M-18,-6 q6,5 12,0 M6,-6 q6,5 12,0" {...st} /><path d="M-12,16 q12,-12 24,0" {...st} />{tear(-14)}{tear(14)}</>),
		shock: (<><circle cx={-11} cy={-8} r={7} fill="white" stroke={INK} strokeWidth={4} /><circle cx={11} cy={-8} r={7} fill="white" stroke={INK} strokeWidth={4} /><circle cx={-11} cy={-8} r={3} fill={INK} /><circle cx={11} cy={-8} r={3} fill={INK} /><ellipse cx={0} cy={16} rx={8} ry={10} fill={INK} /></>),
		smug: (<><path d="M-18,-6 h12 M6,-6 h12" {...st} /><path d="M-10,12 q14,4 22,-6" {...st} /><path d="M-20,-14 l10,-3 M8,-17 l10,3" {...st} /></>),
		love: (<><path d="M-18,-12 c-6,-8 -16,0 -8,8 l8,7 l8,-7 c8,-8 -2,-16 -8,-8" fill={RED} stroke={INK} strokeWidth={2.5} transform="translate(5 0) scale(0.7)" /><path d="M6,-12 c-6,-8 -16,0 -8,8 l8,7 l8,-7 c8,-8 -2,-16 -8,-8" fill={RED} stroke={INK} strokeWidth={2.5} transform="translate(9 0) scale(0.7)" /><path d="M-14,8 q14,14 28,0" {...st} /></>),
		awkward: (<><circle cx={-11} cy={-6} r={4} fill={INK} /><circle cx={11} cy={-6} r={4} fill={INK} /><path d="M-14,14 l6,-4 l6,4 l6,-4 l6,4" {...st} /><path d="M24,-24 q7,9 0,14 q-7,-5 0,-14" fill={BLUE} stroke={INK} strokeWidth={2.5} /></>),
		sad: (<><circle cx={-11} cy={-4} r={4} fill={INK} /><circle cx={11} cy={-4} r={4} fill={INK} /><path d="M-12,18 q12,-10 24,0" {...st} /><path d="M-20,-14 l9,4 M20,-14 l-9,4" {...st} /></>),
		proud: (<><path d="M-18,-8 q6,-7 12,0 M6,-8 q6,-7 12,0" {...st} /><path d="M-14,8 q14,14 28,0" {...st} /><path d="M-30,-30 l6,10 l10,-12" stroke={TEAL} strokeWidth={5} fill="none" strokeLinecap="round" /></>),
	};
	return (
		<svg width={s} height={s} viewBox="-42 -42 84 84" style={{overflow: 'visible'}}>
			<circle cx={4} cy={4} r={36} fill={INK} />
			<circle cx={0} cy={0} r={36} fill={c} stroke={INK} strokeWidth={5} />
			<g transform={`rotate(${Math.sin(f / 7) * 5})`}>{P[mood] ?? P.laugh}</g>
		</svg>
	);
};

// MOOD: a small comic tag that marks the emotion of the moment ("MOOD: EMOTIONAL")
const Mood: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {pop, out} = useLife(dur);
	const m = MOODS[p.mood] ?? MOODS.funny;
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 44), opacity: out, display: 'flex', alignItems: 'center', gap: 0,
			transform: `translateY(${interpolate(pop, [0, 1], [-140, 0])}px) rotate(${p.side === 'right' ? 2 : -2}deg)`}}>
			<div style={{fontFamily: 'Bangers', fontSize: 34, letterSpacing: 3, color: CREAM, background: INK, border: `5px solid ${INK}`, padding: '2px 14px 0'}}>MOOD</div>
			<div style={{fontFamily: 'Bangers', fontSize: 46, letterSpacing: 3, color: INK, background: m.c, ...dots('rgba(0,0,0,.12)', 10), border: `5px solid ${INK}`,
				boxShadow: `7px 7px 0 ${INK}`, padding: '0 20px'}}>{p.text ?? m.label}</div>
		</div>
	);
};

// REACT: a bouncy comic sticker, face + shout ("HA HA!", "AWW!", "OH NO!")
const React_: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	const right = p.side === 'right';
	const bounce = Math.abs(Math.sin(f / 5)) * 12 * interpolate(f, [0, 30], [1, 0.25], clamp);
	return (
		// text only (the user: no emoji-like faces popping up), on a tilted halftone comic label
		<div style={{position: 'absolute', ...corner(p, p.y ?? 80, 40), opacity: out,
			transform: `translateY(${-bounce}px) scale(${interpolate(pop, [0, 1], [0.2, 1])}) rotate(${right ? 5 : -5}deg)`, transformOrigin: right ? 'right center' : 'left center'}}>
			<div style={{background: p.color ?? YELLOW, ...dots('rgba(0,0,0,.14)', 12), border: OUTLINE, boxShadow: SHADOW, padding: '4px 30px 0',
				fontFamily: 'Bangers', fontSize: p.size ?? 84, letterSpacing: 2, color: p.ink ?? RED, WebkitTextStroke: `5px ${INK}`, paintOrder: 'stroke fill',
				textShadow: `5px 5px 0 ${INK}`, lineHeight: 1.0, whiteSpace: 'nowrap'}}>{p.text}</div>
		</div>
	);
};

// STAMP: an ink stamp slammed on ("CERTIFIED BIRYANI BROTHER")
const Stamp: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const out = interpolate(f, [dur - 7, dur], [1, 0], clamp);
	const slam = interpolate(f, [0, 5, 8], [2.5, 0.93, 1], clamp);
	const ink = p.ink ?? RED;
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 90, 50), opacity: out * interpolate(f, [0, 3], [0, 1], clamp), transform: `scale(${slam}) rotate(${p.tilt ?? -10}deg)`}}>
			<div style={{border: `8px solid ${ink}`, outline: `4px solid ${ink}`, outlineOffset: 6, borderRadius: 10, padding: '4px 26px 0', background: 'rgba(246,235,208,.85)',
				fontFamily: 'Bangers', fontSize: p.size ?? 70, letterSpacing: 4, color: ink, lineHeight: 1, textAlign: 'center',
				WebkitMaskImage: 'radial-gradient(circle at 35% 45%, black 58%, rgba(0,0,0,.8) 60%, black 74%)'}}>
				{p.text}
				{p.sub ? <div style={{fontFamily: 'PoppinsBlack', fontSize: 22, letterSpacing: 2, paddingBottom: 6}}>{p.sub}</div> : null}
			</div>
		</div>
	);
};

// THOUGHT: a comic thought balloon with trailing bubbles
const Thought: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	const right = p.side === 'right';
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 60), opacity: out, transform: `scale(${interpolate(pop, [0, 1], [0.3, 1])})`, transformOrigin: right ? 'right bottom' : 'left bottom'}}>
			<svg width={460} height={310} viewBox="0 0 460 310" style={{overflow: 'visible'}}>
				<path d="M80,150 C24,150 26,76 86,78 C80,26 160,16 186,52 C214,6 300,12 312,58 C362,34 430,72 404,124 C458,138 444,212 384,206 C372,248 296,252 274,222 C240,256 166,250 154,214 C100,234 46,198 80,150 Z"
					fill="white" stroke={INK} strokeWidth={7} strokeLinejoin="round" transform={`translate(0 ${Math.sin(f / 9) * 3})`} />
				{[[right ? 380 : 80, 250, 20], [right ? 410 : 50, 282, 13], [right ? 432 : 28, 306, 8]].map(([x, y, r], i) => (
					<circle key={i} cx={x} cy={y} r={r} fill="white" stroke={INK} strokeWidth={6} opacity={interpolate(f, [3 + i * 3, 7 + i * 3], [0, 1], clamp)} />
				))}
			</svg>
			<div style={{position: 'absolute', left: 70, top: 66, width: 330, height: 130, display: 'flex', alignItems: 'center', justifyContent: 'center', flexDirection: 'column', textAlign: 'center'}}>
				{p.lead ? <div style={{fontFamily: 'PoppinsB', fontSize: 24, color: '#555'}}>{p.lead}</div> : null}
				<div style={{fontFamily: 'Bangers', fontSize: p.size ?? 54, letterSpacing: 1.5, color: INK, lineHeight: 1}}>{p.text}</div>
			</div>
		</div>
	);
};

// VERSUS: two comic panels with a VS starburst ("THEN" vs "NOW")
const Versus: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, out} = useLife(dur);
	const a = spring({frame: f, fps, config: {damping: 12}});
	const b = spring({frame: f - 7, fps, config: {damping: 12}});
	const card = (k: string, t: string, c: string, s: number, r: number) => (
		<div style={{background: c, ...dots('rgba(0,0,0,.14)', 12), border: OUTLINE, boxShadow: SHADOW, padding: '6px 22px 4px', width: 380, textAlign: 'center', transform: `scale(${s}) rotate(${r}deg)`}}>
			<div style={{fontFamily: 'PoppinsBlack', fontSize: 24, color: INK}}>{k}</div>
			<div style={{fontFamily: 'Bangers', fontSize: 46, letterSpacing: 1.5, lineHeight: 1, color: CREAM, WebkitTextStroke: `4px ${INK}`, paintOrder: 'stroke fill'}}>{t}</div>
		</div>
	);
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 44, 40), opacity: out, display: 'flex', alignItems: 'center'}}>
			{card(p.k1, p.t1, ORANGE, a, -3)}
			<div style={{position: 'relative', width: 120, height: 120, margin: '0 -20px', zIndex: 2, transform: `scale(${interpolate(f, [8, 14], [0, 1], clamp)}) rotate(${Math.sin(f / 3) * 6}deg)`}}>
				<svg width={120} height={120} style={{position: 'absolute'}}><path d={burstPath(120, 120, 12, 0.7, 4)} fill={YELLOW} stroke={INK} strokeWidth={5} /></svg>
				<div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Bangers', fontSize: 50, color: RED, WebkitTextStroke: `3px ${INK}`, paintOrder: 'stroke fill'}}>VS</div>
			</div>
			{card(p.k2, p.t2, TEAL, b, 3)}
		</div>
	);
};

// METER: a comic gauge with a needle ("TEAR-O-METER")
const Meter: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, pop, out} = useLife(dur);
	const v = Math.min(p.value ?? 100, (p.value ?? 100) * spring({frame: f - 6, fps, config: {damping: 9, mass: 1.1}}));
	const ang = -90 + 180 * (v / 100) + (v >= 99 ? Math.sin(f / 2) * 3 : 0);
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 60), opacity: out, transform: `scale(${interpolate(pop, [0, 1], [0.4, 1])}) rotate(-2deg)`,
			background: CREAM, ...dots('rgba(0,0,0,.08)', 12), border: OUTLINE, boxShadow: SHADOW, padding: '10px 26px 12px', width: 400, textAlign: 'center'}}>
			<div style={{fontFamily: 'Bangers', fontSize: 40, letterSpacing: 2, color: INK}}>{p.label}</div>
			<svg width={300} height={160} viewBox="-150 -140 300 160">
				{[[RED, -90, -30], [YELLOW, -30, 30], [TEAL, 30, 90]].map(([c, a0, a1], i) => {
					const r = 120, p0 = [Math.sin(((a0 as number) * Math.PI) / 180) * r, -Math.cos(((a0 as number) * Math.PI) / 180) * r], p1 = [Math.sin(((a1 as number) * Math.PI) / 180) * r, -Math.cos(((a1 as number) * Math.PI) / 180) * r];
					return <path key={i} d={`M0,0 L${p0[0]},${p0[1]} A${r},${r} 0 0 1 ${p1[0]},${p1[1]} Z`} fill={(p.colors ?? [TEAL, YELLOW, RED])[i] ?? (c as string)} stroke={INK} strokeWidth={5} />;
				})}
				<line x1={0} y1={0} x2={Math.sin((ang * Math.PI) / 180) * 105} y2={-Math.cos((ang * Math.PI) / 180) * 105} stroke={INK} strokeWidth={9} strokeLinecap="round" />
				<circle cx={0} cy={0} r={14} fill={INK} />
			</svg>
			<div style={{fontFamily: 'Bangers', fontSize: 44, color: RED, WebkitTextStroke: `3px ${INK}`, paintOrder: 'stroke fill', marginTop: -8}}>{p.reading ?? `${Math.round(v)}%`}</div>
		</div>
	);
};

// ARROW: a thick comic arrow from a label to a point (tx, ty) - "THE ONE LEAVING"
const Arrow: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, out} = useLife(dur);
	const draw = interpolate(f, [2, 12], [0, 1], clamp);
	const lx = p.lx ?? 1400, ly = p.ly ?? 140, tx = p.tx ?? 900, ty = p.ty ?? 500;
	const mx = (lx + tx) / 2 + (ty - ly) * 0.2, my = (ly + ty) / 2 - (tx - lx) * 0.2;
	const len = Math.hypot(tx - lx, ty - ly) * 1.3;
	const ang = Math.atan2(ty - my, tx - mx);
	const hx = (d: number, s: number) => `${tx - Math.cos(ang + s) * d},${ty - Math.sin(ang + s) * d}`;
	return (
		<AbsoluteFill style={{opacity: out}}>
			<svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
				<path d={`M${lx},${ly} Q${mx},${my} ${tx},${ty}`} fill="none" stroke={INK} strokeWidth={22} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - draw)} />
				<path d={`M${lx},${ly} Q${mx},${my} ${tx},${ty}`} fill="none" stroke={YELLOW} strokeWidth={12} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - draw)} />
				{draw > 0.95 ? <path d={`M${hx(52, 0.5)} L${tx},${ty} L${hx(52, -0.5)} Z`} fill={YELLOW} stroke={INK} strokeWidth={7} strokeLinejoin="round" /> : null}
			</svg>
			<div style={{position: 'absolute', left: lx - (p.lw ?? 420) / 2, top: ly - 60, width: p.lw ?? 420, textAlign: 'center'}}>
				<span style={{display: 'inline-block', fontFamily: 'Bangers', fontSize: p.size ?? 50, letterSpacing: 2, color: INK, background: YELLOW, border: `5px solid ${INK}`,
					boxShadow: `6px 6px 0 ${INK}`, padding: '0 18px', transform: `rotate(-3deg) scale(${interpolate(f, [0, 6], [0.4, 1], clamp)})`}}>{p.text}</span>
			</div>
		</AbsoluteFill>
	);
};

// POLAROID: a memory photo (a still from earlier in the story) pinned with tape, with a handwritten caption
const Polaroid: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 60, 60), opacity: out, transform: `translateY(${interpolate(pop, [0, 1], [-300, 0])}px) rotate(${p.tilt ?? -5}deg)`}}>
			<div style={{background: 'white', padding: '16px 16px 64px', boxShadow: `10px 12px 0 ${INK}`, border: `4px solid ${INK}`, position: 'relative'}}>
				<Img src={staticFile(p.img)} style={{width: p.w ?? 420, height: (p.w ?? 420) * 9 / 16, objectFit: 'cover', display: 'block', border: `3px solid ${INK}`}} />
				<div style={{position: 'absolute', left: 0, right: 0, bottom: 10, textAlign: 'center', fontFamily: 'Bangers', fontSize: 36, letterSpacing: 1.5, color: INK}}>{p.text}</div>
				<div style={{position: 'absolute', top: -20, left: '50%', marginLeft: -60, width: 120, height: 38, background: 'rgba(255,210,63,.75)', transform: 'rotate(-4deg)', border: `2px solid rgba(0,0,0,.25)`}} />
			</div>
			{p.lead ? <div style={{position: 'absolute', top: -46, left: -10, fontFamily: 'Bangers', fontSize: 34, color: CREAM, background: TEAL, border: `4px solid ${INK}`, padding: '0 12px',
				transform: `rotate(-3deg) scale(${interpolate(f, [6, 12], [0, 1], clamp)})`}}>{p.lead}</div> : null}
		</div>
	);
};

// HALFTONE: a chapter transition - a dotted comic burst floods the frame and clears (covers the cut)
const Halftone: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const r = interpolate(f, [0, 4, dur - 6, dur], [1400, 1400, 1400, 0], clamp);
	const sc = interpolate(f, [0, 3, dur - 8, dur], [1, 1, 1, 0], clamp);
	return (
		<AbsoluteFill style={{overflow: 'hidden'}}>
			<div style={{position: 'absolute', left: 960 - r, top: 540 - r, width: r * 2, height: r * 2, borderRadius: r, background: p.color ?? YELLOW, ...dots('rgba(0,0,0,.22)', 18),
				transform: `scale(${sc})`, border: `10px solid ${INK}`}} />
		</AbsoluteFill>
	);
};

const KINDS: Record<string, React.FC<{p: any; dur: number}>> = {burst: Burst, chapter: Chapter, meanwhile: Meanwhile, bubble: Bubble, char: Char, title: Title, sendoff: Title,
	later: Later, badge: Badge, end: End, note: Note,
	mood: Mood, react: React_, stamp: Stamp, thought: Thought, versus: Versus, meter: Meter, arrow: Arrow, polaroid: Polaroid, halftone: Halftone};

export type GfxItem = {id: string; kind: string; frames: number; p: any};
export type GfxReel = {items: GfxItem[]; frames: number};

export const ComicGfx: React.FC<{data: GfxReel}> = ({data}) => {
	const ready = useFonts();
	if (!ready) return null;
	let at = 0;
	return (
		<AbsoluteFill style={{background: 'transparent'}}>
			{data.items.map((it) => {
				const from = at;
				at += it.frames;
				const K = KINDS[it.kind];
				return (
					<Sequence key={it.id} from={from} durationInFrames={it.frames}>
						{K ? <K p={it.p} dur={it.frames} /> : null}
					</Sequence>
				);
			})}
		</AbsoluteFill>
	);
};

// 2560x1440 version: the 1920x1080 layout scaled by 4/3
export const ComicGfx1440: React.FC<{data: GfxReel}> = ({data}) => (
	<AbsoluteFill style={{background: 'transparent'}}>
		<div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: 'scale(1.3333333333)', transformOrigin: '0 0'}}>
			<ComicGfx data={data} />
		</div>
	</AbsoluteFill>
);
