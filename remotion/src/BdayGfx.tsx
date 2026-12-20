import React from 'react';
import {AbsoluteFill, Easing, Img, Sequence, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {Embers, Fire, Flash, Gold, Plate, measure, shake, useFonts} from './BdayIntro';

// Graphics layer of the HAPPY BIRTHDAY RAJINIKANTH SIR podcast episode (bday-v1), drawn at 2560x1440 on a
// transparent background and laid over the footage by engine/longform.py. Same look as the intros: gold metallic
// Anton/Cinzel, black slanted plates with gold edges, procedural fire, orange embers. Text only, never emojis.
// Punch texts sit in the top corners (faces are in the middle band); subtitles are burned in by the engine below.

const W = 2560;
const H = 1440;
const ease = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const CREAM = '#f3d9a4';

type P = {p: any; dur: number};

// in/out envelope: 0..1
const env = (f: number, dur: number, a = 8, b = 8) => Math.min(interpolate(f, [0, a], [0, 1], {...clamp, easing: ease}), interpolate(f, [dur - b, dur], [1, 0], clamp));

// ---------- CHAPTER: full-screen card over a black clip ----------
const Chapter: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const t = f / 30;
	const hitF = 7;
	const k = interpolate(f, [hitF - 5, hitF], [1.5, 1], {...clamp, easing: Easing.in(Easing.quad)});
	const fsz = Math.min(190, (2100 / measure(p.title, '400 100px Anton', 6)) * 100);
	return (
		<AbsoluteFill style={{background: '#050302'}}>
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 620, opacity: 0.9}}>
				<Fire t={t} w={256} h={64} height={0.85} power={interpolate(f, [0, 12], [0.5, 0.85], clamp)} style={{mixBlendMode: 'screen'}} />
			</div>
			<Embers t={t + p.n * 3} n={18} x0={150} x1={2410} top={480} seed={p.n + 3} opacity={0.8} />
			<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: shake(f, [[hitF, 0.9]])}}>
				<div style={{font: '800 44px Montserrat', letterSpacing: 26, color: CREAM, marginBottom: 26, opacity: interpolate(f, [0, 6], [0, 1], clamp)}}>
					{p.kicker ?? `CHAPTER ${String(p.n).padStart(2, '0')}`}
				</div>
				<div style={{transform: `scale(${k})`, opacity: interpolate(f, [hitF - 5, hitF - 2], [0, 1], clamp)}}>
					<Gold text={p.title} font="Anton" size={fsz} spacing={6} sweep={interpolate(f, [hitF + 4, hitF + 34], [-10, 115], clamp)} />
				</div>
				{p.sub ? (
					<div style={{font: '800 46px Montserrat', letterSpacing: 8, color: '#fff', marginTop: 30, opacity: interpolate(f, [hitF + 8, hitF + 16], [0, 1], clamp),
						transform: `translateY(${interpolate(f, [hitF + 8, hitF + 16], [16, 0], {...clamp, easing: ease})}px)`}}>{p.sub}</div>
				) : null}
			</AbsoluteFill>
			<Flash f={f} at={hitF} len={8} peak={0.55} color="#ffb347" />
			<Flash f={f} at={0} len={5} peak={0.8} color="#ff8a1e" />
			<AbsoluteFill style={{background: '#000', opacity: interpolate(f, [dur - 5, dur], [0, 1], clamp)}} />
		</AbsoluteFill>
	);
};

// ---------- NAME tag: lower third above the subtitles ----------
const Name: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const t = f / 30;
	const right = p.side === 'right';
	const k = Math.min(interpolate(f, [0, 10], [0, 1], {...clamp, easing: ease}), interpolate(f, [dur - 10, dur], [1, 0], clamp));
	const o = env(f, dur, 12, 8);
	const nw = measure(p.name, '400 120px Anton', 4) + 120;
	const rw = p.role ? measure(p.role, '800 34px Montserrat', 5) + 80 : 0;
	const w = Math.max(nw, rw, 420);
	return (
		<div style={{position: 'absolute', top: 930, [right ? 'right' : 'left']: 110, width: w}}>
			<Plate w={w} h={160} k={k} fire={0.7} t={t}>
				<div style={{opacity: o, transform: `translateX(${interpolate(f, [4, 16], [right ? 40 : -40, 0], {...clamp, easing: ease})}px)`}}>
					<Gold text={p.name} font="Anton" size={120} spacing={4} sweep={interpolate(f, [12, 40], [-10, 115], clamp)} />
				</div>
			</Plate>
			{p.role ? (
				<div style={{marginTop: 14, display: 'flex', justifyContent: right ? 'flex-end' : 'flex-start', opacity: o}}>
					<div style={{background: 'rgba(8,4,2,.9)', borderLeft: '6px solid #e8a92c', padding: '10px 26px', font: '800 34px Montserrat', letterSpacing: 5, color: CREAM}}>{p.role}</div>
				</div>
			) : null}
		</div>
	);
};

// ---------- SLAM: gold punch text in a top corner ----------
const Slam: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const t = f / 30;
	const right = p.corner === 'tr';
	const maxW = p.maxW || 1250;
	const size = Math.min(p.size || 120, ((maxW - 120) / measure(p.text, '400 100px Anton', 3)) * 100);
	const tw = measure(p.text, `400 ${size}px Anton`, 3);
	const sw = p.sub ? measure(p.sub, '800 36px Montserrat', 5) : 0;
	const w = Math.max(tw, sw) + 120;
	const k = interpolate(f, [0, 5], [1.6, 1], {...clamp, easing: Easing.in(Easing.quad)});
	const o = Math.min(interpolate(f, [0, 3], [0, 1], clamp), interpolate(f, [dur - 8, dur], [1, 0], clamp));
	return (
		<AbsoluteFill>
			<div style={{position: 'absolute', top: 70, [right ? 'right' : 'left']: 90, width: w, opacity: o, transform: `${shake(f, [[5, 0.5]])} scale(${k})`,
				transformOrigin: right ? 'right top' : 'left top'}}>
				<Plate w={w} h={size * 1.32} k={1} fire={p.fire === false ? 0 : 0.6} t={t}>
					<Gold text={p.text} font="Anton" size={size} spacing={3} sweep={interpolate(f, [6, 30], [-10, 115], clamp)} />
				</Plate>
				{p.sub ? (
					<div style={{marginTop: 12, display: 'flex', justifyContent: right ? 'flex-end' : 'flex-start'}}>
						<div style={{background: 'rgba(8,4,2,.9)', borderLeft: '6px solid #e8a92c', padding: '8px 22px', font: '800 36px Montserrat', letterSpacing: 5, color: '#fff'}}>{p.sub}</div>
					</div>
				) : null}
			</div>
			{p.flash === false ? null : <Flash f={f} at={0} len={6} peak={0.28} color="#ff9a2e" />}
		</AbsoluteFill>
	);
};

// ---------- STAMP: a tilted text stamp (PIN-DROP SILENCE, 10 TICKETS) ----------
const Stamp: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const right = p.corner !== 'tl';
	const size = p.size || 92;
	const k = interpolate(f, [0, 6], [2.2, 1], {...clamp, easing: Easing.in(Easing.cubic)});
	const o = Math.min(interpolate(f, [0, 3], [0, 1], clamp), interpolate(f, [dur - 6, dur], [1, 0], clamp));
	return (
		<div style={{position: 'absolute', top: p.top ?? 110, [right ? 'right' : 'left']: 120, opacity: o, transform: `rotate(${p.tilt ?? -6}deg) scale(${k})`,
			transformOrigin: 'center'}}>
			<div style={{border: '9px solid #e8a92c', padding: '12px 34px', background: 'rgba(120,14,6,.92)', boxShadow: '0 16px 50px rgba(0,0,0,.5)',
				font: `400 ${size}px Anton`, letterSpacing: 5, color: '#fff2c8', whiteSpace: 'nowrap'}}>{p.text}</div>
		</div>
	);
};

// ---------- POSTER cutaway: a full-screen still from the user's poster wall, slow push ----------
const Poster: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const t = f / 30;
	const z = interpolate(f, [0, dur], [p.z0 ?? 1.0, p.z1 ?? 1.12]);
	const o = env(f, dur, 5, 6);
	const lo = interpolate(f, [8, 18], [0, 1], clamp);
	return (
		<AbsoluteFill style={{opacity: o}}>
			<AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
				<Img src={staticFile(p.src)} style={{position: 'absolute', left: 0, top: 0, width: W, height: H, objectFit: p.fit || 'cover',
					transformOrigin: `${p.ox ?? 1280}px ${p.oy ?? 720}px`, transform: `scale(${z})`}} />
			</AbsoluteFill>
			{p.label ? (
				<div style={{position: 'absolute', top: 80, left: 90, opacity: lo, transform: `translateX(${interpolate(f, [8, 18], [-40, 0], {...clamp, easing: ease})}px)`}}>
					<Plate w={measure(p.label, '400 96px Anton', 3) + 100} h={128} k={lo} fire={0.5} t={t}>
						<Gold text={p.label} font="Anton" size={96} spacing={3} />
					</Plate>
				</div>
			) : null}
			<Flash f={f} at={0} len={6} peak={0.5} color="#ffb347" />
		</AbsoluteFill>
	);
};

// ---------- RAPID FIRE: this-or-that ----------
const Rapid: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const t = f / 30;
	const o = env(f, dur, 6, 8);
	const pick = p.pick ?? -1; // frame the answer lands
	const chosen = p.choice; // 0 | 1 | 2 (both)
	const box = (txt: string, i: number) => {
		const on = pick >= 0 && f >= pick && (chosen === i || chosen === 2);
		const off = pick >= 0 && f >= pick && !on;
		const sc = on ? interpolate(f, [pick, pick + 6], [1.25, 1.08], clamp) : 1;
		return (
			<div style={{transform: `scale(${sc})`, opacity: off ? 0.38 : 1, filter: off ? 'grayscale(1)' : 'none'}}>
				<Plate w={measure(txt, '400 92px Anton', 3) + 110} h={128} k={interpolate(f, [i * 4, i * 4 + 10], [0, 1], {...clamp, easing: ease})} fire={on ? 0.9 : 0} t={t}>
					{on ? <Gold text={txt} font="Anton" size={92} spacing={3} /> : <div style={{font: '400 92px Anton', letterSpacing: 3, color: '#fff'}}>{txt}</div>}
				</Plate>
			</div>
		);
	};
	const left = Math.max(0, 1 - f / Math.max(1, pick > 0 ? pick : dur));
	return (
		<AbsoluteFill style={{opacity: o}}>
			<div style={{position: 'absolute', top: 60, left: 0, right: 0, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
				<div style={{font: '800 40px Montserrat', letterSpacing: 22, color: CREAM, background: 'rgba(8,4,2,.85)', padding: '8px 28px', marginBottom: 18}}>
					RAPID FIRE {p.n ? `· ${p.n}` : ''}
				</div>
				<div style={{display: 'flex', alignItems: 'center', gap: 50}}>
					{box(p.a, 0)}
					{p.b ? <div style={{font: '400 70px Anton', color: '#ff8a1e', textShadow: '0 4px 16px rgba(0,0,0,.7)'}}>OR</div> : null}
					{p.b ? box(p.b, 1) : null}
				</div>
				<div style={{width: 900, height: 10, background: 'rgba(0,0,0,.6)', marginTop: 22}}>
					<div style={{width: `${left * 100}%`, height: '100%', background: 'linear-gradient(90deg,#ff5a00,#ffd36a)'}} />
				</div>
			</div>
			{pick >= 0 ? <Flash f={f} at={pick} len={6} peak={0.3} color="#ffb347" /> : null}
		</AbsoluteFill>
	);
};

// ---------- FLASH transition (hook cuts, cutaway joins) ----------
const FlashCut: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	return <Flash f={f} at={0} len={dur} peak={p.peak ?? 0.85} color={p.color || '#ffb347'} />;
};

// ---------- COMING UP tag for the cold open ----------
const Badge: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const o = env(f, dur, 6, 6);
	const right = p.corner === 'tr';
	return (
		<div style={{position: 'absolute', top: 70, [right ? 'right' : 'left']: 90, opacity: o, display: 'flex', alignItems: 'center', gap: 18,
			background: 'rgba(8,4,2,.88)', borderLeft: '8px solid #e8a92c', padding: '14px 30px'}}>
			<div style={{width: 22, height: 22, borderRadius: 22, background: '#ff3b1e', opacity: Math.floor(f / 12) % 2 ? 0.35 : 1}} />
			<div style={{font: '800 44px Montserrat', letterSpacing: 10, color: CREAM}}>{p.text}</div>
		</div>
	);
};

// ---------- END screen (over a black card) ----------
const End: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const t = f / 30;
	return (
		<AbsoluteFill style={{background: '#050302', opacity: interpolate(f, [0, 10], [0, 1], clamp)}}>
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 700, opacity: 0.85}}>
				<Fire t={t} w={256} h={70} height={0.8} power={0.8} style={{mixBlendMode: 'screen'}} />
			</div>
			<Embers t={t} n={24} x0={150} x1={2410} top={420} seed={9} opacity={0.8} />
			<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', marginTop: -80}}>
				<div style={{font: '800 46px Montserrat', letterSpacing: 22, color: CREAM, opacity: interpolate(f, [6, 18], [0, 1], clamp)}}>{p.top}</div>
				<div style={{marginTop: 20, transform: `scale(${interpolate(f, [10, 20], [1.3, 1], {...clamp, easing: Easing.in(Easing.quad)})})`, opacity: interpolate(f, [10, 14], [0, 1], clamp)}}>
					<Gold text={p.title} font="Anton" size={210} spacing={6} sweep={interpolate(f, [22, 60], [-10, 115], clamp)} />
				</div>
				<div style={{marginTop: 26, opacity: interpolate(f, [26, 38], [0, 1], clamp)}}>
					<Gold text={p.sub} font="Cinzel" weight={700} size={86} spacing={14} glow={0.3} />
				</div>
				<div style={{marginTop: 70, font: '800 44px Montserrat', letterSpacing: 10, color: '#fff', opacity: interpolate(f, [45, 60], [0, 1], clamp)}}>{p.foot}</div>
			</AbsoluteFill>
			<Flash f={f} at={10} len={8} peak={0.5} color="#ffb347" />
			<AbsoluteFill style={{background: '#000', opacity: interpolate(f, [dur - 20, dur], [0, 1], clamp)}} />
		</AbsoluteFill>
	);
};

const KINDS: Record<string, React.FC<P>> = {chapter: Chapter, name: Name, slam: Slam, stamp: Stamp, poster: Poster, rapid: Rapid, flash: FlashCut, badge: Badge, end: End};

export type GfxItem = {id: string; kind: string; frames: number; p: any};
export type GfxReel = {items: GfxItem[]; frames: number};

export const BdayGfx: React.FC<{data: GfxReel}> = ({data}) => {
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
