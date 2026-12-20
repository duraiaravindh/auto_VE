import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';

// durai02 "Camera Roll" (2026 Rewind, Episode 5): a Reel about looking back through the phone gallery.
// Everything differs from DuraiReel: Montserrat + Permanent Marker type, coral and film-cream, a dark gallery UI,
// Polaroids on cork, a film strip, a viewfinder; transitions are a shutter iris, a camera flash, a gallery-tile
// tap-zoom into the live shot, a swipe, a rewind scroll and a focus pull. Face frames carry only the soft face
// light (stories/durai-v1/grade_front.py); no dark shading. Data from engine/reel5_build.py.
const FPS = 30;
const CORAL = '#FF5A4E';
const CORAL_TXT = '#FF6F63';
const FILM = '#F4EEDF';
const INK = '#1d1a17';
const KRAFT = '#D9B98C';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = (x: number) => 1 - Math.pow(1 - x, 3);
const easeIO = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const pad = (n: number) => String(n).padStart(5, '0');
const sp = (f: number, cfg = {damping: 12, stiffness: 220, mass: 0.6}) => spring({frame: f, fps: FPS, config: cfg});

const fonts: [string, string, FontFaceDescriptors?][] = [
	['Marker', 'fonts/PermanentMarker-Regular.ttf'],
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
const measure = (text: string, font: string) => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = font;
	return ctx.measureText(text).width;
};
const fit = (text: string, family: string, weight: string, max: number, width: number) => Math.min(max, (width / measure(text, `${weight} 100px ${family}`)) * 100);

type Data = {total: number; frames: number; face: number; seq: string; shots: any[]; scenes: any[]; overlays: any[]; subs: any[]};
const frameSrc = (seq: string, f: number, face: number) => staticFile(`seq/${seq}/${pad(Math.max(0, Math.min(Math.round(f), face - 1)))}.jpg`);

// --- drawn "photos": warm flat illustrations standing in for gallery pictures ------------------------
const SKIN = ['#8A5A3C', '#A86E4A', '#6E4530', '#B47A52'];
const P: React.FC<{x: number; y: number; s?: number; c: string; k?: number; arms?: boolean}> = ({x, y, s = 1, c, k = 0, arms}) => (
	<g>
		{arms ? <path d={`M${x - 20 * s} ${y + 34 * s} L${x - 42 * s} ${y - 8 * s} M${x + 20 * s} ${y + 34 * s} L${x + 42 * s} ${y - 8 * s}`} stroke={SKIN[k % 4]} strokeWidth={9 * s} strokeLinecap="round" /> : null}
		<rect x={x - 24 * s} y={y + 22 * s} width={48 * s} height={80 * s} rx={20 * s} fill={c} />
		<circle cx={x} cy={y} r={19 * s} fill={SKIN[k % 4]} />
		<path d={`M${x - 19 * s} ${y - 4 * s} Q${x} ${y - 30 * s} ${x + 19 * s} ${y - 4 * s} Q${x} ${y - 14 * s} ${x - 19 * s} ${y - 4 * s}`} fill="#231710" />
	</g>
);
const Sky: React.FC<{a: string; b: string}> = ({a, b}) => {
	const id = `g${a.slice(1)}${b.slice(1)}`;
	return (
		<>
			<defs>
				<linearGradient id={id} x1="0" y1="0" x2="0" y2="1">
					<stop offset="0" stopColor={a} />
					<stop offset="1" stopColor={b} />
				</linearGradient>
			</defs>
			<rect width={300} height={300} fill={`url(#${id})`} />
		</>
	);
};
const ART: Record<string, React.ReactNode> = {
	random: (
		<>
			<Sky a="#FFB38A" b="#FF7A6B" />
			<circle cx={210} cy={110} r={34} fill="#FFE08A" />
			{[[0, 150, 50], [48, 120, 44], [90, 170, 60], [148, 135, 40], [186, 185, 54], [238, 150, 62]].map(([x, h, w], i) => (
				<rect key={i} x={x} y={300 - h} width={w} height={h} fill={i % 2 ? '#5A3550' : '#6E4262'} />
			))}
			<rect y={270} width={300} height={30} fill="#3B2338" />
		</>
	),
	selfie: (
		<>
			<Sky a="#9AD0EC" b="#D9F0F8" />
			<path d="M205 170 L262 60" stroke={SKIN[1]} strokeWidth={14} strokeLinecap="round" />
			<rect x={244} y={28} width={36} height={58} rx={7} fill="#222" />
			<P x={118} y={150} s={1.7} c={CORAL} k={0} />
			<P x={196} y={164} s={1.55} c="#2F6F8F" k={2} />
		</>
	),
	trip: (
		<>
			<Sky a="#8FD3F4" b="#F6E7C1" />
			<circle cx={70} cy={80} r={26} fill="#FFF2B0" />
			<path d="M-20 210 L90 90 L180 210 Z" fill="#6B8F71" />
			<path d="M110 220 L220 70 L330 220 Z" fill="#4F6F58" />
			<rect y={205} width={300} height={95} fill="#8DB86B" />
			<path d="M120 300 L180 300 L156 205 L146 205 Z" fill="#6b6b6b" />
			<path d="M150 296 L151 280 M151 266 L151 252 M151 240 L151 230 M151 221 L151 214" stroke="#F2E6B3" strokeWidth={3} />
		</>
	),
	party: (
		<>
			<rect width={300} height={300} fill="#3B2A5A" />
			{[[60, 80, CORAL], [118, 58, '#FFC93C'], [240, 76, '#3FC1B0']].map(([x, y, c], i) => (
				<g key={i}>
					<path d={`M${x} ${(y as number) + 36} Q${(x as number) + 8} ${(y as number) + 80} ${x} ${(y as number) + 120}`} stroke="#ddd" strokeWidth={2} fill="none" />
					<ellipse cx={x as number} cy={y as number} rx={26} ry={34} fill={c as string} />
				</g>
			))}
			<rect x={90} y={196} width={120} height={70} rx={8} fill="#F4D6E1" />
			<rect x={90} y={186} width={120} height={22} rx={8} fill="#FF8FB1" />
			{[118, 150, 182].map((x) => (
				<g key={x}>
					<rect x={x - 3} y={160} width={6} height={28} fill="#FFF" />
					<ellipse cx={x} cy={152} rx={5} ry={9} fill="#FFC93C" />
				</g>
			))}
			{[[30, 200], [260, 210], [200, 30], [40, 250], [270, 150], [160, 110]].map(([x, y], i) => (
				<rect key={i} x={x} y={y} width={10} height={5} fill={['#FFC93C', CORAL, '#3FC1B0'][i % 3]} transform={`rotate(${i * 37} ${x} ${y})`} />
			))}
		</>
	),
	food: (
		<>
			<rect width={300} height={300} fill="#A0673A" />
			{[40, 110, 180, 250].map((y) => <rect key={y} y={y} width={300} height={3} fill="#8A5530" />)}
			<circle cx={150} cy={165} r={112} fill="#3E8E41" />
			<circle cx={150} cy={165} r={96} fill="#F5F1E8" />
			<path d="M78 200 L222 120 L230 150 Z" fill="#E3A33B" />
			<path d="M78 200 L222 120 L214 108 Z" fill="#C9852A" />
			{[[105, 120, '#F2F2F2'], [150, 230, '#D9532B'], [205, 210, '#E8C04A']].map(([x, y, c], i) => (
				<g key={i}>
					<circle cx={x as number} cy={y as number} r={24} fill="#fff" />
					<circle cx={x as number} cy={y as number} r={18} fill={c as string} />
				</g>
			))}
			<path d="M230 60 q10 -14 0 -28 M250 64 q10 -14 0 -28" stroke="rgba(255,255,255,.7)" strokeWidth={5} fill="none" strokeLinecap="round" />
		</>
	),
	video: (
		<>
			<Sky a="#1F4E5F" b="#173A47" />
			<circle cx={150} cy={140} r={62} fill="rgba(255,255,255,.92)" />
			<path d="M130 106 L188 140 L130 174 Z" fill={CORAL} />
			<rect x={30} y={250} width={240} height={8} rx={4} fill="rgba(255,255,255,.3)" />
			<rect x={30} y={250} width={150} height={8} rx={4} fill={CORAL} />
			<circle cx={180} cy={254} r={10} fill="#fff" />
		</>
	),
	family: (
		<>
			<Sky a="#FFC58A" b="#F28C6B" />
			<circle cx={230} cy={90} r={30} fill="#FFE7A8" />
			<rect y={240} width={300} height={60} fill="#C46A4E" />
			<P x={70} y={128} s={1.25} c="#2F6F8F" k={2} />
			<P x={128} y={160} s={0.9} c="#FFC93C" k={1} />
			<P x={178} y={166} s={0.85} c="#3FC1B0" k={3} />
			<P x={232} y={132} s={1.2} c={CORAL} k={0} />
		</>
	),
	friends: (
		<>
			<Sky a="#DFF3FF" b="#BFE3A8" />
			<rect y={235} width={300} height={65} fill="#8DC26F" />
			<P x={78} y={140} s={1.15} c="#FFC93C" k={1} arms />
			<P x={150} y={126} s={1.25} c={CORAL} k={0} arms />
			<P x={222} y={140} s={1.15} c="#2F6F8F" k={2} arms />
		</>
	),
	office: (
		<>
			<rect width={300} height={300} fill="#E9E1D3" />
			<rect x={190} y={30} width={80} height={90} fill="#BFE3F5" stroke="#fff" strokeWidth={6} />
			<P x={86} y={110} s={1.2} c="#2F6F8F" k={1} />
			<rect y={200} width={300} height={100} fill="#8B5E3C" />
			<rect x={120} y={130} width={110} height={70} rx={6} fill="#2B2B2B" />
			<rect x={127} y={137} width={96} height={56} fill="#4FA3D1" />
			<rect x={108} y={198} width={134} height={10} rx={4} fill="#3a3a3a" />
			<rect x={250} y={170} width={26} height={30} rx={4} fill={CORAL} />
		</>
	),
	clock: (
		<>
			<rect width={300} height={300} fill="#F2D9B8" />
			<circle cx={150} cy={150} r={100} fill="#fff" stroke={INK} strokeWidth={10} />
			{Array.from({length: 12}).map((_, i) => (
				<rect key={i} x={147} y={62} width={6} height={16} fill={INK} transform={`rotate(${i * 30} 150 150)`} />
			))}
			<path d="M150 150 L150 92 M150 150 L196 170" stroke={INK} strokeWidth={9} strokeLinecap="round" />
			<circle cx={150} cy={150} r={9} fill={CORAL} />
		</>
	),
	repeat: (
		<>
			<rect width={300} height={300} fill="#DCEFEA" />
			<path d="M80 150 A70 70 0 0 1 210 112" stroke={CORAL} strokeWidth={22} fill="none" strokeLinecap="round" />
			<path d="M190 86 L228 112 L188 134 Z" fill={CORAL} />
			<path d="M220 150 A70 70 0 0 1 90 188" stroke="#2F6F8F" strokeWidth={22} fill="none" strokeLinecap="round" />
			<path d="M110 214 L72 188 L112 166 Z" fill="#2F6F8F" />
		</>
	),
};
ART.smile = ART.friends;
const Art: React.FC<{kind: string}> = ({kind}) => (
	<svg viewBox="0 0 300 300" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" style={{display: 'block'}}>
		{ART[kind] ?? ART.random}
	</svg>
);

// the user's own 2026 photos, pulled from their slideshow clip (public/durai02_photos/pNN.jpg, 1440x810)
const Photo: React.FC<{n: number; pos?: string}> = ({n, pos = '50% 40%'}) => (
	<Img src={staticFile(`durai02_photos/p${String(n).padStart(2, '0')}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, display: 'block'}} />
);
const PHOTOS = [2, 11, 5, 3, 12, 15, 7, 13, 1, 16, 19, 9, 14, 6, 17, 10, 20, 8, 18];

// --- paper props ---------------------------------------------------------------------------------------
const CORK: React.CSSProperties = {
	background: '#B98A5A',
	backgroundImage:
		'radial-gradient(rgba(90,55,25,.38) 1.6px, transparent 2.2px), radial-gradient(rgba(240,210,170,.28) 1.2px, transparent 1.8px), radial-gradient(rgba(70,40,15,.25) 2px, transparent 3px)',
	backgroundSize: '13px 13px, 17px 17px, 29px 29px',
	backgroundPosition: '0 0, 6px 9px, 11px 3px',
};
const Tape: React.FC<{x: number; y: number; w?: number; rot?: number}> = ({x, y, w = 150, rot = -4}) => (
	<div style={{position: 'absolute', left: x - w / 2, top: y - 20, width: w, height: 40, background: 'rgba(242,232,205,.78)', boxShadow: '0 2px 4px rgba(0,0,0,.18)', transform: `rotate(${rot}deg)`}} />
);
const Pin: React.FC<{x: number; y: number}> = ({x, y}) => (
	<div style={{position: 'absolute', left: x - 17, top: y - 17, width: 34, height: 34, borderRadius: '50%', background: `radial-gradient(circle at 35% 35%, #FF9C92 0%, ${CORAL} 45%, #B8322A 100%)`, boxShadow: '3px 5px 6px rgba(0,0,0,.4)'}} />
);
// a Polaroid centred at (x, y); the picture is a square, the label is written on the wide bottom strip
const Polaroid: React.FC<{x: number; y: number; w: number; rot?: number; label?: string; scale?: number; opacity?: number; pin?: boolean; ratio?: number; children: React.ReactNode}> = ({x, y, w, rot = 0, label, scale = 1, opacity = 1, pin, ratio = 1, children}) => {
	const m = w * 0.055;
	const ph = (w - 2 * m) * ratio;
	const h = m + ph + w * 0.2;
	return (
		<div style={{position: 'absolute', left: x - w / 2, top: y - h / 2, width: w, height: h, transform: `rotate(${rot}deg) scale(${scale})`, opacity}}>
			<div style={{position: 'absolute', inset: 0, background: '#FBFAF6', boxShadow: '0 14px 34px rgba(0,0,0,.38)', padding: `${m}px ${m}px 0`, boxSizing: 'border-box'}}>
				<div style={{position: 'relative', width: w - 2 * m, height: ph, overflow: 'hidden', background: '#222'}}>{children}</div>
				<div style={{height: w * 0.2, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Marker', fontSize: label ? fit(label, 'Marker', '400', w * 0.11, w * 0.84) : 0, color: INK}}>{label}</div>
			</div>
			{pin ? <Pin x={w / 2} y={m * 0.6} /> : null}
		</div>
	);
};

// --- scenes ---------------------------------------------------------------------------------------------
const TILE = 356;
const GAP = 6;
const MONTHS = ['December', 'November', 'October', 'September', 'August', 'July', 'June', 'May', 'April', 'March', 'February', 'January'];
const KINDS = ['trip', 'food', 'friends', 'random', 'party', 'selfie', 'family', 'office', 'video'];
const STILL_AT = [12, 27, 45, 58, 70, 86, 95, 102, 33, 64];
// the gallery content: a month header then two rows of three, top to bottom
const galleryLayout = () => {
	const items: {kind: 'head' | 'tile'; y: number; x?: number; i?: number; month?: string}[] = [];
	let y = 0;
	let i = 0;
	MONTHS.forEach((month) => {
		items.push({kind: 'head', y, month});
		y += 96;
		for (let r = 0; r < 2; r++) {
			for (let c = 0; c < 3; c++) items.push({kind: 'tile', y, x: c * (TILE + GAP), i: i++});
			y += TILE + GAP;
		}
	});
	return {items, height: y};
};
const GALLERY = galleryLayout();
const GRID_TOP = 300; // screen y where the scrolling content starts, under the fixed header

const Gallery: React.FC<{s: any; t: number; data: Data; frame: number}> = ({s, t, data, frame}) => {
	const rewind = s.mode === 'rewind';
	const scrollEnd = rewind ? s.end - 0.25 : s.tapAt;
	const p = interpolate(t, [s.start + 0.15, scrollEnd], [0, 1], clamp);
	const maxY = GALLERY.height - (1920 - GRID_TOP);
	// the tapped tile: the middle column of the 4th month's first row, brought to screen y ~860
	const target = GALLERY.items.find((x) => x.kind === 'tile' && x.i === 3 * 6 + 1)!;
	const tapY = GRID_TOP + target.y + TILE / 2 - 860;
	const scroll = rewind ? maxY * easeIO(p) : tapY * easeIO(p);
	const v = Math.abs(rewind ? maxY * (easeIO(Math.min(1, p + 0.02)) - easeIO(p)) : tapY * (easeIO(Math.min(1, p + 0.02)) - easeIO(p))) / 0.02 / Math.max(0.1, scrollEnd - s.start - 0.15) / FPS;
	const blur = Math.min(10, v / 14);
	const tapF = rewind ? -1 : (t - s.tapAt) * FPS;
	const grow = tapF > 4 ? easeIO(Math.min(1, (tapF - 4) / 14)) : 0;
	const month = MONTHS[Math.min(11, Math.floor(rewind ? easeIO(p) * 11.99 : easeIO(p) * 3.99))];
	const tile = (it: any) => {
		const live = !rewind && it.i === target.i;
		if (live) return <Img src={frameSrc(data.seq, frame, data.face)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 38%'}} />;
		if (it.i % 7 === 5) return <Art kind={KINDS[(it.i * 5 + 2) % KINDS.length]} />;
		return <Photo n={PHOTOS[(it.i * 7) % PHOTOS.length]} />;
	};
	// the tapped tile's rectangle grows from its grid cell to the whole screen
	const cell = {x: target.x!, y: GRID_TOP + target.y - scroll, w: TILE, h: TILE};
	const r = {x: interpolate(grow, [0, 1], [cell.x, 0]), y: interpolate(grow, [0, 1], [cell.y, 0]), w: interpolate(grow, [0, 1], [cell.w, 1080]), h: interpolate(grow, [0, 1], [cell.h, 1920])};
	return (
		<AbsoluteFill style={{background: '#0E0E10'}}>
			<div style={{position: 'absolute', left: 0, top: GRID_TOP - scroll, width: 1080, filter: blur > 0.4 ? `blur(${blur}px)` : undefined, opacity: 1 - grow * 0.6}}>
				{GALLERY.items.map((it, k) => {
					const sy = GRID_TOP + it.y - scroll;
					if (sy < -TILE - 120 || sy > 1940) return null;
					if (it.kind === 'head')
						return <div key={k} style={{position: 'absolute', left: 34, top: it.y + 22, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 46, color: '#F2F2F2'}}>{it.month}</div>;
					if (!rewind && it.i === target.i && grow > 0) return null;
					return <div key={k} style={{position: 'absolute', left: it.x, top: it.y, width: TILE, height: TILE, overflow: 'hidden', background: '#222'}}>{tile(it)}</div>;
				})}
			</div>
			{/* fixed header */}
			<div style={{position: 'absolute', left: 0, top: 0, width: 1080, height: GRID_TOP, background: 'linear-gradient(#0E0E10 78%, rgba(14,14,16,0))', opacity: 1 - grow}}>
				<div style={{position: 'absolute', left: 34, top: 92, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 40, color: '#9a9a9a', letterSpacing: '0.04em'}}>PHOTOS</div>
				<div style={{position: 'absolute', left: 30, top: 128, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 120, lineHeight: 1, color: 'white'}}>
					20<span style={{color: CORAL}}>26</span>
				</div>
			</div>
			{rewind ? (
				// month pill while rewinding: double back-arrows and the month passing by
				<div style={{position: 'absolute', left: 0, width: 1080, top: 800, textAlign: 'center', transform: `scale(${p >= 1 ? interpolate(t - scrollEnd, [0, 0.2], [1.12, 1], clamp) : 1})`}}>
					<div style={{display: 'inline-flex', alignItems: 'center', gap: 22, background: CORAL, borderRadius: 80, padding: '22px 46px', boxShadow: '0 14px 40px rgba(0,0,0,.5)'}}>
						<svg width={84} height={50} viewBox="0 0 84 50">
							<path d="M40 0 L0 25 L40 50 Z M84 0 L44 25 L84 50 Z" fill="white" />
						</svg>
						<span style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 64, color: 'white', minWidth: 470, textAlign: 'left'}}>{month.toUpperCase()}</span>
					</div>
				</div>
			) : null}
			{!rewind && tapF >= 0 && tapF < 12 ? (
				<div style={{position: 'absolute', left: cell.x + TILE / 2 - 60, top: cell.y + TILE / 2 - 60, width: 120, height: 120, borderRadius: '50%', border: '6px solid white',
					transform: `scale(${interpolate(tapF, [0, 12], [0.3, 1.6])})`, opacity: interpolate(tapF, [0, 12], [0.9, 0])}} />
			) : null}
			{!rewind && grow > 0 ? (
				<div style={{position: 'absolute', left: r.x, top: r.y, width: r.w, height: r.h, overflow: 'hidden', borderRadius: (1 - grow) * 18}}>
					<Img src={frameSrc(data.seq, frame, data.face)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 38%'}} />
				</div>
			) : null}
		</AbsoluteFill>
	);
};

// One live photo on cork: it develops from dark sepia to full colour, then the label is written on
const PolaroidScene: React.FC<{s: any; t: number; data: Data; frame: number}> = ({s, t, data, frame}) => {
	const f = (t - s.start) * FPS;
	const dev = interpolate(f, [4, 34], [0, 1], clamp);
	const drop = sp(f, {damping: 14, stiffness: 160, mass: 0.7});
	const lf = (t - s.titleAt) * FPS;
	return (
		<AbsoluteFill style={CORK}>
			<div style={{position: 'absolute', top: 150, width: 1080, textAlign: 'center', fontFamily: 'Marker', fontSize: 74, color: FILM, textShadow: '0 3px 8px rgba(0,0,0,.45)', opacity: interpolate(f, [6, 12], [0, 1], clamp), transform: 'rotate(-3deg)'}}>
				{s.kicker}
			</div>
			<Polaroid x={540} y={interpolate(drop, [0, 1], [640, 730])} w={720} rot={interpolate(drop, [0, 1], [-9, -2.5])} scale={interpolate(drop, [0, 1], [1.15, 1])} label={lf >= 0 ? s.title.slice(0, Math.max(0, Math.floor(lf * 1.4))) : ''} pin>
				<Img src={frameSrc(data.seq, frame, data.face)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 34%',
					filter: `sepia(${0.85 * (1 - dev)}) brightness(${0.3 + 0.7 * dev}) saturate(${0.4 + 0.6 * dev}) contrast(${1.15 - 0.15 * dev})`}} />
			</Polaroid>
		</AbsoluteFill>
	);
};

// Film strip rolling backwards (rewind), then the series title
const Film: React.FC<{s: any; t: number; data: Data}> = ({s, t, data}) => {
	const f = (t - s.start) * FPS;
	const p = interpolate(f, [0, 40], [0, 1], clamp);
	const roll = 2600 * ease(p);
	const FH = 330;
	const k = sp(f - 9);
	const ek = sp((t - s.epAt) * FPS);
	return (
		<AbsoluteFill style={{background: '#121010'}}>
			<div style={{position: 'absolute', left: 190, top: -400, width: 700, height: 2800, background: '#060606', transform: `rotate(-7deg) translateY(${roll - 2600}px)`,
				filter: p < 1 ? `blur(${(1 - p) * 5}px)` : undefined}}>
				{Array.from({length: 70}).map((_, i) => (
					<React.Fragment key={i}>
						<div style={{position: 'absolute', left: 18, top: i * 40 + 10, width: 26, height: 20, borderRadius: 4, background: '#E8E1D0'}} />
						<div style={{position: 'absolute', right: 18, top: i * 40 + 10, width: 26, height: 20, borderRadius: 4, background: '#E8E1D0'}} />
					</React.Fragment>
				))}
				{Array.from({length: 8}).map((_, i) => (
					<div key={i} style={{position: 'absolute', left: 64, top: i * (FH + 26) + 20, width: 572, height: FH, overflow: 'hidden', background: '#222'}}>
						<Img src={frameSrc(data.seq, STILL_AT[i % STILL_AT.length] * FPS, data.face)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 32%', filter: 'sepia(.35) saturate(.85)'}} />
					</div>
				))}
			</div>
			<div style={{position: 'absolute', top: 560, width: 1080, textAlign: 'center', transform: `scale(${interpolate(k, [0, 1], [0.6, 1])})`, opacity: f >= 9 ? 1 : 0}}>
				<div style={{display: 'inline-flex', alignItems: 'center', gap: 26, background: CORAL, padding: '18px 40px', boxShadow: '0 18px 40px rgba(0,0,0,.5)', transform: 'rotate(-3deg)'}}>
					<svg width={96} height={58} viewBox="0 0 84 50">
						<path d="M40 0 L0 25 L40 50 Z M84 0 L44 25 L84 50 Z" fill="white" />
					</svg>
					<span style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 112, color: 'white', letterSpacing: '-0.01em'}}>{s.title}</span>
				</div>
				<div style={{display: 'inline-block', marginTop: 34, background: INK, padding: '4px 40px 10px', boxShadow: '0 14px 30px rgba(0,0,0,.6)', fontFamily: 'Marker', fontSize: 110, color: FILM, transform: `rotate(-3deg) scale(${interpolate(ek, [0, 1], [0.5, 1])})`, opacity: t >= s.epAt ? 1 : 0}}>
					{s.ep}
				</div>
			</div>
		</AbsoluteFill>
	);
};

// Albums screen: a tile lands on each word
const Albums: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	const W = 300;
	return (
		<AbsoluteFill style={{background: FILM}}>
			<div style={{position: 'absolute', left: 60, top: 150, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 96, color: INK, opacity: interpolate(f, [2, 8], [0, 1], clamp)}}>Albums</div>
			<div style={{position: 'absolute', left: 64, top: 268, width: 180, height: 10, borderRadius: 5, background: CORAL, transform: `scaleX(${interpolate(f, [4, 14], [0, 1], clamp)})`, transformOrigin: 'left'}} />
			{s.items.map(([label, at, kind, photo]: [string, number, string, number], i: number) => {
				const lf = (t - at) * FPS;
				if (lf < 0) return null;
				const k = sp(lf);
				const x = 60 + (i % 3) * (W + 30);
				const y = 360 + Math.floor(i / 3) * (W + 150);
				return (
					<div key={i} style={{position: 'absolute', left: x, top: y, width: W, transform: `translateY(${interpolate(k, [0, 1], [60, 0])}px) scale(${interpolate(k, [0, 1], [0.7, 1])})`, opacity: Math.min(1, lf / 3)}}>
						<div style={{width: W, height: W, borderRadius: 26, overflow: 'hidden', boxShadow: '0 10px 26px rgba(40,25,10,.25)'}}>
							{photo ? <Photo n={photo} /> : <Art kind={kind} />}
						</div>
						<div style={{marginTop: 14, fontFamily: 'Montserrat', fontWeight: 800, fontSize: fit(label, 'Montserrat', '800', 38, W), color: INK}}>{label}</div>
						<div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 28, color: '#8a8173'}}>{[412, 268, 133, 97, 351, 58][i % 6]}</div>
					</div>
				);
			})}
		</AbsoluteFill>
	);
};

// Cork board: a Polaroid pinned on each word
const SPOTS: [number, number, number][] = [[280, 430, -5], [800, 450, 4], [280, 790, 3], [800, 805, -4], [470, 1120, -2]];
const Board: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	return (
		<AbsoluteFill style={CORK}>
			<div style={{position: 'absolute', left: 290, top: 120, width: 500, height: 130, background: FILM, boxShadow: '0 8px 18px rgba(0,0,0,.3)', transform: `rotate(-2deg) scale(${interpolate(sp(f - 3), [0, 1], [0.6, 1])})`, display: 'flex', alignItems: 'center', justifyContent: 'center',
				fontFamily: 'Marker', fontSize: 78, color: INK}}>
				{s.title}
				<Tape x={250} y={0} w={170} rot={3} />
			</div>
			{s.items.map(([label, at, kind, photo]: [string, number, string, number], i: number) => {
				const lf = (t - at) * FPS;
				if (lf < 0) return null;
				const k = sp(lf, {damping: 13, stiffness: 200, mass: 0.6});
				const [x, y, rot] = SPOTS[i % SPOTS.length];
				return (
					<Polaroid key={i} x={x} y={y} w={i === 4 ? 400 : 430} ratio={0.62} rot={rot + (1 - k) * 12} scale={interpolate(k, [0, 1], [1.35, 1])} opacity={Math.min(1, lf / 3)} label={label} pin>
						{photo ? <Photo n={photo} /> : <Art kind={kind} />}
					</Polaroid>
				);
			})}
		</AbsoluteFill>
	);
};

// Every Polaroid of the Reel fans out like a hand of cards, the live one in the middle
const FAN: [string, number][] = [['FAMILY', 16], ['FRIENDS', 19], ['SELFIES', 6], ['ME', 0], ['CELEBRATIONS', 9], ['OFFICE', 18], ['TRIPS', 1]];
const Fan: React.FC<{s: any; t: number; data: Data; frame: number}> = ({s, t, data, frame}) => {
	const f = (t - s.start) * FPS;
	const k = sp(f - 4, {damping: 16, stiffness: 120, mass: 0.8});
	const tk = sp((t - s.titleAt) * FPS);
	return (
		<AbsoluteFill style={{background: FILM}}>
			{FAN.map(([label, photo], i) => {
				const th = ((i - 3) * 12 * Math.PI) / 180;
				const x = 540 + 760 * Math.sin(th) * k;
				const y = 1620 - 760 * Math.cos(th) * k - (1 - k) * 760;
				return (
					<Polaroid key={i} x={x} y={y} w={330} rot={(th * 180) / Math.PI} label={label}>
						{photo ? <Photo n={photo} /> : <Img src={frameSrc(data.seq, frame, data.face)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 34%'}} />}
					</Polaroid>
				);
			})}
			<div style={{position: 'absolute', top: 210, width: 1080, textAlign: 'center', opacity: t >= s.titleAt ? 1 : 0, transform: `scale(${interpolate(tk, [0, 1], [0.6, 1])})`}}>
				<div style={{fontFamily: 'Marker', fontSize: 70, color: INK, transform: 'rotate(-3deg)'}}>one day, they tell</div>
				<div style={{display: 'inline-block', marginTop: 10, background: CORAL, padding: '10px 36px', fontFamily: 'Montserrat', fontWeight: 800, fontSize: fit(s.title, 'Montserrat', '800', 120, 900), color: 'white', whiteSpace: 'nowrap', transform: 'rotate(-2deg)', boxShadow: '0 14px 30px rgba(120,40,30,.3)'}}>{s.title}</div>
			</div>
		</AbsoluteFill>
	);
};

// The user's own slideshow clip flipping on a big landscape print: their real photos flash by while they talk
const CLIP_FRAMES = 122;
const Flip: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	const rate = (CLIP_FRAMES - 1) / ((s.end - s.start) * FPS - 4);
	const cf = Math.max(0, Math.min(CLIP_FRAMES - 1, Math.floor(f * rate)));
	const k = sp(f, {damping: 14, stiffness: 170, mass: 0.7});
	return (
		<AbsoluteFill style={CORK}>
			<div style={{position: 'absolute', top: 260, width: 1080, textAlign: 'center', fontFamily: 'Marker', fontSize: 80, color: FILM, textShadow: '0 3px 8px rgba(0,0,0,.45)', transform: 'rotate(-3deg)', opacity: interpolate(f, [4, 10], [0, 1], clamp)}}>{s.kicker}</div>
			<Polaroid x={540} y={interpolate(k, [0, 1], [1000, 800])} w={1000} ratio={0.5625} rot={interpolate(k, [0, 1], [6, -2])} pin>
				<Img src={staticFile(`durai02_photos/clip/${pad(cf)}.jpg`)} style={{width: '100%', height: '100%', objectFit: 'cover', display: 'block'}} />
			</Polaroid>
		</AbsoluteFill>
	);
};

// Follow card: a live Polaroid with the handle written on it
const Follow: React.FC<{s: any; t: number; data: Data; frame: number}> = ({s, t, data, frame}) => {
	const f = (t - s.start) * FPS;
	const k = sp(f - 2);
	const lf = f - 10;
	return (
		<AbsoluteFill style={CORK}>
			<div style={{position: 'absolute', top: 120, width: 1080, textAlign: 'center', transform: `scale(${interpolate(k, [0, 1], [0.6, 1])})`}}>
				<div style={{display: 'inline-block', background: CORAL, padding: '6px 40px', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 130, color: 'white', transform: 'rotate(-3deg)', boxShadow: '0 14px 30px rgba(0,0,0,.35)'}}>FOLLOW</div>
				<div style={{marginTop: 8, fontFamily: 'Marker', fontSize: 64, color: FILM, textShadow: '0 3px 8px rgba(0,0,0,.5)'}}>for more stories</div>
			</div>
			<Polaroid x={540} y={interpolate(sp(f, {damping: 14, stiffness: 160, mass: 0.7}), [0, 1], [1500, 850])} w={640} rot={3} label={lf > 0 ? s.handle.slice(0, Math.floor(lf * 1.6)) : ''} pin>
				<Img src={frameSrc(data.seq, frame, data.face)} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 34%'}} />
			</Polaroid>
		</AbsoluteFill>
	);
};

// --- overlays on the face shot (all kept in the poster area above the head, y < 480) --------------------
const leaving = (o: any, t: number) => interpolate((o.end - t) * FPS, [0, 5], [1, 0], clamp);

const Note: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const k = sp(f);
	const tk = sp((t - (o.textAt ?? o.start)) * FPS);
	const out = leaving(o, t);
	const size = fit(o.text, 'Montserrat', '800', 104, 820);
	return (
		<div style={{position: 'absolute', top: 150, width: 1080, display: 'flex', justifyContent: 'center', opacity: 1 - out, transform: `scale(${1 - out * 0.15})`}}>
			<div style={{position: 'relative', background: FILM, padding: '26px 44px 28px', boxShadow: '0 12px 28px rgba(0,0,0,.4)', transform: `rotate(-2.5deg) scale(${interpolate(k, [0, 1], [0.5, 1])})`, textAlign: 'center'}}>
				<Tape x={0} y={8} w={130} rot={-38} />
				<div style={{fontFamily: 'Marker', fontSize: 54, color: '#6b5f50', lineHeight: 1.1}}>{o.kicker}</div>
				<div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: size, lineHeight: 1.05, color: CORAL, opacity: t >= (o.textAt ?? o.start) ? 1 : 0, transform: `scale(${interpolate(tk, [0, 1], [0.6, 1])})`}}>{o.text}</div>
			</div>
		</div>
	);
};

// kraft-paper luggage tags, hole and string, one per word
const TAG_SPOTS: [number, number, number][] = [[250, 190, -7], [830, 200, 6], [540, 370, -2]];
const Tags: React.FC<{o: any; t: number}> = ({o, t}) => {
	const out = leaving(o, t);
	return (
		<>
			{o.items.map(([text, at]: [string, number], i: number) => {
				const lf = (t - at) * FPS;
				if (lf < 0) return null;
				const k = sp(lf);
				const [x, y, rot] = TAG_SPOTS[i % 3];
				const size = fit(text, 'Marker', '400', 64, 600);
				return (
					<div key={i} style={{position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) rotate(${rot + (1 - k) * 18}deg) scale(${interpolate(k, [0, 1], [0.4, 1]) * (1 - out * 0.2)})`, opacity: 1 - out}}>
						<div style={{position: 'relative', background: KRAFT, padding: '14px 34px 14px 64px', clipPath: 'polygon(28px 0, 100% 0, 100% 100%, 28px 100%, 0 50%)', boxShadow: '0 6px 14px rgba(0,0,0,.35)'}}>
							<div style={{position: 'absolute', left: 30, top: '50%', marginTop: -9, width: 18, height: 18, borderRadius: '50%', background: '#5a4630'}} />
							<span style={{fontFamily: 'Marker', fontSize: size, color: INK, whiteSpace: 'nowrap'}}>{text}</span>
						</div>
					</div>
				);
			})}
		</>
	);
};

const Flash: React.FC<{f: number; peak?: number; len?: number}> = ({f, peak = 0.9, len = 6}) =>
	f >= 0 && f < len ? <AbsoluteFill style={{background: 'white', opacity: peak * (1 - f / len)}} /> : null;

// camera viewfinder: corner brackets, a focus box on the face, and a flash + word on each beat
const Viewfinder: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const inK = interpolate(f, [0, 6], [0, 1], {...clamp, easing: ease});
	const out = leaving(o, t);
	const beats: [string, number][] = o.beats ?? [];
	const cur = beats.filter(([, at]) => t >= at).length - 1;
	const bf = cur >= 0 ? (t - beats[cur][1]) * FPS : 99;
	const snap = bf < 8 ? interpolate(bf, [0, 8], [1.12, 1]) : 1;
	const inset = interpolate(inK, [0, 1], [-60, 60]);
	const L = 110;
	const corner = (x: number, y: number, sx: number, sy: number) => (
		<path d={`M${x} ${y + sy * L} L${x} ${y} L${x + sx * L} ${y}`} stroke="white" strokeWidth={9} fill="none" strokeLinecap="round" />
	);
	return (
		<>
			<svg width={1080} height={1920} style={{position: 'absolute', opacity: 1 - out, filter: 'drop-shadow(0 2px 4px rgba(0,0,0,.6))'}}>
				{corner(inset, inset + 60, 1, 1)}
				{corner(1080 - inset, inset + 60, -1, 1)}
				{corner(inset, 1860 - inset - 300, 1, -1)}
				{corner(1080 - inset, 1860 - inset - 300, -1, -1)}
				<g transform={`translate(540 820) scale(${snap})`}>
					<rect x={-190} y={-230} width={380} height={460} rx={10} stroke={bf < 8 ? CORAL : 'rgba(255,255,255,.9)'} strokeWidth={5} fill="none" strokeDasharray="60 260" strokeDashoffset={30} />
				</g>
			</svg>
			{cur >= 0 ? (
				<div style={{position: 'absolute', top: 210, width: 1080, textAlign: 'center', opacity: 1 - out}}>
					<span style={{display: 'inline-block', background: CORAL, padding: '10px 34px', fontFamily: 'Montserrat', fontWeight: 800, fontSize: fit(beats[cur][0], 'Montserrat', '800', 96, 800), color: 'white',
						transform: `rotate(-2deg) scale(${interpolate(sp(bf), [0, 1], [0.6, 1])})`, boxShadow: '0 10px 24px rgba(0,0,0,.4)'}}>{beats[cur][0]}</span>
				</div>
			) : null}
			<Flash f={bf} />
		</>
	);
};

const Burst: React.FC<{o: any; t: number}> = ({o, t}) => {
	const last = (o.flashes as number[]).filter((x) => t >= x).pop();
	return (
		<>
			{t >= o.textAt ? <Note o={{...o, kicker: 'we just click,', start: o.textAt}} t={t} /> : null}
			{last !== undefined ? <Flash f={(t - last) * FPS} peak={0.8} /> : null}
		</>
	);
};

const Focus: React.FC<{o: any; t: number}> = ({o, t}) => {
	const lf = (t - o.sharpAt) * FPS;
	if (lf < 0) return null;
	const k = sp(lf);
	const out = leaving(o, t);
	return (
		<div style={{position: 'absolute', top: 200, width: 1080, display: 'flex', justifyContent: 'center', opacity: 1 - out}}>
			<div style={{position: 'relative', background: KRAFT, padding: '18px 40px 18px 76px', clipPath: 'polygon(34px 0, 100% 0, 100% 100%, 34px 100%, 0 50%)', boxShadow: '0 8px 18px rgba(0,0,0,.35)',
				transform: `rotate(${-4 + (1 - k) * 20}deg) scale(${interpolate(k, [0, 1], [0.4, 1])})`}}>
				<div style={{position: 'absolute', left: 36, top: '50%', marginTop: -11, width: 22, height: 22, borderRadius: '50%', background: '#5a4630'}} />
				<span style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 92, color: CORAL}}>{o.text}</span>
			</div>
		</div>
	);
};
const focusBlur = (o: any, t: number) => {
	if (t < o.blurFrom) return 0;
	if (t < o.sharpAt) return interpolate(t, [o.blurFrom, o.sharpAt - 0.1], [0, 9], clamp);
	return interpolate((t - o.sharpAt) * FPS, [0, 4], [9, 0], clamp);
};

// lined notebook card; a coral tick is drawn beside each item on its word
const Checklist: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const k = sp(f);
	const out = leaving(o, t);
	return (
		<div style={{position: 'absolute', left: 40, top: 120, width: 620, padding: '26px 30px 22px', background: '#FDFCF7', boxShadow: '0 12px 28px rgba(0,0,0,.4)',
			backgroundImage: 'repeating-linear-gradient(transparent 0 69px, #CFE0EE 69px 71px)', backgroundPosition: '0 14px',
			transform: `rotate(-2deg) scale(${interpolate(k, [0, 1], [0.5, 1]) * (1 - out * 0.15)})`, transformOrigin: '20% 0', opacity: 1 - out}}>
			<div style={{position: 'absolute', left: 74, top: 0, bottom: 0, width: 3, background: 'rgba(255,90,78,.5)'}} />
			{o.items.map(([text, at]: [string, number], i: number) => {
				const lf = (t - at) * FPS;
				const d = interpolate(lf, [0, 7], [1, 0], clamp);
				return (
					<div key={i} style={{display: 'flex', alignItems: 'center', height: 70, opacity: lf >= -2 ? 1 : 0.28}}>
						<svg width={56} height={56} viewBox="0 0 56 56" style={{flex: 'none'}}>
							<path d="M8 30 L22 44 L50 10" stroke={CORAL} strokeWidth={9} fill="none" strokeLinecap="round" strokeLinejoin="round" strokeDasharray={70} strokeDashoffset={lf >= 0 ? 70 * d : 70} />
						</svg>
						<span style={{marginLeft: 26, fontFamily: 'Marker', fontSize: fit(text, 'Marker', '400', 46, 480), color: INK, whiteSpace: 'nowrap'}}>{text}</span>
					</div>
				);
			})}
		</div>
	);
};

const Stamp: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const k = interpolate(f, [0, 5], [0, 1], {...clamp, easing: ease});
	const out = leaving(o, t);
	return (
		<div style={{position: 'absolute', top: 210, width: 1080, display: 'flex', justifyContent: 'center', opacity: k * (1 - out)}}>
			<div style={{border: `9px solid ${CORAL}`, borderRadius: 14, padding: '10px 34px', background: 'rgba(253,252,247,.92)', transform: `rotate(-7deg) scale(${interpolate(k, [0, 1], [2.2, 1])})`, boxShadow: '0 10px 26px rgba(0,0,0,.35)'}}>
				<span style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: fit(o.text, 'Montserrat', '800', 104, 820), color: CORAL, letterSpacing: '0.02em', whiteSpace: 'nowrap'}}>{o.text}</span>
			</div>
		</div>
	);
};

const Drops: React.FC<{o: any; t: number}> = ({o, t}) => {
	const out = leaving(o, t);
	return (
		<>
			{o.items.map(([label, at, kind, photo]: [string, number, string, number], i: number) => {
				const lf = (t - at) * FPS;
				if (lf < 0) return null;
				const k = sp(lf, {damping: 11, stiffness: 170, mass: 0.7});
				const x = 190 + i * 350;
				return (
					<Polaroid key={i} x={x} y={interpolate(k, [0, 1], [-260, 290])} w={310} ratio={0.75} rot={[-8, 4, -3][i] + (1 - k) * 25} label={label} opacity={1 - out}>
						{photo ? <Photo n={photo} /> : <Art kind={kind} />}
					</Polaroid>
				);
			})}
		</>
	);
};

const Comment: React.FC<{o: any; t: number}> = ({o, t}) => {
	const f = (t - o.start) * FPS;
	const k = sp(f);
	const out = leaving(o, t);
	const typed = t >= o.typeAt ? o.text.slice(0, Math.floor((t - o.typeAt) * 9)) : '';
	const cursor = Math.floor(f / 8) % 2 === 0;
	return (
		<div style={{position: 'absolute', left: 70, top: 170, width: 940, height: 150, borderRadius: 34, background: 'white', boxShadow: '0 14px 34px rgba(0,0,0,.4)', display: 'flex', alignItems: 'center', gap: 26, padding: '0 34px', boxSizing: 'border-box',
			transform: `translateY(${interpolate(k, [0, 1], [-80, 0])}px) scale(${1 - out * 0.1})`, opacity: Math.min(1, f / 4) * (1 - out)}}>
			<div style={{width: 86, height: 86, flex: 'none', borderRadius: '50%', background: CORAL, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Montserrat', fontWeight: 800, fontSize: 46, color: 'white'}}>D</div>
			<div style={{flex: 1, fontFamily: 'Montserrat', fontWeight: 800, fontSize: 48, color: typed ? INK : '#a9a39a', whiteSpace: 'nowrap', overflow: 'hidden'}}>
				{typed || 'Add a comment...'}
				{typed && cursor ? <span style={{color: CORAL}}>|</span> : null}
			</div>
			<svg width={64} height={64} viewBox="0 0 64 64" style={{flex: 'none'}}>
				<circle cx={32} cy={32} r={32} fill={typed ? CORAL : '#ddd'} />
				<path d="M20 32 L44 32 M34 22 L44 32 L34 42" stroke="white" strokeWidth={6} fill="none" strokeLinecap="round" strokeLinejoin="round" />
			</svg>
		</div>
	);
};

// --- shutter iris: six-sided aperture closing on the old picture and opening on the new ------------------
const Iris: React.FC<{f: number}> = ({f}) => {
	// f runs -6..5 around the cut: closed at 0
	const open = f < 0 ? interpolate(f, [-7, 0], [1, 0], clamp) : interpolate(f, [0, 6], [0, 1], clamp);
	if (open >= 1) return null;
	const r = 1180 * ease(open);
	const rot = (1 - open) * 50;
	const pts = Array.from({length: 6}).map((_, i) => {
		const a = ((i * 60 + rot) * Math.PI) / 180;
		return [540 + r * Math.cos(a), 900 + r * Math.sin(a)];
	});
	const hole = pts.map(([x, y], i) => `${i ? 'L' : 'M'}${x} ${y}`).join(' ') + ' Z';
	return (
		<svg width={1080} height={1920} style={{position: 'absolute', left: 0, top: 0}}>
			<path d={`M-10 -10 H1090 V1930 H-10 Z ${hole}`} fill="#0b0b0b" fillRule="evenodd" />
			{pts.map(([x, y], i) => {
				const a = ((i * 60 + rot + 120) * Math.PI) / 180;
				return <path key={i} d={`M${x} ${y} L${x + 1400 * Math.cos(a)} ${y + 1400 * Math.sin(a)}`} stroke="#2b2b2b" strokeWidth={5} />;
			})}
		</svg>
	);
};

// --- subtitles: white Montserrat on black plates, one *key* word in coral ---------------------------------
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
// greedy at 860px decides the line count; then the narrowest width with that count balances the lines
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
	return (
		<div style={{position: 'absolute', left: 0, width: 1080, top: 1440 - lines.length * LH, textAlign: 'center', opacity: k, transform: `translateY(${(1 - k) * 8}px)`}}>
			{lines.map((l, i) => (
				<div key={i} style={{height: LH}}>
					<span style={{display: 'inline-block', background: 'rgba(8,8,8,.8)', borderRadius: 12, padding: '3px 18px 5px', fontFamily: 'Montserrat', fontWeight: 800, fontSize: SUB, lineHeight: '60px', color: 'white', whiteSpace: 'nowrap'}}>
						{l.split(/(\*[^*]+\*)/).map((part, j) => (part.startsWith('*') ? <span key={j} style={{color: CORAL_TXT}}>{part.slice(1, -1)}</span> : <React.Fragment key={j}>{part}</React.Fragment>))}
					</span>
				</div>
			))}
		</div>
	);
};

// --- the Reel ------------------------------------------------------------------------------------------------
export const CameraRoll: React.FC<{data: Data}> = ({data}) => {
	const frame = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = frame / FPS;
	const on = (x: any) => frame >= Math.round(x.start * FPS) && frame < Math.round(x.end * FPS);
	const scene = data.scenes.find(on);
	const overlays = data.overlays.filter(on);
	const sf = scene ? frame - Math.round(scene.start * FPS) : 0;

	const shots = data.shots;
	const si = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to));
	const shot = shots[si];
	const local = frame - shot.from;
	const span = Math.max(shot.to - shot.from, 1);
	const base = shot.zoomTo ? interpolate(local, [0, span], [shot.zoom, shot.zoomTo], {...clamp, easing: (x) => x * (2 - x)}) : shot.zoom * (1 + (0.022 * local) / span);
	// a short punch after every cut and after a cutaway returns, except where the gallery tile zooms into the shot
	const prev = data.scenes.find((s) => frame >= Math.round(s.end * FPS) && frame - Math.round(s.end * FPS) < 6);
	const pf = prev ? frame - Math.round(prev.end * FPS) : local;
	const punch = (shot.from && !shot.zoomTo) || prev ? (prev && prev.tapAt ? 1 : interpolate(pf, [0, 5], [1.05, 1], {...clamp, easing: ease})) : 1;
	const focus = overlays.find((o) => o.type === 'focus');
	const glow = overlays.find((o) => o.type === 'glow');
	const gk = glow ? Math.min(interpolate(t, [glow.start, glow.start + 0.4], [0, 1], clamp), interpolate(t, [glow.end - 0.4, glow.end], [1, 0], clamp)) : 0;

	const face = (dx = 0) => (
		<div style={{position: 'absolute', inset: 0, transformOrigin: '540px 900px', transform: `translateX(${dx}px) scale(${base * punch})`, filter: focus && focusBlur(focus, t) > 0.2 ? `blur(${focusBlur(focus, t)}px)` : undefined}}>
			<Img src={frameSrc(data.seq, frame, data.face)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920}} />
			{gk > 0 ? <Img src={frameSrc(data.seq, frame, data.face)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920, filter: 'blur(22px)', mixBlendMode: 'screen', opacity: 0.32 * gk}} /> : null}
		</div>
	);
	// the swipe: the new screen pushes the face out to the left over 9 frames
	const swipe = scene && scene.in === 'swipe' && sf < 9 ? ease(sf / 9) : 1;
	// the iris closes over the last 7 frames before an iris scene, and opens over its first 6
	const next = data.scenes.find((s) => s.in === 'iris' && Math.round(s.start * FPS) - frame > 0 && Math.round(s.start * FPS) - frame <= 7);
	const irisF = scene && scene.in === 'iris' && sf < 6 ? sf : next ? frame - Math.round(next.start * FPS) : null;

	return (
		<AbsoluteFill style={{background: 'black', overflow: 'hidden'}}>
			{!scene || swipe < 1 ? face(scene ? -1080 * swipe : 0) : null}
			{scene ? (
				<AbsoluteFill style={{transform: `translateX(${(1 - swipe) * 1080}px)`}}>
					<AbsoluteFill style={{transformOrigin: '540px 860px', transform: scene.type === 'gallery' && scene.mode !== 'rewind' ? undefined : `scale(${interpolate(t, [scene.start, scene.end], [1, scene.type === 'albums' ? 1.1 : scene.type === 'gallery' ? 1.03 : 1.05], clamp)})`}}>
						{scene.type === 'gallery' ? <Gallery s={scene} t={t} data={data} frame={frame} /> : null}
						{scene.type === 'polaroid' ? <PolaroidScene s={scene} t={t} data={data} frame={frame} /> : null}
						{scene.type === 'film' ? <Film s={scene} t={t} data={data} /> : null}
						{scene.type === 'albums' ? <Albums s={scene} t={t} /> : null}
						{scene.type === 'board' ? <Board s={scene} t={t} /> : null}
						{scene.type === 'flip' ? <Flip s={scene} t={t} /> : null}
						{scene.type === 'fan' ? <Fan s={scene} t={t} data={data} frame={frame} /> : null}
						{scene.type === 'follow' ? <Follow s={scene} t={t} data={data} frame={frame} /> : null}
					</AbsoluteFill>
				</AbsoluteFill>
			) : null}
			{!scene
				? overlays.map((o, i) => {
						if (o.type === 'note') return <Note key={i} o={o} t={t} />;
						if (o.type === 'tags') return <Tags key={i} o={o} t={t} />;
						if (o.type === 'viewfinder') return <Viewfinder key={i} o={o} t={t} />;
						if (o.type === 'burst') return <Burst key={i} o={o} t={t} />;
						if (o.type === 'focus') return <Focus key={i} o={o} t={t} />;
						if (o.type === 'checklist') return <Checklist key={i} o={o} t={t} />;
						if (o.type === 'stamp') return <Stamp key={i} o={o} t={t} />;
						if (o.type === 'drops') return <Drops key={i} o={o} t={t} />;
						if (o.type === 'comment') return <Comment key={i} o={o} t={t} />;
						return null;
					})
				: null}
			<Subs data={data} frame={frame} />
			{scene && scene.in === 'flash' ? <Flash f={sf} peak={1} len={9} /> : null}
			{irisF !== null ? <Iris f={irisF} /> : null}
		</AbsoluteFill>
	);
};
