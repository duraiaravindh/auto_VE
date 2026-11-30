import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {Doodle} from './Styles';

// A reel5-style talking-head Reel driven by data from engine/reel5_build.py (all times are output seconds).
// The reel5 system: yellow condensed headlines over script kickers, grid paper with white-framed pictures,
// a cream card, small gold serif subtitles. Drawn in code: the phone, the bill, the draining bar, the orbiting
// sums and the choice card. No vignette or dark shading on the face.
const FPS = 30;
const YELLOW = '#F5C533';
const CREAM = '#FDFBE7';
const INK = '#2a2112';
const GOLD = '#F7D94C';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = (x: number) => 1 - Math.pow(1 - x, 3);
const pad = (n: number) => String(n).padStart(5, '0');

const fonts: [string, string, FontFaceDescriptors?][] = [
	['Anton', 'fonts/Anton-Regular.ttf'],
	['Script', 'fonts/Sacramento-Regular.ttf'],
	['Kaushan', 'fonts/KaushanScript-Regular.ttf'],
	['Crimson', 'fonts/CrimsonText-Regular.ttf'],
	['Montserrat', 'fonts/Montserrat-ExtraBold.ttf', {weight: '800'}],
	['Playfair', 'fonts/PlayfairDisplay-Italic-Variable.ttf', {weight: '400 900', style: 'italic'}],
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
const fit = (text: string, font: string, max: number, width: number) => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = font.replace('SIZE', '100px');
	return Math.min(max, (width / ctx.measureText(text).width) * 100);
};

type Data = {total: number; frames: number; face: number; seq: string; clips: Record<string, number>; shots: any[]; scenes: any[]; overlays: any[]; subs: any[]; endCard?: any};

// --- type --------------------------------------------------------------------------------------------
const DARK_EDGE = '0 0 3px rgba(0,0,0,.95), 0 3px 4px rgba(0,0,0,.8), 0 6px 22px rgba(0,0,0,.7)';
const LOOKS: Record<string, {font: string; css: (size: number) => React.CSSProperties}> = {
	yellow: {font: 'normal 400 SIZE Anton', css: () => ({fontFamily: 'Anton', color: YELLOW, textShadow: DARK_EDGE, letterSpacing: '0.01em'})},
	white: {font: 'normal 800 SIZE Montserrat', css: () => ({fontFamily: 'Montserrat', fontWeight: 800, color: 'white', textShadow: DARK_EDGE, letterSpacing: '-0.01em'})},
	// the gradient is painted on each word (Head's "paint"), because a clipped background is lost under the word animation
	fire: {font: 'normal 400 SIZE Anton', css: () => ({fontFamily: 'Anton', filter: 'drop-shadow(0 0 2px rgba(40,10,0,1)) drop-shadow(0 4px 3px rgba(40,10,0,.9)) drop-shadow(0 0 20px rgba(0,0,0,.6))'})},
	tender: {font: 'italic 800 SIZE Playfair', css: () => ({fontFamily: 'Playfair', fontStyle: 'italic', fontWeight: 800, color: '#FFF1CF', textShadow: '0 0 3px rgba(40,15,0,1), 0 3px 14px rgba(40,15,0,.95)'})},
	paper: {font: 'normal 400 SIZE Anton', css: () => ({fontFamily: 'Anton', color: INK, letterSpacing: '0.01em'})},
};

// Kicker in script over a headline whose words land one by one, then blur away (reel5)
const Head: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const length = (o.end - o.start) * FPS;
	const leave = interpolate(f, [length - 5, length], [0, 1], clamp);
	const look = LOOKS[o.paper ? 'paper' : o.look ?? 'yellow'];
	const size = fit(o.text, look.font, o.size ?? 170, o.width ?? 900);
	const words = o.text.split(' ');
	const head = (
		<div style={{position: 'absolute', top: o.top ?? (o.paper ? 170 : 214), left: 0, width: 1080, textAlign: 'center', opacity: 1 - leave, filter: leave ? `blur(${leave * 14}px)` : undefined}}>
			{o.kicker ? (
				<div style={{fontFamily: o.paper ? 'Script' : 'Kaushan', fontSize: o.paper ? 96 : 66, lineHeight: 1.1, color: o.paper ? INK : 'white', marginBottom: o.paper ? -8 : 2,
					WebkitTextStroke: o.paper ? `1.2px ${INK}` : undefined, textShadow: o.paper ? 'none' : '0 0 4px #000, 0 2px 12px rgba(0,0,0,1)',
					opacity: interpolate(f, [0, 4], [0, 1], clamp), transform: `translateY(${interpolate(f, [0, 6], [12, 0], {...clamp, easing: ease})}px)`}}>
					{o.kicker}
				</div>
			) : null}
			<div style={{fontSize: size, lineHeight: 1.08, whiteSpace: 'nowrap', ...look.css(size)}}>
				{words.map((w: string, i: number) => {
					const d = i * 3;
					const pop = spring({frame: f - d, fps: FPS, config: {damping: 13, stiffness: 240, mass: 0.55}});
					return (
						<span key={i} style={{display: 'inline-block', position: 'relative', margin: '0 .1em', opacity: f >= d ? 1 : 0, transform: `scale(${interpolate(pop, [0, 1], [0.72, 1])}) translateY(${interpolate(pop, [0, 1], [24, 0])}px)`}}>
							{o.paper ? <span style={{position: 'absolute', left: '-.08em', right: '-.08em', top: '52%', height: '42%', background: YELLOW, zIndex: -1, transformOrigin: 'left', borderRadius: 6, transform: `scaleX(${interpolate(f - d, [2, 9], [0, 1], {...clamp, easing: ease})}) rotate(-1.2deg)`}} /> : null}
							<span style={o.look === 'fire' && !o.paper
								? {position: 'relative', display: 'inline-block', padding: '0 .04em', backgroundImage: 'linear-gradient(180deg, #FFF16E 0%, #FFB21A 50%, #FF5A14 100%)', WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'}
								: {position: 'relative'}}>{w}</span>
						</span>
					);
				})}
			</div>
		</div>
	);
	// the doodle draws on its own full-frame layer, under the headline and clear of the head
	return o.doodle ? (
		<>
			{head}
			<div style={{position: 'absolute', inset: 0, opacity: 1 - leave}}>
				{/* a dark round plate, so thin white lines stay readable over the poster wall */}
				<div style={{position: 'absolute', left: (o.doodleX ?? 900) - 105, top: (o.doodleY ?? 600) - 105, width: 210, height: 210, borderRadius: '50%', background: 'rgba(18,12,6,.72)', border: `5px solid ${YELLOW}`,
					boxShadow: '0 6px 16px rgba(0,0,0,.45)', transform: `scale(${spring({frame: f, fps: FPS, config: {damping: 10, stiffness: 220, mass: 0.5}})})`}} />
				<Doodle name={o.doodle} f={f + 4} x={o.doodleX ?? 900} y={(o.doodleY ?? 600) - 4} scale={0.95} accent={YELLOW} />
			</div>
		</>
	) : head;
};

// Words stacked under each other, each popping on its spoken word
const Stack: React.FC<{o: any; t: number}> = ({o, t}) => {
	const length = (o.end - o.start) * FPS;
	const leave = interpolate((t - o.start) * FPS, [length - 5, length], [0, 1], clamp);
	return (
		<div style={{position: 'absolute', top: o.top ?? 200, left: 0, width: 1080, textAlign: 'center', opacity: 1 - leave, filter: leave ? `blur(${leave * 14}px)` : undefined}}>
			{o.lines.map(([text, at, look]: [string, number, string], i: number) => {
				const f = (t - at) * FPS;
				if (f < 0) return <div key={i} style={{height: 168}} />;
				const L = LOOKS[look === 'white' ? 'white' : 'yellow'];
				const size = fit(text, L.font, 130, 900);
				const pop = spring({frame: f, fps: FPS, config: {damping: 12, stiffness: 260, mass: 0.5}});
				return (
					<div key={i} style={{height: 168, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
						<div style={{fontSize: size, lineHeight: 1, whiteSpace: 'nowrap', ...L.css(size), transform: `scale(${interpolate(pop, [0, 1], [0.6, 1])})`}}>{text}</div>
					</div>
				);
			})}
		</div>
	);
};

// The month's salary as a bar that drains from full to almost nothing
const Drain: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const length = (o.end - o.start) * FPS;
	const enter = spring({frame: f, fps: FPS, config: {damping: 15, stiffness: 200, mass: 0.6}});
	const level = interpolate(f, [8, length - 6], [1, 0.1], {...clamp, easing: (x) => x * (2 - x)});
	const tint = level > 0.6 ? '#3DBE6A' : level > 0.3 ? '#F5B02E' : '#E5432B';
	const pulse = level < 0.3 ? 0.55 + 0.45 * Math.abs(Math.sin(f / 4)) : 1;
	return (
		<div style={{position: 'absolute', left: 190, top: o.top ?? 440, width: 700, opacity: enter * (1 - interpolate(f, [length - 5, length], [0, 1], clamp)), transform: `translateY(${(1 - enter) * -30}px)`}}>
			<div style={{position: 'relative', height: 62, borderRadius: 18, border: '6px solid white', background: 'rgba(15,10,6,.6)', boxShadow: '0 6px 18px rgba(0,0,0,.5)', overflow: 'hidden'}}>
				<div style={{position: 'absolute', left: 4, top: 4, bottom: 4, width: `calc(${level * 100}% - 8px)`, borderRadius: 10, background: tint, opacity: pulse}} />
				<div style={{position: 'absolute', left: 18, top: 0, bottom: 0, display: 'flex', alignItems: 'center', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 30, color: 'white', letterSpacing: '0.06em', textShadow: '0 2px 4px rgba(0,0,0,.8)'}}>SALARY</div>
				<div style={{position: 'absolute', right: 18, top: 0, bottom: 0, display: 'flex', alignItems: 'center', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 32, color: 'white', textShadow: '0 2px 4px rgba(0,0,0,.8)', fontVariantNumeric: 'tabular-nums'}}>{Math.round(level * 100)}%</div>
			</div>
			<div style={{position: 'absolute', right: -34, top: 14, width: 20, height: 34, borderRadius: 5, background: 'white'}} />
		</div>
	);
};

// Sums that keep running in the mind: symbols in dark bubbles, floating either side of the head
const SYMBOLS = ['+', '−', '×', '÷', '=', '%', '+', '−'];
const SPOTS = [[150, 640], [930, 600], [210, 880], [880, 860], [120, 1120], [960, 1110], [300, 470], [790, 450]];
const Orbit: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const length = (o.end - o.start) * FPS;
	const leave = interpolate(f, [length - 6, length], [0, 1], clamp);
	return (
		<AbsoluteFill style={{opacity: 1 - leave}}>
			{SYMBOLS.map((s, i) => {
				const at = i * 6;
				const pop = spring({frame: f - at, fps: FPS, config: {damping: 10, stiffness: 220, mass: 0.5}});
				if (f < at) return null;
				const [x, y] = SPOTS[i];
				const bob = Math.sin((f + i * 11) / 9) * 14;
				const size = 112 + (i % 3) * 14;
				return (
					<div key={i} style={{position: 'absolute', left: x - size / 2, top: y - size / 2 + bob, width: size, height: size, borderRadius: '50%', background: 'rgba(18,12,6,.62)', border: `4px solid ${i % 2 ? 'white' : YELLOW}`,
						display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 6px 16px rgba(0,0,0,.45)', transform: `scale(${pop}) rotate(${Math.sin((f + i * 7) / 14) * 10}deg)`}}>
						<span style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: size * 0.62, lineHeight: 1, color: i % 2 ? 'white' : YELLOW, marginTop: -size * 0.06}}>{s}</span>
					</div>
				);
			})}
		</AbsoluteFill>
	);
};

// --- scenes ------------------------------------------------------------------------------------------
const Grid: React.FC = () => (
	<AbsoluteFill style={{background: '#D3D6CF'}}>
		<AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(70,110,110,.28) 2px, transparent 2px), linear-gradient(90deg, rgba(70,110,110,.28) 2px, transparent 2px)', backgroundSize: '72px 72px'}} />
		<AbsoluteFill style={{background: 'radial-gradient(circle at 50% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,.22) 100%)'}} />
	</AbsoluteFill>
);
const clipSrc = (name: string, f: number, frames: number) => staticFile(`seq/${name}/${pad(Math.max(0, Math.min(Math.floor(f), frames - 1)))}.jpg`);

const Phone: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	const rise = spring({frame: f, fps: FPS, config: {damping: 15, stiffness: 150, mass: 0.7}});
	const nf = (t - s.notifyAt) * FPS;
	const drop = spring({frame: nf, fps: FPS, config: {damping: 12, stiffness: 210, mass: 0.6}});
	const buzz = nf >= 0 && nf < 10 ? Math.sin(nf * 2.6) * 7 * (1 - nf / 10) : 0;
	return (
		<AbsoluteFill>
			<Grid />
			<div style={{position: 'absolute', left: 330, top: 470, width: 420, height: 810, borderRadius: 62, background: '#111', padding: 16, boxSizing: 'border-box', boxShadow: '0 30px 70px rgba(0,0,0,.45)',
				transform: `translateY(${interpolate(rise, [0, 1], [1100, 0])}px) rotate(${-3 + buzz * 0.4}deg) translateX(${buzz}px)`}}>
				<div style={{position: 'relative', width: '100%', height: '100%', borderRadius: 50, overflow: 'hidden', background: 'linear-gradient(170deg, #2A3D66 0%, #6B4A8C 55%, #F0A35E 100%)'}}>
					<div style={{position: 'absolute', top: 18, left: '50%', width: 120, height: 30, marginLeft: -60, borderRadius: 16, background: '#111'}} />
					<div style={{position: 'absolute', top: 110, width: '100%', textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 110, color: 'rgba(255,255,255,.92)', letterSpacing: '-0.02em'}}>10:30</div>
					{nf >= 0 ? (
						<div style={{position: 'absolute', left: 18, right: 18, top: 300, borderRadius: 30, background: 'rgba(255,255,255,.96)', padding: '22px 22px', display: 'flex', alignItems: 'center', gap: 18,
							boxShadow: '0 10px 30px rgba(0,0,0,.35)', transform: `translateY(${interpolate(drop, [0, 1], [-320, 0])}px) scale(${interpolate(drop, [0, 1], [0.9, 1])})`}}>
							<div style={{width: 78, height: 78, flex: 'none', borderRadius: 20, background: YELLOW, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Arial', fontWeight: 700, fontSize: 52, color: INK}}>₹</div>
							<div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 36, color: INK, lineHeight: 1.1}}>{s.title}</div>
						</div>
					) : null}
					{nf >= 0 ? <div style={{position: 'absolute', left: '50%', top: 380, width: 10, height: 10, marginLeft: -5, borderRadius: '50%', boxShadow: `0 0 0 ${interpolate(nf, [0, 18], [0, 260], clamp)}px rgba(245,197,51,${interpolate(nf, [0, 18], [0.45, 0], clamp)})`}} /> : null}
				</div>
			</div>
		</AbsoluteFill>
	);
};

// Landscape clip kept whole, a soft blurred copy of it filling the frame, a slow push
const Wide: React.FC<{s: any; t: number; frames: number}> = ({s, t, frames}) => {
	const f = (t - s.start) * FPS;
	const src = clipSrc(s.clip, f, frames);
	const push = interpolate(f, [0, (s.end - s.start) * FPS], [1.02, 1.12], clamp);
	return (
		<AbsoluteFill style={{background: 'black'}}>
			<Img src={src} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', transform: 'scale(1.2)', filter: 'blur(30px) brightness(.62) saturate(1.15)'}} />
			<div style={{position: 'absolute', left: 0, top: 640, width: 1080, height: 608, overflow: 'hidden', boxShadow: '0 22px 60px rgba(0,0,0,.55)'}}>
				<Img src={src} style={{width: '100%', height: '100%', objectFit: 'cover', transform: `scale(${push})`, filter: 'sepia(.12) saturate(1.12) contrast(1.04)'}} />
			</div>
		</AbsoluteFill>
	);
};

// A bill on grid paper: each spend is stamped in, and the balance bar shrinks with it
const Bill: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	const land = spring({frame: f, fps: FPS, config: {damping: 15, stiffness: 170, mass: 0.7}});
	const steps = s.rows.map(([, at]: [string, number]) => spring({frame: (t - at) * FPS, fps: FPS, config: {damping: 14, stiffness: 200, mass: 0.6}}));
	const level = 1 - steps.reduce((a: number, k: number, i: number) => a + k * [0.32, 0.26, 0.27][i], 0);
	const tint = level > 0.6 ? '#3DBE6A' : level > 0.3 ? '#F5B02E' : '#E5432B';
	const zig = Array.from({length: 25}, (_, i) => `${(i / 24) * 100}% ${i % 2 ? 97 : 100}%`).join(', ');
	return (
		<AbsoluteFill>
			<Grid />
			<div style={{position: 'absolute', left: 150, top: 380, width: 780, height: 880, background: '#FFFDF3', boxShadow: '0 24px 60px rgba(0,0,0,.35)', clipPath: `polygon(0 0, 100% 0, ${zig.split(', ').reverse().join(', ')})`,
				transform: `translateY(${interpolate(land, [0, 1], [1000, 0])}px) rotate(-2deg)`, padding: '60px 64px', boxSizing: 'border-box'}}>
				{s.rows.map(([text, at]: [string, number], i: number) => {
					const k = steps[i];
					const rf = (t - at) * FPS;
					return (
						<div key={i} style={{position: 'relative', height: 150, borderBottom: `4px dashed rgba(42,33,18,.28)`, display: 'flex', alignItems: 'center', justifyContent: 'space-between', opacity: rf >= 0 ? 1 : 0.0}}>
							<div style={{fontFamily: 'Anton', fontSize: fit(text, 'normal 400 SIZE Anton', 92, 500), color: INK, transform: `translateX(${interpolate(k, [0, 1], [-60, 0])}px)`, opacity: k}}>{text}</div>
							<svg width={110} height={110} viewBox="-55 -55 110 110" style={{transform: `scale(${interpolate(rf, [0, 4, 8], [1.8, 0.92, 1], clamp)}) rotate(-8deg)`, opacity: rf >= 0 ? 1 : 0}}>
								<circle r={46} fill="none" stroke="#D93A2B" strokeWidth={7} />
								<path d="M-24 2 L-6 20 L26 -18" fill="none" stroke="#D93A2B" strokeWidth={11} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - interpolate(rf, [2, 9], [0, 1], clamp)} />
							</svg>
						</div>
					);
				})}
				<div style={{marginTop: 56, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 38, color: INK, letterSpacing: '0.08em'}}>{s.label}</div>
				<div style={{position: 'relative', marginTop: 14, height: 60, borderRadius: 16, border: `5px solid ${INK}`, overflow: 'hidden'}}>
					<div style={{position: 'absolute', left: 4, top: 4, bottom: 4, width: `calc(${level * 100}% - 8px)`, borderRadius: 9, background: tint}} />
				</div>
			</div>
		</AbsoluteFill>
	);
};

// White-framed picture landing on grid paper with a slight tilt, another photo behind it
const Framed: React.FC<{s: any; t: number; clips: Record<string, number>}> = ({s, t, clips}) => {
	const f = (t - s.start) * FPS;
	const land = spring({frame: f, fps: FPS, config: {damping: 15, stiffness: 170, mass: 0.7}});
	const under = spring({frame: f - 4, fps: FPS, config: {damping: 16, stiffness: 160, mass: 0.7}});
	return (
		<AbsoluteFill>
			<Grid />
			{s.under ? (
				<div style={{position: 'absolute', left: 170, top: 520, width: 800, height: 450, background: 'white', padding: 12, boxSizing: 'border-box', boxShadow: '0 16px 40px rgba(0,0,0,.3)', transform: `translateX(${interpolate(under, [0, 1], [900, 0])}px) rotate(7deg)`}}>
					<Img src={clipSrc(s.under, 40, clips[s.under])} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
				</div>
			) : null}
			<div style={{position: 'absolute', left: 50, top: 600, width: 980, height: 584, background: 'white', padding: 18, boxSizing: 'border-box', boxShadow: '0 22px 60px rgba(0,0,0,.42)', transform: `translateY(${interpolate(land, [0, 1], [900, 0])}px) rotate(${-1.8 * land}deg)`}}>
				<Img src={clipSrc(s.clip, f, clips[s.clip])} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
			</div>
		</AbsoluteFill>
	);
};

// Cream card: which one are you? Each answer lands on its spoken words, a marker swipe under it
const Choice: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	const row = ([text, at]: [string, number], letter: string, top: number) => {
		const rf = (t - at) * FPS;
		if (rf < 0) return null;
		const pop = spring({frame: rf, fps: FPS, config: {damping: 12, stiffness: 230, mass: 0.55}});
		const size = fit(text, 'normal 400 SIZE Anton', 128, 720);
		return (
			<div style={{position: 'absolute', left: 70, top, width: 940, height: 190, display: 'flex', alignItems: 'center', gap: 34, transform: `scale(${interpolate(pop, [0, 1], [0.7, 1])})`, opacity: Math.min(pop * 2, 1)}}>
				<div style={{width: 132, height: 132, flex: 'none', borderRadius: '50%', background: INK, color: YELLOW, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Anton', fontSize: 84}}>{letter}</div>
				<div style={{position: 'relative', fontFamily: 'Anton', fontSize: size, color: INK, whiteSpace: 'nowrap', lineHeight: 1}}>
					<span style={{position: 'absolute', left: '-.06em', right: '-.06em', top: '50%', height: '44%', background: YELLOW, borderRadius: 8, transformOrigin: 'left', transform: `scaleX(${interpolate(rf, [3, 11], [0, 1], {...clamp, easing: ease})}) rotate(-1deg)`}} />
					<span style={{position: 'relative'}}>{text}</span>
				</div>
			</div>
		);
	};
	const of = (t - s.or) * FPS;
	return (
		<AbsoluteFill style={{background: CREAM}}>
			<AbsoluteFill style={{backgroundImage: 'linear-gradient(rgba(42,33,18,.06) 2px, transparent 2px), linear-gradient(90deg, rgba(42,33,18,.06) 2px, transparent 2px)', backgroundSize: '72px 72px'}} />
			<div style={{position: 'absolute', top: 250, width: 1080, textAlign: 'center', fontFamily: 'Script', fontSize: 120, color: INK, WebkitTextStroke: `1.4px ${INK}`, opacity: interpolate(f, [0, 8], [0, 1], clamp)}}>tell me honestly</div>
			{row(s.a, 'A', 500)}
			{of >= 0 ? <div style={{position: 'absolute', top: 735, width: 1080, textAlign: 'center', fontFamily: 'Kaushan', fontSize: 92, color: '#B8501A', transform: `scale(${interpolate(of, [0, 5], [1.6, 1], clamp)})`, opacity: interpolate(of, [0, 3], [0, 1], clamp)}}>or</div> : null}
			{row(s.b, 'B', 900)}
		</AbsoluteFill>
	);
};

// Warm light sweeping across a big change (reel5's move into its cream card)
const Leak: React.FC<{f: number}> = ({f}) => {
	const p = interpolate(f, [0, 9], [0, 1], clamp);
	if (p >= 1) return null;
	return <AbsoluteFill style={{mixBlendMode: 'screen', opacity: interpolate(p, [0, 0.35, 1], [0, 0.9, 0]), background: `radial-gradient(ellipse 70% 90% at ${interpolate(p, [0, 1], [-10, 110])}% 50%, #FFD27A 0%, #FF8A2A 38%, rgba(0,0,0,0) 72%)`}} />;
};

// --- subtitles: gold serif on video over a soft strip; dark ink on paper ------------------------------
const SUB = 56;
const subLines = (text: string): string[] => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = `${SUB}px Crimson`;
	if (ctx.measureText(text).width <= 860) return [text];
	const words = text.split(' ');
	let best = 1;
	let score = Infinity;
	for (let i = 1; i < words.length; i++) {
		const worst = Math.max(ctx.measureText(words.slice(0, i).join(' ')).width, ctx.measureText(words.slice(i).join(' ')).width);
		if (worst < score) {
			score = worst;
			best = i;
		}
	}
	return [words.slice(0, best).join(' '), words.slice(best).join(' ')];
};
const Subs: React.FC<{data: Data; frame: number; paper: boolean}> = ({data, frame, paper}) => {
	const p = data.subs.find((x) => frame >= Math.round(x.start * FPS) && frame < Math.round(x.end * FPS));
	if (!p) return null;
	const lines = subLines(p.text);
	const k = interpolate(frame - p.start * FPS, [0, 3], [0, 1], clamp);
	const bottom = 1440;
	const top = bottom - lines.length * 64;
	return (
		<>
			{paper ? null : <div style={{position: 'absolute', left: 0, width: 1080, top: top - 34, height: lines.length * 64 + 62, background: 'linear-gradient(90deg, rgba(10,7,4,0) 0%, rgba(10,7,4,.5) 18%, rgba(10,7,4,.5) 82%, rgba(10,7,4,0) 100%)'}} />}
			<div style={{position: 'absolute', left: 110, width: 860, top, textAlign: 'center', fontFamily: 'Crimson', fontSize: SUB, lineHeight: '64px', color: paper ? INK : GOLD, opacity: k,
				textShadow: paper ? 'none' : '0 0 2px #000, 0 1px 2px #000, 1px 2px 3px rgba(0,0,0,.95), 0 0 9px rgba(0,0,0,.75)'}}>
				{lines.map((l, i) => <div key={i} style={{whiteSpace: 'nowrap'}}>{l}</div>)}
			</div>
		</>
	);
};

// --- the Reel ----------------------------------------------------------------------------------------
export const SalaryReel: React.FC<{data: Data}> = ({data}) => {
	const frame = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = frame / FPS;
	const on = (x: any) => frame >= Math.round(x.start * FPS) && frame < Math.round(x.end * FPS);
	const scene = data.scenes.find(on);
	const overlays = data.overlays.filter(on);
	const ending = frame >= data.face;

	const shots = data.shots;
	const si = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to));
	const shot = shots[si];
	const local = frame - shot.from;
	const span = Math.max(shot.to - shot.from, 1);
	const base = shot.zoomTo ? interpolate(local, [0, span], [shot.zoom, shot.zoomTo], {...clamp, easing: (x) => x * (2 - x)}) : shot.zoom * (1 + (0.025 * local) / span);
	const punch = shot.from && !shot.zoomTo ? interpolate(local, [0, 5], [1.05, 1], {...clamp, easing: ease}) : 1;
	const whip = [shot, shots[si + 1]].find((s) => s && s.in === 'whip' && Math.abs(frame + 0.5 - s.from) < 4);
	const w = whip ? Math.max(0, 1 - Math.abs(frame + 0.5 - whip.from) / 4) : 0;
	const slide = whip ? (frame < whip.from ? -1 : 1) * w * 150 : 0;
	const drain = overlays.find((o) => o.type === 'drain');
	const df = drain ? interpolate(t, [drain.start, drain.end], [0, 1], clamp) : 0;
	const sceneStart = scene ? Math.round(scene.start * FPS) : -99;
	const leakAt = scene && (scene.type === 'choice' || scene.type === 'wide') ? sceneStart : ending ? data.face : undefined;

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
			{!scene && !ending ? (
				<div style={{position: 'absolute', inset: 0, transformOrigin: '540px 900px', transform: `translateX(${slide}px) scale(${base * punch})`,
					filter: [w > 0 ? `url(#whip) brightness(${1 + 0.2 * w})` : '', df ? `saturate(${1 - 0.6 * df}) brightness(${1 - 0.06 * df})` : ''].join(' ').trim() || undefined}}>
					<Img src={staticFile(`seq/${data.seq}/${pad(Math.min(frame, data.face - 1))}.jpg`)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920}} />
				</div>
			) : null}
			{scene ? (
				// a slow push on every card, so a settled card never sits frozen
				<AbsoluteFill style={{transformOrigin: '540px 820px', transform: `scale(${interpolate(t, [scene.start, scene.end], [1, 1.06], clamp)})`}}>
					{scene.type === 'phone' ? <Phone s={scene} t={t} /> : null}
					{scene.type === 'wide' ? <Wide s={scene} t={t} frames={data.clips[scene.clip]} /> : null}
					{scene.type === 'bill' ? <Bill s={scene} t={t} /> : null}
					{scene.type === 'frame' ? <Framed s={scene} t={t} clips={data.clips} /> : null}
					{scene.type === 'choice' ? <Choice s={scene} t={t} /> : null}
				</AbsoluteFill>
			) : null}
			{ending && data.endCard ? (
				<AbsoluteFill style={{background: CREAM}}>
					<div style={{position: 'absolute', top: 700, width: 1080, textAlign: 'center', transform: `scale(${interpolate(frame - data.face, [0, data.frames - data.face], [1, 1.07], clamp)})`}}>
						<div style={{fontFamily: 'Script', fontSize: 104, color: INK, WebkitTextStroke: `1.3px ${INK}`, opacity: interpolate(frame - data.face, [0, 6], [0, 1], clamp)}}>{data.endCard.kicker}</div>
						<div style={{fontFamily: 'Anton', fontSize: 200, lineHeight: 1.05, color: YELLOW, textShadow: `3px 3px 0 ${INK}, -2px -2px 0 ${INK}, 2px -2px 0 ${INK}, -2px 2px 0 ${INK}, 0 8px 20px rgba(42,33,18,.3)`,
							transform: `scale(${interpolate(spring({frame: frame - data.face - 3, fps: FPS, config: {damping: 12, stiffness: 220, mass: 0.6}}), [0, 1], [0.7, 1])})`, opacity: frame - data.face >= 3 ? 1 : 0}}>{data.endCard.text}</div>
					</div>
				</AbsoluteFill>
			) : null}
			{!ending
				? overlays.map((o, i) => {
						if (o.type === 'head') return <Head key={i} o={o} t={t} />;
						if (o.type === 'stack') return <Stack key={i} o={o} t={t} />;
						if (o.type === 'drain') return <Drain key={i} o={o} t={t} />;
						if (o.type === 'orbit') return <Orbit key={i} o={o} t={t} />;
						return null;
					})
				: null}
			{!ending ? <Subs data={data} frame={frame} paper={!!scene && scene.type !== 'wide'} /> : null}
			{leakAt !== undefined && frame - leakAt >= 0 && frame - leakAt < 10 ? <Leak f={frame - leakAt} /> : null}
		</AbsoluteFill>
	);
};
