import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';

// 2026 Rewind, Episode 6 "Street Poster Print": a Reel about a stranger on the street saying "you speak well, post more".
// Graphics behave like riso-printed posters pasted onto the poster wall behind the speaker: fluoro pink + riso blue
// layers that slide into register, halftone dots, cream paper, yellow tape. Type: Archivo Black (posters),
// Caveat Brush (handwritten), Special Elite (the stranger's typed words), Poppins Bold (subtitles).
// Transitions: poster slap, print pass (pink then blue band sweep), paper rip. A drawn smile line bookends the Reel.
// Face frames carry only the soft face light (engine/face_light.py); no dark shading. Data from engine/reel5_build.py.
const FPS = 30;
const PINK = '#FF48B0';
const BLUE = '#0078BF';
const SUN = '#FFE14D';
const PAPER = '#FBF6EA';
const INK = '#16213B';
const GREY = '#E4E6EA';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = (x: number) => 1 - Math.pow(1 - x, 3);
const pad = (n: number) => String(n).padStart(5, '0');
const sp = (f: number, cfg = {damping: 11, stiffness: 240, mass: 0.6}) => spring({frame: f, fps: FPS, config: cfg});

const fonts: [string, string, FontFaceDescriptors?][] = [
	['Archivo', 'fonts/ArchivoBlack-Regular.ttf'],
	['Brush', 'fonts/CaveatBrush-Regular.ttf'],
	['Typed', 'fonts/SpecialElite-Regular.ttf'],
	['Poppins', 'fonts/Poppins-Bold.ttf', {weight: '700'}],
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
const measure = (text: string, font: string) => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = font;
	return ctx.measureText(text).width;
};
const fit = (text: string, family: string, max: number, width: number) => Math.min(max, (width / measure(text, `100px ${family}`)) * 100);

type Data = {total: number; frames: number; face: number; seq: string; shots: any[]; scenes: any[]; overlays: any[]; subs: any[]};
const frameSrc = (seq: string, f: number, face: number) => staticFile(`seq/${seq}/${pad(Math.max(0, Math.min(Math.round(f), face - 1)))}.jpg`);

// ---------- print materials ---------------------------------------------------------------------------
const DOTS = (c: string, size = 9, op = 0.16) => ({
	backgroundImage: `radial-gradient(${c} 28%, transparent 31%)`,
	backgroundSize: `${size}px ${size}px`,
	opacity: op,
});
const Halftone: React.FC<{c?: string; size?: number; op?: number}> = ({c = BLUE, size = 9, op = 0.13}) => (
	<div style={{position: 'absolute', inset: 0, ...DOTS(c, size, op), pointerEvents: 'none'}} />
);
const Tape: React.FC<{x: number; y: number; w?: number; rot?: number}> = ({x, y, w = 130, rot = -6}) => (
	<div style={{position: 'absolute', left: x - w / 2, top: y - 20, width: w, height: 40, background: 'rgba(255,225,77,.82)', transform: `rotate(${rot}deg)`,
		boxShadow: '0 1px 2px rgba(0,0,0,.12)', clipPath: 'polygon(2% 8%, 98% 0, 100% 92%, 0 100%)'}} />
);

// entrance: the sheet slaps onto the wall (big -> settle with a tiny overshoot), and peels away when it leaves
const slapIn = (t: number, at: number) => {
	const f = (t - at) * FPS;
	if (f < 0) return {s: 0, k: 0};
	const s = sp(f, {damping: 10, stiffness: 260, mass: 0.55});
	return {s: interpolate(s, [0, 1], [1.35, 1]), k: Math.min(1, f / 3)};
};
const peel = (t: number, end: number) => interpolate((end - t) * FPS, [0, 6], [1, 0], clamp);

// a paper sheet with tape, slapping in at `at`
const Sheet: React.FC<{x: number; y: number; w: number; h?: number; rot?: number; at: number; end: number; t: number; color?: string; tape?: boolean; children: React.ReactNode; pad?: number}> = ({
	x, y, w, h, rot = 0, at, end, t, color = PAPER, tape = true, children, pad: p = 26,
}) => {
	const {s, k} = slapIn(t, at);
	if (!k) return null;
	const out = peel(t, end);
	return (
		<div style={{position: 'absolute', left: x - w / 2, top: y, width: w, height: h, opacity: k,
			transformOrigin: '50% 0%', transform: `translateY(${-out * 60}px) rotate(${rot + out * -8}deg) scale(${s * (1 - out * 0.08)})`}}>
			<div style={{position: 'relative', background: color, padding: p, boxShadow: '6px 9px 0 rgba(10,20,40,.28)', height: h ? '100%' : undefined, overflow: 'hidden'}}>
				<Halftone c={color === PAPER ? BLUE : INK} op={0.07} size={8} />
				{children}
			</div>
			{tape ? (
				<>
					<Tape x={w * 0.12} y={-4} rot={-14} w={120} />
					<Tape x={w * 0.88} y={-4} rot={12} w={120} />
				</>
			) : null}
		</div>
	);
};

// riso type: a blue plate slides into register under the pink plate
const Riso: React.FC<{text: string; size: number; at: number; t: number; color?: string; under?: string; align?: 'center' | 'left'; family?: string}> = ({
	text, size, at, t, color = PINK, under = BLUE, align = 'center', family = 'Archivo',
}) => {
	const f = (t - at) * FPS;
	const reg = interpolate(f, [0, 8], [1, 0], {...clamp, easing: ease});
	const off = 0.055 * size;
	return (
		<div style={{position: 'relative', fontFamily: family, fontSize: size, lineHeight: 0.98, textAlign: align, whiteSpace: 'nowrap'}}>
			<div style={{position: 'absolute', left: 0, right: 0, top: 0, color: under, transform: `translate(${off + reg * 46}px, ${off + reg * 12}px)`, opacity: interpolate(f, [0, 2], [0, 1], clamp)}}>{text}</div>
			<div style={{position: 'relative', color, mixBlendMode: 'multiply'}}>{text}</div>
		</div>
	);
};

// ---------- overlays (on the face, in the clear wall above the head: y 110..600) ---------------------------
// poster: a pasted sheet with stacked lines, each slapping in at its spoken word
const Poster: React.FC<{o: any; t: number}> = ({o, t}) => {
	const w = o.w ?? 860;
	const inner = w - 56;
	return (
		<Sheet x={o.x ?? 540} y={o.y ?? 150} w={w} rot={o.rot ?? -2} at={o.start} end={o.end} t={t} color={o.paper ?? PAPER}>
			{o.kicker ? (
				<div style={{fontFamily: 'Brush', fontSize: o.kickerSize ?? 54, color: INK, textAlign: 'center', marginBottom: 6, opacity: interpolate((t - o.start) * FPS, [2, 6], [0, 1], clamp)}}>{o.kicker}</div>
			) : null}
			{o.lines.map(([text, at, look]: [string, number, string?], i: number) => {
				if (t < at) return <div key={i} style={{height: 0}} />;
				const {s} = slapIn(t, at);
				const size = fit(text, 'Archivo', o.size ?? 120, inner);
				const blue = look === 'blue';
				return (
					<div key={i} style={{transform: `scale(${s})`, margin: '4px 0'}}>
						{look === 'hand' ? (
							<div style={{fontFamily: 'Brush', fontSize: Math.min(84, size * 1.1), color: BLUE, textAlign: 'center', lineHeight: 1}}>{text}</div>
						) : (
							<Riso text={text} size={size} at={at} t={t} color={blue ? BLUE : PINK} under={blue ? PINK : BLUE} />
						)}
					</div>
				);
			})}
		</Sheet>
	);
};

// note: the stranger's words typed onto a small taped note, letter by letter
const Note: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - (o.typeAt ?? o.start)) * FPS;
	const n = Math.max(0, Math.floor(f * (o.cps ?? 1.6)));
	const shown = o.text.slice(0, n);
	const caret = n < o.text.length || Math.floor(f / 8) % 2 === 0;
	return (
		<Sheet x={o.x ?? 540} y={o.y ?? 160} w={o.w ?? 820} rot={o.rot ?? 1.5} at={o.start} end={o.end} t={t} pad={32}>
			{o.who ? <div style={{fontFamily: 'Brush', fontSize: 46, color: BLUE, marginBottom: 4}}>{o.who}</div> : null}
			<div style={{fontFamily: 'Typed', fontSize: o.size ?? 56, lineHeight: 1.22, color: INK, minHeight: (o.size ?? 56) * 1.22 * (o.rows ?? 2)}}>
				{shown}
				<span style={{opacity: caret ? 1 : 0, color: PINK}}>|</span>
			</div>
		</Sheet>
	);
};

// smile: a hand-drawn smile line that draws on (opening, and again at "made me smile this year")
const Smile: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const d = interpolate(f, [0, 14], [0, 1], {...clamp, easing: ease});
	const out = peel(t, o.end);
	const y = o.y ?? 150;
	return (
		<div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, opacity: 1 - out}}>
			<svg width={1080} height={700} style={{position: 'absolute', left: 0, top: y}}>
				<path d="M250 40 Q540 330 830 40" fill="none" stroke={BLUE} strokeWidth={34} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - d}
					transform="translate(10 12)" opacity={0.9} />
				<path d="M250 40 Q540 330 830 40" fill="none" stroke={PINK} strokeWidth={34} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - d} />
				{[250, 830].map((x, i) => (
					<circle key={i} cx={x} cy={40} r={interpolate(f, [12 + i * 2, 18 + i * 2], [0, 22], clamp)} fill={PINK} />
				))}
			</svg>
			{o.words
				? o.words.map(([text, at, look]: [string, number, string?], i: number) => {
						if (t < at) return null;
						const {s} = slapIn(t, at);
						return (
							<div key={i} style={{position: 'absolute', left: 60, right: 60, top: y + (look === 'hand' ? 250 : 60 + i * 0), transform: `scale(${s}) rotate(${look === 'hand' ? -3 : 0}deg)`}}>
								{look === 'hand' ? (
									<div style={{fontFamily: 'Brush', fontSize: 78, color: 'white', textAlign: 'center', textShadow: `4px 4px 0 ${INK}, -2px -2px 0 ${INK}, 2px -2px 0 ${INK}, -2px 2px 0 ${INK}`}}>{text}</div>
								) : null}
							</div>
						);
				  })
				: null}
		</div>
	);
};

// bubbles: grey comment bubbles that pop in around the top; a pink marker strikes them out at `strikeAt`
const BUB_SPOTS: [number, number, number][] = [[60, 150, -6], [380, 270, 3], [60, 410, 2], [430, 470, -2]];
const Bubbles: React.FC<{o: any; t: number}> = ({o, t}) => {
	const strike = o.strikeAt ? (t - o.strikeAt) * FPS : -1;
	const crumple = o.crumpleAt ? interpolate((t - o.crumpleAt) * FPS, [0, 7], [0, 1], clamp) : 0;
	const out = peel(t, o.end);
	return (
		<div style={{position: 'absolute', inset: 0, opacity: 1 - out}}>
			{o.items.map(([text, at, look]: [string, number, string?], i: number) => {
				if (t < at) return null;
				const [x, y, rot] = BUB_SPOTS[i % BUB_SPOTS.length];
				const s = sp((t - at) * FPS);
				const sc = s * (1 - crumple * 0.85);
				const stamp = look === 'stamp';
				const sw = interpolate(strike - i * 2, [0, 6], [0, 1], clamp);
				return (
					<div key={i} style={{position: 'absolute', left: x, top: y, transformOrigin: '50% 50%', transform: `rotate(${rot + crumple * 40 * (i % 2 ? 1 : -1)}deg) scale(${sc})`, opacity: 1 - crumple}}>
						{stamp ? (
							<div style={{fontFamily: 'Archivo', fontSize: 70, color: '#5E6470', border: '8px solid #5E6470', padding: '6px 22px', background: 'rgba(251,246,234,.95)', transform: 'rotate(-8deg)'}}>{text}</div>
						) : (
							<div style={{position: 'relative', background: GREY, color: '#30343c', fontFamily: 'Poppins', fontWeight: 700, fontSize: 46, padding: '20px 32px', borderRadius: 40,
								boxShadow: '5px 7px 0 rgba(10,20,40,.25)', whiteSpace: 'nowrap'}}>
								{text}
								<div style={{position: 'absolute', left: i % 2 ? undefined : 50, right: i % 2 ? 50 : undefined, bottom: -22, width: 0, height: 0,
									borderLeft: '18px solid transparent', borderRight: '18px solid transparent', borderTop: `26px solid ${GREY}`}} />
							</div>
						)}
						{sw > 0 ? (
							<svg width={600} height={60} style={{position: 'absolute', left: -20, top: '42%', overflow: 'visible'}}>
								<path d="M0 30 C 120 10, 260 50, 380 24 S 560 36, 620 20" fill="none" stroke={PINK} strokeWidth={16} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - sw} />
							</svg>
						) : null}
					</div>
				);
			})}
		</div>
	);
};

// thoughts: torn grey scraps with the worries, drifting gently around the top
const SCRAP_SPOTS: [number, number, number][] = [[50, 140, -4], [470, 215, 3], [70, 335, 2], [440, 445, -3]];
const Thoughts: React.FC<{o: any; t: number}> = ({o, t}) => {
	const out = peel(t, o.end);
	return (
		<div style={{position: 'absolute', inset: 0, opacity: 1 - out}}>
			{o.items.map(([text, at]: [string, number], i: number) => {
				if (t < at) return null;
				const [x, y, rot] = SCRAP_SPOTS[i % SCRAP_SPOTS.length];
				const s = sp((t - at) * FPS);
				const drift = Math.sin((t - at) * 1.4 + i) * 6;
				return (
					<div key={i} style={{position: 'absolute', left: x, top: y + drift, transform: `rotate(${rot}deg) scale(${s})`, transformOrigin: '50% 50%'}}>
						<div style={{background: PAPER, color: INK, fontFamily: 'Brush', fontSize: 56, padding: '14px 28px 18px', boxShadow: '5px 7px 0 rgba(10,20,40,.25)', whiteSpace: 'nowrap',
							clipPath: 'polygon(0 6%, 12% 0, 30% 5%, 52% 0, 70% 6%, 88% 1%, 100% 7%, 98% 94%, 80% 100%, 60% 94%, 40% 100%, 20% 95%, 2% 100%)'}}>
							{text}
						</div>
					</div>
				);
			})}
		</div>
	);
};

// stamp: a rubber stamp that thumps on
const Stamp: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const s = interpolate(f, [0, 3, 6], [2.2, 0.94, 1], clamp);
	const out = peel(t, o.end);
	const c = o.color ?? PINK;
	return (
		<div style={{position: 'absolute', left: o.x ?? 540, top: o.y ?? 470, transform: `translate(-50%, -50%) rotate(${o.rot ?? -8}deg) scale(${s})`, opacity: interpolate(f, [0, 2], [0, 1], clamp) * (1 - out)}}>
			<div style={{fontFamily: 'Archivo', fontSize: o.size ?? 64, color: c, border: `9px solid ${c}`, padding: '8px 26px', background: 'rgba(251,246,234,.95)', whiteSpace: 'nowrap', letterSpacing: 1}}>{o.text}</div>
		</div>
	);
};

// calendar: a torn month page with a handwritten note
const Calendar: React.FC<{o: any; t: number}> = ({o, t}) => (
	<Sheet x={o.x ?? 300} y={o.y ?? 140} w={430} rot={-4} at={o.start} end={o.end} t={t} pad={0}>
		<div style={{background: PINK, color: 'white', fontFamily: 'Archivo', fontSize: 58, textAlign: 'center', padding: '14px 0 10px'}}>{o.month}</div>
		<div style={{fontFamily: 'Archivo', fontSize: 150, color: BLUE, textAlign: 'center', lineHeight: 1.05, padding: '6px 0 0'}}>{o.year}</div>
		<div style={{display: 'grid', gridTemplateColumns: 'repeat(7, 1fr)', gap: 6, padding: '6px 26px 24px'}}>
			{Array.from({length: 21}).map((_, i) => (
				<div key={i} style={{height: 18, borderRadius: 3, background: i === 9 ? PINK : 'rgba(0,120,191,.18)'}} />
			))}
		</div>
	</Sheet>
);

// meter: confidence meter filling in pink blocks
const Meter: React.FC<{o: any; t: number}> = ({o, t}) => {
	const fill = interpolate(t, [o.fillAt ?? o.start + 0.4, (o.fillAt ?? o.start + 0.4) + (o.fillDur ?? 1.6)], [o.from ?? 0.25, 1], {...clamp, easing: ease});
	const N = 10;
	return (
		<Sheet x={540} y={o.y ?? 170} w={840} rot={1.5} at={o.start} end={o.end} t={t} pad={30}>
			<div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'baseline'}}>
				<div style={{fontFamily: 'Archivo', fontSize: 58, color: INK}}>{o.label}</div>
				<div style={{fontFamily: 'Archivo', fontSize: 70, color: PINK}}>{Math.round(fill * 100)}%</div>
			</div>
			<div style={{display: 'flex', gap: 10, marginTop: 14}}>
				{Array.from({length: N}).map((_, i) => {
					const on = fill * N > i + 0.5;
					return <div key={i} style={{flex: 1, height: 74, borderRadius: 8, border: `5px solid ${INK}`, background: on ? (i >= 8 ? BLUE : PINK) : 'transparent', transform: `scaleY(${on ? 1 : 0.86})`}} />;
				})}
			</div>
			{o.note ? <div style={{fontFamily: 'Brush', fontSize: 52, color: BLUE, marginTop: 10, textAlign: 'right', opacity: fill > 0.95 ? 1 : 0}}>{o.note}</div> : null}
		</Sheet>
	);
};

// pins: a pinned card in the middle with strings running out to people dots around the wall, one by one
const PIN_SPOTS: [number, number][] = [[130, 170], [950, 180], [110, 470], [970, 470], [300, 110], [790, 100]];
const Pins: React.FC<{o: any; t: number}> = ({o, t}) => {
	const out = peel(t, o.end);
	const cx = 540;
	const cy = 330;
	const k = sp((t - o.start) * FPS);
	return (
		<div style={{position: 'absolute', inset: 0, opacity: 1 - out}}>
			<svg width={1080} height={700} style={{position: 'absolute', left: 0, top: 0}}>
				{PIN_SPOTS.map(([x, y], i) => {
					const at = o.start + 0.5 + i * (o.step ?? 0.45);
					const d = interpolate((t - at) * FPS, [0, 8], [0, 1], {...clamp, easing: ease});
					if (d <= 0) return null;
					return (
						<g key={i}>
							<path d={`M${cx} ${cy} Q ${(cx + x) / 2} ${Math.max(cy, y) + 60} ${x} ${y}`} stroke={PINK} strokeWidth={7} fill="none" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - d} />
							<g transform={`translate(${x} ${y}) scale(${interpolate((t - at) * FPS, [6, 12], [0, 1], clamp)})`}>
								<circle r={46} fill={PAPER} stroke={BLUE} strokeWidth={8} />
								<circle cy={-10} r={13} fill={BLUE} />
								<path d="M-22 26 Q0 0 22 26" fill={BLUE} />
							</g>
						</g>
					);
				})}
			</svg>
			<div style={{position: 'absolute', left: cx - 170, top: cy - 70, width: 340, transform: `scale(${k}) rotate(-3deg)`, background: PINK, color: 'white', fontFamily: 'Archivo', fontSize: 54, textAlign: 'center',
				padding: '22px 10px', boxShadow: '6px 9px 0 rgba(10,20,40,.28)'}}>
				{o.label}
				<div style={{position: 'absolute', left: 150, top: -16, width: 34, height: 34, borderRadius: 17, background: SUN, border: `4px solid ${INK}`}} />
			</div>
		</div>
	);
};

// claps: big APPLAUSE letters bouncing on the claps
const Claps: React.FC<{o: any; t: number}> = ({o, t}) => {
	const out = peel(t, o.end);
	const f = (t - o.start) * FPS;
	const letters = o.text.split('');
	const size = fit(o.text, 'Archivo', 170, 960);
	return (
		<div style={{position: 'absolute', left: 0, width: 1080, top: o.y ?? 200, textAlign: 'center', opacity: 1 - out}}>
			<div style={{display: 'inline-flex', background: PAPER, padding: '18px 30px', boxShadow: '6px 9px 0 rgba(10,20,40,.28)', transform: `rotate(-2deg) scale(${sp(f)})`}}>
				{letters.map((ch: string, i: number) => {
					const beat = Math.max(0, Math.sin(((f - i * 1.5) / 7.5) * Math.PI));
					return (
						<span key={i} style={{display: 'inline-block', position: 'relative', fontFamily: 'Archivo', fontSize: size, lineHeight: 1, transform: `translateY(${-beat * 26}px) rotate(${(i % 2 ? 1 : -1) * beat * 6}deg)`}}>
							<span style={{position: 'absolute', left: 6, top: 6, color: BLUE}}>{ch}</span>
							<span style={{position: 'relative', color: PINK, mixBlendMode: 'multiply'}}>{ch}</span>
						</span>
					);
				})}
			</div>
			{o.under ? <div style={{fontFamily: 'Brush', fontSize: 66, color: 'white', marginTop: 18, textShadow: `3px 3px 0 ${INK}, -2px -2px 0 ${INK}, 2px -2px 0 ${INK}, -2px 2px 0 ${INK}`, opacity: interpolate(f, [8, 14], [0, 1], clamp)}}>{o.under}</div> : null}
		</div>
	);
};

// arrow: a hand-drawn arrow that draws itself (up for "boost", down for "your turn")
const Arrow: React.FC<{o: any; t: number}> = ({o, t}) => {
	const d = interpolate((t - o.start) * FPS, [0, 10], [0, 1], {...clamp, easing: ease});
	const out = peel(t, o.end);
	const up = o.dir === 'up';
	return (
		<svg width={220} height={300} style={{position: 'absolute', left: (o.x ?? 540) - 110, top: o.y ?? 300, opacity: 1 - out, overflow: 'visible', transform: up ? 'scaleY(-1)' : undefined}}>
			<path d="M110 10 C 60 90, 160 160, 110 270 M50 210 L110 275 L170 210" fill="none" stroke={o.color ?? SUN} strokeWidth={20} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - d}
				style={{filter: `drop-shadow(4px 5px 0 ${INK})`}} />
		</svg>
	);
};

// ---------- full-screen scenes ----------------------------------------------------------------------------
// street: a riso street at golden hour; a stranger seen from behind, a speech bubble typing the question
const Street: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	const pan = interpolate(t, [s.start, s.end], [0, -60]);
	const bub = s.bubbleAt ?? s.start + 0.4;
	const n = Math.max(0, Math.floor((t - bub) * FPS * 1.5));
	const text = s.text.slice(0, n);
	const B: [number, number, number, string][] = [[-40, 560, 300, BLUE], [230, 430, 260, '#3E8FCB'], [470, 620, 240, BLUE], [690, 380, 300, '#3E8FCB'], [960, 520, 260, BLUE]];
	return (
		<AbsoluteFill style={{background: `linear-gradient(180deg, #FFD3E8 0%, #FFE9C7 55%, ${PAPER} 100%)`, overflow: 'hidden'}}>
			<div style={{position: 'absolute', left: 640, top: 210, width: 300, height: 300, borderRadius: 150, background: SUN, opacity: 0.9, transform: `translateY(${-f * 0.3}px)`}} />
			<div style={{position: 'absolute', inset: 0, transform: `translateX(${pan}px)`}}>
				{B.map(([x, top, w, c], i) => (
					<div key={i} style={{position: 'absolute', left: x, top, width: w, bottom: 560, background: c, mixBlendMode: 'multiply'}}>
						{Array.from({length: 12}).map((_, j) => (
							<div key={j} style={{position: 'absolute', left: 30 + (j % 3) * (w / 3.4), top: 40 + Math.floor(j / 3) * 120, width: 46, height: 70, background: random(`w${i}${j}`) > 0.6 ? SUN : 'rgba(255,255,255,.35)'}} />
						))}
					</div>
				))}
				<div style={{position: 'absolute', left: -100, right: -100, bottom: 0, height: 560, background: '#6C7A96'}} />
				<div style={{position: 'absolute', left: -100, right: -100, bottom: 520, height: 40, background: PAPER}} />
				{Array.from({length: 8}).map((_, i) => (
					<div key={i} style={{position: 'absolute', left: i * 180 - 40, bottom: 270, width: 110, height: 18, background: PAPER, opacity: 0.85}} />
				))}
			</div>
			<Halftone c={INK} op={0.1} size={10} />
			{/* the stranger, from behind: head and shoulders in pink, no face */}
			<svg width={1080} height={900} style={{position: 'absolute', left: 0, bottom: 0}}>
				<g transform={`translate(${330} ${400 + Math.sin(f / 9) * 4}) scale(1.35)`}>
					<path d="M-210 560 C -210 300, -150 250, 0 240 C 150 250, 210 300, 210 560 Z" fill={PINK} />
					<path d="M-210 560 C -210 300, -150 250, 0 240 C 150 250, 210 300, 210 560 Z" fill="url(#hp)" />
					<ellipse cx={0} cy={130} rx={110} ry={128} fill="#3A2A2A" />
					<rect x={-40} y={220} width={80} height={40} fill="#7A4A35" />
				</g>
				<defs>
					<pattern id="hp" width={12} height={12} patternUnits="userSpaceOnUse">
						<circle cx={6} cy={6} r={2.6} fill={BLUE} opacity={0.35} />
					</pattern>
				</defs>
			</svg>
			{t >= bub ? (
				<div style={{position: 'absolute', left: 300, top: 860, width: 700, transform: `scale(${sp((t - bub) * FPS)})`, transformOrigin: '20% 100%'}}>
					<div style={{position: 'relative', background: 'white', border: `7px solid ${INK}`, borderRadius: 44, padding: '30px 36px', boxShadow: `8px 10px 0 ${INK}`}}>
						<div style={{fontFamily: 'Typed', fontSize: 64, lineHeight: 1.2, color: INK, minHeight: 154}}>
							{text}
							<span style={{color: PINK, opacity: Math.floor(f / 8) % 2 ? 1 : 0.2}}>|</span>
						</div>
						<div style={{position: 'absolute', left: 60, bottom: -50, width: 0, height: 0, borderLeft: '26px solid transparent', borderRight: '26px solid transparent', borderTop: `52px solid ${INK}`}} />
					</div>
				</div>
			) : null}
			{s.label ? (
				<div style={{position: 'absolute', left: 60, top: 150, transform: `rotate(-4deg) scale(${sp(f - 2)})`, background: PAPER, padding: '10px 26px', boxShadow: '5px 7px 0 rgba(10,20,40,.28)'}}>
					<div style={{fontFamily: 'Brush', fontSize: 62, color: BLUE}}>{s.label}</div>
				</div>
			) : null}
		</AbsoluteFill>
	);
};

// title: full-screen riso poster, 2026 REWIND / EPISODE 6, printed in two passes
const Title: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	const epAt = (s.epAt ?? s.start + 0.8) - s.start;
	return (
		<AbsoluteFill style={{background: PAPER, overflow: 'hidden'}}>
			<Halftone c={PINK} op={0.12} size={12} />
			<div style={{position: 'absolute', left: -200, top: 300, width: 1500, height: 620, background: BLUE, transform: `rotate(-8deg) translateX(${interpolate(f, [0, 8], [-1500, 0], {...clamp, easing: ease})}px)`, mixBlendMode: 'multiply'}} />
			<div style={{position: 'absolute', left: -200, top: 960, width: 1500, height: 260, background: PINK, transform: `rotate(-8deg) translateX(${interpolate(f, [3, 11], [1500, 0], {...clamp, easing: ease})}px)`, mixBlendMode: 'multiply'}} />
			{/* rewind mark: two triangles pointing back */}
			<svg width={420} height={220} style={{position: 'absolute', left: 330, top: 1330, transform: `scale(${sp(f - 6)}) translateX(${-Math.max(0, Math.sin(f / 4)) * 14}px)`}}>
				<path d="M200 20 L40 110 L200 200 Z" fill={INK} />
				<path d="M380 20 L220 110 L380 200 Z" fill={INK} />
			</svg>
			<div style={{position: 'absolute', left: 300, right: 300, top: 1600, height: 22, background: INK, opacity: interpolate(f, [8, 12], [0, 1], clamp)}} />
			<div style={{position: 'absolute', left: 0, right: 0, top: 380, transform: `rotate(-8deg) scale(${interpolate(sp(f - 4), [0, 1], [1.3, 1])})`, opacity: f >= 4 ? 1 : 0}}>
				<Riso text="2026" size={330} at={s.start + 4 / FPS} t={t} color={PAPER} under={INK} />
			</div>
			<div style={{position: 'absolute', left: 0, right: 0, top: 700, transform: `rotate(-8deg) scale(${interpolate(sp(f - 8), [0, 1], [1.3, 1])})`, opacity: f >= 8 ? 1 : 0}}>
				<Riso text="REWIND" size={230} at={s.start + 8 / FPS} t={t} color={SUN} under={INK} />
			</div>
			<div style={{position: 'absolute', left: 0, right: 0, top: 1010, textAlign: 'center', transform: `rotate(-8deg)`}}>
				{f >= epAt * FPS ? (
					<div style={{display: 'inline-block', fontFamily: 'Archivo', fontSize: 92, color: 'white', letterSpacing: 2,
						transform: `scale(${interpolate((f - epAt * FPS), [0, 3, 6], [2, 0.95, 1], clamp)})`}}>{s.ep}</div>
				) : null}
			</div>
		</AbsoluteFill>
	);
};

// end: a pasted follow poster with the handle and a tapped Follow button
const End: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	const tap = (s.tapAt ?? s.start + 1.2) - s.start;
	const tf = f - tap * FPS;
	const followed = tf >= 3;
	return (
		<AbsoluteFill style={{background: BLUE, overflow: 'hidden'}}>
			<Halftone c={PAPER} op={0.12} size={12} />
			<div style={{position: 'absolute', left: 90, right: 90, top: 520, transform: `rotate(-2deg) scale(${interpolate(sp(f), [0, 1], [1.3, 1])})`, background: PAPER, padding: '60px 40px 70px', boxShadow: '10px 14px 0 rgba(10,20,40,.35)', textAlign: 'center'}}>
				<Tape x={120} y={-6} rot={-14} w={170} />
				<Tape x={780} y={-6} rot={12} w={170} />
				<div style={{fontFamily: 'Brush', fontSize: 70, color: BLUE}}>{s.kicker}</div>
				<div style={{marginTop: 20}}>
					<Riso text={s.title} size={fit(s.title, 'Archivo', 140, 780)} at={s.start + 0.2} t={t} />
				</div>
				<div style={{fontFamily: 'Poppins', fontWeight: 700, fontSize: 50, color: INK, marginTop: 36}}>{s.handle}</div>
				<div style={{display: 'inline-block', marginTop: 40, padding: '22px 90px', borderRadius: 22, fontFamily: 'Poppins', fontWeight: 700, fontSize: 52,
					background: followed ? PAPER : PINK, color: followed ? INK : 'white', border: `5px solid ${followed ? INK : PINK}`, transform: `scale(${tf >= 0 && tf < 6 ? interpolate(tf, [0, 2, 6], [1, 0.9, 1]) : 1})`}}>
					{followed ? 'Following' : 'Follow'}
				</div>
				{tf >= -8 && tf < 10 ? (
					<div style={{position: 'absolute', left: 440, top: 760 + interpolate(tf, [-8, 0], [120, 0], clamp), width: 80, height: 80, borderRadius: 40, background: 'rgba(22,33,59,.35)',
						border: '4px solid white', transform: `scale(${tf >= 0 ? interpolate(tf, [0, 4], [1, 1.5], clamp) : 1})`, opacity: tf > 4 ? interpolate(tf, [4, 10], [1, 0], clamp) : 1}} />
				) : null}
			</div>
			{s.foot ? (
				<div style={{position: 'absolute', left: 0, right: 0, top: 1460, textAlign: 'center', fontFamily: 'Brush', fontSize: 74, color: 'white', opacity: interpolate(f, [20, 30], [0, 1], clamp)}}>{s.foot}</div>
			) : null}
		</AbsoluteFill>
	);
};

// ---------- transitions ------------------------------------------------------------------------------------
// print pass: a pink band then a blue band sweep diagonally across; the picture changes under them at frame 0
const Pass: React.FC<{f: number}> = ({f}) => {
	// f runs -7..7 around the cut
	const band = (c: string, d: number) => {
		const x = interpolate(f - d, [-7, 7], [-1900, 1900], clamp);
		return <div style={{position: 'absolute', left: x - 300, top: -400, width: 1500, height: 2800, background: c, transform: 'rotate(18deg)'}} />;
	};
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			{band(PINK, 0)}
			{band(BLUE, 3)}
		</AbsoluteFill>
	);
};
// paper rip: the scene above tears along a jagged line; top half lifts up and away, bottom half drops
const JAG = Array.from({length: 13}).map((_, i) => [i * 90, 930 + (i % 2 ? 40 : -40) + (i % 3) * 10]);
const ripTop = `polygon(0 0, 100% 0, ${JAG.slice().reverse().map(([x, y]) => `${(x / 1080) * 100}% ${(y / 1920) * 100}%`).join(', ')})`;
const ripBot = `polygon(${JAG.map(([x, y]) => `${(x / 1080) * 100}% ${(y / 1920) * 100}%`).join(', ')}, 100% 100%, 0 100%)`;

// ---------- subtitles: white Poppins on black plates, a *key* word with a pink marker swipe ---------------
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
const Subs: React.FC<{data: Data; frame: number}> = ({data, frame}) => {
	const p = data.subs.find((x) => frame >= Math.round(x.start * FPS) && frame < Math.round(x.end * FPS));
	if (!p) return null;
	const lines = wrap(p.text.replace(/\*([^*]+)\*/g, (_m, g: string) => g.split(' ').map((w) => `*${w}*`).join(' '))); // each word of a key phrase marked alone, so a wrap can't strand asterisks
	const lf = frame - p.start * FPS;
	const k = interpolate(lf, [0, 3], [0, 1], clamp);
	const swipe = interpolate(lf, [3, 9], [0, 100], clamp);
	const LH = 74;
	return (
		<div style={{position: 'absolute', left: 0, width: 1080, top: 1440 - lines.length * LH, textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 8}px)`}}>
			{lines.map((l, i) => (
				<div key={i} style={{height: LH}}>
					<span style={{display: 'inline-block', background: 'rgba(8,8,8,.84)', borderRadius: 10, padding: '4px 18px 6px', fontFamily: 'Poppins', fontWeight: 700, fontSize: SUB, lineHeight: '62px', color: 'white', whiteSpace: 'nowrap'}}>
						{l.split(/(\*[^*]+\*)/).map((part, j) =>
							part.startsWith('*') ? (
								<span key={j} style={{backgroundImage: `linear-gradient(${PINK}, ${PINK})`, backgroundRepeat: 'no-repeat', backgroundSize: `${swipe}% 40%`, backgroundPosition: '0 88%', padding: '0 4px'}}>{part.slice(1, -1)}</span>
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

// ---------- the Reel ------------------------------------------------------------------------------------------
export const StreetPoster: React.FC<{data: Data}> = ({data}) => {
	const frame = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = frame / FPS;
	const on = (x: any) => frame >= Math.round(x.start * FPS) && frame < Math.round(x.end * FPS);
	const scenes = data.scenes.map((s) => (s.type === 'end' ? {...s, end: data.total} : s));
	const scene = scenes.find(on);
	const overlays = data.overlays.filter(on);
	const sf = scene ? frame - Math.round(scene.start * FPS) : 0;

	const shots = data.shots;
	const si = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to));
	const shot = shots[si];
	const local = frame - shot.from;
	const span = Math.max(shot.to - shot.from, 1);
	const base = shot.zoomTo ? interpolate(local, [0, span], [shot.zoom, shot.zoomTo], {...clamp, easing: (x) => x * (2 - x)}) : shot.zoom * (1 + (0.02 * local) / span);
	// a short punch after every cut (hides the jump), and a paper-shake when a poster slaps on
	const punch = shot.from && !shot.zoomTo ? interpolate(local, [0, 5], [1.045, 1], {...clamp, easing: ease}) : 1;
	const slap = overlays.find((o) => o.shake && frame - Math.round(o.start * FPS) >= 0 && frame - Math.round(o.start * FPS) < 6);
	const shake = slap ? Math.sin((frame - Math.round(slap.start * FPS)) * 2.4) * interpolate(frame - Math.round(slap.start * FPS), [0, 6], [9, 0], clamp) : 0;

	const face = (
		<div style={{position: 'absolute', inset: 0, transformOrigin: '540px 900px', transform: `translate(${shake}px, ${shake * 0.4}px) scale(${base * punch})`}}>
			<Img src={frameSrc(data.seq, frame, data.face)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920}} />
		</div>
	);
	const sceneView = (s: any) => (
		<AbsoluteFill style={{transformOrigin: '540px 900px', transform: `scale(${interpolate(t, [s.start, s.end], [1, 1.04], clamp)})`}}>
			{s.type === 'street' ? <Street s={s} t={t} /> : null}
			{s.type === 'title' ? <Title s={s} t={t} /> : null}
			{s.type === 'end' ? <End s={s} t={t} /> : null}
		</AbsoluteFill>
	);
	// the rip: in the first 9 frames after a scene with out:'rip' ends, its torn halves fly off over the face
	const ripped = scenes.find((s) => s.out === 'rip' && frame - Math.round(s.end * FPS) >= 0 && frame - Math.round(s.end * FPS) < 10);
	const rf = ripped ? frame - Math.round(ripped.end * FPS) : 0;
	// the print pass straddles the start of a scene with in:'pass' (or the end of one with out:'pass')
	const passAt = scenes.flatMap((s) => [s.in === 'pass' ? Math.round(s.start * FPS) : null, s.out === 'pass' ? Math.round(s.end * FPS) : null]).filter((x) => x !== null) as number[];
	const pass = passAt.find((p) => Math.abs(frame - p) <= 7);
	// a scene with in:'slap' lands like a poster over the face
	const slapK = scene && scene.in === 'slap' && sf < 8 ? interpolate(sp(sf, {damping: 10, stiffness: 260, mass: 0.55}), [0, 1], [1.3, 1]) : 1;

	return (
		<AbsoluteFill style={{background: 'black', overflow: 'hidden'}}>
			{!scene || slapK !== 1 ? face : null}
			{scene ? <AbsoluteFill style={{transform: `scale(${slapK}) rotate(${(slapK - 1) * -8}deg)`, opacity: slapK !== 1 ? interpolate(sf, [0, 2], [0, 1], clamp) : 1}}>{sceneView(scene)}</AbsoluteFill> : null}
			{!scene
				? overlays.map((o, i) => {
						if (o.type === 'poster') return <Poster key={i} o={o} t={t} />;
						if (o.type === 'note') return <Note key={i} o={o} t={t} />;
						if (o.type === 'smile') return <Smile key={i} o={o} t={t} />;
						if (o.type === 'bubbles') return <Bubbles key={i} o={o} t={t} />;
						if (o.type === 'thoughts') return <Thoughts key={i} o={o} t={t} />;
						if (o.type === 'stamp') return <Stamp key={i} o={o} t={t} />;
						if (o.type === 'calendar') return <Calendar key={i} o={o} t={t} />;
						if (o.type === 'meter') return <Meter key={i} o={o} t={t} />;
						if (o.type === 'pins') return <Pins key={i} o={o} t={t} />;
						if (o.type === 'claps') return <Claps key={i} o={o} t={t} />;
						if (o.type === 'arrow') return <Arrow key={i} o={o} t={t} />;
						return null;
				  })
				: null}
			{ripped && !scene ? (
				<>
					<AbsoluteFill style={{clipPath: ripTop, transform: `translateY(${-ease(rf / 9) * 1100}px) rotate(${-ease(rf / 9) * 7}deg)`, transformOrigin: '0% 0%'}}>{sceneView(ripped)}</AbsoluteFill>
					<AbsoluteFill style={{clipPath: ripBot, transform: `translateY(${ease(rf / 9) * 1100}px) rotate(${ease(rf / 9) * 5}deg)`, transformOrigin: '100% 100%'}}>{sceneView(ripped)}</AbsoluteFill>
				</>
			) : null}
			{!scene || scene.subs ? <Subs data={data} frame={frame} /> : null}
			{pass !== undefined ? <Pass f={frame - pass} /> : null}
		</AbsoluteFill>
	);
};
