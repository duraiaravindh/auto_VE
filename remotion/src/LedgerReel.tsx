import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import CLIPS from './buffett_clips.json';

// "The Ledger": a newspaper-and-ledger tribute look (first used for the Warren Buffett Reel, buffett-v1).
// Cream newsprint, Cinzel mastheads, Playfair italic headlines, typewriter kickers, ledger-green and soft gold;
// B-roll sits in framed newspaper photos; a growth curve, a kindness network, a handwritten quote card.
// Transitions: a page turn, an ink blot, a paper slide; cuts back to the face carry a small punch.
// Subtitles: white Montserrat on black plates with one gold *key* word. Face frames carry only the soft face light.
const FPS = 30;
const PAPER = '#F2EADA';
const INK = '#1E1B16';
const GREEN = '#2E7D4F';
const DEEP = '#1C3527';
const GOLD = '#D9A93C';
const GOLD_TXT = '#F2C14E';
const RED = '#B3372C';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = (x: number) => 1 - Math.pow(1 - x, 3);
const pad = (n: number) => String(n).padStart(5, '0');
const sp = (f: number, cfg = {damping: 13, stiffness: 200, mass: 0.6}) => spring({frame: f, fps: FPS, config: cfg});

const fonts: [string, string, FontFaceDescriptors?][] = [
	['Montserrat', 'fonts/Montserrat-ExtraBold.ttf', {weight: '800'}],
	['PlayfairI', 'fonts/PlayfairDisplay-Italic-Variable.ttf', {weight: '400 900'}],
	['Cinzel', 'fonts/Cinzel-Variable.ttf', {weight: '400 900'}],
	['Cormorant', 'fonts/CormorantGaramond-Variable.ttf', {weight: '300 700'}],
	['Typewriter', 'fonts/SpecialElite-Regular.ttf'],
	['Hand', 'fonts/KaushanScript-Regular.ttf'],
	['Slab', 'fonts/AlfaSlabOne-Regular.ttf'],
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
const fit = (text: string, family: string, weight: string, max: number, width: number) => Math.min(max, (width / measure(text, `${weight} 100px ${family}`)) * 100);

type Data = {total: number; frames: number; face: number; seq: string; shots: any[]; scenes: any[]; overlays: any[]; subs: any[]};
const frameSrc = (seq: string, f: number, face: number) => staticFile(`seq/${seq}/${pad(Math.max(0, Math.min(Math.round(f), face - 1)))}.jpg`);

// --- paper ------------------------------------------------------------------------------------------------
const Paper: React.FC<{ledger?: boolean; tone?: string}> = ({ledger, tone = PAPER}) => (
	<AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 35%, #FBF6EA 0%, ${tone} 55%, #E4D7BC 100%)`}}>
		<AbsoluteFill style={{opacity: 0.5, background: 'repeating-linear-gradient(0deg, rgba(120,95,60,.05) 0 2px, transparent 2px 7px)'}} />
		{ledger ? (
			<>
				<AbsoluteFill style={{background: 'repeating-linear-gradient(0deg, rgba(46,125,79,.16) 0 2px, transparent 2px 64px)'}} />
				<div style={{position: 'absolute', left: 110, top: 0, width: 3, height: 1920, background: 'rgba(179,55,44,.35)'}} />
				<div style={{position: 'absolute', left: 118, top: 0, width: 3, height: 1920, background: 'rgba(179,55,44,.35)'}} />
			</>
		) : null}
	</AbsoluteFill>
);
const Rule: React.FC<{y: number; w?: number; double?: boolean; k?: number}> = ({y, w = 960, double, k = 1}) => (
	<div style={{position: 'absolute', left: 540 - (w * k) / 2, top: y, width: w * k, height: double ? 9 : 3, borderTop: `3px solid ${INK}`, borderBottom: double ? `2px solid ${INK}` : undefined}} />
);
const typed = (text: string, f: number, per = 1.2) => text.slice(0, Math.max(0, Math.floor(f / per)));

// --- B-roll photo: a frame folder made by stories/buffett-v1/broll.py, 1080x810 ------------------------------
const Clip: React.FC<{name: string; f: number; x: number; y: number; w: number; frame?: boolean; push?: number; total?: number}> = ({name, f, x, y, w, frame = true, push = 0.06, total}) => {
	const n = (CLIPS as Record<string, number>)[name] || 1;
	const h = (w * 3) / 4;
	const z = 1 + push * Math.min(f / (total || n), 1);
	return (
		<div style={{position: 'absolute', left: x, top: y, width: w, height: h, overflow: 'hidden', border: frame ? `4px solid ${INK}` : undefined, boxShadow: '0 18px 40px rgba(60,40,20,.28)', background: '#222'}}>
			<Img src={staticFile(`seq/${name}/${pad(Math.max(0, Math.min(Math.round(f), n - 1)))}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${z})`}} />
		</div>
	);
};

const Stamp: React.FC<{text: string; f: number; x: number; y: number; rot?: number; size?: number; color?: string}> = ({text, f, x, y, rot = -9, size = 92, color = RED}) => {
	if (f < 0) return null;
	const k = sp(f, {damping: 11, stiffness: 260, mass: 0.5});
	return (
		<div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${interpolate(k, [0, 1], [1.8, 1])})`, opacity: Math.min(1, k * 1.4) * 0.92}}>
			<div style={{border: `7px solid ${color}`, outline: `3px solid ${color}`, outlineOffset: 6, padding: '6px 26px 2px', fontFamily: 'Slab', fontSize: size, color, letterSpacing: 4, whiteSpace: 'nowrap', background: 'rgba(242,234,218,.55)'}}>{text}</div>
		</div>
	);
};

// --- scenes --------------------------------------------------------------------------------------------------
// the hook: an "In Memoriam" front page with the obituary shot as its photo
const Front: React.FC<{s: any; f: number}> = ({s, f}) => {
	const name = 'Warren Buffett';
	const hs = fit(name, 'PlayfairI', '800', 150, 940);
	const k = ease(Math.min(f / 8, 1));
	return (
		<AbsoluteFill>
			<Paper />
			<div style={{position: 'absolute', top: 96, width: 1080, textAlign: 'center', fontFamily: 'Cinzel', fontWeight: 900, fontSize: 86, letterSpacing: 10, color: INK}}>IN MEMORIAM</div>
			<Rule y={208} double />
			<div style={{position: 'absolute', top: 226, width: 1080, textAlign: 'center', fontFamily: 'Typewriter', fontSize: 34, letterSpacing: 5, color: INK}}>DECEMBER 2026 · OMAHA, NEBRASKA</div>
			<Rule y={278} />
			<div style={{position: 'absolute', top: 300, width: 1080, textAlign: 'center', fontFamily: 'PlayfairI', fontWeight: 800, fontSize: hs, lineHeight: 1.1, color: INK, letterSpacing: interpolate(k, [0, 1], [14, 0]), opacity: 0.5 + 0.5 * k}}>{name}</div>
			<div style={{position: 'absolute', top: 486, width: 1080, textAlign: 'center', fontFamily: 'Cinzel', fontWeight: 700, fontSize: 58, letterSpacing: 8, color: GREEN}}>1930 — 2026</div>
			<Clip name={s.clip} f={f} x={90} y={590} w={900} push={0.08} />
		</AbsoluteFill>
	);
};

// a framed newspaper photo with a kicker and a caption; "same" continues the previous page without re-animating it
const ClipScene: React.FC<{s: any; f: number; cf: number; t: number}> = ({s, f, cf, t}) => {
	const cap = s.caption || '';
	const cs = fit(cap, 'PlayfairI', '700', 70, 940);
	const ck = ease(interpolate(cf, [6, 16], [0, 1], clamp));
	return (
		<AbsoluteFill>
			<Paper />
			<Rule y={150} double k={ease(Math.min(cf / 10, 1))} />
			<div style={{position: 'absolute', top: 178, width: 1080, textAlign: 'center', fontFamily: 'Typewriter', fontSize: 46, letterSpacing: 6, color: INK, whiteSpace: 'pre'}}>
				{typed(s.kicker || '', cf, 0.7)}
			</div>
			<Rule y={246} k={ease(Math.min(cf / 10, 1))} />
			<Clip name={s.clip} f={f} x={60} y={286} w={960} />
			<div style={{position: 'absolute', top: 1032, width: 1080, textAlign: 'center', fontFamily: 'PlayfairI', fontWeight: 700, fontSize: cs, color: INK, opacity: ck, transform: `translateY(${(1 - ck) * 16}px)`}}>{cap}</div>
			{s.stamp ? <Stamp text={s.stamp} f={Math.round((t - s.stampAt) * FPS)} x={790} y={920} /> : null}
		</AbsoluteFill>
	);
};

// three-quarters to charity: the family photo and a pie filling to three quarters
const Pie: React.FC<{s: any; f: number; t: number}> = ({s, f, t}) => {
	const fill = ease(interpolate(t, [s.start + 0.5, s.start + 2.2], [0, 1], clamp)) * 0.75;
	const cx = 290;
	const cy = 1085;
	const r = 140;
	const a = fill * 2 * Math.PI;
	const ex = cx + r * Math.sin(a);
	const ey = cy - r * Math.cos(a);
	const lk = ease(interpolate(t, [s.start + 1.9, s.start + 2.4], [0, 1], clamp));
	return (
		<AbsoluteFill>
			<Paper />
			<Rule y={120} double />
			<div style={{position: 'absolute', top: 146, width: 1080, textAlign: 'center', fontFamily: 'Typewriter', fontSize: 46, letterSpacing: 6, color: INK}}>{typed('HIS BIGGEST DECISION', f, 0.7)}</div>
			<Rule y={214} />
			<Clip name={s.clip} f={f} x={120} y={248} w={840} />
			<svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
				<circle cx={cx} cy={cy} r={r} fill="#E7DCC4" stroke={INK} strokeWidth={5} />
				{fill > 0.001 ? <path d={`M${cx} ${cy} L${cx} ${cy - r} A${r} ${r} 0 ${a > Math.PI ? 1 : 0} 1 ${ex} ${ey} Z`} fill={GOLD} stroke={INK} strokeWidth={5} /> : null}
			</svg>
			<div style={{position: 'absolute', left: 480, top: 945, fontFamily: 'PlayfairI', fontWeight: 800, fontSize: 132, lineHeight: 1, color: GREEN}}>3/4</div>
			<div style={{position: 'absolute', left: 484, top: 1095, fontFamily: 'Typewriter', fontSize: 44, letterSpacing: 3, color: INK, opacity: lk, lineHeight: 1.25}}>
				OF ALL HE EARNED
				<br />
				TO CHARITY
			</div>
		</AbsoluteFill>
	);
};

// "Kindness compounds.": a handwritten letter on a deep green desk, written on as it is said
const Quote: React.FC<{s: any; f: number; t: number}> = ({s, f, t}) => {
	const w1 = interpolate(t, [57.75, 58.35], [0, 1], clamp);
	const w2 = interpolate(t, [58.45, 59.15], [0, 1], clamp);
	const sig = ease(interpolate(t, [58.9, 59.3], [0, 1], clamp));
	const rot = interpolate(f, [0, 78], [-2.4, -1.4], clamp);
	return (
		<AbsoluteFill style={{background: `radial-gradient(ellipse at 50% 42%, #2C4E3A 0%, ${DEEP} 60%, #12241A 100%)`}}>
			<div style={{position: 'absolute', left: 80, top: 330, width: 920, height: 900, transform: `rotate(${rot}deg) scale(${interpolate(f, [0, 78], [1, 1.04], clamp)})`, boxShadow: '0 30px 70px rgba(0,0,0,.45)', overflow: 'hidden'}}>
				<Paper ledger />
				<div style={{position: 'absolute', top: 70, width: 920, textAlign: 'center', fontFamily: 'Typewriter', fontSize: 40, letterSpacing: 6, color: INK}}>HIS LAST THANKSGIVING NOTE</div>
				<div style={{position: 'absolute', left: 80, top: 210, width: 800, fontFamily: 'Hand', fontSize: 150, lineHeight: 1.3, color: INK}}>
					<div style={{clipPath: `inset(-20% ${100 - w1 * 100}% -20% 0)`}}>Kindness</div>
					<div style={{clipPath: `inset(-20% ${100 - w2 * 100}% -20% 0)`, paddingLeft: 90}}>compounds.</div>
				</div>
				<svg width={920} height={900} style={{position: 'absolute', left: 0, top: 0}}>
					<path d="M170 640 C 360 610, 560 625, 820 600" stroke={GOLD} strokeWidth={9} fill="none" strokeLinecap="round" strokeDasharray={700} strokeDashoffset={700 * (1 - sig)} />
				</svg>
				<div style={{position: 'absolute', right: 80, top: 700, fontFamily: 'Cormorant', fontStyle: 'italic', fontWeight: 600, fontSize: 60, color: INK, opacity: sig}}>— Warren Buffett</div>
			</div>
		</AbsoluteFill>
	);
};

// one small act reaching many: a tree of dots spreading level by level on ledger paper
const LEVELS = [1, 2, 4, 8, 16];
const Network: React.FC<{s: any; f: number}> = ({s, f}) => {
	const ys = [300, 500, 700, 900, 1100];
	const pos = LEVELS.map((n, l) => Array.from({length: n}).map((_, i) => [70 + ((i + 0.5) * 940) / n, ys[l]]));
	const lvl = (l: number) => ease(interpolate(f, [4 + l * 11, 14 + l * 11], [0, 1], clamp));
	return (
		<AbsoluteFill>
			<Paper ledger />
			<svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
				{pos.slice(1).map((row, l) =>
					row.map(([x, y], i) => {
						const [px, py] = pos[l][Math.floor(i / 2)];
						const k = lvl(l + 1);
						return <line key={`${l}-${i}`} x1={px} y1={py} x2={px + (x - px) * k} y2={py + (y - py) * k} stroke={GREEN} strokeWidth={4} opacity={0.8} />;
					}),
				)}
				{pos.map((row, l) =>
					row.map(([x, y], i) => {
						const k = l === 0 ? sp(f) : sp(f - (14 + (l - 1) * 11));
						return <circle key={`c${l}-${i}`} cx={x} cy={y} r={Math.max(0, [40, 30, 24, 18, 13][l] * k)} fill={l === 0 ? GOLD : l % 2 ? GREEN : GOLD} stroke={INK} strokeWidth={3} />;
					}),
				)}
			</svg>
			<div style={{position: 'absolute', left: 610, top: 250, fontFamily: 'Hand', fontSize: 64, color: INK, opacity: ease(Math.min(f / 8, 1))}}>one small act</div>
			<div style={{position: 'absolute', top: 1160, width: 1080, textAlign: 'center', fontFamily: 'Typewriter', fontSize: 46, letterSpacing: 5, color: INK, opacity: ease(interpolate(f, [52, 60], [0, 1], clamp))}}>... MANY LIVES</div>
		</AbsoluteFill>
	);
};

const Follow: React.FC<{s: any; f: number}> = ({s, f}) => {
	const press = f > 18 && f < 26 ? 0.93 : 1;
	const done = f >= 22;
	const pulse = 1 + 0.02 * Math.sin(f / 6);
	return (
		<AbsoluteFill style={{transform: `scale(${interpolate(f, [0, 120], [1, 1.05], clamp)})`}}>
			<Paper />
			<div style={{position: 'absolute', top: 300, width: 1080, textAlign: 'center', fontFamily: 'Cinzel', fontWeight: 900, fontSize: 76, letterSpacing: 8, color: INK}}>THANK YOU</div>
			<Rule y={410} double />
			<div style={{position: 'absolute', top: 470, width: 1080, textAlign: 'center', fontFamily: 'PlayfairI', fontWeight: 700, fontSize: 92, lineHeight: 1.15, color: INK}}>
				More stories
				<br />
				like this one
			</div>
			<Rule y={720} />
			<div style={{position: 'absolute', top: 760, width: 1080, textAlign: 'center', fontFamily: 'Typewriter', fontSize: 50, letterSpacing: 2, color: GREEN}}>@duraiyoda_uraiyadal</div>
			<div style={{position: 'absolute', left: 290, top: 880, width: 500, height: 130, borderRadius: 65, background: done ? 'white' : INK, border: `5px solid ${INK}`, transform: `scale(${press * (done ? 1 : pulse)})`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 56, letterSpacing: 3, color: done ? INK : PAPER}}>
				{done ? 'FOLLOWING' : 'FOLLOW'}
			</div>
		</AbsoluteFill>
	);
};

// --- overlays on the face: paper cards in the top band, clear of the head -----------------------------------
const fadeOut = (o: any, t: number) => interpolate((o.end - t) * FPS, [0, 6], [0, 1], clamp);
const Card: React.FC<{o: any; t: number; top?: number; h: number; children: React.ReactNode; rot?: number}> = ({o, t, top = 96, h, children, rot = 0}) => {
	const f = (t - o.start) * FPS;
	const k = sp(f);
	return (
		<div style={{position: 'absolute', left: 60, top, width: 960, height: h, transform: `translateY(${(1 - k) * -60}px) rotate(${rot}deg)`, opacity: Math.min(1, k * 1.5) * fadeOut(o, t), boxShadow: '0 16px 36px rgba(0,0,0,.35)', overflow: 'hidden'}}>
			<Paper />
			{children}
		</div>
	);
};

const Tri: React.FC = () => (
	<svg width={30} height={26} style={{display: 'inline-block', margin: '0 18px 0 12px', verticalAlign: 'middle'}}>
		<path d="M15 2 L28 24 L2 24 Z" fill="#5CC98A" />
	</svg>
);
const Ticker: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const items = ['BERKSHIRE HATHAWAY', 'COCA-COLA', 'AMERICAN EXPRESS', 'APPLE', 'BANK OF AMERICA'];
	return (
		<Card o={o} t={t} h={250}>
			<div style={{position: 'absolute', left: 0, top: 0, width: 960, height: 84, background: INK, overflow: 'hidden'}}>
				<div style={{position: 'absolute', top: 20, left: 40 - f * 7, whiteSpace: 'nowrap', fontFamily: 'Typewriter', fontSize: 40, color: PAPER, letterSpacing: 2}}>
					{[...items, ...items].map((x, i) => (
						<span key={i}>
							{x}
							<Tri />
						</span>
					))}
				</div>
			</div>
			<div style={{position: 'absolute', top: 104, width: 960, textAlign: 'center', fontFamily: 'PlayfairI', fontWeight: 800, fontSize: fit("Among the world's richest", 'PlayfairI', '800', 88, 880), color: INK, whiteSpace: 'nowrap'}}>Among the world's richest</div>
		</Card>
	);
};

// growth curve on ledger paper; "kindness" mode adds a gold curve above the green one when the line turns
const curve = (w: number, h: number, steep: number) =>
	Array.from({length: 41})
		.map((_, i) => {
			const x = i / 40;
			const y = (Math.exp(steep * x) - 1) / (Math.exp(steep) - 1);
			return `${i ? 'L' : 'M'}${(x * w).toFixed(1)} ${(h - y * h).toFixed(1)}`;
		})
		.join(' ');
const Chart: React.FC<{o: any; t: number}> = ({o, t}) => {
	const gx = 120;
	const gy = 120;
	const W = 720;
	const H = 260;
	const g1 = interpolate(t, [o.start + 0.3, o.mode === 'money' ? o.end - 1.2 : o.start + 2.6], [0, 1], clamp);
	const g2 = o.kindAt ? interpolate(t, [o.kindAt, o.kindAt + 1.8], [0, 1], clamp) : 0;
	const title = o.mode === 'money' ? 'SMALL START · STEADY GROWTH' : 'WHAT COMPOUNDS';
	return (
		<Card o={o} t={t} h={460}>
			<Paper ledger />
			<div style={{position: 'absolute', top: 28, width: 960, textAlign: 'center', fontFamily: 'Typewriter', fontSize: 42, letterSpacing: 5, color: INK}}>{title}</div>
			<svg width={960} height={460} style={{position: 'absolute', left: 0, top: 0}}>
				<path d={`M${gx} ${gy - 10} L${gx} ${gy + H} L${gx + W + 20} ${gy + H}`} stroke={INK} strokeWidth={4} fill="none" />
				<g transform={`translate(${gx} ${gy})`}>
					<path d={curve(W, H, 3.2)} stroke={GREEN} strokeWidth={9} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - g1} />
					{o.kindAt ? <path d={curve(W, H, 4.6)} transform={`translate(0 -26)`} stroke={GOLD} strokeWidth={11} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - g2} /> : null}
				</g>
			</svg>
			<div style={{position: 'absolute', left: gx + 470, top: gy + 150, fontFamily: 'Hand', fontSize: 58, color: GREEN, opacity: ease(interpolate(g1, [0.75, 1], [0, 1], clamp))}}>{o.mode === 'money' ? 'his wealth' : 'money'}</div>
			{o.kindAt ? <div style={{position: 'absolute', left: gx + 250, top: gy - 30, fontFamily: 'Hand', fontSize: 64, color: '#9A6E12', opacity: ease(interpolate(g2, [0.6, 1], [0, 1], clamp))}}>kindness too</div> : null}
		</Card>
	);
};

const Note: React.FC<{o: any; t: number}> = ({o, t}) => {
	const w = interpolate(t, [o.start + 0.1, o.start + 1.3], [0, 1], clamp);
	return (
		<Card o={o} t={t} h={250} top={120} rot={-1.5}>
			<Paper ledger />
			<div style={{position: 'absolute', left: 0, top: 50, width: 960, textAlign: 'center', fontFamily: 'Hand', fontSize: fit(o.text, 'Hand', '400', 96, 860), whiteSpace: 'nowrap', color: INK, clipPath: `inset(-30% ${100 - w * 100}% -30% 0)`}}>{o.text}</div>
		</Card>
	);
};

const Strike: React.FC<{o: any; t: number}> = ({o, t}) => {
	const sk = ease(interpolate(t, [85.3, 85.7], [0, 1], clamp));
	const nk = ease(interpolate(t, [85.5, 85.9], [0, 1], clamp));
	const ws = fit(o.word, 'Cinzel', '900', 120, 820);
	return (
		<Card o={o} t={t} h={290}>
			<div style={{position: 'absolute', top: 40, width: 960, textAlign: 'center', fontFamily: 'Cinzel', fontWeight: 900, fontSize: ws, color: INK, letterSpacing: 4}}>{o.word}</div>
			<svg width={960} height={290} style={{position: 'absolute', left: 0, top: 0}}>
				<path d="M90 120 C 300 100, 620 140, 870 96" stroke={RED} strokeWidth={14} fill="none" strokeLinecap="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - sk} />
			</svg>
			<div style={{position: 'absolute', top: 178, width: 960, textAlign: 'center', fontFamily: 'Hand', fontSize: 76, color: RED, opacity: nk, transform: `rotate(-3deg) scale(${0.9 + 0.1 * nk})`}}>{o.note}</div>
		</Card>
	);
};

const Box: React.FC<{on: number}> = ({on}) => (
	<svg width={64} height={64} style={{position: 'absolute', left: 0, top: 2}}>
		<rect x={4} y={4} width={56} height={56} fill="none" stroke={INK} strokeWidth={5} />
		<path d="M14 32 L28 46 L54 12" stroke={GREEN} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - on} />
	</svg>
);
const Poll: React.FC<{o: any; t: number}> = ({o, t}) => {
	const a = ease(interpolate(t, [o.aAt, o.aAt + 0.3], [0, 1], clamp));
	const b = ease(interpolate(t, [o.bAt, o.bAt + 0.3], [0, 1], clamp));
	const c = sp((t - o.cAt) * FPS);
	const row = (k: number, text: string, y: number, tick: number) => (
		<div style={{position: 'absolute', left: 80, top: y, opacity: k, transform: `translateX(${(1 - k) * 40}px)`, height: 70}}>
			<Box on={tick} />
			<div style={{position: 'absolute', left: 92, top: 6, whiteSpace: 'nowrap', fontFamily: 'Typewriter', fontSize: 50, color: INK}}>{text}</div>
		</div>
	);
	return (
		<Card o={o} t={t} h={470} top={80}>
			<div style={{position: 'absolute', top: 26, width: 960, textAlign: 'center', fontFamily: 'PlayfairI', fontWeight: 800, fontSize: 92, color: INK}}>What is true success?</div>
			<div style={{position: 'absolute', left: 60, top: 150, width: 840, height: 3, background: INK}} />
			{row(a, 'Earning a lot of money', 186, 0)}
			{row(b, "Improving someone's life", 276, 0)}
			{t >= o.cAt ? (
				<div style={{position: 'absolute', left: 480 - 330, top: 372, width: 660, height: 74, borderRadius: 37, background: GREEN, transform: `scale(${c})`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 40, color: 'white', letterSpacing: 1}}>
					TELL ME IN THE COMMENTS
				</div>
			) : null}
		</Card>
	);
};

// --- subtitles: white Montserrat on black plates, one *key* word in gold --------------------------------------
const SUB = 50;
const SUB_FONT = `800 ${SUB}px Montserrat`;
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
	const lines = wrap(p.text);
	const k = interpolate(frame - p.start * FPS, [0, 3], [0, 1], clamp);
	const LH = 70;
	// a *key* phrase may break across lines: carry the gold state word by word
	let gold = false;
	const rendered = lines.map((l) =>
		l.split(' ').map((w) => {
			const opens = w.startsWith('*');
			if (opens) gold = true;
			const on = gold;
			if (w.slice(opens ? 1 : 0).includes('*')) gold = false;
			return {w: w.replace(/\*/g, ''), on};
		}),
	);
	return (
		<div style={{position: 'absolute', left: 0, width: 1080, top: 1440 - lines.length * LH, textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 8}px)`}}>
			{rendered.map((ws, i) => (
				<div key={i} style={{height: LH}}>
					<span style={{display: 'inline-block', background: 'rgba(8,8,8,.82)', borderRadius: 12, padding: '3px 18px 5px', fontFamily: 'Montserrat', fontWeight: 800, fontSize: SUB, lineHeight: '60px', color: 'white', whiteSpace: 'nowrap'}}>
						{ws.map((x, j) => (
							<React.Fragment key={j}>
								{j ? ' ' : ''}
								<span style={{color: x.on ? GOLD_TXT : 'white'}}>{x.w}</span>
							</React.Fragment>
						))}
					</span>
				</div>
			))}
		</div>
	);
};

// --- the Reel ------------------------------------------------------------------------------------------------
const TR = 10; // transition length in frames
export const LedgerReel: React.FC<{data: Data}> = ({data}) => {
	const frame = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = frame / FPS;
	const sStart = (s: any) => Math.round(s.start * FPS);
	const sEnd = (s: any) => (s.type === 'follow' ? data.frames : Math.round(s.end * FPS));
	const scene = data.scenes.find((s) => frame >= sStart(s) && frame < sEnd(s));
	const overlays = data.overlays.filter((o) => frame >= Math.round(o.start * FPS) && frame < Math.round(o.end * FPS));
	const sf = scene ? frame - sStart(scene) : 0;
	// a "same" page continues the previous one: its chrome keeps the previous page's clock
	const si = scene ? data.scenes.indexOf(scene) : -1;
	let head = si;
	while (head > 0 && data.scenes[head].same) head--;
	const cf = scene ? frame - sStart(data.scenes[head]) : 0;

	const shots = data.shots;
	const shi = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to));
	const shot = shots[shi];
	const local = frame - shot.from;
	const span = Math.max(shot.to - shot.from, 1);
	const base = shot.zoomTo ? interpolate(local, [0, span], [shot.zoom, shot.zoomTo], {...clamp, easing: (x) => x * (2 - x)}) : shot.zoom * (1 + (0.02 * local) / span);
	const prev = data.scenes.find((s) => frame >= sEnd(s) && frame - sEnd(s) < 6);
	const pf = prev ? frame - sEnd(prev) : local;
	const punch = (shot.from && !shot.zoomTo) || prev ? interpolate(pf, [0, 5], [1.05, 1], {...clamp, easing: ease}) : 1;

	const face = (
		<div style={{position: 'absolute', inset: 0, transformOrigin: '540px 900px', transform: `scale(${base * punch})`}}>
			<Img src={frameSrc(data.seq, frame, data.face)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920}} />
		</div>
	);

	// entrance: turn (page swings in about its left edge), ink (a blot opens from the middle), slide (paper lands from below)
	const kIn = scene && scene.in && scene.in !== 'cut' && sf < TR ? ease(sf / TR) : 1;
	// the hook page turns away to reveal the face
	const kOut = scene && scene.type === 'front' && sEnd(scene) - frame <= TR ? ease((sEnd(scene) - frame) / TR) : 1;
	const showFace = !scene || kIn < 1 || kOut < 1;
	let sceneStyle: React.CSSProperties = {};
	if (scene && kIn < 1) {
		if (scene.in === 'turn') sceneStyle = {transformOrigin: '0px 960px', transform: `perspective(2400px) rotateY(${(1 - kIn) * 95}deg)`};
		if (scene.in === 'slide') sceneStyle = {transform: `translateY(${(1 - kIn) * 1920}px) rotate(${(1 - kIn) * 6}deg)`};
		if (scene.in === 'ink') sceneStyle = {clipPath: `circle(${kIn * 1150}px at 540px 900px)`};
	}
	if (scene && kOut < 1) sceneStyle = {transformOrigin: '0px 960px', transform: `perspective(2400px) rotateY(${-(1 - kOut) * 95}deg)`};
	const inkRing = scene && scene.in === 'ink' && kIn < 1 ? <AbsoluteFill style={{background: DEEP, clipPath: `circle(${kIn * 1150 + 40}px at 540px 900px)`}} /> : null;

	return (
		<AbsoluteFill style={{background: 'black', overflow: 'hidden'}}>
			{showFace ? face : null}
			{inkRing}
			{scene ? (
				<AbsoluteFill style={sceneStyle}>
					<AbsoluteFill style={{transformOrigin: '540px 860px', transform: scene.type === 'follow' ? undefined : `scale(${interpolate(t, [scene.start, scene.end], [1, 1.03], clamp)})`}}>
						{scene.type === 'front' ? <Front s={scene} f={sf} /> : null}
						{scene.type === 'clip' ? <ClipScene s={scene} f={sf} cf={cf} t={t} /> : null}
						{scene.type === 'pie' ? <Pie s={scene} f={sf} t={t} /> : null}
						{scene.type === 'quote' ? <Quote s={scene} f={sf} t={t} /> : null}
						{scene.type === 'network' ? <Network s={scene} f={sf} /> : null}
						{scene.type === 'follow' ? <Follow s={scene} f={sf} /> : null}
					</AbsoluteFill>
				</AbsoluteFill>
			) : null}
			{!scene
				? overlays.map((o, i) => {
						if (o.type === 'ticker') return <Ticker key={i} o={o} t={t} />;
						if (o.type === 'chart') return <Chart key={i} o={o} t={t} />;
						if (o.type === 'note') return <Note key={i} o={o} t={t} />;
						if (o.type === 'strike') return <Strike key={i} o={o} t={t} />;
						if (o.type === 'poll') return <Poll key={i} o={o} t={t} />;
						return null;
					})
				: null}
			<Subs data={data} frame={frame} />
		</AbsoluteFill>
	);
};
