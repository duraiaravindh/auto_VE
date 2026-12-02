import React, {useEffect, useState} from 'react';
import {StudentAvatar} from './Avatar';
import {Composer, G, Icon, MakingImage, Screen, UserMsg} from './ChatGPTUI';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, spring, staticFile, useCurrentFrame} from 'remotion';

const GIRL = staticFile('aiclass/aiclass_girl_face.png');
const GIRL_PHOTO = staticFile('aiclass/aiclass_girl_photo.png');
const DOLL_FACE = staticFile('aiclass/aiclass_girl_doll.png');

// AI Class Reel (stories/aiclass-v1): a transparent 1080x1920 overlay for a little girl explaining how to make an AI
// photo. Cute pastel "little teacher" look. Step cards live in the top band (the pillows above her head, y < 420);
// English subtitles sit on black plates over her top (y > 1440); a soft pink frame runs round the edge.
// Nothing is drawn over her face. Text-only stickers: no emojis, no drawn faces, no brand logos.
// Times come from aiclass.json (stories/aiclass-v1/build.py), already on the cut timeline.

const FPS = 30;
const PINK = '#FF6FA5';
const PINK_L = '#FFD0E2';
const LAV = '#B79CFF';
const LAV_L = '#EEE6FF';
const MINT = '#7FD9C0';
const CREAM = '#FFF8FB';
const PLUM = '#4A2C5E';
const YELLOW = '#FFD65C';
const CARD = {x: 56, y: 40, w: 968, h: 380};
const SUB_TOP = 1450;

type Cue = {t: number; kind: string; [k: string]: any};
type Sub = {a: number; b: number; text: string; style: string};
export type CuteData = {frames: number; fps: number; subs: Sub[]; gfx: Cue[]; cuts: number[]; man?: number[][]};

const useFonts = () => {
	const [handle] = useState(() => delayRender('fonts'));
	useEffect(() => {
		Promise.all([
			new FontFace('Baloo', `url(${staticFile('fonts/Baloo2-Variable.ttf')})`, {weight: '400 800'}),
			new FontFace('PoppinsB', `url(${staticFile('fonts/Poppins-Bold.ttf')})`, {weight: '700'}),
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

// ------------------------------------------------------------------ scenes: one card in the top band at a time
type Scene = {kind: string; from: number; to: number; p: any; marks: Cue[]};
const MARK_KINDS = ['press', 'pick', 'count', 'pulse', 'sticker'];
const parse = (gfx: Cue[], total: number): {scenes: Scene[]; stickers: Cue[]} => {
	const scenes: Scene[] = [];
	const stickers: Cue[] = [];
	for (const c of gfx) {
		if (c.kind === 'sticker' || c.kind === 'label') { stickers.push(c); continue; }
		if (MARK_KINDS.includes(c.kind)) { scenes[scenes.length - 1]?.marks.push(c); continue; }
		if (scenes.length) scenes[scenes.length - 1].to = c.t;
		scenes.push({kind: c.kind, from: c.t, to: total, p: c, marks: []});
	}
	return {scenes, stickers};
};

// ------------------------------------------------------------------ small parts
const Pill: React.FC<{bg: string; color?: string; size?: number; children: React.ReactNode; style?: React.CSSProperties}> =
	({bg, color = PLUM, size = 40, children, style}) => (
		<div style={{background: bg, color, fontFamily: 'Baloo', fontWeight: 800, fontSize: size, lineHeight: 1,
			padding: `${size * 0.32}px ${size * 0.62}px ${size * 0.18}px`, borderRadius: 999, border: `4px solid ${PLUM}`,
			whiteSpace: 'nowrap', ...style}}>{children}</div>
	);

const Ripple: React.FC<{c: Clock; t?: number; color: string; size: number}> = ({c, t, color, size}) => {
	if (t === undefined || c.t < t || c.t > t + 0.7) return null;
	const k = c.ease(t, 0.7);
	return <div style={{position: 'absolute', left: '50%', top: '50%', width: size, height: size, borderRadius: size,
		border: `8px solid ${color}`, transform: `translate(-50%,-50%) scale(${1 + k * 0.9})`, opacity: 1 - k}} />;
};

const RoundButton: React.FC<{c: Clock; press?: number; bg: string; children: React.ReactNode; size?: number}> =
	({c, press, bg, children, size = 170}) => (
		<div style={{position: 'relative', width: size, height: size}}>
			<Ripple c={c} t={press} color={bg} size={size} />
			<div style={{width: size, height: size, borderRadius: size * 0.32, background: bg, border: `6px solid ${PLUM}`,
				boxShadow: `6px 8px 0 ${PLUM}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
				transform: `scale(${1 - 0.14 * c.bump(press, 0.35)})`}}>{children}</div>
		</div>
	);

const PlusIcon = () => (
	<svg width={96} height={96} viewBox="0 0 96 96"><path d="M48 14 V82 M14 48 H82" stroke="#fff" strokeWidth={16} strokeLinecap="round" /></svg>
);
const SendIcon = () => (
	<svg width={100} height={100} viewBox="0 0 100 100"><path d="M50 82 V22 M24 46 L50 20 L76 46" stroke="#fff" strokeWidth={14}
		strokeLinecap="round" strokeLinejoin="round" fill="none" /></svg>
);

const Grid: React.FC<{c: Clock; from: number; pick?: number}> = ({c, from, pick}) => {
	const cols = [PINK_L, LAV_L, '#D6F5EC', '#FFF0C2', PINK_L, LAV_L];
	return (
		<div style={{display: 'grid', gridTemplateColumns: 'repeat(3, 92px)', gap: 12}}>
			{cols.map((bg, i) => {
				const k = c.sp(from + 0.25 + i * 0.12, 12, 200);
				const me = i === 4 && pick !== undefined && c.t >= pick;
				const mk = me ? c.sp(pick, 9, 200) : 0;
				return (
					<div key={i} style={{position: 'relative', width: 92, height: 92, borderRadius: 18, background: me ? PINK : bg,
						border: `4px solid ${PLUM}`, transform: `scale(${k * (1 + 0.22 * mk)})`, zIndex: me ? 2 : 1,
						boxShadow: me ? `0 0 0 6px ${YELLOW}` : 'none'}}>
						{i === 4 && <Img src={GIRL} style={{position: 'absolute', inset: 0, width: '100%', height: '100%', objectFit: 'cover', borderRadius: 14}} />}
						{/* a little landscape doodle in the other photo tiles */}
						{i !== 4 && <svg width={84} height={84} viewBox="0 0 84 84" style={{position: 'absolute', left: 0, top: 0}}>
							<circle cx={60} cy={24} r={9} fill={me ? '#fff' : YELLOW} />
							<path d="M6 74 L30 44 L46 62 L56 52 L78 74 Z" fill={me ? '#fff' : LAV} opacity={0.9} />
						</svg>}
						{me && (
							<div style={{position: 'absolute', left: '50%', top: -44, transform: `translateX(-50%) scale(${mk}) rotate(-6deg)`}}>
								<Pill bg={YELLOW} size={34}>ME!</Pill>
							</div>
						)}
					</div>
				);
			})}
		</div>
	);
};

const Typing: React.FC<{c: Clock; from: number; text: string}> = ({c, from, text}) => {
	const start = from + 0.5;
	const n = Math.floor(clamp((c.t - start) / 2.6) * text.length);
	const caret = Math.floor(c.t * 2.5) % 2 === 0;
	const shown = text.slice(0, n);
	return (
		<div style={{position: 'relative', background: '#fff', border: `5px solid ${PLUM}`, borderRadius: 34, padding: '18px 30px 12px',
			boxShadow: `6px 8px 0 ${PLUM}`, fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 44, color: PLUM, minWidth: 620, maxWidth: 820}}>
			{shown.split(/(red churidar)/).map((s, i) => (s === 'red churidar'
				? <span key={i} style={{color: '#E0245E'}}>{s}</span> : <span key={i}>{s}</span>))}
			<span style={{opacity: caret ? 1 : 0, color: PINK}}>|</span>
		</div>
	);
};

const Cube: React.FC<{c: Clock; from: number; count?: Cue}> = ({c, from, count}) => {
	const rot = (c.t - from) * 70;
	const face = (bg: string, tf: string) => (
		<div style={{position: 'absolute', width: 130, height: 130, background: bg, border: `5px solid ${PLUM}`, borderRadius: 18,
			transform: tf, boxSizing: 'border-box', opacity: 0.96}} />
	);
	const k = count ? clamp((c.t - count.t) / (count.end - count.t)) : 0;
	const val = Math.round(k * (count?.to ?? 100));
	const done = count && c.t >= count.end;
	return (
		<div style={{display: 'flex', alignItems: 'center', gap: 56}}>
			<div style={{width: 130, height: 130, perspective: 600, transform: `scale(${c.sp(from + 0.2)})`}}>
				<div style={{position: 'relative', width: 130, height: 130, transformStyle: 'preserve-3d',
					transform: `rotateX(-22deg) rotateY(${rot}deg)`}}>
					{face(PINK_L, 'translateZ(65px)')}
					{face(LAV_L, 'rotateY(90deg) translateZ(65px)')}
					{face('#D6F5EC', 'rotateY(180deg) translateZ(65px)')}
					{face('#FFF0C2', 'rotateY(-90deg) translateZ(65px)')}
					{face(PINK, 'rotateX(90deg) translateZ(65px)')}
					{face(LAV, 'rotateX(-90deg) translateZ(65px)')}
				</div>
			</div>
			{count && c.t >= count.t && (
				<div style={{display: 'flex', flexDirection: 'column', gap: 12}}>
					<div style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 110, color: done ? PINK : PLUM, lineHeight: 0.9,
						transform: `scale(${1 + 0.25 * c.bump(count.end, 0.5)})`, transformOrigin: 'left center'}}>{val}</div>
					<div style={{width: 420, height: 34, borderRadius: 34, border: `5px solid ${PLUM}`, background: '#fff', overflow: 'hidden'}}>
						<div style={{width: `${k * 100}%`, height: '100%', background: `linear-gradient(90deg, ${LAV}, ${PINK})`}} />
					</div>
				</div>
			)}
		</div>
	);
};

// A paper-doll of her: her real face (from the video) on a drawn red churidar with a gold dupatta.
const Doll: React.FC = () => (
	<div style={{position: 'relative', width: 180, height: 232}}>
		<svg width={180} height={232} viewBox="0 0 180 232" style={{position: 'absolute', left: 0, top: 0}}>
			{/* legs: churidar leggings with gathers, little gold juttis */}
			<path d="M72 176 L70 222 M108 176 L110 222" stroke="#B0154A" strokeWidth={18} strokeLinecap="round" />
			<path d="M63 196 h16 M63 204 h16 M101 196 h16 M101 204 h16" stroke="#8E0F3B" strokeWidth={3} />
			<ellipse cx={68} cy={226} rx={14} ry={6} fill={YELLOW} stroke={PLUM} strokeWidth={3} />
			<ellipse cx={112} cy={226} rx={14} ry={6} fill={YELLOW} stroke={PLUM} strokeWidth={3} />
			{/* arms */}
			<path d="M52 96 Q36 130 44 160" stroke="#C98B62" strokeWidth={14} strokeLinecap="round" fill="none" />
			<path d="M128 96 Q144 130 136 160" stroke="#C98B62" strokeWidth={14} strokeLinecap="round" fill="none" />
			{/* kurta: fitted top, flared to the knee, gold neckline and hem */}
			<path d="M64 84 Q90 96 116 84 L132 102 L120 112 L122 128 L148 184 L32 184 L58 128 L60 112 L48 102 Z"
				fill="#E0245E" stroke={PLUM} strokeWidth={5} strokeLinejoin="round" />
			<path d="M76 88 Q90 104 104 88" stroke={YELLOW} strokeWidth={6} fill="none" strokeLinecap="round" />
			<path d="M36 174 H144" stroke={YELLOW} strokeWidth={7} />
			<circle cx={70} cy={150} r={4} fill={YELLOW} /><circle cx={90} cy={156} r={4} fill={YELLOW} /><circle cx={110} cy={150} r={4} fill={YELLOW} />
			{/* dupatta over one shoulder */}
			<path d="M118 86 Q96 130 60 178 L50 170 Q86 128 108 84 Z" fill={YELLOW} opacity={0.85} stroke={PLUM} strokeWidth={3} />
			{/* neck */}
			<rect x={82} y={70} width={16} height={18} fill="#C98B62" />
		</svg>
		{/* her face */}
		<Img src={DOLL_FACE} style={{position: 'absolute', left: 43, top: -12, width: 94, height: 94, borderRadius: 94, objectFit: 'cover',
			objectPosition: '50% 50%', border: `4px solid ${PLUM}`, boxSizing: 'border-box'}} />
	</div>
);

// ------------------------------------------------------------------ the card in the top band
const TopCard: React.FC<{s: Scene; c: Clock}> = ({s, c}) => {
	const inK = c.sp(s.from, 13, 150);
	const outK = c.ease(s.to - 0.2, 0.2);
	const mark = (kind: string) => s.marks.find((m) => m.kind === kind);
	const wrap = (children: React.ReactNode, bg = CREAM) => (
		<div style={{position: 'absolute', left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h, borderRadius: 44, background: bg,
			border: `6px solid ${PLUM}`, boxShadow: `0 12px 0 ${PINK}, 0 18px 40px rgba(0,0,0,0.25)`, overflow: 'visible',
			transform: `translateY(${(1 - inK) * -520 - outK * 60}px) rotate(${(1 - inK) * -4}deg)`, opacity: 1 - outK,
			backgroundImage: `radial-gradient(${PINK_L} 3px, transparent 3.5px)`, backgroundSize: '34px 34px'}}>
			{children}
		</div>
	);
	const header = (n: number | string, title: string, color = PINK) => (
		<div style={{position: 'absolute', left: 34, top: 26, display: 'flex', alignItems: 'center', gap: 20}}>
			<Pill bg={color} color="#fff" size={40}>{typeof n === 'number' ? `STEP ${n}` : n}</Pill>
			<span style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 66, color: PLUM, lineHeight: 1, paddingTop: 8}}>{title}</span>
		</div>
	);
	const body = (children: React.ReactNode) => (
		<div style={{position: 'absolute', left: 0, right: 0, top: 120, bottom: 20, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>
			{children}
		</div>
	);

	if (s.kind === 'title') {
		const a = c.sp(s.from + 0.1, 9, 160);
		const b = c.sp(s.from + 0.55, 12, 170);
		const d = c.sp(s.from + 0.9, 12, 170);
		return wrap(
			<div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 14}}>
				<div style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 170, lineHeight: 0.9, color: PINK, WebkitTextStroke: `6px ${PLUM}`,
					textShadow: `8px 10px 0 ${PLUM}`, transform: `scale(${a}) rotate(-3deg)`, paddingTop: 20}}>AI CLASS</div>
				<div style={{display: 'flex', gap: 18}}>
					<div style={{transform: `scale(${b}) rotate(-2deg)`}}><Pill bg={LAV} color="#fff" size={42}>with a little teacher</Pill></div>
					<div style={{transform: `scale(${d}) rotate(3deg)`}}><Pill bg={YELLOW} size={42}>make your AI photo</Pill></div>
				</div>
			</div>,
		);
	}
	// ChatGPT screens (steps and result): the app's real look, with a small cute STEP tag on the corner
	const screen = (children: React.ReactNode, tag?: React.ReactNode, bar = true) => (
		<div style={{position: 'absolute', left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h,
			transform: `translateY(${(1 - inK) * -520 - outK * 60}px)`, opacity: 1 - outK}}>
			<Screen w={CARD.w} h={CARD.h} bar={bar}>{children}</Screen>
			{tag && <div style={{position: 'absolute', left: -14, top: -22, transform: `rotate(-4deg) scale(${c.sp(s.from + 0.3, 11, 170)})`,
				transformOrigin: 'left center'}}>{tag}</div>}
		</div>
	);
	const stepTag = (n: number, title: string) => (
		<Pill bg={n % 2 ? PINK : LAV} color="#fff" size={34} style={{boxShadow: `4px 5px 0 ${PLUM}`}}>STEP {n} · {title}</Pill>
	);
	const tapK = (t?: number) => (t === undefined ? 0 : c.ease(t, 0.6));
	if (s.kind === 'step') {
		const icon = s.p.icon;
		const pin = (children: React.ReactNode) => (
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 18, display: 'flex', justifyContent: 'center'}}>{children}</div>
		);
		let content: React.ReactNode = null;
		if (icon === 'plus') {
			const press = mark('press')?.t;
			content = <>
				<div style={{position: 'absolute', left: 0, right: 0, top: 34, textAlign: 'center', fontSize: 50, fontWeight: 600, letterSpacing: -0.5}}>
					What can I help with?
				</div>
				{pin(<Composer w={CARD.w - 60} t={c.t} ring={c.seen(press) ? 'plus' : undefined} tapK={tapK(press)} />)}
			</>;
		}
		if (icon === 'grid') {
			const pick = mark('pick')?.t;
			const tiles = ['linear-gradient(160deg,#9ED0F5,#F7D9A8)', 'linear-gradient(160deg,#B8E0C8,#6FA98A)', 'face',
				'linear-gradient(160deg,#F5C2CF,#C9A0DC)', 'linear-gradient(160deg,#FCE3B0,#E8A27C)'];
			content = <div style={{position: 'absolute', inset: '14px 26px', display: 'flex', flexDirection: 'column', gap: 18}}>
				<div style={{display: 'flex', gap: 14}}>
					{tiles.map((bg, i) => {
						const k = c.sp(s.from + 0.2 + i * 0.1, 12, 200);
						const me = bg === 'face';
						const picked = me && c.seen(pick);
						return (
							<div key={i} style={{position: 'relative', width: 166, height: 166, borderRadius: 22, overflow: 'hidden', transform: `scale(${k * (picked ? 1 + 0.06 * c.bump(pick, 0.5) : 1)})`,
								background: me ? '#ddd' : bg, boxShadow: picked ? `0 0 0 6px ${G.blue}` : 'none'}}>
								{me && <Img src={GIRL} style={{width: '100%', height: '100%', objectFit: 'cover'}} />}
								<div style={{position: 'absolute', right: 8, top: 8, transform: `scale(${picked ? c.sp(pick, 9, 220) : 1})`}}>
									{picked ? Icon.check(46) : <div style={{width: 40, height: 40, borderRadius: 40, border: '3px solid #fff', background: 'rgba(0,0,0,0.15)'}} />}
								</div>
							</div>
						);
					})}
				</div>
				<div style={{display: 'flex', gap: 16}}>
					{([['Camera', Icon.camera(40)], ['Photos', Icon.photos(40)], ['Files', Icon.file(40)]] as [string, React.ReactNode][]).map(([label, ic]) => (
						<div key={label} style={{display: 'flex', alignItems: 'center', gap: 12, background: G.bubble, borderRadius: 22, padding: '12px 26px',
							fontSize: 34, fontWeight: 500}}>{ic}{label}</div>
					))}
				</div>
			</div>;
			return screen(content, stepTag(2, 'pick your photo'), false);
		}
		if (icon === 'send') {
			const press = mark('press')?.t;
			content = pin(<Composer w={CARD.w - 60} t={c.t} attach={GIRL} send ring={c.seen(press) ? 'send' : undefined} tapK={tapK(press)} />);
		}
		if (icon === 'chat') {
			const n = Math.floor(clamp((c.t - s.from - 0.5) / 2.6) * s.p.type.length);
			content = pin(<Composer w={CARD.w - 60} t={c.t} attach={GIRL} send text={s.p.type.slice(0, n)} caret />);
		}
		if (icon === 'cube') {
			const cnt = mark('count');
			const k = cnt ? clamp((c.t - cnt.t) / (cnt.end - cnt.t)) : 0;
			content = <div style={{position: 'absolute', inset: '6px 30px 10px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start'}}>
				<MakingImage k={k} t={c.t} size={222}>
					<div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at 50% 40%, #FFE6F0, ${PINK_L})`,
						display: 'flex', alignItems: 'flex-end', justifyContent: 'center'}}><div style={{transform: 'scale(0.9) translateY(10px)'}}><Doll /></div></div>
				</MakingImage>
				<UserMsg photo={GIRL} text="Wear a red churidar like this" size={32} />
			</div>;
		}
		const titles: Record<string, string> = {plus: 'tap +', send: 'tap send', chat: 'say what you want', cube: 'wait till 100'};
		return screen(content, stepTag(s.p.n, titles[icon] ?? s.p.title));
	}
	if (s.kind === 'result') {
		const pulse = c.bump(mark('pulse')?.t, 0.6);
		const p2 = c.sp(s.from + 0.7, 9, 180);
		return <>
			{screen(
				<div style={{position: 'absolute', inset: '6px 30px 10px', display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start'}}>
					<div style={{transform: `scale(${1 + 0.05 * pulse})`, transformOrigin: 'left top'}}>
						<MakingImage k={1} t={c.t} size={222}>
							<div style={{position: 'absolute', inset: 0, background: `radial-gradient(circle at 50% 40%, #FFE6F0, ${PINK_L})`,
								display: 'flex', alignItems: 'flex-end', justifyContent: 'center'}}><div style={{transform: 'scale(0.9) translateY(10px)'}}><Doll /></div></div>
						</MakingImage>
					</div>
					<UserMsg photo={GIRL} text="Wear a red churidar like this" size={32} />
				</div>,
				<Pill bg={MINT} size={34} style={{boxShadow: `4px 5px 0 ${PLUM}`}}>TA-DA! your AI photo</Pill>,
			)}
			<div style={{position: 'absolute', left: CARD.x + 290, top: CARD.y + 150, transform: `scale(${p2 * (1 + 0.15 * pulse)}) rotate(-5deg)`}}>
				<Pill bg={YELLOW} size={40} style={{boxShadow: `4px 5px 0 ${PLUM}`}}>SAME FACE!</Pill>
			</div>
		</>;
	}
	if (s.kind === 'question') {
		const k = c.sp(s.from + 0.1, 10, 170);
		return wrap(
			<div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 30}}>
				<span style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 88, color: PLUM, lineHeight: 1.05, transform: `scale(${k})`, paddingTop: 12, maxWidth: 640, textAlign: 'center'}}>
					But HOW does it do it?
				</span>
			</div>, LAV_L,
		);
	}
	if (s.kind === 'dontknow') {
		const k = c.sp(s.from, 7, 190);
		const wob = Math.sin((c.t - s.from) * 9) * 3 * (1 - c.ease(s.from, 1.5));
		return wrap(
			<div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', gap: 16}}>
				<div style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 128, lineHeight: 0.95, color: PINK, WebkitTextStroke: `5px ${PLUM}`,
					textShadow: `7px 9px 0 ${PLUM}`, transform: `scale(${k}) rotate(${wob - 2}deg)`, paddingTop: 16}}>I DON'T KNOW!</div>
				<div style={{transform: `scale(${c.sp(s.from + 0.6, 10, 170)}) rotate(3deg)`}}>
					<Pill bg={YELLOW} size={42}>honest teacher</Pill>
				</div>
			</div>, '#FFF4F8',
		);
	}
	return null;
};

// ------------------------------------------------------------------ stickers, frame, subtitles
const Label: React.FC<{s: Cue; c: Clock}> = ({s, c}) => {
	const dur = s.dur ?? 2;
	if (c.t < s.t || c.t > s.t + dur) return null;
	const k = c.sp(s.t, 9, 190) * (1 - c.ease(s.t + dur - 0.2, 0.2));
	const bg = {pink: PINK, lav: LAV, yellow: YELLOW}[s.bg as string] ?? PINK;
	const ink = s.bg === 'yellow' ? PLUM : '#fff';
	return (
		<div style={{position: 'absolute', left: s.x, top: s.y, transform: `translate(-50%,-50%) scale(${k}) rotate(${s.tilt ?? -4}deg)`}}>
			<div style={{position: 'absolute', left: '50%', top: -22, transform: 'translateX(-50%)', width: 0, height: 0,
				borderLeft: '18px solid transparent', borderRight: '18px solid transparent', borderBottom: `24px solid ${PLUM}`}} />
			<Pill bg={bg} color={ink} size={s.size ?? 48} style={{boxShadow: `5px 6px 0 ${PLUM}`, whiteSpace: 'pre', textAlign: 'center', lineHeight: 1.05}}>{s.text}</Pill>
		</div>
	);
};

const Sticker: React.FC<{s: Cue; c: Clock}> = ({s, c}) => {
	const dur = s.dur ?? 1.6;
	if (c.t < s.t || c.t > s.t + dur) return null;
	const k = c.sp(s.t, 8, 200) * (1 - c.ease(s.t + dur - 0.2, 0.2));
	return (
		<div style={{position: 'absolute', left: CARD.x + CARD.w - 40, top: CARD.y + CARD.h - 6,
			transform: `translate(-100%,-50%) scale(${k}) rotate(5deg)`, transformOrigin: 'right center'}}>
			<Pill bg={YELLOW} size={50} style={{boxShadow: `5px 6px 0 ${PLUM}`}}>{s.text}</Pill>
		</div>
	);
};

const Frame: React.FC = () => (
	<div style={{position: 'absolute', inset: 14, borderRadius: 46, border: `10px solid ${PINK_L}`,
		boxShadow: `inset 0 0 0 3px rgba(255,255,255,0.85)`}} />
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
				<div style={{position: 'relative', width: 150, height: 150, flexShrink: 0, transform: `scale(${av})`}}>
					<StudentAvatar size={150} style={{filter: `drop-shadow(4px 6px 0 ${PLUM})`}} />
					<div style={{position: 'absolute', left: '50%', bottom: -20, transform: 'translateX(-50%) rotate(-4deg)'}}>
						<Pill bg={LAV} color="#fff" size={26}>STUDENT</Pill>
					</div>
				</div>
			)}
			<div style={{maxWidth: off ? 760 : 940, textAlign: 'center', background: 'rgba(0,0,0,0.86)', borderRadius: 26, padding: '12px 30px 10px',
				fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 52, lineHeight: 1.28, color: off ? '#E4E4E4' : '#fff',
				fontStyle: off ? 'italic' : 'normal'}}>
				{s.text.split('**').map((p, i) => (i % 2 ? <span key={i} style={{color: '#FF9CC6'}}>{p}</span> : <span key={i}>{p}</span>))}
			</div>
		</div>
	);
};

const manAt = (man: number[][] | undefined, f: number) => {
	if (!man || !man.length || f < man[0][0] || f > man[man.length - 1][0]) return undefined;
	let lo = 0, hi = man.length - 1;
	while (lo < hi) { const mid = (lo + hi) >> 1; if (man[mid][0] < f) lo = mid + 1; else hi = mid; }
	return man[lo][0] === f ? man[lo] : undefined;
};

export const CuteClass: React.FC<{data: CuteData}> = ({data}) => {
	useFonts();
	const c = useClock();
	const {scenes, stickers} = React.useMemo(() => parse(data.gfx, data.frames / FPS), [data]);
	return (
		<AbsoluteFill>
			<Frame />
			{/* the man's face is covered by the student avatar wherever he is in shot */}
			{(() => {
				const m = manAt(data.man, c.f);
				return m ? <StudentAvatar size={m[3]} style={{position: 'absolute', left: m[1] - m[3] / 2, top: m[2] - m[3] / 2}} /> : null;
			})()}
			{scenes.filter((s) => c.t >= s.from && c.t < s.to).map((s, i) => <TopCard key={i} s={s} c={c} />)}
			{stickers.map((s, i) => (s.kind === 'label' ? <Label key={i} s={s} c={c} /> : <Sticker key={i} s={s} c={c} />))}
			<Subtitle subs={data.subs} c={c} />
		</AbsoluteFill>
	);
};
