import React, {useEffect, useState} from 'react';
import {StudentAvatar} from './Avatar';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, spring, staticFile, useCurrentFrame} from 'remotion';

// Same-Face Trick Reel (stories/sameface-v1, video003): a transparent 1080x1920 overlay in a coquette "girl's diary"
// look, different from CuteClass: gingham-bordered diary pages with stitched edges, washi tape, ribbon bows, a
// handwritten script, blush subtitle plates. Cards live in the top band (above her head, y < 410); small stickers sit
// on the card's bottom edge; subtitles at y 1460, under her chin. Nothing over her face; text-only, no emojis, no logos.
// Times come from sameface.json (stories/sameface-v1/build.py), already on the cut timeline.

const FPS = 30;
const BLUSH = '#F9C9D7';
const ROSE = '#E8789A';
const BERRY = '#C2185B';
const INK = '#5B1E3A';
const CREAM = '#FFF6EE';
const LILAC = '#D9C6F2';
const SAGE = '#BFE3D0';
const GOLD = '#F2C14E';
const CARD = {x: 66, y: 44, w: 948, h: 356};
const SUB_TOP = 1460;
const GIRL = staticFile('sameface/sameface_girl.png');

type Cue = {t: number; kind: string; [k: string]: any};
type Sub = {a: number; b: number; text: string; style: string};
export type DiaryData = {frames: number; fps: number; subs: Sub[]; gfx: Cue[]; cuts: number[]};

const useFonts = () => {
	const [handle] = useState(() => delayRender('fonts'));
	useEffect(() => {
		Promise.all([
			new FontFace('Baloo', `url(${staticFile('fonts/Baloo2-Variable.ttf')})`, {weight: '400 800'}),
			new FontFace('PoppinsB', `url(${staticFile('fonts/Poppins-Bold.ttf')})`, {weight: '700'}),
			new FontFace('Kaushan', `url(${staticFile('fonts/KaushanScript-Regular.ttf')})`),
			new FontFace('Sacramento', `url(${staticFile('fonts/Sacramento-Regular.ttf')})`),
		].map((f) => f.load().then((x) => document.fonts.add(x))))
			.then(() => continueRender(handle))
			.catch((e) => cancelRender(e));
	}, [handle]);
};

const clamp = (x: number) => Math.max(0, Math.min(1, x));
const useClock = () => {
	const f = useCurrentFrame();
	const t = f / FPS;
	const sp = (t0: number | undefined, damping = 11, stiffness = 170) =>
		t0 === undefined ? 0 : spring({frame: f - Math.round(t0 * FPS), fps: FPS, config: {damping, stiffness}});
	const ease = (t0: number | undefined, d: number) => (t0 === undefined ? 0 : clamp((t - t0) / d));
	const bump = (t0: number | undefined, d = 0.45) => (t0 === undefined || t < t0 || t > t0 + d ? 0 : Math.sin((Math.PI * (t - t0)) / d));
	const seen = (t0: number | undefined) => t0 !== undefined && t >= t0;
	return {f, t, sp, ease, bump, seen};
};
type Clock = ReturnType<typeof useClock>;

type Scene = {kind: string; from: number; to: number; p: any; marks: Cue[]};
const SCENES = ['title', 'call', 'orb', 'tip', 'compare', 'guard', 'recipe'];
const parse = (gfx: Cue[], total: number) => {
	const scenes: Scene[] = [];
	const stickers: Cue[] = [];
	for (const c of gfx) {
		if (c.kind === 'sticker') { stickers.push(c); continue; }
		if (SCENES.includes(c.kind)) {
			if (scenes.length) scenes[scenes.length - 1].to = c.t;
			scenes.push({kind: c.kind, from: c.t, to: total, p: c, marks: []});
		} else scenes[scenes.length - 1]?.marks.push(c);
	}
	return {scenes, stickers};
};

// ------------------------------------------------------------------ decorations
const gingham = (col: string) => ({
	backgroundColor: '#fff',
	backgroundImage: `repeating-linear-gradient(0deg, ${col}88 0 14px, transparent 14px 28px), repeating-linear-gradient(90deg, ${col}88 0 14px, transparent 14px 28px)`,
});

const Bow: React.FC<{size?: number; color?: string}> = ({size = 90, color = BERRY}) => (
	<svg width={size} height={size * 0.72} viewBox="0 0 100 72">
		<path d="M50 30 C34 6 6 4 8 26 C10 44 34 42 50 34 Z" fill={color} stroke={INK} strokeWidth={4} strokeLinejoin="round" />
		<path d="M50 30 C66 6 94 4 92 26 C90 44 66 42 50 34 Z" fill={color} stroke={INK} strokeWidth={4} strokeLinejoin="round" />
		<path d="M46 36 L32 68 L42 64 L48 70 L50 38 Z M54 36 L68 68 L58 64 L52 70 L50 38 Z" fill={color} stroke={INK} strokeWidth={4} strokeLinejoin="round" />
		<ellipse cx={50} cy={32} rx={9} ry={8} fill={ROSE} stroke={INK} strokeWidth={4} />
	</svg>
);

const Tape: React.FC<{x: number; y: number; r: number; col?: string}> = ({x, y, r, col = LILAC}) => (
	<div style={{position: 'absolute', left: x, top: y, width: 150, height: 42, transform: `rotate(${r}deg)`, opacity: 0.88,
		backgroundImage: `repeating-linear-gradient(45deg, ${col} 0 12px, #ffffffcc 12px 24px)`, boxShadow: '0 2px 4px rgba(0,0,0,0.15)'}} />
);

const Pill: React.FC<{bg: string; color?: string; size?: number; children: React.ReactNode; style?: React.CSSProperties}> =
	({bg, color = INK, size = 40, children, style}) => (
		<div style={{background: bg, color, fontFamily: 'Baloo', fontWeight: 800, fontSize: size, lineHeight: 1,
			padding: `${size * 0.32}px ${size * 0.6}px ${size * 0.18}px`, borderRadius: 999, border: `4px solid ${INK}`,
			whiteSpace: 'nowrap', ...style}}>{children}</div>
	);

const Script: React.FC<{size?: number; color?: string; children: React.ReactNode; style?: React.CSSProperties}> =
	({size = 56, color = BERRY, children, style}) => (
		<span style={{fontFamily: 'Kaushan', fontSize: size, color, lineHeight: 1.1, ...style}}>{children}</span>
	);

const Stamp: React.FC<{c: Clock; t?: number; text: string; x: number; y: number}> = ({c, t, text, x, y}) => {
	if (!c.seen(t)) return null;
	const k = c.ease(t, 0.14);
	return (
		<div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(-12deg) scale(${2.2 - 1.2 * k})`,
			opacity: k, border: `6px solid ${BERRY}`, borderRadius: 14, padding: '8px 22px 2px', color: BERRY,
			fontFamily: 'Baloo', fontWeight: 800, fontSize: 52, letterSpacing: 3, background: '#ffffffd9'}}>{text}</div>
	);
};

// ------------------------------------------------------------------ the diary page in the top band
const Page: React.FC<{s: Scene; c: Clock}> = ({s, c}) => {
	const inK = c.sp(s.from, 13, 150);
	const outK = c.ease(s.to - 0.2, 0.2);
	const mark = (kind: string, i = 0) => s.marks.filter((m) => m.kind === kind)[i];
	const head = (label: string, note: string, col = ROSE) => (
		<div style={{position: 'absolute', left: 40, top: 30, display: 'flex', alignItems: 'center', gap: 18}}>
			<Pill bg={col} color="#fff" size={34}>{label}</Pill>
			<Script size={54}>{note}</Script>
		</div>
	);
	const body = (children: React.ReactNode) => (
		<div style={{position: 'absolute', left: 20, right: 20, top: 108, bottom: 16, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
			{children}
		</div>
	);
	let inner: React.ReactNode = null;

	if (s.kind === 'title') {
		const a = c.sp(s.from + 0.15, 10, 160);
		const b = c.sp(s.from + 0.5, 12, 160);
		const w = c.ease(s.from + 0.8, 0.9);
		inner = (
			<div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
				<div style={{display: 'flex', alignItems: 'center', gap: 22, transform: `scale(${a})`}}>
					<span style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 118, color: BERRY, lineHeight: 1, paddingTop: 14}}>AI Class</span>
					<div style={{transform: `scale(${b}) rotate(6deg)`}}><Pill bg={GOLD} size={40}>part 2</Pill></div>
				</div>
				<div style={{clipPath: `inset(0 ${100 - w * 100}% 0 0)`, marginTop: -6}}>
					<span style={{fontFamily: 'Sacramento', fontSize: 118, color: INK, lineHeight: 1.05}}>the same-face trick</span>
				</div>
			</div>
		);
	}
	if (s.kind === 'call') {
		const tap = mark('tap')?.t;
		const talk = mark('talk')?.t;
		const k = c.sp(s.from + 0.2);
		const ripple = tap !== undefined && c.t >= tap && c.t < tap + 0.8 ? c.ease(tap, 0.8) : -1;
		inner = <>
			{head('step 1', 'find the Call button')}
			{body(
				<div style={{display: 'flex', alignItems: 'center', gap: 46, transform: `scale(${k})`}}>
					<div style={{position: 'relative', width: 170, height: 170}}>
						{ripple >= 0 && <div style={{position: 'absolute', inset: 0, borderRadius: 170, border: `8px solid ${ROSE}`,
							transform: `scale(${1 + ripple})`, opacity: 1 - ripple}} />}
						<div style={{width: 170, height: 170, borderRadius: 170, background: SAGE, border: `6px solid ${INK}`, boxShadow: `5px 7px 0 ${INK}`,
							display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${1 - 0.14 * c.bump(tap, 0.35)})`}}>
							{/* phone handset */}
							<svg width={92} height={92} viewBox="0 0 100 100"><path d="M28 14 C20 14 12 22 14 34 C20 62 38 80 66 86 C78 88 86 80 86 72 L86 64 L68 56 L58 66 C46 60 40 54 34 42 L44 32 L36 14 Z"
								fill={INK} /></svg>
						</div>
					</div>
					<div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-start', gap: 10}}>
						<Pill bg="#fff" size={46}>Call</Pill>
						{c.seen(talk) && (
							<div style={{display: 'flex', alignItems: 'center', gap: 16, opacity: c.ease(talk, 0.2)}}>
								<div style={{display: 'flex', alignItems: 'center', gap: 7, height: 70}}>
									{[0, 1, 2, 3, 4, 5, 6].map((i) => (
										<div key={i} style={{width: 12, borderRadius: 6, background: BERRY,
											height: 18 + 46 * Math.abs(Math.sin((c.t - talk!) * 7 + i * 0.9))}} />
									))}
								</div>
								<Script size={58}>it talks!</Script>
							</div>
						)}
					</div>
				</div>,
			)}
		</>;
	}
	if (s.kind === 'orb') {
		const red = mark('orb_red')?.t;
		const white = mark('orb_white')?.t;
		const pulse = c.bump(mark('pulse')?.t, 0.6);
		const any = mark('anything')?.t;
		const ask = mark('ask')?.t;
		const col = c.seen(white) ? '#FFFFFF' : c.seen(red) ? '#E53950' : LILAC;
		const swap = Math.max(c.bump(red, 0.4), c.bump(white, 0.4));
		const breathe = 1 + 0.05 * Math.sin(c.t * 4);
		inner = <>
			{head('step 2', 'talk to it')}
			{body(
				<div style={{display: 'flex', alignItems: 'center', gap: 40}}>
					<div style={{display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8}}>
						<div style={{width: 160, height: 160, borderRadius: 160, border: `6px solid ${INK}`, transform: `scale(${c.sp(s.from + 0.2) * breathe * (1 + 0.15 * (swap + pulse))})`,
							background: `radial-gradient(circle at 35% 30%, #fff, ${col} 60%)`, boxShadow: `0 0 ${30 + 30 * swap}px ${col === '#FFFFFF' ? '#ffffff' : col}`}} />
						<Script size={40} color={INK}>{c.seen(white) ? 'white' : c.seen(red) ? 'red' : 'listening...'}</Script>
					</div>
					<div style={{display: 'flex', flexDirection: 'column', gap: 18}}>
						{c.seen(any) && (
							<div style={{transform: `scale(${c.sp(any, 11, 170)})`, transformOrigin: 'left center', background: '#fff', border: `5px solid ${INK}`,
								borderRadius: '30px 30px 30px 6px', padding: '10px 26px 4px', fontFamily: 'Baloo', fontWeight: 800, fontSize: 44, color: INK}}>
								talk about <span style={{color: BERRY}}>ANYTHING</span>
							</div>
						)}
						{c.seen(ask) && (
							<div style={{transform: `scale(${c.sp(ask, 11, 170)})`, transformOrigin: 'left center', background: BLUSH, border: `5px solid ${INK}`,
								borderRadius: '30px 30px 6px 30px', padding: '10px 26px 4px', fontFamily: 'Baloo', fontWeight: 800, fontSize: 44, color: INK, marginLeft: 60}}>
								ask <span style={{color: BERRY}}>ANYTHING</span>
							</div>
						)}
					</div>
				</div>,
			)}
		</>;
	}
	if (s.kind === 'tip') {
		const hi = mark('highlight')?.t;
		const pulse = c.bump(mark('pulse')?.t, 0.6) + c.bump(hi, 0.5);
		const words = (s.p.quote as string).split('SAME FACE');
		const sw = c.ease(hi, 0.4);
		inner = <>
			{head('PRO TIP', 'tell it this, last:', GOLD)}
			{body(
				<div style={{position: 'relative', transform: `scale(${c.sp(s.from + 0.3) * (1 + 0.06 * pulse)}) rotate(-1.5deg)`, background: '#fff',
					border: `5px solid ${INK}`, borderRadius: 10, padding: '18px 44px 8px', boxShadow: `7px 8px 0 ${ROSE}`}}>
					<span style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 72, color: INK, lineHeight: 1, whiteSpace: 'nowrap'}}>
						"{words[0]}
						<span style={{color: BERRY, backgroundImage: `linear-gradient(${GOLD}b0, ${GOLD}b0)`, backgroundRepeat: 'no-repeat',
							backgroundSize: `${sw * 100}% 42%`, backgroundPosition: '0 88%', padding: '0 6px'}}>SAME FACE</span>{words[1]}"
					</span>
				</div>,
			)}
			<Stamp c={c} t={mark('stamp')?.t} text={mark('stamp')?.text ?? ''} x={CARD.w - 170} y={78} />
		</>;
	}
	if (s.kind === 'compare') {
		const other = mark('other')?.t;
		const shake = mark('shake')?.t;
		const sh = shake !== undefined && c.t >= shake && c.t < shake + 0.6 ? Math.sin((c.t - shake) * 50) * 8 * (1 - c.ease(shake, 0.6)) : 0;
		const pol = (children: React.ReactNode, cap: string, k: number, tilt: number, x = 0) => (
			<div style={{background: '#fff', border: `5px solid ${INK}`, borderRadius: 10, padding: '10px 10px 0', width: 196,
				boxShadow: `5px 7px 0 ${INK}`, transform: `translateX(${x}px) scale(${k}) rotate(${tilt}deg)`}}>
				<div style={{position: 'relative', width: 176, height: 176, borderRadius: 6, overflow: 'hidden'}}>{children}</div>
				<div style={{fontFamily: 'Kaushan', fontSize: 32, color: INK, textAlign: 'center', padding: '4px 0 4px'}}>{cap}</div>
			</div>
		);
		const tick = c.ease(s.from + 0.6, 0.3);
		const cross = c.ease((other ?? 1e9) + 0.3, 0.3);
		inner = (
			<div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 60}}>
				<div style={{position: 'relative'}}>
					{pol(<Img src={GIRL} style={{width: '100%', height: '100%', objectFit: 'cover'}} />, 'same face', c.sp(s.from + 0.1), -4)}
					<svg width={110} height={90} viewBox="0 0 110 90" style={{position: 'absolute', right: -40, top: -26}}>
						<path d="M10 48 L40 76 L100 12" stroke={'#2E9E6B'} strokeWidth={16} strokeLinecap="round" strokeLinejoin="round" fill="none"
							pathLength={1} strokeDasharray={1} strokeDashoffset={1 - tick} />
					</svg>
				</div>
				<Script size={64} color={INK} style={{opacity: c.ease(other, 0.3)}}>vs</Script>
				<div style={{position: 'relative', opacity: c.seen(other) ? 1 : 0}}>
					{pol(
						<div style={{position: 'absolute', inset: 0, background: '#E9E3EF', display: 'flex', alignItems: 'flex-end', justifyContent: 'center'}}>
							{/* a plain grey head-and-shoulders silhouette: someone else (no features) */}
							<svg width={150} height={160} viewBox="0 0 150 160"><circle cx={75} cy={58} r={36} fill="#A99BB8" />
								<path d="M10 160 C14 112 40 100 75 100 C110 100 136 112 140 160 Z" fill="#A99BB8" /></svg>
							<div style={{position: 'absolute', top: 30, fontFamily: 'Baloo', fontWeight: 800, fontSize: 70, color: '#fff'}}>?</div>
						</div>, 'someone else', c.sp(other, 10, 170), 4, sh)}
					<svg width={100} height={100} viewBox="0 0 100 100" style={{position: 'absolute', right: -36, top: -30}}>
						<path d="M16 16 L84 84 M84 16 L16 84" stroke={BERRY} strokeWidth={16} strokeLinecap="round" fill="none"
							pathLength={1} strokeDasharray={1} strokeDashoffset={1 - cross} />
					</svg>
				</div>
			</div>
		);
	}
	if (s.kind === 'guard') {
		const k = c.sp(s.from + 0.15);
		inner = <>
			{head('the rule', 'for the AI', LILAC)}
			{body(
				<div style={{display: 'flex', alignItems: 'center', gap: 36, transform: `scale(${k})`}}>
					<svg width={150} height={170} viewBox="0 0 150 170">
						<path d="M75 8 L136 30 C136 96 112 140 75 162 C38 140 14 96 14 30 Z" fill={BLUSH} stroke={INK} strokeWidth={7} strokeLinejoin="round" />
						<path d="M46 86 L68 108 L106 62" stroke={BERRY} strokeWidth={13} strokeLinecap="round" strokeLinejoin="round" fill="none" />
					</svg>
					<div style={{display: 'flex', flexDirection: 'column', gap: 6}}>
						<span style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 64, color: INK, lineHeight: 1}}>only the</span>
						<span style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 84, color: BERRY, lineHeight: 1}}>SAME FACE</span>
					</div>
				</div>,
			)}
			<Stamp c={c} t={mark('stamp')?.t} text={mark('stamp')?.text ?? ''} x={CARD.w - 175} y={84} />
		</>;
	}
	if (s.kind === 'recipe') {
		const item = (i: number, node: React.ReactNode) => (
			<div style={{transform: `scale(${c.sp(mark('item', i)?.t, 10, 190)}) rotate(${[-3, 2, -2][i]}deg)`}}>{node}</div>
		);
		const plus = (i: number) => <span style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 64, color: ROSE, opacity: c.ease(mark('item', i)?.t, 0.2)}}>+</span>;
		const bye = mark('bye')?.t;
		inner = <>
			{head('her recipe', 'that\'s all it takes!', BERRY)}
			{body(
				<div style={{display: 'flex', alignItems: 'center', gap: 18}}>
					{item(0, <Pill bg="#fff" size={46}>1 photo</Pill>)}
					{plus(1)}
					{item(1, <Pill bg={LILAC} size={46}>1 prompt</Pill>)}
					{plus(2)}
					{item(2, <Pill bg={GOLD} size={46}>SAME FACE</Pill>)}
				</div>,
			)}
			{c.seen(bye) && (
				<div style={{position: 'absolute', right: 30, bottom: -46, display: 'flex', alignItems: 'center', gap: 6,
					transform: `scale(${c.sp(bye, 9, 190)}) rotate(4deg)`, transformOrigin: 'right center'}}>
					<Bow size={84} />
					<Pill bg={BERRY} color="#fff" size={40} style={{boxShadow: `4px 6px 0 ${INK}`}}>class dismissed</Pill>
				</div>
			)}
		</>;
	}

	return (
		<div style={{position: 'absolute', left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h,
			transform: `translateY(${(1 - inK) * -480 - outK * 50}px) rotate(${(1 - inK) * 3}deg)`, opacity: 1 - outK}}>
			<div style={{position: 'absolute', inset: 0, borderRadius: 30, padding: 14, boxSizing: 'border-box', ...gingham(ROSE),
				border: `5px solid ${INK}`, boxShadow: `0 16px 36px rgba(0,0,0,0.25)`}}>
				<div style={{position: 'relative', width: '100%', height: '100%', borderRadius: 20, background: CREAM, overflow: 'visible',
					boxShadow: `inset 0 0 0 3px ${CREAM}, inset 0 0 0 5px ${ROSE}55`}}>
					<div style={{position: 'absolute', inset: 9, borderRadius: 14, border: `3px dashed ${ROSE}`, pointerEvents: 'none'}} />
					{inner}
				</div>
			</div>
			<Tape x={-34} y={-12} r={-28} />
			<Tape x={CARD.w - 116} y={-12} r={28} col={BLUSH} />
			{s.kind === 'title' && <div style={{position: 'absolute', left: CARD.w / 2 - 55, top: -40}}><Bow size={110} /></div>}
		</div>
	);
};

const Sticker: React.FC<{s: Cue; c: Clock}> = ({s, c}) => {
	const dur = s.dur ?? 1.6;
	if (c.t < s.t || c.t > s.t + dur) return null;
	const k = c.sp(s.t, 8, 200) * (1 - c.ease(s.t + dur - 0.2, 0.2));
	return (
		<div style={{position: 'absolute', left: CARD.x + 60, top: CARD.y + CARD.h + 44,
			transform: `translateY(-50%) scale(${k}) rotate(-5deg)`, transformOrigin: 'left center', display: 'flex', alignItems: 'center', gap: 4}}>
			<Bow size={70} color={ROSE} />
			<Pill bg={GOLD} size={46} style={{boxShadow: `4px 6px 0 ${INK}`}}>{s.text}</Pill>
		</div>
	);
};

const Frame: React.FC = () => (
	<>
		<div style={{position: 'absolute', inset: 0, padding: 12, boxSizing: 'border-box', pointerEvents: 'none',
			WebkitMask: 'linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0)', mask: 'linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0)',
			...gingham(ROSE)}} />
		<div style={{position: 'absolute', inset: 12, border: `3px solid #fff`, pointerEvents: 'none'}} />
	</>
);

const Subtitle: React.FC<{subs: Sub[]; c: Clock}> = ({subs, c}) => {
	const s = subs.find((x) => c.t >= x.a && c.t < x.b);
	if (!s) return null;
	const k = c.ease(s.a, 0.12);
	const off = s.style === 'off';
	const av = off ? c.sp(s.a, 10, 190) : 0;
	return (
		<div style={{position: 'absolute', left: 0, right: 0, top: SUB_TOP, display: 'flex', justifyContent: 'center', alignItems: 'center',
			gap: 18, opacity: k, transform: `translateY(${(1 - k) * 10}px)`}}>
			{off && (
				<div style={{position: 'relative', width: 140, height: 140, flexShrink: 0, transform: `scale(${av})`}}>
					<StudentAvatar size={140} ring={LILAC} style={{filter: `drop-shadow(4px 6px 0 ${INK})`}} />
					<div style={{position: 'absolute', left: '50%', bottom: -18, transform: 'translateX(-50%) rotate(-4deg)'}}>
						<Pill bg={LILAC} size={24}>STUDENT</Pill>
					</div>
				</div>
			)}
			<div style={{maxWidth: off ? 760 : 940, textAlign: 'center', background: off ? '#F4EEFB' : CREAM, borderRadius: 30,
				border: `4px solid ${off ? LILAC : ROSE}`, padding: '12px 30px 10px', boxShadow: `0 6px 18px rgba(0,0,0,0.25)`,
				fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 50, lineHeight: 1.28, color: INK, fontStyle: off ? 'italic' : 'normal'}}>
				{s.text.split('**').map((p, i) => (i % 2 ? <span key={i} style={{color: BERRY}}>{p}</span> : <span key={i}>{p}</span>))}
			</div>
		</div>
	);
};

export const DiaryClass: React.FC<{data: DiaryData}> = ({data}) => {
	useFonts();
	const c = useClock();
	const {scenes, stickers} = React.useMemo(() => parse(data.gfx, data.frames / FPS), [data]);
	return (
		<AbsoluteFill>
			<Frame />
			{scenes.filter((s) => c.t >= s.from && c.t < s.to).map((s, i) => <Page key={i} s={s} c={c} />)}
			{stickers.map((s, i) => <Sticker key={i} s={s} c={c} />)}
			<Subtitle subs={data.subs} c={c} />
		</AbsoluteFill>
	);
};
