import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';

// "Viewfinder": a perspective-and-awareness Reel. Aravindh asks, Arun (a wedding photographer) answers: take creative
// risks, never life risks. Calm, respectful camera language instead of loud graphics: viewfinder corners, amber focus
// brackets that snap onto key words, focus pulls (soft -> sharp) for each realisation, a shutter-blade transition between
// chapters, cream "print" cards with Playfair Display headlines and IBM Plex Mono camera labels.
// The take is landscape 4K: frames arrive as 3200x1800 JPGs and every shot crops itself here, either one speaker in 9:16
// (layout 'single', centred on cx/cy) or both stacked (layout 'split': a = top, b = bottom). Data from engine/reel5_build.py.
export const FPS = 30;
export const SW = 3200;
export const SH = 1800;
export const CHAR = '#141414';
export const CREAM = '#F4EFE6';
export const AMBER = '#F2A93B';
export const ACCENT = '#C4601A'; // amber dark enough to read on cream
export const MUTED = '#6E6862';
export const RED = '#D93B3B';
export const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ease = (x: number) => 1 - Math.pow(1 - Math.min(Math.max(x, 0), 1), 3);
export const pad = (n: number) => String(n).padStart(5, '0');
export const sp = (f: number, cfg = {damping: 14, stiffness: 220, mass: 0.6}) => spring({frame: f, fps: FPS, config: cfg});

const fonts: [string, string, FontFaceDescriptors?][] = [
	['Serif', 'fonts/PlayfairDisplay-Variable.ttf', {weight: '400 900'}],
	['Serif', 'fonts/PlayfairDisplay-Italic-Variable.ttf', {weight: '400 900', style: 'italic'}],
	['Mono', 'fonts/IBMPlexMono-Medium.ttf', {weight: '500'}],
	['Mono', 'fonts/IBMPlexMono-Regular.ttf', {weight: '400'}],
	['Poppins', 'fonts/Poppins-Bold.ttf', {weight: '700'}],
];
export const useFonts = () => {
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
export const measure = (text: string, font: string) => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = font;
	return ctx.measureText(text).width;
};
// font size that fits `text` in `width`, capped at `max`; `font` is a CSS font shorthand without the size, e.g. '900 Serif'
export const fit = (text: string, font: string, max: number, width: number) => {
	const [w, ...fam] = font.split(' ');
	return Math.min(max, (width / measure(text, `${w} 100px ${fam.join(' ')}`)) * 100);
};

export type Data = {total: number; frames: number; face: number; seq: string; shots: any[]; scenes: any[]; overlays: any[]; subs: any[]};
export const frameSrc = (seq: string, f: number, face: number) => staticFile(`seq/${seq}/${pad(Math.max(0, Math.min(Math.round(f), face - 1)))}.jpg`);

// ---------- the picture: a window onto the landscape frame -------------------------------------------------
// shows the frame scaled so its height fills h*zoom, placed so the face point (cx, cy) lands at (w/2, h*fy), kept covering
export const Window: React.FC<{src: string; w: number; h: number; cx: number; cy: number; zoom: number; fy?: number; blur?: number}> = ({src, w, h, cx, cy, zoom, fy = 0.4, blur = 0}) => {
	const s = (h / SH) * zoom;
	const W = SW * s;
	const H = SH * s;
	const left = Math.min(0, Math.max(w - W, w / 2 - cx * W));
	const top = Math.min(0, Math.max(h - H, h * fy - cy * H));
	return (
		<div style={{position: 'absolute', inset: 0, overflow: 'hidden', width: w, height: h}}>
			<Img src={src} style={{position: 'absolute', left, top, width: W, height: H, filter: blur > 0.05 ? `blur(${blur}px)` : undefined}} />
		</div>
	);
};

// ---------- camera furniture -----------------------------------------------------------------------------
export const Bracket: React.FC<{x: number; y: number; w: number; h: number; arm?: number; c?: string; th?: number}> = ({x, y, w, h, arm = 34, c = AMBER, th = 5}) => {
	const L = (l: number, t: number, bl: boolean, bt: boolean) => (
		<div style={{position: 'absolute', left: l, top: t, width: arm, height: arm, borderColor: c, borderStyle: 'solid', borderWidth: 0,
			[bt ? 'borderTopWidth' : 'borderBottomWidth']: th, [bl ? 'borderLeftWidth' : 'borderRightWidth']: th} as React.CSSProperties} />
	);
	return (
		<div style={{position: 'absolute', left: x, top: y, width: w, height: h, pointerEvents: 'none'}}>
			{L(0, 0, true, true)}
			{L(w - arm, 0, false, true)}
			{L(0, h - arm, true, false)}
			{L(w - arm, h - arm, false, false)}
		</div>
	);
};
// the four viewfinder corners that sit over the whole Reel, very light
const Corners: React.FC = () => <Bracket x={42} y={150} w={996} h={1560} arm={70} c="rgba(255,255,255,0.75)" th={4} />;

// shutter: two charcoal blades meet in the middle and part again around a chapter cut
export const Shutter: React.FC<{f: number}> = ({f}) => {
	const k = f < 0 ? interpolate(f, [-4, 0], [0, 1], clamp) : interpolate(f, [0, 6], [1, 0], {...clamp, easing: (x) => x * x});
	const h = 960 * ease(k);
	return (
		<>
			<div style={{position: 'absolute', left: 0, right: 0, top: 0, height: h, background: CHAR, borderBottom: k > 0.05 ? `3px solid ${AMBER}` : undefined}} />
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: h, background: CHAR, borderTop: k > 0.05 ? `3px solid ${AMBER}` : undefined}} />
		</>
	);
};

// ---------- cards ---------------------------------------------------------------------------------------
// a cream print that develops into focus (blur -> sharp) and lifts away at its end
export const develop = (t: number, start: number, end: number) => {
	const f = (t - start) * FPS;
	const inK = ease(f / 11);
	const outK = interpolate((end - t) * FPS, [0, 7], [0, 1], clamp);
	return {inK, outK, style: {opacity: Math.min(inK * 1.4, outK), filter: `blur(${(1 - inK) * 9}px)`, transform: `translateY(${(1 - inK) * 26 - (1 - outK) * 24}px)`}};
};
const cardLeft = (o: any, w: number) => (o.side === 'left' ? 60 : o.side === 'right' ? 1080 - 60 - w : 540 - w / 2);
export const Card: React.FC<{o: any; t: number; w?: number; children: React.ReactNode; brackets?: number}> = ({o, t, w = 920, children, brackets}) => {
	const d = develop(o.instant ? o.start - 1 : t, o.instant ? o.start - 1 : o.start, o.end);
	if (o.instant) d.style = {...develop(t + 1, o.start, o.end).style, opacity: interpolate((o.end - t) * FPS, [0, 7], [0, 1], clamp), filter: 'none', transform: 'none'};
	const bf = brackets !== undefined ? (t - brackets) * FPS : -1;
	const bk = bf >= 0 ? sp(bf, {damping: 12, stiffness: 260, mass: 0.5}) : 0;
	return (
		<div style={{position: 'absolute', left: cardLeft(o, w), top: o.y ?? 210, width: w, ...d.style}}>
			<div style={{background: CREAM, borderRadius: 4, padding: '26px 36px 30px', boxShadow: '0 22px 48px rgba(0,0,0,.30)', position: 'relative'}}>{children}</div>
			{bf >= 0 ? (
				<div style={{position: 'absolute', inset: 0, transform: `scale(${interpolate(bk, [0, 1], [1.22, 1])})`, opacity: Math.min(1, bk * 2)}}>
					<Bracket x={-16} y={-16} w={w + 32} h={9999} arm={40} />
				</div>
			) : null}
		</div>
	);
};
// a line that pulls into focus at its own time
export const Pull: React.FC<{t: number; at: number; children: React.ReactNode; style?: React.CSSProperties}> = ({t, at, children, style}) => {
	const k = ease((t - at) * FPS / 9);
	return <div style={{opacity: k, filter: `blur(${(1 - k) * 7}px)`, transform: `translateY(${(1 - k) * 10}px)`, ...style}}>{children}</div>;
};
export const Kicker: React.FC<{text: string; c?: string}> = ({text, c = MUTED}) => (
	<div style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 30, letterSpacing: 3, color: c, textTransform: 'uppercase', marginBottom: 10}}>{text}</div>
);

// head: a kicker and serif lines [text, at, look]; looks: big (default), accent, mid, italic, strike (struck through at strikeAt)
const LOOKS: Record<string, [string, number, string]> = {
	big: ['900 Serif', 92, CHAR],
	accent: ['900 Serif', 92, ACCENT],
	mid: ['800 Serif', 62, CHAR],
	italic: ['italic 500 Serif', 48, MUTED],
};
export const Head: React.FC<{o: any; t: number}> = ({o, t}) => {
	const w = o.w ?? 920;
	const inner = w - 72;
	// the brackets snap onto the card when its last line lands
	const lastAt = Math.max(...o.lines.map((l: any) => l[1]));
	return (
		<Card o={o} t={t} w={w} brackets={o.brackets === false ? undefined : lastAt + 0.1}>
			{o.kicker ? <Pull t={t} at={o.start}><Kicker text={o.kicker} /></Pull> : null}
			{o.lines.map(([text, at, look = 'big']: [string, number, string], i: number) => {
				const [font, max, c] = LOOKS[look] ?? LOOKS.big;
				const size = fit(text, font, max, inner);
				const [wt, ...fam] = font.split(' ');
				const italic = font.startsWith('italic');
				return (
					<Pull key={i} t={t} at={at}>
						<div style={{fontFamily: 'Serif', fontStyle: italic ? 'italic' : 'normal', fontWeight: Number(italic ? font.split(' ')[1] : wt), fontSize: size, lineHeight: 1.08, color: c, whiteSpace: 'nowrap', textAlign: o.align ?? 'left'}}>
							{text}
						</div>
					</Pull>
				);
			})}
		</Card>
	);
};

// count: the cold-open counter, 1000 PHOTOS ticking down to 1 LIFE
export const Count: React.FC<{o: any; t: number}> = ({o, t}) => {
	const k = interpolate(t, [o.countAt, o.countAt + (o.countDur ?? 1.1)], [0, 1], {...clamp, easing: (x) => x * x * (3 - 2 * x)});
	const n = Math.max(1, Math.round(o.from - (o.from - 1) * k));
	const done = n === 1;
	const label = done ? o.label2 : o.label1;
	const pop = done ? sp((t - (o.countAt + (o.countDur ?? 1.1))) * FPS, {damping: 9, stiffness: 300, mass: 0.5}) : 0;
	return (
		<Card o={o} t={t} w={o.w ?? 720} brackets={done ? o.countAt + (o.countDur ?? 1.1) : undefined}>
			<Kicker text={done ? o.kicker2 : o.kicker1} c={done ? ACCENT : MUTED} />
			<div style={{display: 'flex', alignItems: 'baseline', gap: 26}}>
				<div style={{fontFamily: 'Serif', fontWeight: 900, fontSize: 190, lineHeight: 1, color: done ? ACCENT : CHAR, fontVariantNumeric: 'tabular-nums', transform: `scale(${1 + pop * 0.0 + (done ? interpolate(pop, [0, 1], [0.2, 0]) : 0)})`, transformOrigin: 'left bottom'}}>{n}</div>
				<div style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 52, letterSpacing: 4, color: CHAR}}>{label}</div>
			</div>
		</Card>
	);
};

// focus: a stack of mono labels; the amber brackets jump to each new one, the older ones dim
export const Focus: React.FC<{o: any; t: number}> = ({o, t}) => {
	const d = develop(t, o.start, o.end);
	const items: [string, number][] = o.items;
	const cur = items.reduce((acc, [, at], i) => (t >= at ? i : acc), -1);
	// only the three newest reasons stay on screen, so the stack never reaches the speaker's head
	const first = Math.max(0, cur - 2);
	const rowH = 86;
	const FS = 44;
	const rel = cur - first;
	const mv = cur > 0 ? ease(((t - items[cur][1]) * FPS) / 7) : 1;
	const by = cur <= 0 ? 0 : interpolate(mv, [0, 1], [(rel - 1) * rowH, rel * rowH]);
	const snap = cur >= 0 ? sp((t - items[cur][1]) * FPS, {damping: 11, stiffness: 300, mass: 0.45}) : 0;
	const label = (x: string) => x.toUpperCase();
	return (
		<div style={{position: 'absolute', left: o.x ?? 90, top: o.y ?? 200, width: 900, ...d.style}}>
			{o.kicker ? <div style={{marginBottom: 12}}><span style={{display: 'inline-block', fontFamily: 'Mono', fontWeight: 500, fontSize: 28, letterSpacing: 3, color: AMBER, background: 'rgba(20,20,20,.86)', padding: '5px 14px', borderRadius: 3, textTransform: 'uppercase'}}>{o.kicker}</span></div> : null}
			<div style={{position: 'relative'}}>
				{items.slice(first, Math.max(cur + 1, first)).map(([text, at], j) => {
					const i = first + j;
					const k = ease(((t - at) * FPS) / 8);
					return (
						<div key={i} style={{height: rowH, display: 'flex', alignItems: 'center', opacity: i === cur ? 1 : 0.55, filter: `blur(${(1 - k) * 6}px)`}}>
							<span style={{background: i === cur ? CREAM : 'rgba(20,20,20,.86)', color: i === cur ? CHAR : CREAM, fontFamily: 'Mono', fontWeight: 500, fontSize: FS, letterSpacing: 2, padding: '6px 20px', borderRadius: 3}}>
								{label(text)}
							</span>
						</div>
					);
				})}
				{cur >= 0 ? (
					<div style={{position: 'absolute', left: 0, top: by, transform: `scale(${interpolate(snap, [0, 1], [1.25, 1])})`, transformOrigin: '20% 50%'}}>
						<Bracket x={-14} y={8} w={measure(label(items[cur][0]), `500 ${FS}px Mono`) + 2 * items[cur][0].length + 40 + 28} h={rowH - 16} arm={24} />
					</div>
				) : null}
			</div>
		</div>
	);
};

// versus: CREATIVE RISK with a drawn tick, LIFE RISK with a drawn red cross
const Draw: React.FC<{d: string; t: number; at: number; c: string; len?: number; w?: number}> = ({d, t, at, c, len = 200, w = 14}) => {
	const k = ease((t - at) * FPS / 9);
	return <path d={d} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={len} strokeDashoffset={len * (1 - k)} />;
};
export const Versus: React.FC<{o: any; t: number}> = ({o, t}) => {
	const d = develop(t, o.start, o.end);
	const col = (title: string, sub: string, at: number, markAt: number, good: boolean) => {
		const k = ease((t - at) * FPS / 9);
		return (
			<div style={{width: 430, background: CREAM, borderRadius: 4, padding: '24px 26px 26px', boxShadow: '0 22px 48px rgba(0,0,0,.3)', opacity: k, filter: `blur(${(1 - k) * 8}px)`, transform: `translateY(${(1 - k) * 20}px)`}}>
				<svg width={90} height={90} viewBox="0 0 90 90" style={{display: 'block', marginBottom: 6}}>
					{good ? <Draw d="M14 48 L36 70 L78 20" t={t} at={markAt} c={CHAR} len={110} /> : (
						<>
							<Draw d="M18 18 L72 72" t={t} at={markAt} c={RED} len={80} />
							<Draw d="M72 18 L18 72" t={t} at={markAt + 0.15} c={RED} len={80} />
						</>
					)}
				</svg>
				<div style={{fontFamily: 'Serif', fontWeight: 900, fontSize: 58, lineHeight: 1.02, color: good ? CHAR : RED}}>{title}</div>
				<div style={{fontFamily: 'Mono', fontWeight: 400, fontSize: 27, color: MUTED, marginTop: 10, lineHeight: 1.3}}>{sub}</div>
			</div>
		);
	};
	return (
		<div style={{position: 'absolute', left: o.x ?? 0, right: o.x !== undefined ? undefined : 0, top: o.y ?? 190, display: 'flex', justifyContent: 'center', gap: 30, ...d.style}}>
			{col(o.left ?? 'CREATIVE RISK', o.leftSub ?? 'test, experiment, try', o.start, o.tickAt, true)}
			{col(o.right ?? 'LIFE RISK', o.rightSub ?? 'never worth a frame', o.rightAt, o.crossAt, false)}
		</div>
	);
};

// frames: ten film frames fill one by one, then "ENOUGH."
export const Frames: React.FC<{o: any; t: number}> = ({o, t}) => {
	const n = o.n ?? 10;
	const filled = Math.min(n, Math.max(0, Math.floor((t - o.fillAt) / ((o.fillDur ?? 1.4) / n)) + 1));
	return (
		<Card o={o} t={t} w={940} brackets={o.wordAt}>
			<Kicker text={o.kicker ?? 'shot count'} />
			<div style={{display: 'flex', gap: 10, background: CHAR, padding: '16px 14px', borderRadius: 4}}>
				{Array.from({length: n}).map((_, i) => (
					<div key={i} style={{flex: 1, height: 70, borderRadius: 3, background: i < filled ? AMBER : 'rgba(255,255,255,.12)', transform: `scale(${i === filled - 1 ? 1.08 : 1})`}} />
				))}
			</div>
			<div style={{display: 'flex', alignItems: 'baseline', justifyContent: 'space-between', marginTop: 14}}>
				<div style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 40, color: CHAR, letterSpacing: 2}}>{String(filled).padStart(2, '0')} / {n} GOOD PHOTOS</div>
				<Pull t={t} at={o.wordAt}>
					<div style={{fontFamily: 'Serif', fontStyle: 'italic', fontWeight: 800, fontSize: 64, color: ACCENT}}>{o.word ?? 'enough.'}</div>
				</Pull>
			</div>
		</Card>
	);
};

// hook: the topic strip on the very first frame (sharp, no fade-in), for people scrolling past
export const Hook: React.FC<{o: any; t: number}> = ({o, t}) => {
	const out = interpolate((o.end - t) * FPS, [0, 6], [0, 1], clamp);
	const line = interpolate((t - o.start) * FPS, [0, 12], [0, 100], clamp);
	return (
		<div style={{position: 'absolute', left: 0, right: 0, top: o.y ?? 140, display: 'flex', justifyContent: 'center', opacity: out}}>
			<div style={{background: CHAR, padding: '12px 26px 14px', borderRadius: 3, position: 'relative'}}>
				<div style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 40, letterSpacing: 4, color: AMBER, textTransform: 'uppercase', whiteSpace: 'nowrap'}}>{o.text}</div>
				<div style={{position: 'absolute', left: 0, bottom: 0, height: 4, width: `${line}%`, background: AMBER}} />
			</div>
		</div>
	);
};

// tag: who is speaking, a charcoal plate with the name in serif and the role in mono
export const Tag: React.FC<{o: any; t: number}> = ({o, t}) => {
	const d = develop(t, o.start, o.end);
	const lineK = ease((t - o.start - 0.15) * FPS / 10);
	return (
		<div style={{position: 'absolute', left: o.x ?? 80, top: o.y ?? 200, ...d.style}}>
			<div style={{background: 'rgba(20,20,20,.88)', padding: '14px 24px 16px', borderRadius: 3, borderLeft: `6px solid ${AMBER}`}}>
				<div style={{fontFamily: 'Serif', fontWeight: 800, fontSize: 52, color: CREAM, lineHeight: 1.05}}>{o.name}</div>
				<div style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 26, letterSpacing: 3, color: AMBER, marginTop: 6, textTransform: 'uppercase', clipPath: `inset(0 ${(1 - lineK) * 100}% 0 0)`}}>{o.role}</div>
			</div>
		</div>
	);
};

// chapter: a small mono label at the top, "02  WHY IT HAPPENS"
export const Chapter: React.FC<{o: any; t: number}> = ({o, t}) => {
	const d = develop(t, o.start, o.end);
	const chars = Math.round(interpolate((t - o.start) * FPS, [2, 2 + o.text.length * 0.8], [0, o.text.length], clamp));
	return (
		<div style={{position: 'absolute', left: 80, top: 176, display: 'flex', alignItems: 'center', gap: 14, ...d.style, filter: undefined}}>
			<span style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 28, color: CHAR, background: AMBER, padding: '3px 10px', borderRadius: 2}}>{o.n}</span>
			<span style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 28, letterSpacing: 3, color: 'white', background: 'rgba(20,20,20,.72)', padding: '3px 12px', borderRadius: 2}}>{o.text.slice(0, chars)}</span>
		</div>
	);
};

// ---------- B-roll: the user's AI illustration, symbolic parts only, labelled as an illustration -----------------
const BRoll: React.FC<{s: any; frame: number; clips: Record<string, number>}> = ({s, frame, clips}) => {
	const f = frame - Math.round(s.start * FPS);
	const n = clips[s.clip] ?? 1;
	const span = Math.max(Math.round((s.end - s.start) * FPS), 1);
	const k = ease(f / 10);
	return (
		<AbsoluteFill style={{background: CHAR}}>
			<Img src={staticFile(`seq/${s.clip}/${pad(Math.max(0, Math.min(f, n - 1)))}.jpg`)}
				style={{position: 'absolute', inset: 0, width: 1080, height: 1920, objectFit: 'cover', transformOrigin: '50% 45%',
					transform: `scale(${interpolate(f, [0, span], [1.0, 1.06], clamp)})`, filter: k < 1 ? `blur(${(1 - k) * 12}px)` : undefined}} />
			{s.label ? (
				<div style={{position: 'absolute', right: 80, top: 176, fontFamily: 'Mono', fontWeight: 500, fontSize: 24, letterSpacing: 3, color: CREAM,
					background: 'rgba(20,20,20,.62)', padding: '3px 12px', borderRadius: 2, textTransform: 'uppercase'}}>{s.label}</div>
			) : null}
		</AbsoluteFill>
	);
};

// ---------- end card ------------------------------------------------------------------------------------
const End: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	return (
		<AbsoluteFill style={{background: CHAR}}>
			<AbsoluteFill style={{transformOrigin: '50% 48%', transform: `scale(${interpolate(f, [0, 120], [1, 1.045], clamp)})`}}>
			<Bracket x={90} y={470} w={900} h={860} arm={64} c={AMBER} th={5} />
			<div style={{position: 'absolute', left: 150, right: 150, top: 560}}>
				<Pull t={t} at={s.start + 0.1}><Kicker text={s.kicker ?? 'a gentle reminder'} c={AMBER} /></Pull>
				<Pull t={t} at={s.start + 0.35}><div style={{fontFamily: 'Serif', fontWeight: 900, fontSize: 150, lineHeight: 1, color: CREAM}}>{s.title ?? 'Safety first.'}</div></Pull>
				<Pull t={t} at={s.start + 0.8}><div style={{fontFamily: 'Serif', fontStyle: 'italic', fontWeight: 500, fontSize: 58, lineHeight: 1.25, color: CREAM, opacity: 0.88, marginTop: 30}}>{s.line ?? 'Creative risk, yes. Life risk, never.'}</div></Pull>
				<Pull t={t} at={s.start + 1.4}><div style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 38, letterSpacing: 1, color: AMBER, marginTop: 70, lineHeight: 1.4}}>{s.share ?? 'Share this with a photographer friend.'}</div></Pull>
			</div>
			{s.handle ? (
				<Pull t={t} at={s.start + 1.9}>
					<div style={{position: 'absolute', left: 0, right: 0, top: 1150, textAlign: 'center'}}>
						<span style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 34, letterSpacing: 2, color: CHAR, background: AMBER, padding: '10px 26px', borderRadius: 3}}>Follow {s.handle}</span>
					</div>
				</Pull>
			) : null}
			{s.credit ? (
				<div style={{position: 'absolute', left: 0, right: 0, top: 1400, textAlign: 'center', fontFamily: 'Mono', fontWeight: 400, fontSize: 32, letterSpacing: 2, color: 'rgba(244,239,230,.7)', opacity: interpolate(f, [55, 70], [0, 1], clamp)}}>{s.credit}</div>
			) : null}
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

// ---------- subtitles: white Poppins on black plates, a *key* word underlined in amber ---------------------
const SUB = 52;
const SUB_FONT = `700 ${SUB}px Poppins`;
const greedy = (text: string, max: number): string[] => {
	const lines: string[] = [];
	let cur = '';
	for (const w of text.split(' ')) {
		const next = cur ? `${cur} ${w}` : w;
		if (cur && measure(next.replace(/\*/g, ''), SUB_FONT) > max) {
			lines.push(cur);
			cur = w;
		} else cur = next;
	}
	if (cur) lines.push(cur);
	return lines;
};
const wrap = (text: string): string[] => {
	const n = greedy(text, 860).length;
	if (n === 1) return [text];
	let lo = 200;
	let hi = 860;
	while (hi - lo > 4) {
		const mid = (lo + hi) / 2;
		if (greedy(text, mid).length <= n) hi = mid;
		else lo = mid;
	}
	return greedy(text, hi);
};
const Subs: React.FC<{data: Data; frame: number; seam?: boolean}> = ({data, frame, seam}) => {
	const p = data.subs.find((x) => frame >= Math.round(x.start * FPS) && frame < Math.round(x.end * FPS));
	if (!p) return null;
	// each word of a *key phrase* is marked on its own, so a line break can't strand an asterisk
	const lines = wrap(p.text.replace(/\*([^*]+)\*/g, (_m: string, g: string) => g.split(' ').map((w) => `*${w}*`).join(' ')));
	const lf = frame - p.start * FPS;
	const k = interpolate(lf, [0, 3], [0, 1], clamp);
	const swipe = interpolate(lf, [3, 9], [0, 100], clamp);
	const LH = 74;
	return (
		<div style={{position: 'absolute', left: 0, width: 1080, top: seam ? 960 - (lines.length * LH) / 2 : 1440 - lines.length * LH, textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 8}px)`}}>
			{lines.map((l, i) => (
				<div key={i} style={{height: LH}}>
					<span style={{display: 'inline-block', background: 'rgba(8,8,8,.84)', borderRadius: 10, padding: '4px 18px 6px', fontFamily: 'Poppins', fontWeight: 700, fontSize: SUB, lineHeight: '62px', color: 'white', whiteSpace: 'nowrap'}}>
						{l.split(/(\*[^*]+\*)/).map((part, j) =>
							part.startsWith('*') ? (
								<span key={j} style={{backgroundImage: `linear-gradient(${AMBER}, ${AMBER})`, backgroundRepeat: 'no-repeat', backgroundSize: `${swipe}% 12%`, backgroundPosition: '0 96%', color: '#FFD796'}}>{part.slice(1, -1)}</span>
							) : (
								<React.Fragment key={j}>{part}</React.Fragment>
							),
						)}
					</span>
				</div>
			))}
		</div>
	);
};

// ---------- composition ---------------------------------------------------------------------------------
export const Viewfinder: React.FC<{data: Data}> = ({data}) => {
	const frame = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = frame / FPS;
	const on = (x: any) => frame >= Math.round(x.start * FPS) && frame < Math.round(x.end * FPS);
	const scenes = data.scenes.map((s) => (s.type === 'end' ? {...s, end: data.total} : s));
	const scene = scenes.find(on);
	const overlays = data.overlays.filter(on);

	const shots = data.shots;
	const si = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to));
	const shot = shots[si];
	const local = frame - shot.from;
	const span = Math.max(shot.to - shot.from, 1);
	const zoom = shot.zoomTo ? interpolate(local, [0, span], [shot.zoom, shot.zoomTo], {...clamp, easing: (x) => x * (2 - x)}) : shot.zoom * (1 + (0.025 * local) / span);
	// a small settle after each plain cut hides the jump; a focus pull (soft -> sharp) on shots marked focus
	const settle = shot.from && !shot.focus ? interpolate(local, [0, 6], [1.035, 1], {...clamp, easing: ease}) : 1;
	const blur = shot.focus ? interpolate(local, [0, 16], [18, 0], {...clamp, easing: ease}) : 0;
	const src = frameSrc(data.seq, frame, data.face);
	const picture =
		shot.layout === 'split' ? (
			<>
				<div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 956}}>
					<Window src={src} w={1080} h={956} cx={shot.a.cx} cy={shot.a.cy} zoom={(shot.a.zoom ?? 1.9) * settle} fy={0.46} blur={blur} />
				</div>
				<div style={{position: 'absolute', left: 0, top: 964, width: 1080, height: 956}}>
					<Window src={src} w={1080} h={956} cx={shot.b.cx} cy={shot.b.cy} zoom={(shot.b.zoom ?? 1.9) * settle} fy={0.42} blur={blur} />
				</div>
				<div style={{position: 'absolute', left: 0, right: 0, top: 956, height: 8, background: CHAR}} />
				<div style={{position: 'absolute', left: 0, top: 957, width: interpolate(local, [0, 14], [0, 1080], {...clamp, easing: ease}), height: 6, background: AMBER}} />
			</>
		) : (
			<Window src={src} w={1080} h={1920} cx={shot.cx} cy={shot.cy} zoom={zoom * settle} fy={shot.fy ?? 0.47} blur={blur} />
		);

	// shutter blades around every shot marked shutter
	const sh = shots.find((s) => s.shutter && frame - s.from >= -4 && frame - s.from < 7);

	return (
		<AbsoluteFill style={{background: CHAR, overflow: 'hidden'}}>
			{!scene ? picture : null}
			{scene && scene.type === 'end' ? <End s={scene} t={t} /> : null}
			{scene && scene.type === 'broll' ? <BRoll s={scene} frame={frame} clips={(data as any).clips ?? {}} /> : null}
			{!scene || scene.type === 'broll' ? <Corners /> : null}
			{!scene
				? overlays.map((o, i) => {
						if (o.type === 'head') return <Head key={i} o={o} t={t} />;
						if (o.type === 'hook') return <Hook key={i} o={o} t={t} />;
						if (o.type === 'count') return <Count key={i} o={o} t={t} />;
						if (o.type === 'focus') return <Focus key={i} o={o} t={t} />;
						if (o.type === 'versus') return <Versus key={i} o={o} t={t} />;
						if (o.type === 'frames') return <Frames key={i} o={o} t={t} />;
						if (o.type === 'tag') return <Tag key={i} o={o} t={t} />;
						if (o.type === 'chapter') return <Chapter key={i} o={o} t={t} />;
						return null;
				  })
				: null}
			{!scene || scene.subs ? <Subs data={data} frame={frame} seam={!scene && shot.layout === 'split'} /> : null}
			{sh ? <Shutter f={frame - sh.from} /> : null}
		</AbsoluteFill>
	);
};
