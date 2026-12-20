import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, interpolate, random, spring, staticFile, useCurrentFrame} from 'remotion';

// "The Doctor's Appointment" (doom-v1): Durai under a hood -> "the doctor I mentioned" -> Doctor Doom.
// Green Doom theme: acid-green glitch cuts (slice bars, RGB split, green flash), a terminal-style APPOINTMENT STATUS card
// that flips PENDING -> CONFIRMED, regal Cinzel titles with a cold metal fill and green glow, IBM Plex Mono labels.
// The picture is one pre-built sequence (seq/doom): Durai's take and trailer panels composited by stories/doom-v1/make_doom.py.
const FPS = 30;
const GREEN = '#3DFF6E';
const GREEN_DIM = '#8BFFA8';
const DEEP = 'rgba(3,12,6,0.9)';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const pad = (n: number) => String(n).padStart(5, '0');
const sp = (f: number, cfg = {damping: 13, stiffness: 200, mass: 0.6}) => spring({frame: f, fps: FPS, config: cfg});

const fonts: [string, string, FontFaceDescriptors?][] = [
	['Regal', 'fonts/Cinzel-Variable.ttf', {weight: '400 900'}],
	['Mono', 'fonts/IBMPlexMono-Medium.ttf', {weight: '500'}],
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

type Seg = {kind: 'durai' | 'broll' | 'reveal'; start: number; end: number; z0?: number; z1?: number; label?: string; push?: boolean; ramp?: number[]; vid?: string};
type Data = {
	frames: number;
	seq: string;
	segs: Seg[];
	subs: {start: number; end: number; text: string}[];
	status: {start: number; confirm: number; end: number};
	reveal: {kicker: number; title: number; end: number; text: string};
	beeps: number[];
	flatline: number;
	shakes: number[];
	eyes?: {start: number; track: number[][]};
	outro: {start: number; line1: string; line2: string; small: string};
	arrival: {start: number; flip: number; end: number};
};

// metal title: cold steel fill, green rim glow
const metal: React.CSSProperties = {
	fontFamily: 'Regal',
	fontWeight: 800,
	background: 'linear-gradient(180deg, #F4F8F4 0%, #B9C4BC 45%, #6F7C74 55%, #DDE6DF 100%)',
	WebkitBackgroundClip: 'text',
	backgroundClip: 'text',
	color: 'transparent',
	filter: `drop-shadow(0 0 14px rgba(61,255,110,.55)) drop-shadow(0 4px 0 rgba(0,0,0,.8))`,
};

// ---------- glitch cut: slice bars, RGB split, green flash, layer jitter ------------------------------------------
const glitchAmt = (frame: number, cuts: number[]) => {
	let a = 0;
	for (const c of cuts) {
		const d = Math.abs(frame - c);
		if (d <= 5) a = Math.max(a, 1 - d / 6);
	}
	return a;
};

const Glitch: React.FC<{frame: number; amt: number; src: string}> = ({frame, amt, src}) => {
	if (amt <= 0) return null;
	const bars = Array.from({length: 9}, (_, i) => {
		const r = (k: number) => random(`b${frame}-${i}-${k}`);
		return {y: r(1) * 1920, h: 6 + r(2) * 60, x: (r(3) - 0.5) * 160 * amt, green: r(4) > 0.45, o: 0.35 + r(5) * 0.5};
	});
	const off = 26 * amt;
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			{/* RGB split: green and magenta ghosts of the same frame */}
			<Img src={src} style={{position: 'absolute', width: 1080, height: 1920, left: off, top: 0, mixBlendMode: 'screen', opacity: 0.45 * amt,
				filter: 'grayscale(1) sepia(1) hue-rotate(65deg) saturate(6)'}} />
			<Img src={src} style={{position: 'absolute', width: 1080, height: 1920, left: -off, top: 0, mixBlendMode: 'screen', opacity: 0.3 * amt,
				filter: 'grayscale(1) sepia(1) hue-rotate(260deg) saturate(5)'}} />
			{/* displaced slices of the picture */}
			{bars.slice(0, 5).map((b, i) => (
				<div key={'s' + i} style={{position: 'absolute', left: 0, top: b.y, width: 1080, height: b.h, overflow: 'hidden', opacity: amt}}>
					<Img src={src} style={{position: 'absolute', width: 1080, height: 1920, left: b.x, top: -b.y}} />
				</div>
			))}
			{bars.slice(5).map((b, i) => (
				<div key={'b' + i} style={{position: 'absolute', left: 0, top: b.y, width: 1080, height: b.h * 0.5,
					background: b.green ? GREEN : '#000', opacity: b.o * amt, mixBlendMode: b.green ? 'screen' : 'normal'}} />
			))}
			<AbsoluteFill style={{background: `radial-gradient(circle at 50% 45%, ${GREEN} 0%, rgba(61,255,110,.35) 40%, transparent 75%)`,
				mixBlendMode: 'screen', opacity: 0.42 * amt * amt}} />
			<AbsoluteFill style={{backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,.35) 0px, rgba(0,0,0,.35) 2px, transparent 2px, transparent 5px)', opacity: amt}} />
		</AbsoluteFill>
	);
};

// ---------- ECG heart-monitor trace: a QRS spike at every monitor beep, flat after `flatline` ----------------------
const ecgAt = (tt: number, beeps: number[], flatline: number) => {
	if (tt >= flatline) return 0;
	let y = 0;
	for (const b of beeps) {
		const d = tt - b;
		if (d < -0.12 || d > 0.3) continue;
		if (d >= -0.1 && d < -0.04) y += 0.12 * Math.sin(((d + 0.1) / 0.06) * Math.PI);     // P
		else if (d >= 0 && d < 0.025) y -= 0.25 * (d / 0.025);                             // Q
		else if (d >= 0.025 && d < 0.06) y += -0.25 + 1.25 * ((d - 0.025) / 0.035);        // R up
		else if (d >= 0.06 && d < 0.1) y += 1.0 - 1.45 * ((d - 0.06) / 0.04);              // R down to S
		else if (d >= 0.1 && d < 0.13) y += -0.45 + 0.45 * ((d - 0.1) / 0.03);             // back
		else if (d >= 0.17 && d < 0.3) y += 0.18 * Math.sin(((d - 0.17) / 0.13) * Math.PI);  // T
	}
	return y;
};
const ECG: React.FC<{frame: number; beeps: number[]; flatline: number; w: number; h: number}> = ({frame, beeps, flatline, w, h}) => {
	const t = frame / FPS;
	const span = 2.2;
	const pts: string[] = [];
	for (let x = 0; x <= w; x += 3) {
		const tt = t - span + (x / w) * span;
		pts.push(`${x},${(h * 0.62 - ecgAt(tt, beeps, flatline) * h * 0.5).toFixed(1)}`);
	}
	const flat = t >= flatline;
	const col = flat ? '#FF4D4D' : GREEN;
	return (
		<svg width={w} height={h} style={{display: 'block', overflow: 'visible'}}>
			<polyline points={pts.join(' ')} fill="none" stroke={col} strokeWidth={4} strokeLinejoin="round" style={{filter: `drop-shadow(0 0 6px ${col})`}} />
			<circle cx={w} cy={h * 0.62 - ecgAt(t, beeps, flatline) * h * 0.5} r={7} fill={col} style={{filter: `drop-shadow(0 0 10px ${col})`}} />
		</svg>
	);
};

// ---------- APPOINTMENT STATUS card ---------------------------------------------------------------------------------
const Status: React.FC<{frame: number; d: Data['status']; beeps: number[]; flatline: number}> = ({frame, d, beeps, flatline}) => {
	const s = Math.round(d.start * FPS), c = Math.round(d.confirm * FPS), e = Math.round(d.end * FPS);
	if (frame < s || frame >= e) return null;
	const inn = sp(frame - s);
	const done = frame >= c;
	const pop = done ? sp(frame - c, {damping: 9, stiffness: 260, mass: 0.5}) : 0;
	const dots = '.'.repeat(1 + (Math.floor(frame / 8) % 3));
	const blink = Math.floor(frame / 15) % 2 === 0;
	return (
		<div style={{position: 'absolute', top: 120, left: 140, width: 800, transform: `translateY(${(1 - inn) * -40}px)`, opacity: inn}}>
			<div style={{background: DEEP, border: `2px solid ${done ? GREEN : 'rgba(139,255,168,.55)'}`, padding: '20px 28px 22px',
				boxShadow: done ? `0 0 ${30 * pop}px rgba(61,255,110,.6)` : 'none'}}>
				<div style={{fontFamily: 'Mono', fontSize: 27, letterSpacing: 5, color: GREEN_DIM, display: 'flex', justifyContent: 'space-between'}}>
					<span>APPOINTMENT STATUS</span>
					<span style={{color: done ? GREEN : '#FFB547'}}>{done ? '●' : blink ? '●' : '○'}</span>
				</div>
				<div style={{height: 2, background: 'rgba(139,255,168,.3)', margin: '12px 0 10px'}} />
				{!done ? (
					<div style={{fontFamily: 'Regal', fontWeight: 700, fontSize: 76, letterSpacing: 6, color: '#C8D3CB'}}>
						PENDING<span style={{color: GREEN_DIM}}>{dots}</span>
					</div>
				) : (
					<div style={{fontFamily: 'Regal', fontWeight: 900, fontSize: 82, letterSpacing: 6, color: GREEN, transform: `scale(${0.6 + 0.4 * pop})`,
						transformOrigin: 'left center', textShadow: `0 0 22px rgba(61,255,110,.9)`}}>CONFIRMED</div>
				)}
				<div style={{fontFamily: 'Mono', fontSize: 26, letterSpacing: 3, color: GREEN_DIM, marginTop: 8, display: 'flex', alignItems: 'center', gap: 14}}>
					DOCTOR: <span style={{display: 'inline-block', width: 260, height: 26, background: 'rgba(139,255,168,.85)'}} />
				</div>
				<div style={{marginTop: 12}}><ECG frame={frame} beeps={beeps} flatline={flatline} w={740} h={70} /></div>
			</div>
		</div>
	);
};

// ---------- subtitles: plain English on a black plate, the word "doctor" in green --------------------------------
const Subs: React.FC<{frame: number; subs: Data['subs']}> = ({frame, subs}) => {
	const p = subs.find((x) => frame >= Math.round(x.start * FPS) && frame < Math.round(x.end * FPS));
	if (!p) return null;
	const k = sp(frame - Math.round(p.start * FPS), {damping: 16, stiffness: 260, mass: 0.5});
	const words = p.text.split(' ');
	return (
		<div style={{position: 'absolute', top: 560, left: 90, width: 860, display: 'flex', justifyContent: 'center', alignItems: 'flex-start', opacity: k, transform: `translateY(${(1 - k) * 18}px)`}}>
			<div style={{background: 'rgba(0,0,0,.86)', padding: '14px 26px', borderRadius: 10, borderLeft: `5px solid ${GREEN}`, textAlign: 'center',
				fontFamily: 'Poppins', fontWeight: 700, fontSize: 46, lineHeight: 1.25, color: '#fff'}}>
				{words.map((w, i) => (
					<span key={i} style={{color: /doctor/i.test(w) ? GREEN : '#fff'}}>{w}{i < words.length - 1 ? ' ' : ''}</span>
				))}
			</div>
		</div>
	);
};

// heart rate shown on the panels: from the last two monitor beeps
const bpmAt = (t: number, beeps: number[]) => {
	const past = beeps.filter((b, i) => b <= t && (i === 0 || b - beeps[i - 1] > 0.2));   // a double beep is one beat
	if (past.length < 2) return 72;
	return Math.round(60 / (past[past.length - 1] - past[past.length - 2]));
};

// ---------- Doom eyes (version 3 only; unused: the user found drawn slits funny, the light is now in the frames) --
const Eyes: React.FC<{frame: number; d: Data['eyes']}> = ({frame, d}) => {
	const s = Math.round(d.start * FPS);
	if (frame < s) return null;
	const p = d.track.find((x) => x[0] === frame) ?? d.track[d.track.length - 1];
	const [, cx, cy] = p;
	const open = interpolate(frame - s, [0, 5], [0, 1], clamp);
	const flick = 0.85 + 0.15 * random(`ey${frame}`);
	const eye = (dx: number, rot: number) => (
		<div style={{position: 'absolute', left: cx + dx - 36, top: cy - 11, width: 72, height: 22, transform: `rotate(${rot}deg) scaleY(${open})`, opacity: flick}}>
			<div style={{position: 'absolute', inset: 0, borderRadius: '50% / 50%', background: 'radial-gradient(ellipse at 50% 50%, #F4FFF6 0%, #9CFFB4 28%, #3DFF6E 55%, rgba(61,255,110,0) 75%)',
				boxShadow: '0 0 18px 6px rgba(61,255,110,.85), 0 0 46px 18px rgba(61,255,110,.45)'}} />
		</div>
	);
	return (
		<>
			<div style={{position: 'absolute', left: cx - 260, top: cy - 120, width: 520, height: 240, borderRadius: '50%',
				background: 'radial-gradient(ellipse at 50% 50%, rgba(61,255,110,.32) 0%, rgba(61,255,110,0) 70%)', mixBlendMode: 'screen', opacity: open * flick}} />
			{eye(-94, 11)}
			{eye(94, -11)}
		</>
	);
};

// ---------- trailer panel frame + montage label -------------------------------------------------------------------
const Panel: React.FC<{frame: number; seg: Seg; idx: number; beeps: number[]; flatline: number}> = ({frame, seg, idx, beeps, flatline}) => {
	const s = Math.round(seg.start * FPS);
	const k = sp(frame - s);
	const corner = (style: React.CSSProperties) => <div style={{position: 'absolute', width: 54, height: 54, borderColor: GREEN, borderStyle: 'solid', borderWidth: 0, ...style}} />;
	const bpm = bpmAt(frame / FPS, beeps);
	const hot = bpm > 140;
	const full = seg.vid === 'vert';   // full-screen vertical shot: the HUD frames the whole picture
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			{full ? <div style={{position: 'absolute', left: 0, top: 1440, width: 1080, height: 480, background: 'linear-gradient(rgba(0,0,0,0), rgba(0,0,0,.6) 30%, rgba(0,0,0,.6))'}} /> : null}
			<div style={{position: 'absolute', left: 0, top: full ? 120 : 420, width: 1080, height: full ? 1380 : 1080, boxShadow: `inset 0 0 0 2px rgba(61,255,110,.55)`}}>
				{corner({left: 18, top: 18, borderLeftWidth: 5, borderTopWidth: 5})}
				{corner({right: 18, top: 18, borderRightWidth: 5, borderTopWidth: 5})}
				{corner({left: 18, bottom: 18, borderLeftWidth: 5, borderBottomWidth: 5})}
				{corner({right: 18, bottom: 18, borderRightWidth: 5, borderBottomWidth: 5})}
				<div style={{position: 'absolute', left: 32, bottom: -54, fontFamily: 'Mono', fontSize: 26, letterSpacing: 4, color: GREEN_DIM}}>
					<span style={{color: GREEN}}>●</span> CAM 0{idx + 1} · LIVE
				</div>
				<div style={{position: 'absolute', right: 32, bottom: -56, fontFamily: 'Mono', fontSize: 30, letterSpacing: 4, color: hot ? '#FF5A5A' : GREEN, textShadow: `0 0 10px ${hot ? '#FF5A5A' : GREEN}`}}>
					HR {String(bpm).padStart(3, '0')} BPM
				</div>
				<div style={{position: 'absolute', left: 32, bottom: -150}}><ECG frame={frame} beeps={beeps} flatline={flatline} w={1016} h={80} /></div>
			</div>
			{seg.label ? (
				<div style={{position: 'absolute', top: 236, width: 1080, textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 30}px)`,
					letterSpacing: interpolate(k, [0, 1], [24, 6])}}>
					<span style={{...metal, fontSize: seg.label.length > 12 ? 64 : 84}}>{seg.label}</span>
				</div>
			) : null}
		</AbsoluteFill>
	);
};

const Reveal: React.FC<{frame: number; d: Data['reveal']}> = ({frame, d}) => {
	const s = Math.round(d.kicker * FPS), ti = Math.round(d.title * FPS), e = Math.round(d.end * FPS);
	if (frame < s || frame >= e) return null;
	const k = frame < ti ? 0 : sp(frame - ti, {damping: 10, stiffness: 160, mass: 0.7});
	const kick = sp(frame - s);
	return (
		<>
			{/* the status card's blacked-out doctor name: the bar wipes away as the name lands */}
			<div style={{position: 'absolute', top: 146, width: 1080, display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 16, fontFamily: 'Mono', fontSize: 30, letterSpacing: 8, color: GREEN_DIM, opacity: kick}}>
				DOCTOR:
				<span style={{display: 'inline-block', width: 300, height: 30}}>
					<span style={{display: 'block', marginLeft: 'auto', width: 300 * (1 - interpolate(frame - ti, [0, 6], [0, 1], clamp)), height: 30, background: 'rgba(139,255,168,.85)'}} />
				</span>
			</div>
			<div style={{position: 'absolute', top: 196, width: 1080, textAlign: 'center', transform: `scale(${1.35 - 0.35 * k})`, opacity: Math.min(1, k * 1.4)}}>
				<span style={{...metal, fontSize: 158, letterSpacing: 10}}>{d.text}</span>
			</div>
		</>
	);
};

// ---------- hospital display over the Doom shots: DOCTOR ARRIVING ... -> DOCTOR HAS ARRIVED ----------------------
const Arrival: React.FC<{frame: number; d: Data['arrival']}> = ({frame, d}) => {
	const s = Math.round(d.start * FPS), fl = Math.round(d.flip * FPS), e = Math.round(d.end * FPS);
	if (frame < s || frame >= e) return null;
	const k = sp(frame - s);
	const done = frame >= fl;
	const pop = done ? sp(frame - fl, {damping: 9, stiffness: 220, mass: 0.6}) : 0;
	const dots = '·'.repeat(1 + (Math.floor((frame - s) / 8) % 3));
	const prog = done ? 1 : interpolate(frame, [s, fl], [0.04, 0.92], clamp);
	const flash = done ? Math.max(0, 1 - (frame - fl) / 8) : 0;
	return (
		<div style={{position: 'absolute', top: 150, width: 1080, display: 'flex', justifyContent: 'center', opacity: k, transform: `translateY(${(1 - k) * -24}px) scale(${done ? 1 + 0.12 * (1 - pop) : 1})`}}>
			<div style={{background: `rgba(0,0,0,${0.82})`, border: `2px solid ${GREEN}`, borderRadius: 8, padding: '16px 34px 14px', minWidth: 560, textAlign: 'center',
				boxShadow: `0 0 ${18 + 40 * flash}px rgba(61,255,110,${0.35 + 0.5 * flash})`}}>
				<div style={{fontFamily: 'Mono', fontSize: 36, letterSpacing: 6, color: done ? GREEN : GREEN_DIM, textShadow: done ? `0 0 12px ${GREEN}` : 'none', whiteSpace: 'nowrap'}}>
					{done ? 'DOCTOR HAS ARRIVED' : <>DOCTOR ARRIVING <span style={{color: GREEN, display: 'inline-block', width: 64, textAlign: 'left'}}>{dots}</span></>}
				</div>
				<div style={{marginTop: 12, height: 6, background: 'rgba(139,255,168,.18)', borderRadius: 3}}>
					<div style={{width: `${prog * 100}%`, height: 6, background: GREEN, borderRadius: 3, boxShadow: `0 0 8px ${GREEN}`}} />
				</div>
			</div>
		</div>
	);
};

const Outro: React.FC<{frame: number; d: Data['outro']; beeps: number[]; flatline: number}> = ({frame, d, beeps, flatline}) => {
	const s = Math.round(d.start * FPS);
	if (frame < s) return null;
	const k1 = sp(frame - s), k2 = sp(frame - s - 8), k3 = sp(frame - s - 18);
	return (
		<div style={{position: 'absolute', top: 110, left: 110, width: 860, background: DEEP, border: `2px solid ${GREEN}`, padding: '22px 20px 20px', textAlign: 'center',
			opacity: k1, transform: `translateY(${(1 - k1) * -30}px)`, boxShadow: '0 0 26px rgba(61,255,110,.45)'}}>
			<div style={{...metal, fontSize: 70, letterSpacing: 8, lineHeight: 1.05}}>{d.line1}</div>
			<div style={{fontFamily: 'Regal', fontWeight: 800, fontSize: 56, letterSpacing: 4, color: GREEN, opacity: k2, textShadow: '0 0 16px rgba(61,255,110,.8)', marginTop: 4}}>{d.line2}</div>
			<div style={{fontFamily: 'Mono', fontSize: 24, letterSpacing: 4, color: GREEN_DIM, marginTop: 12, opacity: k3}}>{d.small}</div>
			<div style={{marginTop: 14, display: 'flex', justifyContent: 'center', opacity: k3}}><ECG frame={frame} beeps={beeps} flatline={flatline} w={780} h={70} /></div>
		</div>
	);
};

export const DoomReel: React.FC<{data: Data}> = ({data}) => {
	const ready = useFonts();
	const frame = useCurrentFrame();
	if (!ready) return null;
	const t = frame / FPS;
	const idx = data.segs.findIndex((x) => t >= x.start && t < x.end);
	const seg = data.segs[Math.max(0, idx)];
	const src = staticFile(`seq/${data.seq}/${pad(Math.min(frame, data.frames - 1) + 1)}.jpg`);
	const gcuts = data.segs.slice(1).filter((x, i) => x.kind === 'durai' || data.segs[i].kind === 'durai').map((x) => Math.round(x.start * FPS));
	const fcuts = data.segs.slice(1).filter((x, i) => x.kind !== 'durai' && data.segs[i].kind !== 'durai').map((x) => Math.round(x.start * FPS));
	const amt = frame < 6 ? Math.max(0, 1 - frame / 6) : glitchAmt(frame, gcuts);
	const fl = fcuts.reduce((a, c) => (frame >= c && frame < c + 4 ? Math.max(a, 1 - (frame - c) / 4) : a), 0);
	const p = (t - seg.start) / (seg.end - seg.start);
	let zoom = 1;
	if (seg.kind === 'durai') zoom = interpolate(p, [0, 1], [seg.z0 ?? 1, seg.z1 ?? 1], clamp);
	if (seg.kind === 'reveal') zoom = interpolate(p, [0, 1], [1.0, 1.07], clamp);
	if (seg.kind === 'broll' && seg.push) zoom = interpolate(p, [0, 1], [1.0, 1.1], clamp);
	if (seg.kind === 'broll' && !seg.push) zoom = 1 + 0.12 * Math.exp(-(frame - Math.round(seg.start * FPS)) / 4) + 0.03 * p;   // beat punch
	let sx = 0, sy = 0;
	for (const sh of data.shakes) {
		const d = frame - Math.round(sh * FPS);
		if (d >= 0 && d < 10) {
			const a = 22 * (1 - d / 10);
			sx += (random(`sx${frame}`) - 0.5) * 2 * a;
			sy += (random(`sy${frame}`) - 0.5) * 2 * a;
		}
	}
	const jx = amt > 0 ? (random(`jx${frame}`) - 0.5) * 50 * amt : 0;
	const brollIdx = data.segs.filter((x) => x.kind === 'broll').indexOf(seg);
	return (
		<AbsoluteFill style={{background: '#000'}}>
			<AbsoluteFill style={{transform: `translate(${jx + sx}px, ${sy}px) scale(${zoom})`, transformOrigin: seg.kind === 'durai' ? '50% 48%' : '50% 50%'}}>
				<Img src={src} style={{width: 1080, height: 1920}} />
			</AbsoluteFill>
			{seg.kind === 'broll' ? <Panel frame={frame} seg={seg} idx={brollIdx} beeps={data.beeps} flatline={data.flatline} /> : null}
			{seg.kind === 'reveal' ? <Panel frame={frame} seg={{...seg, label: ''}} idx={data.segs.filter((x) => x.kind === 'broll').length} beeps={data.beeps} flatline={data.flatline} /> : null}
			<Status frame={frame} d={data.status} beeps={data.beeps} flatline={data.flatline} />
			<Arrival frame={frame} d={data.arrival} />
			<Reveal frame={frame} d={data.reveal} />
			<Outro frame={frame} d={data.outro} beeps={data.beeps} flatline={data.flatline} />
			<Subs frame={frame} subs={data.subs} />
			<Glitch frame={frame} amt={amt} src={src} />
			{fl > 0 ? <AbsoluteFill style={{background: `radial-gradient(circle at 50% 50%, #F2FFF4 0%, ${GREEN} 45%, rgba(61,255,110,.2) 100%)`, opacity: 0.6 * fl, mixBlendMode: 'screen'}} /> : null}
		</AbsoluteFill>
	);
};
