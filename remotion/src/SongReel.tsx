import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';

// Yazhini sings Kalaivani Nin Karunai: the uncut 1:57 performance as a temple-themed Reel (stories/song-v1/build.py).
// Intro: the real stage, full frame, following her. At the first note the frame folds into a gold temple arch over
// maroon and saffron, with line drawings above it that change with each verse (veena, rosary, swaras, lotus).
// When the camera turns away, a lit lamp fills the arch. Below the subtitles two cartoon Bharatanatyam dancers dance adavus. English subtitles are the user's own translation.
// No vignette or dark shading on the footage; no emojis or sparkles.
const FPS = 30;
const GOLD = '#F3C969';
const GOLD_DEEP = '#C8922E';
const CREAM = '#FFF4DC';
const MAROON = '#4A0E14';
const INK = '#2B1408';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = (x: number) => 1 - Math.pow(1 - x, 3);
const pad = (n: number) => String(n).padStart(5, '0');

const fonts: [string, string, FontFaceDescriptors?][] = [
	['Cinzel', 'fonts/Cinzel-Variable.ttf', {weight: '400 900'}],
	['Cormorant', 'fonts/CormorantGaramond-Variable.ttf', {weight: '300 700'}],
	['Crimson', 'fonts/CrimsonText-Regular.ttf'],
	['Anton', 'fonts/Anton-Regular.ttf'],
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

type Data = {
	total: number; frames: number; seq: string; src: [number, number]; songStart: number; songEnd: number;
	subs: {start: number; end: number; text: string}[]; crop: number[][];
	name: number[]; question: number[]; title: number[]; mygod: number[]; end: number[];
	header: [number, number, string][]; covers: number[][];
};

// fade in over `a` seconds, out over `b`, inside [s, e]
const env = (t: number, s: number, e: number, a = 0.5, b = 0.5) =>
	Math.min(interpolate(t, [s, s + a], [0, 1], clamp), interpolate(t, [e - b, e], [1, 0], clamp));

// --- the footage window ----------------------------------------------------------------------------------
// Fits a window of W x H around her: the centre and source width come from the face track (5 keys a second).
const cropAt = (data: Data, t: number) => {
	const k = data.crop;
	const i = Math.max(0, Math.min(k.length - 2, Math.floor(t * 5)));
	const u = Math.max(0, Math.min(1, t * 5 - i));
	return [1, 2, 3].map((j) => k[i][j] + (k[i + 1][j] - k[i][j]) * u);
};

const Footage: React.FC<{data: Data; frame: number; w: number; h: number; zoom?: number; filter?: string}> = ({data, frame, w, h, zoom = 1, filter}) => {
	const [SW, SH] = data.src;
	const [cx, cy, cw0] = cropAt(data, frame / FPS);
	const scale = Math.max(w / (cw0 / zoom), h / SH);
	const cw = w / scale;
	const ch = h / scale;
	const x = Math.max(0, Math.min(SW - cw, cx - cw / 2));
	const y = Math.max(0, Math.min(SH - ch, cy - 0.36 * ch));
	return (
		<Img
			src={staticFile(`seq/${data.seq}/${pad(Math.max(0, Math.min(frame, data.frames - 1)))}.jpg`)}
			style={{position: 'absolute', left: -x * scale, top: -y * scale, width: SW * scale, height: SH * scale, maxWidth: 'none', filter}}
		/>
	);
};

// --- drawings (gold line art that draws itself) -------------------------------------------------------------
const draw = (p: number, len = 1600) => ({strokeDasharray: len, strokeDashoffset: len * (1 - Math.max(0, Math.min(1, p)))});
const LINE = {fill: 'none', stroke: GOLD, strokeWidth: 4, strokeLinecap: 'round', strokeLinejoin: 'round'} as const;

const Veena: React.FC<{p: number}> = ({p}) => (
	<svg width={720} height={170} viewBox="0 0 720 170">
		<path d="M 40 100 C 40 40, 170 40, 170 100 C 170 160, 40 160, 40 100 Z" {...LINE} style={draw(p * 1.6, 420)} />
		<path d="M 70 100 C 70 70, 140 70, 140 100 C 140 130, 70 130, 70 100 Z" {...LINE} strokeWidth={2.5} style={draw(p * 1.6 - 0.3, 260)} />
		<path d="M 170 92 L 610 92 M 170 108 L 610 108" {...LINE} style={draw(p * 1.4 - 0.15, 900)} />
		{Array.from({length: 14}, (_, i) => (
			<line key={i} x1={210 + i * 28} y1={86} x2={210 + i * 28} y2={114} {...LINE} strokeWidth={2.5} opacity={interpolate(p, [0.35 + i * 0.03, 0.45 + i * 0.03], [0, 1], clamp)} />
		))}
		<path d="M 610 100 C 610 70, 660 62, 690 78 L 700 92 C 688 98, 660 100, 650 96" {...LINE} style={draw(p * 1.5 - 0.4, 200)} />
		<circle cx={560} cy={135} r={22} {...LINE} style={draw(p * 1.5 - 0.5, 140)} />
		<path d="M 560 113 L 560 108" {...LINE} strokeWidth={3} opacity={interpolate(p, [0.8, 0.9], [0, 1], clamp)} />
		<path d="M 175 100 L 640 100" stroke={CREAM} strokeWidth={1.2} opacity={interpolate(p, [0.85, 1], [0, 0.8], clamp)} />
	</svg>
);

const Rosary: React.FC<{p: number; t: number}> = ({p, t}) => {
	const n = 27;
	return (
		<svg width={720} height={170} viewBox="0 0 720 170">
			<path d="M 60 30 Q 360 200 660 30" {...LINE} strokeWidth={1.5} opacity={0.5} style={draw(p * 1.3, 760)} />
			{Array.from({length: n}, (_, i) => {
				const u = i / (n - 1);
				const x = (1 - u) * (1 - u) * 60 + 2 * (1 - u) * u * 360 + u * u * 660;
				const y = (1 - u) * (1 - u) * 30 + 2 * (1 - u) * u * 200 + u * u * 30;
				const on = interpolate(p, [i / n * 0.8, i / n * 0.8 + 0.12], [0, 1], clamp);
				const glint = 0.5 + 0.5 * Math.sin(t * 2.2 - i * 0.5);
				return <circle key={i} cx={x} cy={y} r={i === Math.floor(n / 2) ? 13 : 9} fill={GOLD} opacity={on * (0.75 + 0.25 * glint)} transform={`translate(0 ${(1 - on) * -12})`} />;
			})}
			<path d="M 360 128 L 350 160 L 370 160 Z" fill={GOLD_DEEP} opacity={interpolate(p, [0.85, 1], [0, 1], clamp)} />
		</svg>
	);
};

const Swaras: React.FC<{t: number; s: number}> = ({t, s}) => {
	const notes = ['Sa', 'Ri', 'Ga', 'Ma', 'Pa', 'Da', 'Ni'];
	return (
		<div style={{display: 'flex', gap: 26, alignItems: 'flex-end', height: 170, justifyContent: 'center'}}>
			{notes.map((n, i) => {
				const k = ease(interpolate(t - s, [i * 0.22, i * 0.22 + 0.6], [0, 1], clamp));
				const bob = Math.sin((t - s) * 1.6 + i * 0.7) * 5;
				return (
					<div key={n} style={{fontFamily: 'Cinzel', fontWeight: 700, fontSize: 54, color: GOLD, opacity: k, transform: `translateY(${(1 - k) * 40 - i * 13 + bob}px)`,
						textShadow: '0 2px 10px rgba(30,5,0,.6)'}}>{n}</div>
				);
			})}
		</div>
	);
};

const Lotus: React.FC<{p: number; size?: number}> = ({p, size = 170}) => {
	const petals = [-64, -32, 0, 32, 64];
	return (
		<svg width={size * 1.6} height={size} viewBox="0 0 272 170">
			{petals.map((a, i) => {
				const open = ease(interpolate(p, [0.1 + Math.abs(a) / 300, 0.75], [0, 1], clamp));
				return (
					<path key={a} d="M 136 150 C 110 110, 112 60, 136 30 C 160 60, 162 110, 136 150 Z" transform={`rotate(${a * open} 136 150)`}
						fill={i === 2 ? 'rgba(243,201,105,.28)' : 'rgba(243,201,105,.14)'} {...{stroke: GOLD, strokeWidth: 3.5}} opacity={interpolate(p, [0, 0.2], [0, 1], clamp)} />
				);
			})}
			<path d="M 60 154 Q 136 172 212 154" {...LINE} style={draw(p * 1.4 - 0.3, 170)} />
		</svg>
	);
};

const Title: React.FC<{k: number; small?: boolean}> = ({k, small}) => (
	<div style={{textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 16}px)`}}>
		<div style={{fontFamily: 'Cinzel', fontWeight: 600, fontSize: small ? 30 : 34, letterSpacing: '0.42em', color: CREAM, opacity: 0.9, marginRight: '-0.42em'}}>YAZHINI</div>
		<div style={{fontFamily: 'Cinzel', fontWeight: 800, fontSize: small ? 62 : 70, lineHeight: 1.05, color: GOLD, marginTop: 8,
			textShadow: '0 2px 0 rgba(90,40,0,.7), 0 6px 24px rgba(20,0,0,.55)'}}>Kalaivani Nin Karunai</div>
	</div>
);

const Divider: React.FC<{p: number; width?: number}> = ({p, width = 520}) => (
	<svg width={width} height={30} viewBox={`0 0 ${width} 30`}>
		<path d={`M 0 15 L ${width / 2 - 22} 15 M ${width / 2 + 22} 15 L ${width} 15`} {...LINE} strokeWidth={2} style={draw(p, width)} />
		<path d={`M ${width / 2} 3 L ${width / 2 + 12} 15 L ${width / 2} 27 L ${width / 2 - 12} 15 Z`} fill={GOLD} opacity={interpolate(p, [0.6, 1], [0, 1], clamp)} />
	</svg>
);

// The lit lamp that fills the arch while the camera looks away from the stage.
const Deepam: React.FC<{t: number}> = ({t}) => {
	const flick = 1 + 0.05 * Math.sin(t * 13) + 0.03 * Math.sin(t * 29 + 1);
	const sway = Math.sin(t * 3.1) * 2.5;
	return (
		<AbsoluteFill style={{background: `radial-gradient(circle at 50% 46%, #D98A45 0%, #8E3418 30%, ${MAROON} 68%)`}}>
			<svg width={780} height={960} viewBox="0 0 780 960" style={{position: 'absolute', left: 0, top: 0}}>
				<g transform={`translate(390 600) scale(${1 + 0.02 * Math.sin(t * 0.8)})`}>
					<ellipse cx={0} cy={-150} rx={70 * flick} ry={110 * flick} fill="rgba(255,200,110,.25)" />
					<path d={`M 0 -235 C ${24 + sway} -180, 26 -150, 0 -118 C -26 -150, ${-24 + sway} -180, 0 -235 Z`} fill="#FFD27A" transform={`scale(${flick} ${flick})`} style={{transformOrigin: '0px -118px'}} />
					<path d={`M 0 -196 C ${11 + sway / 2} -165, 12 -146, 0 -126 C -12 -146, ${-11 + sway / 2} -165, 0 -196 Z`} fill="#FFF6DA" />
					<line x1={0} y1={-122} x2={0} y2={-100} stroke={INK} strokeWidth={4} />
					<path d="M -150 -100 C -120 10, 120 10, 150 -100 C 90 -80, -90 -80, -150 -100 Z" fill={GOLD_DEEP} stroke={GOLD} strokeWidth={4} />
					<path d="M 150 -100 C 175 -110, 190 -104, 196 -96" {...LINE} />
					<path d="M -110 -60 C -60 -40, 60 -40, 110 -60" {...LINE} strokeWidth={2} opacity={0.7} />
					<path d="M -40 -6 L 40 -6 L 60 40 L -60 40 Z" fill={GOLD_DEEP} stroke={GOLD} strokeWidth={4} />
					<path d="M -90 40 L 90 40" {...LINE} strokeWidth={5} />
				</g>
			</svg>
		</AbsoluteFill>
	);
};

// --- text -------------------------------------------------------------------------------------------------------
const Subtitle: React.FC<{data: Data; t: number; song: boolean}> = ({data, t, song}) => {
	const s = data.subs.find((x) => t >= x.start && t < x.end);
	if (!s || (t >= data.mygod[0] && t < data.mygod[1] + 0.8)) return null;
	const k = env(t, s.start, s.end, 0.18, 0.18);
	return (
		<div style={{position: 'absolute', left: 90, width: 900, top: song ? 1188 : 1330, display: 'flex', justifyContent: 'center'}}>
			<div style={{fontFamily: 'Crimson', fontSize: 50, lineHeight: '62px', textAlign: 'center', color: song ? CREAM : 'white', opacity: k,
				padding: song ? 0 : '8px 26px 12px', borderRadius: 18, background: song ? 'none' : 'rgba(20,8,4,.62)',
				textShadow: song ? '0 2px 6px rgba(30,5,0,.9)' : 'none'}}>{s.text}</div>
		</div>
	);
};

const Plate: React.FC<{children: React.ReactNode; style?: React.CSSProperties}> = ({children, style}) => (
	<div style={{padding: '20px 40px 24px', borderRadius: 26, background: 'rgba(40,10,6,.72)', border: `2px solid ${GOLD}`, ...style}}>{children}</div>
);

const Intro: React.FC<{data: Data; t: number; frame: number}> = ({data, t, frame}) => {
	const out = interpolate(t, [data.songStart - 0.4, data.songStart - 0.05], [1, 0], clamp);
	const nk = spring({frame: frame - data.name[0] * FPS, fps: FPS, config: {damping: 13}});
	const nOut = interpolate(t, [data.name[1] - 0.3, data.name[1]], [1, 0], clamp);
	const qk = spring({frame: frame - data.question[0] * FPS, fps: FPS, config: {damping: 8}});
	const qOut = interpolate(t, [data.question[1] - 0.2, data.question[1] + 0.1], [1, 0], clamp);
	const tk = ease(interpolate(t, [data.title[0], data.title[0] + 0.7], [0, 1], clamp));
	return (
		<>
			{t >= data.name[0] && t < data.name[1] ? (
				<div style={{position: 'absolute', left: 70, top: 1120, opacity: nOut, transform: `translateX(${(1 - nk) * -80}px)`}}>
					<Plate>
						<div style={{fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 600, fontSize: 40, color: CREAM}}>meet</div>
						<div style={{fontFamily: 'Cinzel', fontWeight: 800, fontSize: 92, lineHeight: 1, color: GOLD, letterSpacing: '0.06em'}}>YAZHINI</div>
					</Plate>
				</div>
			) : null}
			{t >= data.question[0] && t < data.question[1] + 0.1 ? (
				<div style={{position: 'absolute', right: 120, top: 330, fontFamily: 'Anton', fontSize: 190, color: GOLD, opacity: qOut,
					transform: `scale(${qk}) rotate(${(1 - qk) * 30 + 8}deg)`, textShadow: '0 0 3px rgba(0,0,0,.9), 0 6px 18px rgba(0,0,0,.6)'}}>?</div>
			) : null}
			{t >= data.title[0] ? (
				<div style={{position: 'absolute', left: 0, width: 1080, top: 1060, display: 'flex', justifyContent: 'center'}}>
					<Plate style={{opacity: tk * out, transform: `translateY(${(1 - tk) * 30}px)`, textAlign: 'center'}}>
						<div style={{fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 600, fontSize: 42, color: CREAM}}>a devotional song</div>
						<div style={{fontFamily: 'Cinzel', fontWeight: 800, fontSize: 62, color: GOLD, marginTop: 2}}>Kalaivani Nin Karunai</div>
					</Plate>
				</div>
			) : null}
		</>
	);
};

const Header: React.FC<{data: Data; t: number}> = ({data, t}) => {
	const h = data.header.find(([s, e]) => t >= s && t < e);
	if (!h) return null;
	const [s, e, kind] = h;
	const k = env(t, s, e, 0.6, 0.5);
	const p = interpolate(t, [s, s + 2.2], [0, 1], clamp);
	const body =
		kind === 'veena' ? <Veena p={p} /> :
		kind === 'rosary' ? <Rosary p={p} t={t} /> :
		kind === 'swaras' ? <Swaras t={t} s={s} /> :
		kind === 'lotus' ? <Lotus p={p} /> :
		<Title k={ease(p)} />;
	return (
		<div style={{position: 'absolute', left: 0, width: 1080, top: 28, height: 190, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: k}}>{body}</div>
	);
};

// --- the dancers: two cartoon Bharatanatyam dancers below the subtitles ------------------------------------------
// Each arm is [upper, forearm] in "outward" degrees: 0 points away from the body sideways, 90 straight down,
// -90 straight up. The left arm is the mirror (180 - angle), so one pose table drives both arms and blends cleanly.
type Pose = {d: number; r: [number, number]; l: [number, number]; leg: number; lean: number};
const POSES: Record<string, Pose> = {
	namaste: {d: 0, r: [100, -120], l: [100, -120], leg: 0, lean: 0},
	side: {d: 1, r: [4, -6], l: [4, -6], leg: 0, lean: 0},
	reach: {d: 1, r: [-70, -150], l: [2, -2], leg: 1, lean: -4},
	hips: {d: 1, r: [60, 160], l: [60, 160], leg: 0, lean: 0},
	point: {d: 1, r: [-22, -34], l: [60, 160], leg: 0, lean: 5},
	anjali: {d: 0.6, r: [-62, -160], l: [-62, -160], leg: 0, lean: 0},
	sweep: {d: 1, r: [30, 10], l: [-40, -70], leg: 0, lean: -5},
};
const STEPS = ['side', 'reach', 'hips', 'point', 'side', 'anjali', 'sweep', 'hips'];
const BEAT = 0.75; // a steady, gentle step under her unaccompanied singing

const mix = (a: Pose, b: Pose, u: number): Pose => {
	const l = (x: number, y: number) => x + (y - x) * u;
	return {d: l(a.d, b.d), r: [l(a.r[0], b.r[0]), l(a.r[1], b.r[1])], l: [l(a.l[0], b.l[0]), l(a.l[1], b.l[1])], leg: l(a.leg, b.leg), lean: l(a.lean, b.lean)};
};

const poseAt = (t: number, start: number, end: number): {p: Pose; beat: number} => {
	if (t < start + 2 * BEAT) return {p: POSES.namaste, beat: 0};
	if (t >= end) return {p: mix(POSES[STEPS[STEPS.length - 1]], POSES.namaste, ease(interpolate(t, [end, end + 0.5], [0, 1], clamp))), beat: 0};
	const s = Math.max(0, (t - start - 2 * BEAT) / (2 * BEAT)); // floating point can land a hair below zero on the first step
	const i = Math.floor(s);
	const prev = i === 0 ? POSES.namaste : POSES[STEPS[(i - 1) % STEPS.length]];
	const u = ease(Math.min(1, (s - i) * 2 * BEAT / 0.45));
	return {p: mix(prev, POSES[STEPS[i % STEPS.length]], u), beat: (t - start) / BEAT};
};

const SKIN = '#B9774F';
const HAIR = '#1C100B';
const rad = (a: number) => (a * Math.PI) / 180;

const Dancer: React.FC<{pose: Pose; beat: number; dress: string; trim: string}> = ({pose, beat, dress, trim}) => {
	const {d, leg, lean} = pose;
	const bob = beat ? 3 * Math.abs(Math.sin(Math.PI * beat)) : 0;
	const hipY = 176 + 10 * d + bob;
	const sh = hipY - 66;
	// the stamping foot: right on even beats, left on odd, never the extended leg
	const ph = beat ? Math.sin(Math.PI * beat) : 0;
	const liftR = leg > 0.5 ? 0 : 7 * Math.max(0, ph) * (Math.floor(beat) % 2 === 0 ? 1 : 0);
	const liftL = 7 * Math.max(0, ph) * (Math.floor(beat) % 2 === 1 ? 1 : 0);
	const kneeR = {x: 164 + 10 + 36 * d + (205 - (174 + 36 * d)) * leg, y: hipY + 44 - 6 * d - 2 * leg};
	const footR = {x: 162 + 6 * d + (248 - 162 - 6 * d) * leg, y: 272 - liftR - 4 * leg};
	const kL = {x: 126 - 36 * d, y: hipY + 44 - 6 * d}; // the left leg always keeps the half-sitting stance
	const footL = {x: 138 - 6 * d, y: 272 - liftL};
	const arm = (side: 1 | -1, [u, f]: [number, number]) => {
		const g = (a: number) => (side === 1 ? a : 180 - a);
		const s = {x: 150 + side * 24, y: sh + 6};
		const e = {x: s.x + 44 * Math.cos(rad(g(u))), y: s.y + 44 * Math.sin(rad(g(u)))};
		const h = {x: e.x + 40 * Math.cos(rad(g(f))), y: e.y + 40 * Math.sin(rad(g(f)))};
		const b = {x: e.x + 30 * Math.cos(rad(g(f))), y: e.y + 30 * Math.sin(rad(g(f)))};
		const sl = {x: s.x + 16 * Math.cos(rad(g(u))), y: s.y + 16 * Math.sin(rad(g(u)))};
		return (
			<g>
				<path d={`M ${s.x} ${s.y} L ${e.x} ${e.y} L ${h.x} ${h.y}`} fill="none" stroke={SKIN} strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" />
				<path d={`M ${s.x} ${s.y} L ${sl.x} ${sl.y}`} stroke={dress} strokeWidth={15} strokeLinecap="round" />
				<circle cx={b.x} cy={b.y} r={6.5} fill="none" stroke={GOLD} strokeWidth={3} />
				<circle cx={h.x} cy={h.y} r={7.5} fill={SKIN} />
				<circle cx={h.x} cy={h.y} r={3} fill="#C0262D" />
			</g>
		);
	};
	const headX = 150 + (beat ? 4 * Math.sin(2 * Math.PI * beat / 2) : 0);
	const hy = sh - 30;
	// the pleated fan between the knees
	const fanTop = {x: 150, y: hipY - 2};
	const fl = {x: kL.x + 12, y: kL.y + 8};
	const fr = {x: kneeR.x - 12, y: kneeR.y + 8};
	const fanBottomY = Math.max(fl.y, fr.y) + 34 * (0.4 + 0.6 * d);
	const pleats = Array.from({length: 7}, (_, i) => {
		const u = (i + 1) / 8;
		const x = (1 - u) * (1 - u) * fl.x + 2 * (1 - u) * u * 150 + u * u * fr.x;
		const y = (1 - u) * (1 - u) * fl.y + 2 * (1 - u) * u * fanBottomY + u * u * fr.y;
		return `M ${fanTop.x} ${fanTop.y + 6} L ${x} ${y}`;
	}).join(' ');
	return (
		<svg width={300} height={300} viewBox="0 0 300 300" style={{overflow: 'visible'}}>
			<ellipse cx={150 + 30 * leg} cy={278} rx={80 + 20 * leg} ry={9} fill="rgba(40,8,0,.28)" />
			<g transform={`rotate(${lean} 150 ${hipY})`}>
				{/* legs: pyjama in the dress colour, red-painted feet with ankle bells */}
				{[[{x: 136, y: hipY}, kL, footL], [{x: 164, y: hipY}, kneeR, footR]].map(([h, k, f], i) => (
					<g key={i}>
						<path d={`M ${h.x} ${h.y} L ${k.x} ${k.y} L ${f.x} ${f.y - 12}`} fill="none" stroke={dress} strokeWidth={22} strokeLinecap="round" strokeLinejoin="round" />
						<path d={`M ${f.x - (i ? -4 : 4)} ${f.y - 10} L ${f.x} ${f.y}`} stroke={SKIN} strokeWidth={9} strokeLinecap="round" />
						<ellipse cx={f.x + (i ? 9 : -9)} cy={f.y + 1} rx={13} ry={5.5} fill="#A8342B" />
						{[-6, 0, 6].map((o) => <circle key={o} cx={f.x + o} cy={f.y - 12} r={2.8} fill={GOLD} />)}
					</g>
				))}
				<path d={`M ${fanTop.x} ${fanTop.y} L ${fl.x} ${fl.y} Q 150 ${fanBottomY + 10} ${fr.x} ${fr.y} Z`} fill={trim} stroke={GOLD} strokeWidth={2.5} strokeLinejoin="round" />
				<path d={pleats} stroke={dress} strokeWidth={2} opacity={0.6} />
				{/* torso and belt */}
				<path d={`M 130 ${hipY + 2} L 170 ${hipY + 2} L 177 ${sh + 8} Q 150 ${sh - 2} 123 ${sh + 8} Z`} fill={dress} />
				<path d={`M 140 ${sh + 2} L 150 ${sh + 22} L 160 ${sh + 2}`} fill="none" stroke={GOLD} strokeWidth={3} />
				<circle cx={150} cy={sh + 24} r={4} fill="#C0262D" stroke={GOLD} strokeWidth={1.5} />
				<rect x={128} y={hipY - 8} width={44} height={9} rx={4} fill={GOLD} />
				<rect x={146} y={hipY - 10} width={8} height={13} rx={2} fill="#C0262D" />
				{/* head: jasmine behind, hair, ornaments, a cheerful face */}
				<rect x={headX - 6} y={hy + 16} width={12} height={16} fill={SKIN} />
				{Array.from({length: 11}, (_, i) => {
					const a = rad(200 + i * 14);
					return <circle key={i} cx={headX + 29 * Math.cos(a)} cy={hy + 29 * Math.sin(a)} r={4.2} fill="#FFFDF4" stroke="#E8DFC6" strokeWidth={0.8} />;
				})}
				<circle cx={headX} cy={hy} r={23} fill={SKIN} />
				<path d={`M ${headX - 24} ${hy + 2} C ${headX - 26} ${hy - 30}, ${headX + 26} ${hy - 30}, ${headX + 24} ${hy + 2} C ${headX + 14} ${hy - 12}, ${headX - 14} ${hy - 12}, ${headX - 24} ${hy + 2} Z`} fill={HAIR} />
				<path d={`M ${headX} ${hy - 21} L ${headX} ${hy - 9}`} stroke={GOLD} strokeWidth={2} />
				<circle cx={headX} cy={hy - 8} r={3} fill={GOLD} />
				<circle cx={headX} cy={hy - 2} r={2.2} fill="#C0262D" />
				<path d={`M ${headX - 12} ${hy + 3} q 4 -4 8 0 M ${headX + 4} ${hy + 3} q 4 -4 8 0`} fill="none" stroke={HAIR} strokeWidth={2.6} strokeLinecap="round" />
				<path d={`M ${headX - 5} ${hy + 12} q 5 5 10 0`} fill="none" stroke="#8E1F22" strokeWidth={2.4} strokeLinecap="round" />
				<circle cx={headX - 13} cy={hy + 10} r={4} fill="#E5807A" opacity={0.5} />
				<circle cx={headX + 13} cy={hy + 10} r={4} fill="#E5807A" opacity={0.5} />
				{[-1, 1].map((s) => <path key={s} d={`M ${headX + s * 23} ${hy + 6} l 0 7`} stroke={GOLD} strokeWidth={4} strokeLinecap="round" />)}
				{arm(-1, pose.l)}
				{arm(1, pose.r)}
			</g>
		</svg>
	);
};

const SmallLamp: React.FC<{t: number; o: number}> = ({t, o}) => {
	const f = 1 + 0.08 * Math.sin(t * 12 + o) + 0.04 * Math.sin(t * 27 + o * 2);
	return (
		<svg width={70} height={70} viewBox="0 0 70 70">
			<ellipse cx={35} cy={30} rx={16} ry={20} fill="rgba(255,200,110,.22)" />
			<path d={`M 35 ${14 - 6 * (f - 1)} C 41 24, 41 30, 35 36 C 29 30, 29 24, 35 ${14 - 6 * (f - 1)} Z`} fill="#FFD27A" transform={`scale(1 ${f})`} style={{transformOrigin: '35px 36px'}} />
			<path d="M 12 38 C 16 54, 54 54, 58 38 C 46 42, 24 42, 12 38 Z" fill={GOLD_DEEP} stroke={GOLD} strokeWidth={2} />
		</svg>
	);
};

const Dancers: React.FC<{data: Data; t: number; k: number}> = ({data, t, k}) => {
	const {p, beat} = poseAt(t, data.songStart, data.songEnd);
	return (
		<div style={{position: 'absolute', left: 0, top: DANCE_Y, width: 1080, height: 300, opacity: k, transform: `translateY(${(1 - k) * 40}px)`}}>
			<div style={{position: 'absolute', left: 170, top: 0, transform: 'scale(1.25)', transformOrigin: '150px 272px'}}><Dancer pose={p} beat={beat} dress="#D23A6E" trim="#F6B73C" /></div>
			<div style={{position: 'absolute', left: 610, top: 0, transform: 'scaleX(-1) scale(1.25)', transformOrigin: '150px 272px'}}><Dancer pose={p} beat={beat} dress="#13897A" trim="#F6B73C" /></div>
			{[0, 1, 2].map((i) => <div key={i} style={{position: 'absolute', left: 470 + i * 35, top: 222 - (i === 1 ? 12 : 0), transform: 'scale(1.2)', transformOrigin: '35px 52px'}}><SmallLamp t={t} o={i * 1.7} /></div>)}
			<svg width={900} height={20} style={{position: 'absolute', left: 90, top: 284}}>
				<path d="M 0 10 L 900 10" stroke={GOLD} strokeWidth={2} opacity={0.7} />
				{Array.from({length: 19}, (_, i) => <circle key={i} cx={i * 50} cy={10} r={3} fill={GOLD} opacity={0.8} />)}
			</svg>
		</div>
	);
};

// --- the composition --------------------------------------------------------------------------------------------
const ARCH = {x: 150, y: 250, w: 780, h: 880};
const DANCE_Y = 1338;

export const SongReel: React.FC<{data: Data}> = ({data}) => {
	const ready = useFonts();
	const frame = useCurrentFrame();
	if (!ready) return null;
	const t = frame / FPS;
	const S = data.songStart;
	// the full-frame stage folds into the arch over 0.9 s at her first note
	const m = ease(interpolate(t, [S - 0.25, S + 0.65], [0, 1], clamp));
	const win = {x: m * ARCH.x, y: m * ARCH.y, w: 1080 + m * (ARCH.w - 1080), h: 1920 + m * (ARCH.h - 1920)};
	const r = m * ARCH.w / 2;
	const song = t >= S;
	const endK = ease(interpolate(t, [data.end[0], data.end[0] + 0.8], [0, 1], clamp));
	// the deepam covers, and a slow push in on her face in the lotus verse
	const cover = Math.max(0, ...data.covers.map(([a, b]) => env(t, a, b, 0.45, 0.45)));
	const lotus = data.header.find((h) => h[2] === 'lotus');
	const zoom = lotus ? 1 + 0.1 * Math.sin(Math.PI * interpolate(t, [lotus[0], lotus[1]], [0, 1], clamp)) : 1;
	// warm light sweeping across at the first note
	const sweep = interpolate(t, [S - 0.1, S + 1.3], [-0.6, 1.4], clamp);
	const rot = t * 2.2;
	const myk = spring({frame: frame - data.mygod[0] * FPS, fps: FPS, config: {damping: 9}});
	const myOut = interpolate(t, [data.mygod[1] + 0.2, data.mygod[1] + 0.6], [1, 0], clamp);

	return (
		<AbsoluteFill style={{background: MAROON, overflow: 'hidden'}}>
			{/* temple background: maroon to saffron, a slow mandala */}
			<AbsoluteFill style={{opacity: m, background: 'linear-gradient(180deg, #3A0A10 0%, #5E1416 40%, #8E2E16 75%, #B9561C 100%)'}}>
				<svg width={1500} height={1500} viewBox="-750 -750 1500 1500" style={{position: 'absolute', left: -210, top: 30, opacity: 0.13, transform: `rotate(${rot}deg)`}}>
					{Array.from({length: 24}, (_, i) => (
						<g key={i} transform={`rotate(${i * 15})`}>
							<path d="M 0 -200 C 60 -330, 60 -470, 0 -620 C -60 -470, -60 -330, 0 -200 Z" fill="none" stroke={GOLD} strokeWidth={3} />
							<circle cx={0} cy={-680} r={14} fill="none" stroke={GOLD} strokeWidth={3} />
						</g>
					))}
					<circle r={200} fill="none" stroke={GOLD} strokeWidth={3} />
					<circle r={720} fill="none" stroke={GOLD} strokeWidth={2} />
				</svg>
			</AbsoluteFill>

			{/* gold arch frame behind the window */}
			{m > 0 ? (
				<div style={{position: 'absolute', left: ARCH.x - 22, top: ARCH.y - 22, width: ARCH.w + 44, height: ARCH.h + 44, opacity: m,
					borderRadius: `${ARCH.w / 2 + 22}px ${ARCH.w / 2 + 22}px 34px 34px`, border: `5px solid ${GOLD}`, boxShadow: '0 18px 60px rgba(20,0,0,.5)'}}>
					<div style={{position: 'absolute', inset: 8, borderRadius: `${ARCH.w / 2 + 8}px ${ARCH.w / 2 + 8}px 24px 24px`, border: `2px solid ${GOLD_DEEP}`}} />
				</div>
			) : null}

			{/* the footage: full frame for the chat, then inside the arch */}
			<div style={{position: 'absolute', left: win.x, top: win.y, width: win.w, height: win.h, overflow: 'hidden', borderRadius: `${r}px ${r}px ${m * 20}px ${m * 20}px`,
				opacity: 1 - endK}}>
				<Footage data={data} frame={frame} w={win.w} h={win.h} zoom={zoom} filter={song ? 'saturate(1.06) sepia(0.10) brightness(1.03)' : 'saturate(1.04)'} />
				{cover > 0 ? <AbsoluteFill style={{opacity: cover}}><Deepam t={t} /></AbsoluteFill> : null}
				{sweep > -0.6 && sweep < 1.4 ? (
					<AbsoluteFill style={{background: `linear-gradient(115deg, transparent ${(sweep - 0.25) * 100}%, rgba(255,214,140,.55) ${sweep * 100}%, transparent ${(sweep + 0.25) * 100}%)`,
						mixBlendMode: 'screen'}} />
				) : null}
			</div>

			{!song ? <Intro data={data} t={t} frame={frame} /> : null}

			{song ? (
				<>
					<Header data={data} t={t} />
					<Dancers data={data} t={t} k={interpolate(t, [S + 0.3, S + 1.1], [0, 1], clamp) * (1 - endK)} />
					<div style={{position: 'absolute', left: 280, top: ARCH.y + ARCH.h + 18, opacity: interpolate(t, [S + 0.4, S + 1.2], [0, 0.85], clamp) * (1 - endK)}}>
						<Divider p={interpolate(t, [S + 0.4, S + 1.6], [0, 1], clamp)} />
					</div>
				</>
			) : null}

			<Subtitle data={data} t={t} song={song && t < data.songEnd} />

			{/* MY GOD! from the hall, then the end card */}
			{t >= data.mygod[0] && t < data.mygod[1] + 0.6 ? (
				<div style={{position: 'absolute', left: 0, width: 1080, top: 900, textAlign: 'center', fontFamily: 'Anton', fontSize: 150, color: GOLD, opacity: myOut,
					transform: `scale(${myk}) rotate(-4deg)`, textShadow: '0 0 3px rgba(30,5,0,1), 0 4px 0 #7A2A0C, 0 10px 26px rgba(20,0,0,.7)'}}>MY GOD!</div>
			) : null}
			{endK > 0 ? (
				<AbsoluteFill style={{opacity: endK, alignItems: 'center', justifyContent: 'center', flexDirection: 'column',
					background: 'radial-gradient(circle at 50% 42%, #FFF4DC 0%, #F6DDAE 55%, #E7B977 100%)'}}>
					<div style={{transform: `scale(${1 + 0.12 * interpolate(t, [data.end[0], data.total], [0, 1], clamp)})`, display: 'flex', flexDirection: 'column', alignItems: 'center', marginTop: -160}}>
						<div style={{filter: 'brightness(.55) saturate(1.4)'}}><Lotus p={interpolate(t, [data.end[0] + 0.2, data.end[0] + 1.8], [0, 1], clamp)} size={210} /></div>
						<div style={{fontFamily: 'Cinzel', fontWeight: 800, fontSize: 132, lineHeight: 1, color: '#7A1E14', letterSpacing: '0.08em', marginTop: 30, marginRight: '-0.08em'}}>YAZHINI</div>
						<div style={{marginTop: 26, filter: 'brightness(.55) saturate(1.4)'}}><Divider p={interpolate(t, [data.end[0] + 0.5, data.end[0] + 1.5], [0, 1], clamp)} width={420} /></div>
						<div style={{fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 600, fontSize: 64, color: INK, marginTop: 20}}>Kalaivani Nin Karunai</div>
					</div>
				</AbsoluteFill>
			) : null}
		</AbsoluteFill>
	);
};
