import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {Doodle, TornPaper} from './Styles';

// The full Men's Day Reel, driven by mensday90.json (built by engine/mensday_build.py; all times are output seconds).
// Same look as the approved sample (MensSample.tsx): Video-97320 big word behind the head, stacked words with an orange
// key word and a doodle, torn paper; Video-868 one white word at a time and the RGB smear whip; the priority Reel's
// small white lead line over a big yellow word. Everything is drawn in code.
const FPS = 30;
const ORANGE = '#FF6A1A';
const YELLOW = '#FFD21F';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const pad = (n: number) => String(n).padStart(5, '0');
const ease = (x: number) => 1 - Math.pow(1 - x, 3);

const fonts: [string, string, FontFaceDescriptors?][] = [
	['PoppinsBlack', 'fonts/Poppins-Black.ttf', {weight: '900'}],
	['PoppinsXB', 'fonts/Poppins-ExtraBold.ttf', {weight: '800'}],
	['PoppinsB', 'fonts/Poppins-Bold.ttf', {weight: '700'}],
	['Montserrat', 'fonts/Montserrat-ExtraBold.ttf', {weight: '800'}],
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
const fit = (text: string, family: string, weight: number, max: number, width: number) => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = `${weight} 100px ${family}`;
	return Math.min(max, (width / ctx.measureText(text).width) * 100);
};

type Line = {text: string; at: number; key?: boolean};
type Shot = {from: number; to: number; zoom: number; in?: 'cut' | 'whip' | 'torn'};
export type MensData = {total: number; frames: number; seq: string; shots: Shot[]; beats: any[]};

// --- pieces ----------------------------------------------------------------------------------------
const Behind: React.FC<{t: number; b: any}> = ({t, b}) => {
	const f = (t - b.at) * FPS;
	if (f < 0) return null;
	const k = interpolate(f, [0, 9], [0, 1], {...clamp, easing: ease});
	const lines: string[] = b.lines;
	const size = Math.min(...lines.map((l) => fit(l, 'PoppinsBlack', 900, 330, 1000)));
	const bottom = b.bottom ?? 760; // bottom of the last line's capitals; the crown of the head is near 700
	const lastTop = bottom - 0.85 * size;
	return (
		<div style={{position: 'absolute', inset: 0, opacity: k, transformOrigin: '540px 500px', transform: `scale(${1.3 - 0.3 * k})`,
			filter: `blur(${(1 - k) * 18}px) drop-shadow(0 0 3px rgba(60,20,0,.55)) drop-shadow(0 6px 16px rgba(0,0,0,.45))`}}>
			{lines.map((l, i) => (
				<div key={i} style={{position: 'absolute', left: 0, width: 1080, top: lastTop - (lines.length - 1 - i) * 0.82 * size, textAlign: 'center', fontFamily: 'PoppinsBlack', fontWeight: 900,
					fontSize: size, lineHeight: 1, letterSpacing: '-0.03em'}}>
					<span style={{background: `linear-gradient(180deg, #FFE066 0%, #FFB21A 45%, ${ORANGE} 100%)`, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'}}>{l}</span>
				</div>
			))}
		</div>
	);
};

const Stack: React.FC<{t: number; b: any}> = ({t, b}) => {
	const y = b.y ?? 1440;
	const lines: Line[] = b.lines;
	const key = lines.find((l) => l.key);
	return (
		<AbsoluteFill>
			<div style={{position: 'absolute', left: 90, width: 900, top: y - 180, height: 360, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center'}}>
				{lines.filter((l) => t >= l.at - 0.02).map((l, i) => {
					const pop = b.first && l.at === b.start ? 1 : spring({frame: (t - l.at) * FPS, fps: FPS, config: {damping: 12, stiffness: 260, mass: 0.5}});
					const size = l.key ? fit(l.text, 'PoppinsBlack', 900, 132, 640) : fit(l.text, 'PoppinsXB', 800, 82, 560);
					const strike = l.key && b.strike ? interpolate((t - b.strike) * FPS, [0, 6], [0, 1], {...clamp, easing: ease}) : 0;
					return (
						<div key={i} style={{position: 'relative', fontFamily: l.key ? 'PoppinsBlack' : 'PoppinsXB', fontWeight: l.key ? 900 : 800, fontSize: size, lineHeight: 0.95, letterSpacing: '-0.02em',
							color: l.key ? ORANGE : 'white', textShadow: '0 3px 8px rgba(0,0,0,.7)', marginTop: i ? -size * 0.06 : 0, transform: `scale(${interpolate(pop, [0, 1], [0.6, 1])})`}}>
							{l.text}
							{strike > 0 ? <div style={{position: 'absolute', left: -12, top: '52%', height: size * 0.11, width: `calc(${strike * 100}% + ${strike * 24}px)`, background: 'white', borderRadius: 8, transform: 'rotate(-4deg)', boxShadow: '0 2px 6px rgba(0,0,0,.5)'}} /> : null}
						</div>
					);
				})}
			</div>
			{b.icon && key && t >= key.at ? <Doodle name={b.icon} f={(t - key.at) * FPS} y={y + 280} scale={0.95} accent={ORANGE} /> : null}
		</AbsoluteFill>
	);
};

const fmtCount = (b: any, t: number) => {
	const k = interpolate((t - b.wordAt) * FPS, [0, b.countFrames ?? 18], [0, 1], {...clamp, easing: ease});
	const v = b.count * k;
	const n = b.decimals ? v.toFixed(b.decimals) : Math.round(v).toLocaleString('en-IN');
	return `${b.prefix ?? ''}${n}${b.suffix ?? ''}`;
};
const Top: React.FC<{t: number; b: any}> = ({t, b}) => {
	const lf = (t - b.leadAt) * FPS, wf = (t - b.wordAt) * FPS;
	if (lf < 0 && wf < 0) return null;
	const word = b.count !== undefined ? fmtCount(b, t) : b.word;
	const final = b.count !== undefined ? fmtCount(b, 1e9) : b.word;
	const size = fit(final, 'Montserrat', 800, b.max ?? 190, 940);
	const pop = interpolate(wf, [0, 3, 6], [1.18, 0.97, 1], clamp);
	return (
		<div style={{position: 'absolute', right: 56, top: b.top ?? 190, textAlign: 'right'}}>
			{b.lead ? (
				<div style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 44, color: 'white', textShadow: '0 2px 6px rgba(0,0,0,.75)', opacity: interpolate(lf, [0, 3], [0, 1], clamp),
					transform: `translateY(${interpolate(lf, [0, 5], [14, 0], clamp)}px)`}}>
					{b.lead}
				</div>
			) : null}
			{wf >= 0 ? (
				<div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: size, lineHeight: 1.02, color: YELLOW, letterSpacing: '-0.01em', marginTop: -4, fontVariantNumeric: 'tabular-nums',
					textShadow: '0 4px 10px rgba(0,0,0,.55), 0 0 30px rgba(0,0,0,.35)', transform: `scale(${pop})`, transformOrigin: 'right center'}}>
					{word}
				</div>
			) : null}
			{b.sub && wf >= 0 ? (
				<div style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 38, color: 'white', textShadow: '0 2px 6px rgba(0,0,0,.75)', opacity: interpolate(wf, [6, 10], [0, 1], clamp)}}>{b.sub}</div>
			) : null}
		</div>
	);
};

// four people, the lit ones solid orange, appearing one by one: "three of every four"
const People: React.FC<{t: number; b: any}> = ({t, b}) => {
	const y = b.y ?? 1500;
	return (
		<AbsoluteFill>
			<svg width={1080} height={1920} style={{position: 'absolute', inset: 0, filter: 'drop-shadow(0 3px 6px rgba(0,0,0,.55))'}}>
				{Array.from({length: b.total}, (_, i) => {
					const f = (t - b.at - i * 0.12) * FPS;
					if (f < 0) return null;
					const draw = interpolate(f, [0, 10], [0, 1], {...clamp, easing: ease});
					const lit = i < b.lit;
					const color = lit ? ORANGE : 'rgba(255,255,255,.55)';
					const stroke = {fill: lit ? 'rgba(255,106,26,.28)' : 'none', stroke: color, strokeWidth: 9, strokeLinecap: 'round' as const, pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - draw};
					return (
						<g key={i} transform={`translate(${540 + (i - (b.total - 1) / 2) * 200} ${y})`}>
							<circle cx={0} cy={-58} r={36} {...stroke} />
							<path d="M-62 70 C-62 2 62 2 62 70 Z" {...stroke} />
						</g>
					);
				})}
			</svg>
			{b.label && t >= b.at + 0.5 ? (
				<div style={{position: 'absolute', top: y + 100, width: 1080, textAlign: 'center', fontFamily: 'PoppinsXB', fontWeight: 800, fontSize: 64, color: 'white', textShadow: '0 3px 8px rgba(0,0,0,.7)',
					opacity: interpolate((t - b.at - 0.5) * FPS, [0, 4], [0, 1], clamp)}}>
					<span style={{color: ORANGE}}>{b.labelKey}</span> {b.label}
				</div>
			) : null}
		</AbsoluteFill>
	);
};

// full-sentence subtitle, always in the same spot as the stacked words; *word* turns orange
const Sub: React.FC<{t: number; b: any}> = ({t, b}) => {
	const fr = Math.round(t * FPS);
	const p = b.phrases.find((x: any) => fr >= Math.round(x.start * FPS) && fr < Math.round(x.end * FPS));
	if (!p) return null;
	const k = interpolate((t - p.start) * FPS, [0, 4], [0, 1], {...clamp, easing: ease});
	const y = b.y ?? 1440;
	return (
		<div style={{position: 'absolute', left: 90, width: 900, top: y - 160, height: 320, display: 'flex', alignItems: 'center', justifyContent: 'center', textAlign: 'center'}}>
			<div style={{fontFamily: 'PoppinsXB', fontWeight: 800, fontSize: b.size ?? 60, lineHeight: 1.16, letterSpacing: '-0.01em', color: 'white',
				textShadow: '0 3px 8px rgba(0,0,0,.75), 0 0 22px rgba(0,0,0,.4)', opacity: k, transform: `translateY(${(1 - k) * 16}px)`}}>
				{p.text.split(/\*(.+?)\*/).map((part: string, i: number) => (i % 2 ? <span key={i} style={{color: ORANGE}}>{part}</span> : <span key={i}>{part}</span>))}
			</div>
		</div>
	);
};

// a phone message that types itself out: the call to action
const Chat: React.FC<{t: number; b: any}> = ({t, b}) => {
	const f = (t - b.start) * FPS;
	const enter = spring({frame: f, fps: FPS, config: {damping: 14, stiffness: 180, mass: 0.6}});
	const typing = t < b.typeAt;
	const shown = typing ? '' : b.text.slice(0, Math.ceil(((t - b.typeAt) * FPS) * 2.2));
	return (
		<div style={{position: 'absolute', left: 90, width: 900, top: b.y ?? 170, opacity: enter, transform: `translateY(${(1 - enter) * -40}px)`}}>
			<div style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 30, color: 'white', opacity: 0.9, marginLeft: 10, marginBottom: 10, textShadow: '0 2px 6px rgba(0,0,0,.7)'}}>{b.to}</div>
			<div style={{display: 'inline-block', maxWidth: 820, background: '#2F80ED', color: 'white', borderRadius: 36, borderBottomLeftRadius: 10, padding: '24px 34px', fontFamily: 'PoppinsB', fontWeight: 700,
				fontSize: 46, lineHeight: 1.25, boxShadow: '0 10px 30px rgba(0,0,0,.4)'}}>
				{typing ? <span style={{letterSpacing: '0.2em'}}>{'•••'.slice(0, 1 + (Math.floor(f / 6) % 3))}</span> : shown}
			</div>
		</div>
	);
};

const Tag: React.FC<{t: number; b: any}> = ({t, b}) => {
	const outK = interpolate(t, [b.end - 0.2, b.end], [1, 0], clamp);
	return (
		<div style={{position: 'absolute', top: 150, left: 0, width: 1080, display: 'flex', justifyContent: 'center', opacity: outK}}>
			<div style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 34, letterSpacing: '0.08em', color: 'white', background: 'rgba(15,10,8,.55)', padding: '12px 30px', borderRadius: 40,
				border: `2px solid ${ORANGE}`, boxShadow: '0 6px 18px rgba(0,0,0,.35)'}}>
				{b.text}
			</div>
		</div>
	);
};

const EndCard: React.FC<{t: number; b: any}> = ({t, b}) => {
	const f = (t - b.start) * FPS;
	const k = interpolate(f, [0, 8], [0, 1], {...clamp, easing: ease});
	return (
		<div style={{position: 'absolute', left: 0, width: 1080, top: b.y ?? 1330, textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 30}px)`}}>
			<div style={{fontFamily: 'PoppinsXB', fontWeight: 800, fontSize: 58, color: 'white', textShadow: '0 3px 8px rgba(0,0,0,.7)'}}>{b.line1}</div>
			<div style={{fontFamily: 'PoppinsBlack', fontWeight: 900, fontSize: 104, color: ORANGE, lineHeight: 1, letterSpacing: '-0.02em', textShadow: '0 3px 10px rgba(0,0,0,.6)'}}>{b.line2}</div>
		</div>
	);
};

// --- the Reel --------------------------------------------------------------------------------------------
export const MensDay: React.FC<{data: MensData}> = ({data}) => {
	const frame = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = frame / FPS;
	const shots = data.shots;
	const si = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to));
	const shot = shots[si];
	const local = frame - shot.from;
	const punch = interpolate(local, [0, 5], [1.05, 1], {...clamp, easing: ease});
	const settle = interpolate(frame, [0, 7], [1.12, 1], {...clamp, easing: ease});
	const creep = 1 + (0.03 * local) / Math.max(shot.to - shot.from, 1);
	const zoom = shot.zoom * (shot.from ? (shot.in === 'torn' ? 1 : punch) : settle) * creep;
	// RGB smear whip on any shot that enters with one
	const whipAt = [shot, shots[si + 1]].find((s) => s && s.in === 'whip' && Math.abs(frame + 0.5 - s.from) < 4);
	const w = whipAt ? Math.max(0, 1 - Math.abs(frame + 0.5 - whipAt.from) / 4) : 0;
	const slide = whipAt ? (frame < whipAt.from ? -1 : 1) * w * 150 : 0;
	const torn = shots.find((s) => s.in === 'torn' && frame >= s.from && frame < s.from + 13);
	const onFrame = (a: number, b: number) => frame >= Math.round(a * FPS) && frame < Math.round(b * FPS);
	const active = data.beats.filter((b) => onFrame(b.start, b.end));
	const behind = active.find((b) => b.type === 'behind');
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
				{behind ? (
					<>
						<Behind t={t} b={behind} />
						<Img src={staticFile(`seq/${data.seq}_cut/${pad(frame)}.png`)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1080}} />
					</>
				) : null}
			</div>
			{active.map((b, i) => {
				if (b.type === 'stack') return <Stack key={i} t={t} b={b} />;
				if (b.type === 'words') return <Sub key={i} t={t} b={b} />;
				if (b.type === 'top') return <Top key={i} t={t} b={b} />;
				if (b.type === 'people') return <People key={i} t={t} b={b} />;
				if (b.type === 'chat') return <Chat key={i} t={t} b={b} />;
				if (b.type === 'tag') return <Tag key={i} t={t} b={b} />;
				if (b.type === 'end') return <EndCard key={i} t={t} b={b} />;
				return null;
			})}
			{torn ? <TornPaper f={frame - torn.from} seed={`t${torn.from}`} /> : null}
		</AbsoluteFill>
	);
};
