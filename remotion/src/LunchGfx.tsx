import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Sequence, cancelRender, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// Graphics for the long-form Koottanchoru videos (16:9). Every graphic is one item of a reel rendered back to back
// with a transparent background; engine/longform.py lays each piece over the edit at its own time.
// Look: the gold-on-black plates of the Reels, plus banana-leaf green for the series brand.
// Tamil text uses the system's Nirmala UI.
export const GOLD = '#F6C915';
export const LEAF = '#2F8F3A';
const INK = 'rgba(0,0,0,0.86)';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const useFonts = () => {
	const [handle] = useState(() => delayRender('fonts'));
	const [ready, setReady] = useState(false);
	useEffect(() => {
		const faces: [string, string, FontFaceDescriptors?][] = [
			['Montserrat', 'fonts/Montserrat-ExtraBold.ttf', {weight: '800'}],
			['PoppinsBlack', 'fonts/Poppins-Black.ttf', {weight: '900'}],
			['PoppinsB', 'fonts/Poppins-Bold.ttf', {weight: '700'}],
			['Anton', 'fonts/Anton-Regular.ttf'],
			['PlayfairI', 'fonts/PlayfairDisplay-Italic-Variable.ttf', {weight: '400 900', style: 'italic'}],
		];
		Promise.all(faces.map(([f, file, o]) => new FontFace(f, `url(${staticFile(file)})`, o).load().then((x) => document.fonts.add(x))))
			.then(() => document.fonts.load('700 60px "Nirmala UI"'))
			.then(() => setReady(true))
			.catch((e) => cancelRender(e));
	}, []);
	useEffect(() => {
		if (ready) continueRender(handle);
	}, [ready, handle]);
	return ready;
};

const hasTamil = (s: string) => /[஀-௿]/.test(s);
const font = (s: string, latin = 'Montserrat') => (hasTamil(s) ? '"Nirmala UI", sans-serif' : latin);

// in/out envelope shared by most graphics: pop in over ~6 frames, fade out over the last 6
const useLife = (dur: number) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const pop = spring({frame: f, fps, config: {damping: 13, stiffness: 180, mass: 0.6}});
	const out = interpolate(f, [dur - 6, dur], [1, 0], clamp);
	return {f, pop, out};
};

// big punchline: gold words on a black plate, optional white lead line above
const Punch: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {pop, out} = useLife(dur);
	const y = p.y ?? 760;
	const size = p.size ?? 86;
	return (
		<div style={{position: 'absolute', left: p.side === 'right' ? undefined : p.side === 'left' ? 50 : 0, right: p.side === 'left' ? undefined : p.side === 'right' ? 50 : 0, top: y,
			display: 'flex', flexDirection: 'column', alignItems: p.side === 'left' ? 'flex-start' : p.side === 'right' ? 'flex-end' : 'center', gap: 10, opacity: out,
			transformOrigin: p.side === 'left' ? 'left top' : p.side === 'right' ? 'right top' : 'center',
			transform: `scale(${interpolate(pop, [0, 1], [0.6, 1])}) rotate(${p.tilt ?? -2}deg)`}}>
			{p.lead ? (
				<div style={{fontFamily: font(p.lead, '"Segoe UI", sans-serif'), fontWeight: 700, fontSize: 40, color: 'white', background: INK, padding: '4px 18px 7px', borderRadius: 8}}>{p.lead}</div>
			) : null}
			<div style={{fontFamily: font(p.text), fontWeight: 800, fontSize: size, lineHeight: 1.12, color: p.color ?? GOLD, background: INK, padding: '6px 26px 12px', borderRadius: 12,
				whiteSpace: 'nowrap', boxShadow: '0 10px 30px rgba(0,0,0,.35)'}}>{p.text}</div>
		</div>
	);
};

// emoji burst at a point
const Emoji: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	const wob = Math.sin(f / 3) * 8 * interpolate(f, [0, 20], [1, 0.3], clamp);
	return (
		<div style={{position: 'absolute', left: (p.x ?? 960) - 90, top: (p.y ?? 300) - 90, width: 180, height: 180, fontSize: p.size ?? 140, lineHeight: '180px', textAlign: 'center',
			fontFamily: '"Segoe UI Emoji", sans-serif', opacity: out, transform: `scale(${pop}) rotate(${wob}deg)`}}>{p.text}</div>
	);
};

// character-select card: name + title slide in beside the frozen person
const Char: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	const left = p.side !== 'right';
	const slide = interpolate(pop, [0, 1], [left ? -700 : 700, 0]);
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{position: 'absolute', [left ? 'left' : 'right']: 70, bottom: 120, transform: `translateX(${slide}px)`, display: 'flex', flexDirection: 'column', alignItems: left ? 'flex-start' : 'flex-end', gap: 8}}>
				<div style={{fontFamily: 'PoppinsB', fontSize: 30, letterSpacing: '0.25em', color: 'white', background: LEAF, padding: '4px 16px', borderRadius: 6}}>{p.tag ?? 'PLAYER'}</div>
				<div style={{fontFamily: 'Anton', fontSize: 150, lineHeight: 1, color: GOLD, textShadow: '6px 6px 0 #000, 0 0 30px rgba(0,0,0,.5)'}}>{p.name}</div>
				<div style={{fontFamily: font(p.title, '"Segoe UI", sans-serif'), fontWeight: 700, fontSize: 44, color: 'white', background: INK, padding: '6px 18px 9px', borderRadius: 8,
					opacity: interpolate(f, [5, 10], [0, 1], clamp)}}>{p.title}</div>
			</div>
		</AbsoluteFill>
	);
};

// series sting: KOOTTANCHORU letters drop in on a leaf-green band, episode line under it (opaque card)
const Sting: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const word = p.word ?? 'KOOTTANCHORU';
	const out = interpolate(f, [dur - 8, dur], [1, 0], clamp);
	const band = spring({frame: f, fps, config: {damping: 16}});
	return (
		<AbsoluteFill style={{opacity: out, background: p.opaque ? '#111' : 'transparent', justifyContent: 'center', alignItems: 'center'}}>
			<div style={{position: 'absolute', left: 0, right: 0, top: 380, height: 300, background: LEAF, transform: `scaleX(${band})`, boxShadow: '0 20px 60px rgba(0,0,0,.45)'}} />
			<div style={{position: 'absolute', top: 400, display: 'flex', gap: 4}}>
				{word.split('').map((c: string, i: number) => {
					const s = spring({frame: f - 4 - i * 2, fps, config: {damping: 10, stiffness: 200}});
					return <span key={i} style={{fontFamily: 'Anton', fontSize: 220, lineHeight: 1.15, color: GOLD, textShadow: '7px 7px 0 #000', transform: `translateY(${interpolate(s, [0, 1], [-260, 0])}px)`, opacity: s}}>{c}</span>;
				})}
			</div>
			<div style={{position: 'absolute', top: 700, fontFamily: font(p.sub ?? '', 'PoppinsB'), fontWeight: 700, fontSize: 52, color: 'white', background: INK, padding: '6px 26px 10px', borderRadius: 10,
				opacity: interpolate(f, [24, 32], [0, 1], clamp)}}>{p.sub}</div>
			{p.emoji ? <div style={{position: 'absolute', top: 250, fontSize: 120, fontFamily: '"Segoe UI Emoji"', transform: `scale(${spring({frame: f - 20, fps})})`}}>{p.emoji}</div> : null}
		</AbsoluteFill>
	);
};

// chapter tag: slides in top-left, number on gold, title on black
const Chapter: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {pop, out} = useLife(dur);
	return (
		<div style={{position: 'absolute', left: 50, top: 50, display: 'flex', opacity: out, transform: `translateX(${interpolate(pop, [0, 1], [-900, 0])}px)`, boxShadow: '0 8px 24px rgba(0,0,0,.4)'}}>
			<div style={{fontFamily: 'Anton', fontSize: 58, color: '#000', background: GOLD, padding: '4px 22px', borderRadius: '10px 0 0 10px'}}>{p.n}</div>
			<div style={{fontFamily: font(p.title, 'PoppinsB'), fontWeight: 700, fontSize: 46, color: 'white', background: INK, padding: '12px 26px', borderRadius: '0 10px 10px 0'}}>{p.title}</div>
		</div>
	);
};

// running-gag counter pill, top-right; the number ticks from "from" to "to" with a bump
const Counter: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	const {fps} = useVideoConfig();
	const tick = p.to !== undefined && f >= (p.tickAt ?? 20);
	const bump = tick ? spring({frame: f - (p.tickAt ?? 20), fps, config: {damping: 8}}) : 0;
	return (
		<div style={{position: 'absolute', right: 50, top: 60, display: 'flex', alignItems: 'center', gap: 14, opacity: out, transform: `scale(${pop})`, transformOrigin: 'right top',
			background: INK, borderRadius: 40, padding: '10px 12px 10px 28px', boxShadow: '0 8px 24px rgba(0,0,0,.4)'}}>
			<div style={{fontFamily: 'PoppinsB', fontSize: 34, color: 'white'}}>{p.label}</div>
			<div style={{fontFamily: 'Anton', fontSize: 52, color: '#000', background: GOLD, borderRadius: 30, minWidth: 70, textAlign: 'center', padding: '0 16px',
				transform: `scale(${1 + 0.35 * Math.sin(Math.min(bump, 1) * Math.PI)})`}}>{tick ? p.to : p.from}</div>
		</div>
	);
};

// menu board: title + items ticking in one by one
const Menu: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	const {fps} = useVideoConfig();
	return (
		<div style={{position: 'absolute', right: 60, top: 140, width: 640, opacity: out, transform: `translateX(${interpolate(pop, [0, 1], [700, 0])}px) rotate(1.5deg)`,
			background: '#14281a', border: `6px solid ${GOLD}`, borderRadius: 18, padding: '26px 34px 30px', boxShadow: '0 20px 50px rgba(0,0,0,.5)'}}>
			<div style={{fontFamily: 'Anton', fontSize: 74, color: GOLD, letterSpacing: '0.04em', lineHeight: 1.1}}>{p.title ?? "TODAY'S MENU"}</div>
			<div style={{height: 4, background: GOLD, opacity: 0.6, margin: '10px 0 18px'}} />
			{(p.items ?? []).map((it: string, i: number) => {
				const s = spring({frame: f - 12 - i * 10, fps, config: {damping: 14}});
				return (
					<div key={i} style={{fontFamily: font(it, 'PoppinsB'), fontWeight: 700, fontSize: 44, color: 'white', lineHeight: 1.5, opacity: s, transform: `translateX(${interpolate(s, [0, 1], [40, 0])}px)`}}>
						<span style={{color: GOLD}}>{p.marks?.[i] ?? '•'}</span> {it}
					</div>
				);
			})}
		</div>
	);
};

// fact card: small heading + lines, bottom-left
const Fact: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {pop, out} = useLife(dur);
	return (
		<div style={{position: 'absolute', left: 60, bottom: p.top === undefined ? 210 : undefined, top: p.top, maxWidth: 900, opacity: out,
			transform: `translateY(${interpolate(pop, [0, 1], [p.top === undefined ? 300 : -300, 0])}px)`,
			background: INK, borderLeft: `12px solid ${GOLD}`, borderRadius: 12, padding: '20px 30px 24px', boxShadow: '0 12px 30px rgba(0,0,0,.45)'}}>
			<div style={{fontFamily: 'PoppinsB', fontSize: 30, letterSpacing: '0.18em', color: GOLD}}>{p.head ?? 'DID YOU KNOW?'}</div>
			{(p.lines ?? []).map((l: string, i: number) => (
				<div key={i} style={{fontFamily: font(l, 'PoppinsB'), fontWeight: 700, fontSize: i === 0 ? 50 : 38, color: 'white', lineHeight: 1.3, marginTop: 6}}>{l}</div>
			))}
		</div>
	);
};

// name tag (lower third)
const Tag: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {pop, out} = useLife(dur);
	const left = p.x ?? 80;
	return (
		<div style={{position: 'absolute', left, top: p.y ?? 860, opacity: out, transform: `scaleX(${pop})`, transformOrigin: 'left center', display: 'flex', flexDirection: 'column', gap: 4}}>
			<div style={{fontFamily: 'Anton', fontSize: 64, color: GOLD, background: INK, padding: '0 20px', borderRadius: 8, lineHeight: 1.25}}>{p.name}</div>
			{p.role ? <div style={{fontFamily: font(p.role, 'PoppinsB'), fontWeight: 700, fontSize: 32, color: 'white', background: LEAF, padding: '2px 14px 4px', borderRadius: 6, alignSelf: 'flex-start'}}>{p.role}</div> : null}
		</div>
	);
};

// full-screen cartoon time card ("4 MINUTES LATER...")
const Later: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const s = spring({frame: f, fps, config: {damping: 9, stiffness: 160}});
	const out = interpolate(f, [dur - 5, dur], [1, 0], clamp);
	return (
		<AbsoluteFill style={{background: p.bg ?? '#5B2BB5', opacity: out, justifyContent: 'center', alignItems: 'center'}}>
			<div style={{position: 'absolute', inset: 0, background: 'repeating-conic-gradient(from 0deg at 50% 50%, rgba(255,255,255,.08) 0deg 10deg, transparent 10deg 20deg)', transform: `rotate(${f * 0.6}deg) scale(2)`}} />
			<div style={{fontFamily: 'Anton', fontSize: 190, color: GOLD, textShadow: '9px 9px 0 #000', transform: `scale(${s}) rotate(-4deg)`, textAlign: 'center', lineHeight: 1.05}}>{p.text}</div>
		</AbsoluteFill>
	);
};

// replay tag while a slow-motion replay plays
const Replay: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop, out} = useLife(dur);
	const blink = Math.floor(f / 10) % 2 === 0 ? 1 : 0.35;
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{position: 'absolute', left: 50, top: 50, display: 'flex', alignItems: 'center', gap: 14, transform: `scale(${pop})`, transformOrigin: 'left top'}}>
				<div style={{width: 30, height: 30, borderRadius: 15, background: '#E53935', opacity: blink}} />
				<div style={{fontFamily: 'Anton', fontSize: 64, color: 'white', textShadow: '4px 4px 0 #000'}}>{p.text ?? 'REPLAY'}</div>
				<div style={{fontFamily: 'PoppinsB', fontSize: 34, color: '#000', background: GOLD, padding: '2px 14px', borderRadius: 6}}>{p.speed ?? '0.5x'}</div>
			</div>
			<div style={{position: 'absolute', inset: 20, border: '4px solid rgba(255,255,255,.55)', borderRadius: 16}} />
		</AbsoluteFill>
	);
};

// end screen: leaves room for YouTube's end-screen elements (video box left, subscribe circle right)
const End: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {f, pop} = useLife(dur + 100);
	return (
		<AbsoluteFill style={{background: 'rgba(10,20,12,0.72)'}}>
			<div style={{position: 'absolute', top: 90, left: 0, right: 0, textAlign: 'center', fontFamily: 'Anton', fontSize: 120, color: GOLD, textShadow: '6px 6px 0 #000', transform: `scale(${pop})`}}>{p.title ?? 'WATCH PART 2'}</div>
			<div style={{position: 'absolute', left: 150, top: 330, width: 900, height: 506, border: `8px dashed ${GOLD}`, borderRadius: 18, opacity: 0.9}} />
			<div style={{position: 'absolute', right: 230, top: 380, width: 400, height: 400, borderRadius: 200, border: `8px dashed white`, opacity: 0.9}} />
			<div style={{position: 'absolute', left: 150, top: 860, width: 900, textAlign: 'center', fontFamily: 'PoppinsB', fontSize: 44, color: 'white', opacity: interpolate(f, [15, 25], [0, 1], clamp)}}>{p.left ?? 'Next episode ▶'}</div>
			<div style={{position: 'absolute', right: 230, top: 810, width: 400, textAlign: 'center', fontFamily: 'PoppinsB', fontSize: 44, color: 'white', opacity: interpolate(f, [15, 25], [0, 1], clamp)}}>{p.right ?? 'Subscribe'}</div>
		</AbsoluteFill>
	);
};

// small corner badge (e.g. "5× speed" on a sped-up shot)
const Badge: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {out} = useLife(dur);
	return (
		<div style={{position: 'absolute', right: 50, top: 50, opacity: out, fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 34, color: '#000', background: GOLD,
			borderRadius: 8, padding: '4px 14px'}}>{p.text}</div>
	);
};

// name labels pinned above people in a wide shot: [{name, x, y}] in frame pixels
const Labels: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const out = interpolate(f, [dur - 8, dur], [1, 0], clamp);
	return (
		<AbsoluteFill style={{opacity: out}}>
			{(p.people ?? []).map((m: any, i: number) => {
				const s = spring({frame: f - i * 4, fps, config: {damping: 14, stiffness: 160}});
				return (
					<div key={i} style={{position: 'absolute', left: m.x, top: m.y, transform: `translate(-50%, -100%) scale(${s})`, transformOrigin: '50% 100%',
						display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
						<div style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 30, color: '#000', background: GOLD, borderRadius: 8, padding: '3px 12px', whiteSpace: 'nowrap',
							boxShadow: '0 4px 14px rgba(0,0,0,.35)'}}>{m.name}</div>
						<div style={{width: 0, height: 0, borderLeft: '9px solid transparent', borderRight: '9px solid transparent', borderTop: `10px solid ${GOLD}`}} />
					</div>
				);
			})}
		</AbsoluteFill>
	);
};

// cinematic letterbox: black bars glide in and out (for the emotional moments)
const Bars: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const h = (p.h ?? 132) * interpolate(f, [0, 18, dur - 18, dur], [0, 1, 1, 0], clamp);
	return (
		<AbsoluteFill>
			<div style={{position: 'absolute', left: 0, right: 0, top: 0, height: h, background: '#000'}} />
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: h, background: '#000'}} />
		</AbsoluteFill>
	);
};

// quiet time note, top-left ("Earlier that day..."): italic serif on a soft plate, fades in and out
const Note: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const o = interpolate(f, [0, 12, dur - 12, dur], [0, 1, 1, 0], clamp);
	return (
		<div style={{position: 'absolute', left: 60, top: 60, opacity: o, fontFamily: 'PlayfairI', fontStyle: 'italic', fontWeight: 600, fontSize: 52, color: 'white',
			background: 'rgba(0,0,0,0.55)', padding: '8px 26px 12px', borderRadius: 10, transform: `translateY(${interpolate(f, [0, 12], [10, 0], clamp)}px)`}}>{p.text}</div>
	);
};

// meme caption slammed onto the frame ("PLOT TWIST", "BRUH"): big outlined letters that land with a small shake
const Stamp: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const land = spring({frame: f, fps, config: {damping: 11, stiffness: 260, mass: 0.7}});
	const shake = f > 3 && f < 12 ? Math.sin(f * 2.7) * (12 - f) * 1.2 : 0;
	const out = interpolate(f, [dur - 6, dur], [1, 0], clamp);
	return (
		<div style={{position: 'absolute', left: p.side === 'right' ? undefined : p.side === 'left' ? 60 : p.x ?? 960, right: p.side === 'right' ? 60 : undefined, top: p.y ?? 190, opacity: out,
			transformOrigin: p.side === 'left' ? 'left center' : p.side === 'right' ? 'right center' : 'center',
			transform: `translate(${p.side ? '0' : '-50%'}, -50%) translate(${shake}px, ${shake * 0.6}px) scale(${interpolate(land, [0, 1], [2.4, 1])}) rotate(${p.tilt ?? -6}deg)`}}>
			<div style={{fontFamily: font(p.text, 'Anton'), fontSize: p.size ?? 120, lineHeight: 1.05, color: p.color ?? GOLD, whiteSpace: 'nowrap', textAlign: 'center',
				WebkitTextStroke: '6px #000', paintOrder: 'stroke fill', textShadow: '8px 8px 0 #000, 0 0 40px rgba(0,0,0,.45)'}}>{p.text}</div>
			{p.sub ? (
				<div style={{fontFamily: font(p.sub, 'PoppinsB'), fontWeight: 700, fontSize: 40, color: 'white', background: INK, padding: '4px 18px 7px', borderRadius: 8,
					margin: '8px auto 0', width: 'fit-content', whiteSpace: 'nowrap'}}>{p.sub}</div>
			) : null}
		</div>
	);
};

// live-stream style reactions: a handful of emojis float up one side of the frame, wobbling, and fade
const Float: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const marks: string[] = Array.from(p.text ?? '😂').length > 1 ? Array.from(p.text) : [p.text ?? '😂'];
	const n = p.n ?? 9;
	const right = (p.side ?? 'right') === 'right';
	return (
		<AbsoluteFill>
			{Array.from({length: n}).map((_, i) => {
				const born = Math.round((i * (dur - 30)) / n);
				const life = f - born;
				if (life < 0) return null;
				const span = 42;
				const k = life / span;
				if (k > 1) return null;
				const seed = Math.sin(i * 12.9898) * 43758.5453;
				const r = seed - Math.floor(seed);
				const x = (right ? 1920 - 120 - r * 150 : 120 + r * 150) + Math.sin(life / 5 + i) * 18;
				const y = 1000 - k * 620;
				const s = interpolate(life, [0, 6], [0.3, 1], clamp) * (0.8 + r * 0.5);
				return (
					<div key={i} style={{position: 'absolute', left: x - 50, top: y - 50, width: 100, height: 100, fontSize: 84, lineHeight: '100px', textAlign: 'center',
						fontFamily: '"Segoe UI Emoji", sans-serif', opacity: interpolate(k, [0, 0.1, 0.7, 1], [0, 1, 1, 0]), transform: `scale(${s}) rotate(${(r - 0.5) * 30}deg)`}}>
						{marks[i % marks.length]}
					</div>
				);
			})}
		</AbsoluteFill>
	);
};

// --- meme graphics, all drawn in code (no meme-template photos: those are film/TV stills or real people) ---

// "Deal with it": pixel sunglasses drop from the top onto her eyes, then the caption slams in.
// p.keys: [[t seconds, eyeX, eyeY, width]] in frame pixels, following her face.
const Shades: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const t = f / fps;
	const k: number[][] = p.keys;
	const next = k.findIndex((r) => r[0] > t);
	const i = next < 0 ? k.length - 2 : Math.max(0, Math.min(k.length - 2, next - 1)); // past the last key: hold it
	const u = Math.max(0, Math.min(1, (t - k[i][0]) / Math.max(0.01, k[i + 1][0] - k[i][0])));
	const [x, y, w] = [1, 2, 3].map((j) => k[i][j] + (k[i + 1][j] - k[i][j]) * u);
	const drop = interpolate(f, [0, 16], [-700, 0], {...clamp, easing: (z) => z * z});
	const out = interpolate(f, [dur - 6, dur], [1, 0], clamp);
	const px = w / 12;
	// 12 x 3 pixel glasses: two lenses joined by a bridge, a white glint in each lens
	const rows = ['111111111111', '011110011110', '001100001100'];
	return (
		<AbsoluteFill style={{opacity: out}}>
			<div style={{position: 'absolute', left: x - w / 2, top: y - px * 1.5 + drop, width: w, height: px * 3}}>
				{rows.map((r, ri) => r.split('').map((c, ci) => (c === '1' ? (
					<div key={`${ri}-${ci}`} style={{position: 'absolute', left: ci * px, top: ri * px, width: px + 0.5, height: px + 0.5,
						background: (ri === 1 && (ci === 2 || ci === 8)) ? 'white' : '#000'}} />
				) : null)))}
			</div>
			{f >= 18 ? (
				<div style={{position: 'absolute', left: 0, right: 0, top: p.textY ?? 860, textAlign: 'center', fontFamily: 'Anton', fontSize: 110, color: 'white',
					WebkitTextStroke: '7px #000', paintOrder: 'stroke fill', letterSpacing: '0.02em',
					transform: `scale(${interpolate(f, [18, 24], [1.8, 1], clamp)})`}}>DEAL WITH IT</div>
			) : null}
		</AbsoluteFill>
	);
};

// Game-style achievement toast sliding in from the right.
const Achieve: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const k = spring({frame: f, fps, config: {damping: 14, stiffness: 160}});
	const out = interpolate(f, [dur - 8, dur], [0, 1], clamp);
	return (
		<div style={{position: 'absolute', right: 50, top: p.y ?? 60, transform: `translateX(${(1 - k) * 700 + out * 700}px)`, display: 'flex', alignItems: 'center', gap: 22,
			background: 'linear-gradient(180deg, #2b2b2b, #111)', border: '3px solid #F6C915', borderRadius: 60, padding: '16px 40px 16px 18px', boxShadow: '0 10px 30px rgba(0,0,0,.5)'}}>
			<div style={{width: 84, height: 84, borderRadius: '50%', background: '#F6C915', display: 'flex', alignItems: 'center', justifyContent: 'center',
				fontFamily: 'Anton', fontSize: 52, color: '#111'}}>{p.badge ?? 'A'}</div>
			<div>
				<div style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 28, color: '#F6C915', letterSpacing: '0.08em'}}>ACHIEVEMENT UNLOCKED</div>
				<div style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 40, color: 'white', whiteSpace: 'nowrap'}}>{p.text}</div>
			</div>
		</div>
	);
};

// A loading bar: fills from p.from to p.to percent (p.stuck holds it there, blinking).
const Loading: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const inn = interpolate(f, [0, 6], [0, 1], clamp);
	const out = interpolate(f, [dur - 6, dur], [1, 0], clamp);
	const ease = (z: number) => 1 - Math.pow(1 - z, 2);
	const v = p.stuck ? p.to : p.from + (p.to - p.from) * ease(interpolate(f, [4, dur - 14], [0, 1], clamp));
	const blink = p.stuck && Math.floor(f / 10) % 2 === 0;
	return (
		<div style={{position: 'absolute', left: 560, width: 800, top: p.y ?? 820, opacity: inn * out, background: 'rgba(245,245,245,.96)', borderRadius: 14,
			border: '3px solid #222', padding: '18px 26px 22px', boxShadow: '0 12px 30px rgba(0,0,0,.45)'}}>
			<div style={{display: 'flex', justifyContent: 'space-between', fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 36, color: '#222'}}>
				<span>{p.text}</span><span style={{opacity: blink ? 0.25 : 1}}>{Math.floor(v)}%</span>
			</div>
			<div style={{marginTop: 12, height: 34, borderRadius: 8, background: '#ddd', border: '2px solid #222', overflow: 'hidden'}}>
				<div style={{width: `${v}%`, height: '100%', background: 'repeating-linear-gradient(45deg, #2F8F3A 0 18px, #3fae4c 18px 36px)'}} />
			</div>
		</div>
	);
};

// The YouTube-commentary red circle with an arrow pointing at it.
const Circle: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const draw = interpolate(f, [0, 8], [0, 1], clamp);
	const arrow = interpolate(f, [6, 12], [0, 1], clamp);
	const out = interpolate(f, [dur - 5, dur], [1, 0], clamp);
	const L = 2 * Math.PI * p.r;
	const [ax, ay] = p.from;
	const ang = Math.atan2(p.y - ay, p.x - ax);
	const tx = p.x - Math.cos(ang) * (p.r + 18);
	const ty = p.y - Math.sin(ang) * (p.r + 18);
	const hx = ax + (tx - ax) * arrow;
	const hy = ay + (ty - ay) * arrow;
	const head = (a: number) => `${hx + Math.cos(ang + Math.PI + a) * 60},${hy + Math.sin(ang + Math.PI + a) * 60}`;
	return (
		<AbsoluteFill style={{opacity: out}}>
			<svg width={1920} height={1080}>
				<circle cx={p.x} cy={p.y} r={p.r} fill="none" stroke="#E5232B" strokeWidth={14} strokeDasharray={L} strokeDashoffset={L * (1 - draw)}
					transform={`rotate(-90 ${p.x} ${p.y})`} style={{filter: 'drop-shadow(0 0 4px rgba(0,0,0,.6))'}} />
				{arrow > 0 ? (
					<g style={{filter: 'drop-shadow(0 0 4px rgba(0,0,0,.6))'}}>
						<line x1={ax} y1={ay} x2={hx} y2={hy} stroke="#E5232B" strokeWidth={16} strokeLinecap="round" />
						<polygon points={`${hx},${hy} ${head(0.45)} ${head(-0.45)}`} fill="#E5232B" />
					</g>
				) : null}
			</svg>
		</AbsoluteFill>
	);
};

// A desktop error box (generic, no logos): "rules.exe has stopped working".
const ErrorBox: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const f = useCurrentFrame();
	const {fps} = useVideoConfig();
	const k = spring({frame: f, fps, config: {damping: 12, stiffness: 300}});
	const out = interpolate(f, [dur - 4, dur], [1, 0], clamp);
	return (
		<div style={{position: 'absolute', left: p.x ?? 960, top: p.y ?? 420, transform: `translate(-50%, -50%) scale(${interpolate(k, [0, 1], [0.6, 1])})`, opacity: out,
			width: 760, background: '#f0f0f0', border: '2px solid #6b6b6b', boxShadow: '0 18px 40px rgba(0,0,0,.55)', fontFamily: '"Segoe UI", sans-serif'}}>
			<div style={{background: 'linear-gradient(90deg, #1f4e9c, #3d7bd9)', color: 'white', fontSize: 30, fontWeight: 700, padding: '8px 16px', display: 'flex', justifyContent: 'space-between'}}>
				<span>{p.title ?? 'rules.exe'}</span>
				<span style={{background: '#c94040', padding: '0 14px', borderRadius: 4}}>X</span>
			</div>
			<div style={{display: 'flex', gap: 26, alignItems: 'center', padding: '28px 30px 18px'}}>
				<div style={{width: 76, height: 76, borderRadius: '50%', background: '#d93636', color: 'white', fontSize: 56, fontWeight: 900, display: 'flex',
					alignItems: 'center', justifyContent: 'center', flex: 'none'}}>X</div>
				<div style={{fontSize: 36, color: '#111', lineHeight: 1.25}}>{p.text}</div>
			</div>
			<div style={{display: 'flex', justifyContent: 'flex-end', gap: 16, padding: '6px 26px 22px'}}>
				{(p.buttons ?? ['OK']).map((b: string) => (
					<div key={b} style={{fontSize: 28, padding: '6px 34px', border: '2px solid #555', background: '#e3e3e3', color: '#111'}}>{b}</div>
				))}
			</div>
		</div>
	);
};

// Labels for a side-by-side "what she said / what she did" split.
const Versus: React.FC<{p: any; dur: number}> = ({p, dur}) => {
	const {pop, out} = useLife(dur);
	const lab = (text: string, sub: string, x: number, color: string) => (
		<div style={{position: 'absolute', left: x, width: 940, top: 150, textAlign: 'center', transform: `scale(${interpolate(pop, [0, 1], [0.7, 1])})`}}>
			<div style={{display: 'inline-block', fontFamily: 'Anton', fontSize: 84, color, WebkitTextStroke: '5px #000', paintOrder: 'stroke fill', textShadow: '6px 6px 0 #000'}}>{text}</div>
			{sub ? <div style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 34, color: 'white', background: INK, padding: '2px 16px 5px', borderRadius: 8, width: 'fit-content', margin: '4px auto 0'}}>{sub}</div> : null}
		</div>
	);
	return (
		<AbsoluteFill style={{opacity: out}}>
			{lab(p.left, p.leftSub, 10, GOLD)}
			{lab(p.right, p.rightSub, 970, '#FF5A4E')}
			<div style={{position: 'absolute', left: 955, top: 0, width: 10, height: 1080, background: '#111'}} />
		</AbsoluteFill>
	);
};

const KINDS: Record<string, React.FC<{p: any; dur: number}>> = {stamp: Stamp, float: Float, note: Note, bars: Bars, badge: Badge, labels: Labels,punch: Punch, emoji: Emoji, char: Char, sting: Sting, chapter: Chapter, counter: Counter, menu: Menu, fact: Fact, tag: Tag, later: Later, replay: Replay, end: End,
	shades: Shades, achieve: Achieve, loading: Loading, circle: Circle, error: ErrorBox, versus: Versus};

export type GfxItem = {id: string; kind: string; frames: number; p: any};
export type GfxReel = {items: GfxItem[]; frames: number};

export const LunchGfx: React.FC<{data: GfxReel}> = ({data}) => {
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
						<K p={it.p} dur={it.frames} />
					</Sequence>
				);
			})}
		</AbsoluteFill>
	);
};

// The same graphics drawn at exactly 2560x1440 (for 1440p videos): the 1920x1080 layout scaled by 4/3, so text and
// shapes stay sharp and the frame size is a whole number of pixels.
export const LunchGfx1440: React.FC<{data: GfxReel}> = ({data}) => (
	<AbsoluteFill style={{background: 'transparent'}}>
		<div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, transform: 'scale(1.3333333333)', transformOrigin: '0 0'}}>
			<LunchGfx data={data} />
		</div>
	</AbsoluteFill>
);
