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
			['Kaushan', 'fonts/KaushanScript-Regular.ttf'],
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
	if (p.plain) {
		// no YouTube boxes or buttons (Instagram): just the title, and an optional line under it, at the top (off her face)
		return (
			<AbsoluteFill style={{background: 'rgba(20,20,20,0.25)', display: 'flex', alignItems: 'center', justifyContent: 'flex-start', paddingTop: p.top ?? 60, flexDirection: 'column', gap: 26}}>
				<div style={{fontFamily: 'Bangers', fontSize: p.size ?? 140, letterSpacing: 5, color: YELLOW, WebkitTextStroke: `7px ${INK}`, paintOrder: 'stroke fill', textShadow: `10px 10px 0 ${INK}`,
					transform: `scale(${s}) rotate(-2deg)`, textAlign: 'center', lineHeight: 1}}>{p.title}</div>
				{p.sub ? <div style={{fontFamily: 'Bangers', fontSize: 58, letterSpacing: 2, color: INK, background: CREAM, border: OUTLINE, boxShadow: `8px 8px 0 ${RED}`, padding: '6px 28px 0',
					opacity: interpolate(f, [14, 22], [0, 1], clamp), transform: `rotate(1.5deg) translateY(${interpolate(f, [14, 22], [30, 0], clamp)}px)`}}>{p.sub}</div> : null}
			</AbsoluteFill>
		);
	}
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

// ================= rule-book pack (2026-12-05, morning routine: a kid's strict rules, broken one by one) =================
const PAPER = '#FFFDF4';
const LINE = 'rgba(70,120,200,.28)';
const PEN = '#1C3E8C';
// notebook paper: ruled lines, red margin, punched holes on the left
const Paper: React.FC<{w: number; h: number; children?: React.ReactNode; style?: React.CSSProperties}> = ({w, h, children, style}) => (
	<div style={{position: 'relative', width: w, height: h, background: PAPER, border: OUTLINE, boxShadow: SHADOW, overflow: 'hidden', ...style,
		backgroundImage: `linear-gradient(${PAPER} 0 ${Math.round(h * 0.2)}px, transparent 0), repeating-linear-gradient(transparent 0 58px, ${LINE} 58px 61px)`}}>
		<div style={{position: 'absolute', left: 92, top: 0, bottom: 0, width: 4, background: 'rgba(224,65,47,.55)'}} />
		{Array.from({length: Math.max(2, Math.floor(h / 210))}, (_, i) => (
			<div key={i} style={{position: 'absolute', left: 28, top: (h / Math.max(2, Math.floor(h / 210))) * (i + 0.5) - 16, width: 32, height: 32, borderRadius: 16,
				background: '#D9D2C0', boxShadow: 'inset 3px 3px 0 rgba(0,0,0,.25)'}} />
		))}
		{children}
	</div>
);

// hand-drawn marks: a red double-scribble X, a teal tick; drawn on stroke by stroke
const MarkX: React.FC<{s: number; t: number}> = ({s, t}) => (
	<svg width={s} height={s} viewBox="0 0 100 100" style={{overflow: 'visible'}}>
		<path d="M10,12 Q50,48 92,90" stroke={RED} strokeWidth={13} fill="none" strokeLinecap="round" strokeDasharray={130} strokeDashoffset={130 * (1 - Math.min(1, t * 2))} />
		<path d="M90,10 Q48,52 8,92" stroke={RED} strokeWidth={13} fill="none" strokeLinecap="round" strokeDasharray={130} strokeDashoffset={130 * (1 - Math.max(0, Math.min(1, t * 2 - 1)))} />
	</svg>
);
const MarkTick: React.FC<{s: number; t: number}> = ({s, t}) => (
	<svg width={s} height={s} viewBox="0 0 100 100" style={{overflow: 'visible'}}>
		<path d="M8,52 L38,84 L96,10" stroke={TEAL} strokeWidth={14} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={150} strokeDashoffset={150 * (1 - Math.min(1, t))} />
	</svg>
);

// RULEBOOK: full-screen card - a tilted notebook page on a pop-art ray background. Header, a handwritten by-line, the
// rules written in one by one (optional), each later marked x / tick, then a stamp slams on ("STRICTLY FOLLOWED", score).
const Rulebook: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const page = spring({frame: f, fps, config: {damping: 13, stiffness: 120}});
	const rules: {text: string; mark?: string; note?: string}[] = p.rules ?? [];
	const writeAt = (i: number) => 8 + i * (p.gap ?? 9);
	const markAt = (i: number) => (p.markAt ?? 8 + rules.length * (p.gap ?? 9) + 4) + i * 12;
	const stampAt = p.stampAt ?? (rules.some((r) => r.mark) ? markAt(rules.length) + 2 : 16);
	const slam = interpolate(f, [stampAt, stampAt + 5, stampAt + 8], [2.6, 0.92, 1], clamp);
	const shake = f > stampAt + 4 && f < stampAt + 12 ? Math.sin(f * 3.1) * (stampAt + 12 - f) * 1.2 : 0;
	const W = 1180, H = rules.length ? 860 : 640;
	return (
		<RayCard p={p} dur={dur} bg={p.bg ?? TEAL} ray="rgba(255,255,255,.12)">
			<div style={{position: 'absolute', left: (1920 - W) / 2, top: (1080 - H) / 2 + 10, transform: `translate(${shake}px, ${interpolate(page, [0, 1], [900, 0])}px) rotate(${p.tilt ?? -2.5}deg)`}}>
				<Paper w={W} h={H}>
					<div style={{position: 'absolute', left: 130, right: 40, top: 26, fontFamily: 'Bangers', fontSize: p.size ?? 128, letterSpacing: 4, lineHeight: 1, color: p.ink ?? RED,
						WebkitTextStroke: `5px ${INK}`, paintOrder: 'stroke fill', textShadow: `6px 6px 0 ${INK}`}}>{p.title ?? 'MY MORNING RULES'}</div>
					{p.by ? <div style={{position: 'absolute', left: 140, top: 170, fontFamily: 'Kaushan', fontSize: 44, color: PEN, transform: 'rotate(-2deg)',
						opacity: interpolate(f, [6, 12], [0, 1], clamp)}}>{p.by}</div> : null}
					{rules.map((r, i) => {
						const w = interpolate(f, [writeAt(i), writeAt(i) + 10], [0, 1], clamp);
						const m = interpolate(f, [markAt(i), markAt(i) + 10], [0, 1], clamp);
						const top = 250 + i * 150;
						return (
							<div key={i} style={{position: 'absolute', left: 130, top, right: 40, height: 130, display: 'flex', alignItems: 'center'}}>
								<div style={{fontFamily: 'Kaushan', fontSize: 64, color: PEN, whiteSpace: 'nowrap', clipPath: `inset(0 ${100 - w * 100}% 0 0)`}}>{`${i + 1}. ${r.text}`}</div>
								{r.mark && f >= markAt(i) ? (
									<div style={{position: 'absolute', right: 30, top: -10, display: 'flex', alignItems: 'center', gap: 14}}>
										{r.note ? <div style={{fontFamily: 'Bangers', fontSize: 48, letterSpacing: 2, color: r.mark === 'x' ? RED : TEAL, opacity: m, transform: 'rotate(-6deg)'}}>{r.note}</div> : null}
										{r.mark === 'x' ? <MarkX s={120} t={m} /> : <MarkTick s={120} t={m} />}
									</div>
								) : null}
							</div>
						);
					})}
				</Paper>
				{p.stamp && f >= stampAt ? (
					<div style={{position: 'absolute', right: -60, bottom: p.stampBottom ?? -50, transform: `scale(${slam}) rotate(${p.stampTilt ?? -9}deg)`, opacity: interpolate(f, [stampAt, stampAt + 3], [0, 1], clamp)}}>
						<div style={{border: `9px solid ${p.stampInk ?? RED}`, outline: `4px solid ${p.stampInk ?? RED}`, outlineOffset: 7, borderRadius: 12, padding: '6px 30px 0', background: 'rgba(255,253,244,.92)',
							fontFamily: 'Bangers', fontSize: p.stampSize ?? 92, letterSpacing: 5, color: p.stampInk ?? RED, lineHeight: 1, textAlign: 'center',
							WebkitMaskImage: 'radial-gradient(circle at 35% 45%, black 58%, rgba(0,0,0,.8) 60%, black 74%)'}}>
							{p.stamp}
							{p.stampSub ? <div style={{fontFamily: 'PoppinsBlack', fontSize: 26, letterSpacing: 2, paddingBottom: 8}}>{p.stampSub}</div> : null}
						</div>
					</div>
				) : null}
			</div>
		</RayCard>
	);
};

// RULE: a torn notebook note in a top corner - "RULE #1" + the rule in her handwriting. broken: a red X scribbles across
// and a BROKEN stamp lands (after `breakAt` frames, default 10).
const Rule: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	const right = p.side !== 'left';
	const b = p.broken ? (p.breakAt ?? 10) : 1e9;
	const x = interpolate(f, [b, b + 10], [0, 1], clamp);
	const slam = interpolate(f, [b + 8, b + 13, b + 16], [2.4, 0.92, 1], clamp);
	return (
		<div style={{position: 'absolute', ...corner({side: right ? 'right' : 'left'}, p.y ?? 50, 50), opacity: out,
			transform: `translateY(${interpolate(pop, [0, 1], [-420, 0])}px) rotate(${p.tilt ?? (right ? 3 : -3)}deg)`}}>
			<Paper w={p.w ?? 640} h={p.h ?? 250} style={{boxShadow: `9px 9px 0 ${INK}`}}>
				<div style={{position: 'absolute', left: 120, top: 14, fontFamily: 'Bangers', fontSize: 56, letterSpacing: 3, color: CREAM, background: RED, border: `5px solid ${INK}`, padding: '0 16px',
					transform: 'rotate(-3deg)'}}>{p.lead ?? 'RULE #1'}</div>
				<div style={{position: 'absolute', left: 120, right: 24, top: 96, fontFamily: 'Kaushan', fontSize: p.size ?? 50, lineHeight: 1.12, color: PEN}}>{p.text}</div>
				{f >= b ? <div style={{position: 'absolute', left: 120, right: 24, top: 92, height: (p.h ?? 250) - 110}}>
					<svg width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none" style={{overflow: 'visible'}}>
						<path d="M2,10 L98,90" stroke={RED} strokeWidth={9} vectorEffect="non-scaling-stroke" fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.min(1, x * 2)} style={{strokeWidth: 12}} />
						<path d="M98,8 L2,92" stroke={RED} fill="none" vectorEffect="non-scaling-stroke" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - Math.max(0, Math.min(1, x * 2 - 1))} style={{strokeWidth: 12}} />
					</svg>
				</div> : null}
			</Paper>
			{f >= b + 8 ? (
				<div style={{position: 'absolute', right: -24, bottom: -46, transform: `scale(${slam}) rotate(-12deg)`}}>
					<div style={{fontFamily: 'Bangers', fontSize: 70, letterSpacing: 4, color: CREAM, background: RED, border: OUTLINE, boxShadow: `6px 6px 0 ${INK}`, padding: '0 22px', lineHeight: 1.1, textAlign: 'center'}}>
						{p.stamp ?? 'BROKEN'}
						{p.stampSub ? <div style={{fontFamily: 'PoppinsBlack', fontSize: 24, letterSpacing: 1, color: CREAM, paddingBottom: 4}}>{p.stampSub}</div> : null}
					</div>
				</div>
			) : null}
		</div>
	);
};

// SHADES: "deal with it" pixel sunglasses that drop onto her eyes and stay on them, tilting with her head.
// keys: [[t, eye-centre x, eye-centre y, eye span (outer corners), roll deg], ...] per frame (engine/eye_track.py).
const Shades: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const t = f / fps;
	const k: number[][] = p.keys;
	const next = k.findIndex((r) => r[0] > t);
	const i = next < 0 ? k.length - 2 : Math.max(0, Math.min(k.length - 2, next - 1));
	const u = Math.max(0, Math.min(1, (t - k[i][0]) / Math.max(0.01, k[i + 1][0] - k[i][0])));
	const [x, y, span, ang] = [1, 2, 3, 4].map((j) => k[i][j] + (k[i + 1][j] - k[i][j]) * u);
	const w = span * (p.scale ?? 1.6);
	const px = w / 12;
	const dropF = p.drop ?? 14;
	const drop = interpolate(f, [0, dropF], [-y - px * 4, 0], {...clamp, easing: (z) => z * z});
	const land = f >= dropF ? Math.max(0, 1 - (f - dropF) / 5) : 0;
	const out = interpolate(f, [dur - 6, dur], [1, 0], clamp);
	const rows = ['111111111111', '011110011110', '001100001100'];
	const cap = spring({frame: f - dropF - 2, fps, config: {damping: 9, stiffness: 180}});
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{position: 'absolute', left: x - w / 2, top: y - px * 1.5 + drop, width: w, height: px * 3,
				transform: `rotate(${ang}deg) scaleY(${1 - land * 0.12})`, transformOrigin: '50% 50%'}}>
				{rows.map((r, ri) => r.split('').map((c, ci) => (c === '1' ? (
					<div key={`${ri}-${ci}`} style={{position: 'absolute', left: ci * px, top: ri * px, width: px + 0.6, height: px + 0.6,
						background: ri === 1 && (ci === 2 || ci === 8) ? 'white' : '#000'}} />
				) : null)))}
			</div>
			{p.text && f >= dropF + 2 ? (
				<div style={{position: 'absolute', right: 70, top: p.textY ?? 330, transform: `scale(${interpolate(cap, [0, 1], [0.2, 1])}) rotate(-4deg)`, transformOrigin: 'right center'}}>
					<div style={{fontFamily: 'Bangers', fontSize: p.size ?? 104, letterSpacing: 3, color: YELLOW, background: INK, border: `6px solid ${INK}`, boxShadow: `10px 10px 0 ${RED}`,
						padding: '4px 30px 0', lineHeight: 1, WebkitTextStroke: `3px ${INK}`, paintOrder: 'stroke fill'}}>{p.text}</div>
				</div>
			) : null}
		</AbsoluteFill>
	);
};

// SPLIT: labels for a side-by-side split (what she said | what she did): a comic caption box on top of each half
// and a jagged lightning divider down the middle
const Split: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, out} = useLife(dur);
	const a = spring({frame: f, fps, config: {damping: 12}});
	const b = spring({frame: f - 8, fps, config: {damping: 12}});
	const zig = Array.from({length: 13}, (_, i) => `${960 + (i % 2 ? 22 : -22)},${i * 90}`).join(' ');
	const box = (txt: string, sub: string, c: string, s: number, r: number, left: number) => (
		<div style={{position: 'absolute', left, top: 36, width: 860, display: 'flex', justifyContent: 'center', transform: `translateY(${interpolate(s, [0, 1], [-260, 0])}px) rotate(${r}deg)`}}>
			<div style={{background: c, ...dots('rgba(0,0,0,.14)', 12), border: OUTLINE, boxShadow: SHADOW, padding: '6px 30px 2px', textAlign: 'center'}}>
				<div style={{fontFamily: 'Bangers', fontSize: 66, letterSpacing: 3, lineHeight: 1, color: CREAM, WebkitTextStroke: `4px ${INK}`, paintOrder: 'stroke fill', textShadow: `4px 4px 0 ${INK}`}}>{txt}</div>
				{sub ? <div style={{fontFamily: 'PoppinsBlack', fontSize: 24, color: INK, paddingBottom: 4}}>{sub}</div> : null}
			</div>
		</div>
	);
	return (
		<AbsoluteFill style={{opacity: out}}>
			<svg width={1920} height={1080} style={{position: 'absolute'}}>
				<polyline points={zig} fill="none" stroke={INK} strokeWidth={26} strokeLinejoin="miter" />
				<polyline points={zig} fill="none" stroke={YELLOW} strokeWidth={12} strokeLinejoin="miter" />
			</svg>
			{box(p.left, p.leftSub, TEAL, a, -2, 50)}
			{box(p.right, p.rightSub, RED, b, 2, 1010)}
		</AbsoluteFill>
	);
};

// ================= meme pack (2026-12-09, Instagram cut): text-only meme formats drawn in code, no template images =================
// MEME: a white text-meme card ("NOBODY: / HER, AT 7 AM:"); lines fade up one by one at their `at` frame. The card keeps
// its full size from the start so nothing jumps as lines arrive.
const Meme: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, pop, out} = useLife(dur);
	const lines: {t: string; at?: number; big?: boolean; c?: string; size?: number}[] = p.lines ?? [];
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 50), opacity: out, width: p.w ?? 560, transform: `scale(${interpolate(pop, [0, 1], [0.5, 1])}) rotate(${p.tilt ?? 2}deg)`,
			transformOrigin: p.side === 'right' ? 'right top' : 'left top', background: 'white', border: OUTLINE, boxShadow: SHADOW, padding: '18px 28px 22px'}}>
			{p.head ? <div style={{display: 'inline-block', fontFamily: 'Bangers', fontSize: 36, letterSpacing: 2, color: CREAM, background: p.headC ?? RED, border: `4px solid ${INK}`,
				padding: '0 14px', marginBottom: 12, transform: 'rotate(-2deg)'}}>{p.head}</div> : null}
			{lines.map((l, i) => {
				const at = l.at ?? i * 12;
				const s = f >= at ? spring({frame: f - at, fps, config: {damping: 12, stiffness: 210}}) : 0;
				return (
					<div key={i} style={{fontFamily: l.big ? 'Bangers' : 'PoppinsBlack', fontSize: l.size ?? (l.big ? 66 : 38), letterSpacing: l.big ? 2 : 0, lineHeight: 1.12, color: l.c ?? INK,
						marginTop: i ? 8 : 0, opacity: s, transform: `translateY(${(1 - s) * 22}px)`}}>{l.t}</div>
				);
			})}
		</div>
	);
};

// HOOK: the opening dare, two or three big lines slammed in one after another on the right
const Hook: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, out} = useLife(dur);
	const lines: string[] = p.lines ?? [];
	return (
		<div style={{position: 'absolute', right: 56, top: p.y ?? 60, width: p.w ?? 620, opacity: out, display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 14}}>
			{lines.map((t, i) => {
				const at = i * (p.gap ?? 14);
				const slam = interpolate(f, [at, at + 5, at + 8], [2.2, 0.94, 1], clamp);
				const c = i === lines.length - 1 ? YELLOW : CREAM;
				return f >= at ? (
					<div key={i} style={{fontFamily: 'Bangers', fontSize: p.size ?? 74, letterSpacing: 3, lineHeight: 1, color: c, background: i === lines.length - 1 ? RED : INK, border: OUTLINE,
						boxShadow: `8px 8px 0 ${i === lines.length - 1 ? INK : RED}`, padding: '8px 22px 2px', textAlign: 'right', WebkitTextStroke: `3px ${INK}`, paintOrder: 'stroke fill',
						transform: `scale(${slam}) rotate(${i % 2 ? 2 : -2}deg)`, transformOrigin: 'right center'}}>{t}</div>
				) : null;
			})}
		</div>
	);
};

// COUNTER: a comic scoreboard; each row's number flips from `from` to `to` at frame `at` with a bump
const Counter: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, pop, out} = useLife(dur);
	const rows: {label: string; from: number | string; to: number | string; at?: number; c?: string}[] = p.rows ?? [];
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 50), opacity: out, width: p.w ?? 580, transform: `scale(${interpolate(pop, [0, 1], [0.4, 1])}) rotate(${p.tilt ?? -2}deg)`,
			transformOrigin: 'right top', background: CREAM, ...dots('rgba(0,0,0,.08)', 12), border: OUTLINE, boxShadow: SHADOW}}>
			<div style={{fontFamily: 'Bangers', fontSize: 40, letterSpacing: 2, color: YELLOW, background: INK, padding: '6px 20px 2px', textAlign: 'center'}}>{p.title}</div>
			{rows.map((r, i) => {
				const at = r.at ?? 10;
				const flipped = f >= at;
				const bump = flipped ? 1 + 0.45 * Math.max(0, 1 - spring({frame: f - at, fps, config: {damping: 8, stiffness: 220}})) + (f - at < 10 ? 0.25 * Math.sin(((f - at) / 10) * Math.PI) : 0) : 1;
				return (
					<div key={i} style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '10px 22px', borderTop: i ? `4px dashed rgba(20,20,20,.35)` : 'none'}}>
						<div style={{fontFamily: 'PoppinsBlack', fontSize: 28, lineHeight: 1.1, color: INK, width: 380}}>{r.label}</div>
						<div style={{fontFamily: 'Bangers', fontSize: 86, lineHeight: 1, minWidth: 110, textAlign: 'center', color: r.c ?? RED, background: 'white', border: `5px solid ${INK}`,
							boxShadow: `5px 5px 0 ${INK}`, padding: '6px 10px 0', transform: `scale(${bump}) rotate(${flipped ? 0 : -3}deg)`}}>{flipped ? r.to : r.from}</div>
					</div>
				);
			})}
		</div>
	);
};

// CREDITS: movie end-credit lines stacking up in a dark panel ("A FILM BY HER")
const Credits: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, pop, out} = useLife(dur);
	const lines: [string, string][] = p.lines ?? [];
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 50), opacity: out, width: p.w ?? 560, transform: `scale(${interpolate(pop, [0, 1], [0.5, 1])}) rotate(${p.tilt ?? 2}deg)`,
			transformOrigin: 'right top', background: INK, border: `6px solid ${YELLOW}`, boxShadow: `10px 10px 0 ${RED}`, padding: '16px 26px 20px', textAlign: 'center'}}>
			<div style={{fontFamily: 'Bangers', fontSize: 54, letterSpacing: 4, color: YELLOW, lineHeight: 1}}>{p.title ?? 'A FILM BY HER'}</div>
			<div style={{height: 4, background: YELLOW, margin: '10px 40px 8px'}} />
			{lines.map(([role, who], i) => {
				const at = 8 + i * (p.gap ?? 13);
				const s = f >= at ? spring({frame: f - at, fps, config: {damping: 13}}) : 0;
				const last = i === lines.length - 1;
				return (
					<div key={i} style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline', gap: 16, marginTop: 6, opacity: s, transform: `translateY(${(1 - s) * 26}px)`}}>
						<div style={{fontFamily: 'PoppinsB', fontSize: 26, letterSpacing: 2, color: 'rgba(246,235,208,.8)'}}>{role}</div>
						<div style={{fontFamily: 'Bangers', fontSize: last ? 46 : 42, letterSpacing: 2, color: last ? RED : CREAM, WebkitTextStroke: last ? `2px ${CREAM}` : undefined}}>{who}</div>
					</div>
				);
			})}
		</div>
	);
};

// DRAKE: the two-row "no / yes" meme layout over a full-screen insert whose left column holds her two faces (rows of
// 760x540, work/drake.mp4). Draws the right-hand text panels, a red X / teal tick, and hides row 2 until `at`.
const Drake: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, out} = useLife(dur);
	const at = p.at ?? 36;
	const r2 = f >= at ? spring({frame: f - at, fps, config: {damping: 13, stiffness: 160}}) : 0;
	const panel = (top: number, text: string, good: boolean, s: number) => (
		<div style={{position: 'absolute', left: 760, top, width: 1160, height: 540, background: good ? '#FFF6DA' : CREAM, ...dots('rgba(0,0,0,.06)', 14), display: 'flex', alignItems: 'center', gap: 30,
			padding: '0 60px', boxSizing: 'border-box', opacity: s}}>
			<div style={{flex: 1, fontFamily: 'Bangers', fontSize: p.size ?? 84, letterSpacing: 2, lineHeight: 1.05, color: INK, transform: `translateX(${(1 - s) * 60}px)`}}>{text}</div>
			<div style={{flex: 'none'}}>{good ? <MarkTick s={170} t={Math.min(1, (f - at - 4) / 10)} /> : <MarkX s={160} t={Math.min(1, f / 12)} />}</div>
		</div>
	);
	return (
		<AbsoluteFill style={{opacity: out}}>
			{panel(0, p.no, false, 1)}
			{f < at ? <div style={{position: 'absolute', left: 0, top: 540, width: 1920, height: 540, background: CREAM}} /> : null}
			{panel(540, p.yes, true, r2)}
			<div style={{position: 'absolute', left: 0, right: 0, top: 534, height: 12, background: INK}} />
			<div style={{position: 'absolute', left: 754, top: 0, bottom: 0, width: 12, background: INK}} />
			<div style={{position: 'absolute', inset: 0, border: `12px solid ${INK}`}} />
		</AbsoluteFill>
	);
};

// CALC: the "calculating" meme - equations drift and flicker around her head (positions chosen off her face)
const Calc: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, out} = useLife(dur);
	const items: {t: string; x: number; y: number; at?: number; r?: number; size?: number}[] = p.items ?? [];
	return (
		<AbsoluteFill style={{opacity: out}}>
			{items.map((it, i) => {
				const at = it.at ?? i * 5;
				const o = interpolate(f, [at, at + 6], [0, 1], clamp) * (0.82 + 0.18 * Math.sin((f + i * 7) / 4));
				return (
					<div key={i} style={{position: 'absolute', left: it.x + Math.sin((f + i * 11) / 14) * 14, top: it.y + Math.cos((f + i * 5) / 17) * 10, opacity: o,
						fontFamily: 'PoppinsBlack', fontSize: it.size ?? 46, color: 'white', WebkitTextStroke: `7px ${INK}`, paintOrder: 'stroke fill', whiteSpace: 'nowrap',
						transform: `rotate(${it.r ?? 0}deg) scale(${interpolate(f, [at, at + 6], [0.6, 1], clamp)})`}}>{it.t}</div>
				);
			})}
		</AbsoluteFill>
	);
};

// REPLAY: sports-style instant-replay bug in a top corner, a blinking red dot and a speed tag; optional red circle
const Replay: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	const ring = interpolate(f, [p.ringAt ?? 10, (p.ringAt ?? 10) + 10], [0, 1], clamp);
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{position: 'absolute', ...corner(p, p.y ?? 44), transform: `scale(${interpolate(pop, [0, 1], [0.4, 1])}) rotate(-2deg)`, transformOrigin: 'right top', display: 'flex', alignItems: 'center',
				background: INK, border: `6px solid ${YELLOW}`, boxShadow: `9px 9px 0 ${RED}`, padding: '6px 26px 0'}}>
				<div style={{width: 34, height: 34, borderRadius: 17, background: RED, marginRight: 18, marginBottom: 6, opacity: Math.floor(f / 8) % 2 ? 0.25 : 1}} />
				<div style={{fontFamily: 'Bangers', fontSize: 88, letterSpacing: 5, color: CREAM, lineHeight: 1}}>{p.text ?? 'INSTANT REPLAY'}</div>
				<div style={{fontFamily: 'Bangers', fontSize: 46, color: INK, background: YELLOW, marginLeft: 20, marginBottom: 8, padding: '0 12px'}}>{p.tag ?? '0.5x'}</div>
			</div>
			{p.cx != null ? (
				<svg width={1920} height={1080} style={{position: 'absolute'}}>
					<ellipse cx={p.cx} cy={p.cy} rx={p.rx ?? 230} ry={p.ry ?? 150} fill="none" stroke={RED} strokeWidth={14} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ring}
						transform={`rotate(-8 ${p.cx} ${p.cy})`} />
				</svg>
			) : null}
		</AbsoluteFill>
	);
};

// RIP: a cartoon tombstone sliding up in a corner ("R.I.P. RULE #2")
const Rip: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, out} = useLife(dur);
	const up = spring({frame: f, fps, config: {damping: 14, stiffness: 120}});
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 90, 90), opacity: out, transform: `translateY(${interpolate(up, [0, 1], [700, 0])}px) rotate(${Math.sin(f / 10) * 1.5}deg)`}}>
			<div style={{width: p.w ?? 460, height: p.h ?? 560, background: '#B9B9B4', ...dots('rgba(0,0,0,.12)', 12), border: OUTLINE, boxShadow: SHADOW, borderRadius: '230px 230px 14px 14px',
				display: 'flex', flexDirection: 'column', alignItems: 'center', paddingTop: 80, boxSizing: 'border-box', textAlign: 'center'}}>
				<div style={{fontFamily: 'Bangers', fontSize: 110, letterSpacing: 6, color: INK, lineHeight: 1}}>R.I.P.</div>
				<div style={{fontFamily: 'Bangers', fontSize: 64, letterSpacing: 3, color: RED, WebkitTextStroke: `2px ${INK}`, lineHeight: 1.1, marginTop: 10}}>{p.title}</div>
				<div style={{fontFamily: 'Kaushan', fontSize: 40, color: INK, marginTop: 14, padding: '0 30px', lineHeight: 1.15}}>{p.text}</div>
				<div style={{fontFamily: 'PoppinsBlack', fontSize: 26, color: '#333', marginTop: 18}}>{p.sub}</div>
			</div>
		</div>
	);
};

// ================= spy pack (2026-12-09, morning routine "The Secret Mission": dad's phone, juice, murukku) =================
const MANILA = '#E9C77B';
// DOSSIER: full-screen card - a manila case file on a dark ray background. Title, typed rows (label: value) that type in
// one by one, optional marks per row (x / tick + note), then a rubber stamp slams on ("TOP SECRET", "MISSION COMPLETE").
const Dossier: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const page = spring({frame: f, fps, config: {damping: 13, stiffness: 120}});
	const rows: {k: string; v: string; mark?: string; note?: string}[] = p.rows ?? [];
	const rowAt = (i: number) => 8 + i * (p.gap ?? 8);
	const markAt = (i: number) => (p.markAt ?? 999) + i * 12;
	const stampAt = p.stampAt ?? rowAt(rows.length) + 4;
	const slam = interpolate(f, [stampAt, stampAt + 5, stampAt + 8], [2.6, 0.92, 1], clamp);
	const shake = f > stampAt + 4 && f < stampAt + 12 ? Math.sin(f * 3.1) * (stampAt + 12 - f) * 1.2 : 0;
	const W = 1240, H = 120 + 150 + rows.length * 112 + 40;
	return (
		<RayCard p={p} dur={dur} bg={p.bg ?? '#1F2A36'} ray="rgba(255,210,63,.08)">
			<div style={{position: 'absolute', left: (1920 - W) / 2, top: (1080 - H) / 2 + 20, transform: `translate(${shake}px, ${interpolate(page, [0, 1], [900, 0])}px) rotate(${p.tilt ?? 2}deg)`}}>
				{/* folder tab */}
				<div style={{position: 'absolute', left: 60, top: -58, width: 380, height: 70, background: MANILA, border: OUTLINE, borderBottom: 'none', borderRadius: '18px 18px 0 0',
					fontFamily: 'PoppinsBlack', fontSize: 28, letterSpacing: 3, color: 'rgba(20,20,20,.7)', display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{p.tab ?? 'CASE FILE #007'}</div>
				<div style={{position: 'relative', width: W, height: H, background: MANILA, ...dots('rgba(120,80,20,.10)', 14), border: OUTLINE, boxShadow: SHADOW, boxSizing: 'border-box', padding: '34px 60px'}}>
					<div style={{fontFamily: 'Bangers', fontSize: p.size ?? 104, letterSpacing: 4, lineHeight: 1, color: p.ink ?? RED, WebkitTextStroke: `5px ${INK}`, paintOrder: 'stroke fill', textShadow: `6px 6px 0 ${INK}`}}>{p.title}</div>
					{p.by ? <div style={{fontFamily: 'Kaushan', fontSize: 42, color: PEN, marginTop: 6, transform: 'rotate(-1.5deg)', opacity: interpolate(f, [5, 11], [0, 1], clamp)}}>{p.by}</div> : null}
					<div style={{height: 5, background: INK, margin: '18px 0 8px', opacity: .8}} />
					{rows.map((r, i) => {
						const at = rowAt(i);
						const chars = Math.max(0, Math.floor((f - at) * 1.6));
						const m = interpolate(f, [markAt(i), markAt(i) + 10], [0, 1], clamp);
						return f >= at ? (
							<div key={i} style={{position: 'relative', display: 'flex', alignItems: 'baseline', gap: 22, height: 112, borderBottom: `3px dashed rgba(20,20,20,.3)`}}>
								<div style={{fontFamily: 'PoppinsBlack', fontSize: 34, letterSpacing: 3, color: 'rgba(20,20,20,.62)', width: 300, paddingTop: 30}}>{r.k}</div>
								<div style={{fontFamily: '"Courier New", monospace', fontWeight: 900, fontSize: p.vsize ?? 50, color: INK, whiteSpace: 'nowrap', paddingTop: 24}}>{r.v.slice(0, chars)}</div>
								{r.mark && f >= markAt(i) ? (
									<div style={{position: 'absolute', right: -10, top: -6, display: 'flex', alignItems: 'center', gap: 12}}>
										{r.note ? <div style={{fontFamily: 'Bangers', fontSize: 46, letterSpacing: 2, color: r.mark === 'x' ? RED : TEAL, opacity: m, transform: 'rotate(-6deg)',
											WebkitTextStroke: `1.5px ${INK}`}}>{r.note}</div> : null}
										{r.mark === 'x' ? <MarkX s={110} t={m} /> : <MarkTick s={110} t={m} />}
									</div>
								) : null}
							</div>
						) : null;
					})}
				</div>
				{p.stamp && f >= stampAt ? (
					<div style={{position: 'absolute', right: p.stampRight ?? -70, bottom: p.stampBottom ?? -40, transform: `scale(${slam}) rotate(${p.stampTilt ?? -10}deg)`, opacity: interpolate(f, [stampAt, stampAt + 3], [0, 1], clamp)}}>
						<div style={{border: `9px solid ${p.stampInk ?? RED}`, outline: `4px solid ${p.stampInk ?? RED}`, outlineOffset: 7, borderRadius: 12, padding: '6px 30px 0', background: 'rgba(255,253,244,.9)',
							fontFamily: 'Bangers', fontSize: p.stampSize ?? 100, letterSpacing: 6, color: p.stampInk ?? RED, lineHeight: 1, textAlign: 'center',
							WebkitMaskImage: 'radial-gradient(circle at 35% 45%, black 58%, rgba(0,0,0,.8) 60%, black 74%)'}}>
							{p.stamp}
							{p.stampSub ? <div style={{fontFamily: 'PoppinsBlack', fontSize: 26, letterSpacing: 2, paddingBottom: 8}}>{p.stampSub}</div> : null}
						</div>
					</div>
				) : null}
			</div>
		</RayCard>
	);
};

// HUD: spy-camera overlay - corner brackets round the frame, a blinking REC dot + label top-left, and a countdown box
// ("DAD WAKES UP IN 04:12") that counts down from `from` seconds at 1x (or jumps to `to` at `jumpAt`).
const mmss = (s: number) => `${String(Math.floor(Math.max(0, s) / 60)).padStart(2, '0')}:${String(Math.floor(Math.max(0, s) % 60)).padStart(2, '0')}`;
const Hud: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, out} = useLife(dur);
	const inn = interpolate(f, [0, 6], [0, 1], clamp);
	const L = 90, T = 10;
	const br = (x: number, y: number, sx: number, sy: number) => (
		<path d={`M${x},${y + sy * L} L${x},${y} L${x + sx * L},${y}`} fill="none" stroke="white" strokeWidth={T} strokeLinecap="square" style={{filter: 'drop-shadow(3px 3px 0 rgba(0,0,0,.6))'}} />
	);
	const jump = p.jumpAt != null && f >= p.jumpAt;
	const secs = jump ? (p.to ?? 0) - (f - p.jumpAt) / fps * (p.rate ?? 1) : (p.from ?? 300) - (f / fps) * (p.rate ?? 1);
	const warn = secs <= (p.warn ?? 10);
	const bump = jump ? interpolate(f - p.jumpAt, [0, 4, 8], [1.5, 0.95, 1], clamp) : 1;
	return (
		<AbsoluteFill style={{opacity: out * inn}}>
			{p.frame !== false ? (
				<svg width={1920} height={1080} style={{position: 'absolute'}}>
					{br(40, 40, 1, 1)}{br(1880, 40, -1, 1)}{br(40, 1040, 1, -1)}{br(1880, 1040, -1, -1)}
				</svg>
			) : null}
			<div style={{position: 'absolute', left: 74, top: 66, display: 'flex', alignItems: 'center', gap: 14, fontFamily: 'Bangers', fontSize: 50, letterSpacing: 4, color: 'white',
				textShadow: '3px 3px 0 rgba(0,0,0,.7)'}}>
				<div style={{width: 30, height: 30, borderRadius: 15, background: RED, border: '3px solid white', opacity: Math.floor(f / 10) % 2 ? 0.2 : 1}} />
				{p.label ?? 'AGENT CAM'}
			</div>
			{p.timer !== false ? (
				<div style={{position: 'absolute', ...corner({side: p.side ?? 'right'}, p.y ?? 56, 70), transform: `scale(${interpolate(f, [0, 8], [0.5, 1], clamp) * bump}) rotate(2deg)`, transformOrigin: 'right top',
					background: INK, border: `6px solid ${warn ? RED : YELLOW}`, boxShadow: `8px 8px 0 ${warn ? YELLOW : RED}`, padding: '6px 24px 4px', textAlign: 'center'}}>
					<div style={{fontFamily: 'PoppinsBlack', fontSize: 26, letterSpacing: 3, color: CREAM}}>{p.title ?? 'DAD WAKES UP IN'}</div>
					<div style={{fontFamily: '"Courier New", monospace', fontWeight: 900, fontSize: 84, lineHeight: 1, color: warn && Math.floor(f / 6) % 2 ? RED : YELLOW}}>{p.text ?? mmss(secs)}</div>
				</div>
			) : null}
		</AbsoluteFill>
	);
};

// ALERT: "BUSTED!" - the frame edge flashes red like a siren, and a big tilted banner slams in at the top
const Alert: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, out} = useLife(dur);
	const flash = Math.floor(f / 4) % 2 === 0;
	const slam = interpolate(f, [2, 7, 10], [2.8, 0.92, 1], clamp);
	const shake = f > 6 && f < 18 ? Math.sin(f * 2.7) * (18 - f) * 1.6 : 0;
	return (
		<AbsoluteFill style={{opacity: out}}>
			<AbsoluteFill style={{boxShadow: `inset 0 0 0 ${flash ? 26 : 14}px ${flash ? RED : 'rgba(224,65,47,.5)'}`}} />
			{f >= 2 ? (
				<div style={{position: 'absolute', ...corner(p, p.y ?? 60, 70), transform: `translateX(${shake}px) scale(${slam}) rotate(${p.tilt ?? -5}deg)`, transformOrigin: p.side === 'right' ? 'right top' : 'left top', textAlign: 'center'}}>
					<div style={{fontFamily: 'Bangers', fontSize: p.size ?? 170, letterSpacing: 6, lineHeight: 0.95, color: CREAM, background: RED, border: `8px solid ${INK}`, boxShadow: `12px 12px 0 ${INK}`,
						padding: '10px 40px 0', WebkitTextStroke: `5px ${INK}`, paintOrder: 'stroke fill'}}>{p.text ?? 'BUSTED!'}</div>
					{p.sub ? <div style={{display: 'inline-block', marginTop: 16, fontFamily: 'PoppinsBlack', fontSize: 34, color: INK, background: YELLOW, border: `5px solid ${INK}`, padding: '4px 18px',
						opacity: interpolate(f, [10, 16], [0, 1], clamp)}}>{p.sub}</div> : null}
				</div>
			) : null}
		</AbsoluteFill>
	);
};

// LOADBAR: a computer dialog with a progress bar ("SENDING JUICE TO VIEWERS..."); stalls at `stall`% then at frame `failAt`
// turns into an error box ("ERROR: JUICE CANNOT BE SENT").
const Loadbar: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, fps, pop, out} = useLife(dur);
	const failAt = p.failAt ?? 40;
	const fail = f >= failAt;
	const pct = Math.min(p.stall ?? 99, interpolate(f, [4, failAt - 8], [0, p.stall ?? 99], clamp));
	const shake = fail && f < failAt + 10 ? Math.sin(f * 3) * (failAt + 10 - f) * 1.5 : 0;
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 60), opacity: out, width: p.w ?? 640, transform: `translateX(${shake}px) scale(${interpolate(pop, [0, 1], [0.4, 1])}) rotate(${p.tilt ?? -2}deg)`,
			transformOrigin: p.side === 'right' ? 'right top' : 'left top', background: CREAM, border: OUTLINE, boxShadow: SHADOW}}>
			<div style={{display: 'flex', alignItems: 'center', justifyContent: 'space-between', background: fail ? RED : TEAL, borderBottom: `6px solid ${INK}`, padding: '4px 16px 0'}}>
				<div style={{fontFamily: 'Bangers', fontSize: 38, letterSpacing: 2, color: CREAM, WebkitTextStroke: `2px ${INK}`, paintOrder: 'stroke fill'}}>{fail ? (p.errTitle ?? 'ERROR') : (p.title ?? 'PLEASE WAIT')}</div>
				<div style={{width: 34, height: 34, background: CREAM, border: `4px solid ${INK}`, fontFamily: 'PoppinsBlack', fontSize: 22, lineHeight: '28px', textAlign: 'center'}}>x</div>
			</div>
			<div style={{padding: '18px 26px 24px'}}>
				<div style={{fontFamily: 'PoppinsBlack', fontSize: 36, lineHeight: 1.15, color: INK}}>{fail ? p.err : p.text}</div>
				{fail ? (
					p.errSub ? <div style={{fontFamily: 'PoppinsB', fontSize: 28, color: '#444', marginTop: 8}}>{p.errSub}</div> : null
				) : (
					<div style={{marginTop: 16, height: 50, border: `5px solid ${INK}`, background: 'white', position: 'relative'}}>
						<div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${pct}%`, background: `repeating-linear-gradient(-45deg, ${YELLOW} 0 18px, ${ORANGE} 18px 36px)`,
							backgroundPositionX: `${f * 2}px`}} />
						<div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Bangers', fontSize: 34, color: INK}}>{Math.round(pct)}%</div>
					</div>
				)}
			</div>
		</div>
	);
};

// ================= little-director pack (2026-12-09, "her first film on dad's phone") =================
// CLAPPER: a film clapperboard. Full screen (title card): the striped arm is open, then snaps shut at `snapAt` with a
// shake; chalk rows on the slate. small: a smaller board in a top corner that snaps on `text` ("CUT!").
const Clapper: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const snapAt = p.snapAt ?? 18;
	const arm = f < snapAt ? interpolate(f, [0, snapAt - 4, snapAt], [-28, -30, 0], clamp) : 0;
	const shake = f >= snapAt && f < snapAt + 10 ? Math.sin(f * 3.3) * (snapAt + 10 - f) * 1.4 : 0;
	const rise = spring({frame: f, fps, config: {damping: 13, stiffness: 130}});
	const W = p.small ? 560 : 1120;
	const stripes = `repeating-linear-gradient(-55deg, ${INK} 0 ${W / 14}px, white ${W / 14}px ${W / 7}px)`;
	const rows: [string, string][] = p.rows ?? [];
	const board = (
		<div style={{position: 'relative', width: W, transform: `translate(${shake}px, 0)`}}>
			<div style={{height: W * 0.12, background: stripes, border: OUTLINE, transformOrigin: '0% 100%', transform: `rotate(${arm}deg)`, boxShadow: `6px 6px 0 ${INK}`}} />
			<div style={{height: W * 0.08, background: stripes, border: OUTLINE, borderTop: 'none', backgroundPositionX: `${W / 28}px`}} />
			<div style={{background: '#232323', border: OUTLINE, borderTop: 'none', boxShadow: SHADOW, padding: p.small ? '18px 26px' : '26px 46px 30px'}}>
				{p.text ? (
					<div style={{fontFamily: 'Bangers', fontSize: p.size ?? 120, letterSpacing: 6, color: YELLOW, textAlign: 'center', lineHeight: 1, WebkitTextStroke: `3px ${INK}`, paintOrder: 'stroke fill'}}>{p.text}</div>
				) : null}
				{p.title ? <div style={{fontFamily: 'Bangers', fontSize: 110, letterSpacing: 5, color: YELLOW, lineHeight: 1, textAlign: 'center', marginBottom: 14}}>{p.title}</div> : null}
				{rows.map(([k, v], i) => (
					<div key={i} style={{display: 'flex', alignItems: 'baseline', gap: 26, borderTop: '3px solid rgba(255,255,255,.35)', padding: '10px 0 4px',
						opacity: interpolate(f, [6 + i * 4, 12 + i * 4], [0, 1], clamp)}}>
						<div style={{fontFamily: 'PoppinsBlack', fontSize: 30, letterSpacing: 3, color: 'rgba(255,255,255,.6)', width: 270}}>{k}</div>
						<div style={{fontFamily: 'Kaushan', fontSize: 58, color: 'white', lineHeight: 1.1}}>{v}</div>
					</div>
				))}
			</div>
		</div>
	);
	if (p.small) {
		const out = interpolate(f, [dur - 6, dur], [1, 0], clamp);
		return <div style={{position: 'absolute', ...corner(p, p.y ?? 60, 70), opacity: out, transform: `scale(${interpolate(rise, [0, 1], [0.3, 1])}) rotate(${p.tilt ?? 4}deg)`, transformOrigin: 'right top'}}>{board}</div>;
	}
	return (
		<RayCard p={p} dur={dur} bg={p.bg ?? YELLOW} ray="rgba(232,116,44,.28)">
			<div style={{position: 'absolute', left: (1920 - W) / 2, top: 150, transform: `translateY(${interpolate(rise, [0, 1], [800, 0])}px) rotate(-2deg)`}}>{board}</div>
		</RayCard>
	);
};

// STORY: warm handwritten lines that appear one by one beside her (the ending), white with a soft dark shadow
const Story: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const out = interpolate(f, [dur - 10, dur], [1, 0], clamp);
	const lines: {t: string; at: number; big?: boolean}[] = p.lines ?? [];
	return (
		<div style={{position: 'absolute', ...corner(p, p.y ?? 120, 90), width: p.w ?? 760, opacity: out, textAlign: p.side === 'right' ? 'right' : 'left'}}>
			{lines.map((l, i) => {
				const o = interpolate(f, [l.at, l.at + 12], [0, 1], clamp);
				return (
					<div key={i} style={{fontFamily: l.big ? 'Bangers' : 'Kaushan', fontSize: l.big ? 96 : 70, letterSpacing: l.big ? 3 : 0, lineHeight: 1.15, marginBottom: 18,
						color: l.big ? YELLOW : 'white', opacity: o, transform: `translateY(${(1 - o) * 20}px)`,
						textShadow: '0 4px 18px rgba(0,0,0,.65), 3px 3px 0 rgba(0,0,0,.5)', WebkitTextStroke: l.big ? `3px ${INK}` : undefined, paintOrder: 'stroke fill'}}>{l.t}</div>
				);
			})}
		</div>
	);
};

// LETTER: full-screen notebook page on a soft cream card: a handwritten note, the last line big in red marker
const Letter: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const page = spring({frame: f, fps, config: {damping: 15, stiffness: 110}});
	const lines: {t: string; at?: number; big?: boolean}[] = p.lines ?? [];
	return (
		<RayCard p={p} dur={dur} bg={p.bg ?? CREAM} ray="rgba(242,141,178,.18)">
			<div style={{position: 'absolute', left: 260, top: (1080 - (p.h ?? 560)) / 2, transform: `translateY(${interpolate(page, [0, 1], [700, 0])}px) rotate(${p.tilt ?? -1.5}deg)`}}>
				<Paper w={1400} h={p.h ?? 560}>
					<div style={{position: 'absolute', left: 140, right: 60, top: 60}}>
						{lines.map((l, i) => {
							const at = l.at ?? 8 + i * 16;
							const w = interpolate(f, [at, at + 14], [0, 1], clamp);
							return (
								<div key={i} style={{fontFamily: l.big ? 'Bangers' : 'Kaushan', fontSize: l.big ? 104 : 66, letterSpacing: l.big ? 3 : 0, lineHeight: l.big ? 1.05 : 1.3,
									color: l.big ? RED : PEN, marginTop: l.big ? 26 : 0, clipPath: `inset(0 ${100 - w * 100}% 0 0)`, WebkitTextStroke: l.big ? `3px ${INK}` : undefined,
									paintOrder: 'stroke fill', textShadow: l.big ? `5px 5px 0 ${INK}` : undefined}}>{l.t}</div>
							);
						})}
					</div>
				</Paper>
			</div>
		</RayCard>
	);
};

const KINDS: Record<string, React.FC<{p: any; dur: number}>> = {clapper: Clapper, story: Story, letter: Letter, dossier: Dossier, hud: Hud, alert: Alert, loadbar: Loadbar, drake: Drake, calc: Calc, replay: Replay, rip: Rip, meme: Meme, hook: Hook, counter: Counter, credits: Credits, burst: Burst, chapter: Chapter, meanwhile: Meanwhile, bubble: Bubble, char: Char, title: Title, sendoff: Title,
	later: Later, badge: Badge, end: End, note: Note,
	mood: Mood, react: React_, stamp: Stamp, thought: Thought, versus: Versus, meter: Meter, arrow: Arrow, polaroid: Polaroid, halftone: Halftone,
	rulebook: Rulebook, rule: Rule, shades: Shades, split: Split};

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
