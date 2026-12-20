import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Easing, Sequence, cancelRender, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';

// Graphics layer of "Talks with Yazhu" (yazhu-v1), the kids' podcast: crayon-and-notebook look in pink, purple and
// yellow. Drawn at 2560x1440 on a transparent background and laid over the footage by engine/longform.py.
// Everything is drawn: hand-drawn SVG doodles that draw themselves and "boil" like a crayon drawing, round stickers,
// notebook-paper chapter pages, scribble wipes. Text only, never emojis. Positions (x, y = centre in output pixels)
// are chosen by the build script away from faces. The same items render at 1080x1920 for the vertical Reels
// (YazhuReelGfx); there an item may carry p.scale, which shrinks it around its (x, y).

const W = 2560;
const H = 1440;
const FPS = 30;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const ease = Easing.bezier(0.16, 1, 0.3, 1);

export const PINK = '#ff4f9a';
export const PURPLE = '#8b5cf6';
export const YELLOW = '#ffd23f';
export const MINT = '#2fd18b';
export const SKY = '#38bdf8';
export const ORANGE = '#ff8a3d';
export const RED = '#ff4d4d';
export const INK = '#2b1d4a';
export const PAPER = '#fff9ec';
const COLORS: Record<string, string> = {pink: PINK, purple: PURPLE, yellow: YELLOW, mint: MINT, sky: SKY, orange: ORANGE, red: RED};
const col = (c?: string, d = PINK) => (c ? COLORS[c] || c : d);
const ROUND = '"Baloo 2", Poppins, sans-serif';
const MARKER = '"Permanent Marker", "Baloo 2", sans-serif';

const fonts: [string, string, FontFaceDescriptors?][] = [
	['Baloo 2', 'fonts/Baloo2-Variable.ttf', {weight: '400 800'}],
	['Permanent Marker', 'fonts/PermanentMarker-Regular.ttf'],
	['Poppins', 'fonts/Poppins-ExtraBold.ttf', {weight: '800'}],
];
export const useKidFonts = () => {
	const [handle] = useState(() => delayRender('kid fonts'));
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

type P = {p: any; dur: number};
const env = (f: number, dur: number, a = 8, b = 8) => Math.min(interpolate(f, [0, a], [0, 1], clamp), interpolate(f, [dur - b, dur], [1, 0], clamp));
const pop = (f: number, delay = 0, damping = 9) => spring({frame: f - delay, fps: FPS, config: {damping, stiffness: 170, mass: 0.7}});

// crayon edges: a displacement whose seed changes every 4 frames, so lines "boil" like a hand drawing
const Crayon: React.FC<{id: string; f: number; amt?: number}> = ({id, f, amt = 5}) => (
	<defs>
		<filter id={id} x="-10%" y="-10%" width="120%" height="120%">
			<feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves={2} seed={Math.floor(f / 4) % 4} result="n" />
			<feDisplacementMap in="SourceGraphic" in2="n" scale={amt} />
		</filter>
	</defs>
);

// ---------- doodle library (200 x 200 boxes): [d, fill, stroke width?] ----------
type Part = [string, string | null, number?];
const circle = (cx: number, cy: number, r: number) => `M${cx} ${cy - r} a${r} ${r} 0 1 0 0.1 0 Z`;
export const DOODLES: Record<string, Part[]> = {
	star: [['M100 18 L123 74 L182 77 L136 115 L152 174 L100 141 L48 174 L64 115 L18 77 L77 74 Z', YELLOW]],
	heart: [['M100 172 C40 132 14 96 30 60 C46 27 86 30 100 62 C114 30 154 27 170 60 C186 96 160 132 100 172 Z', PINK]],
	sun: [[circle(100, 100, 42), YELLOW], ['M100 12 L100 40 M100 160 L100 188 M12 100 L40 100 M160 100 L188 100 M38 38 L58 58 M142 142 L162 162 M162 38 L142 58 M38 162 L58 142', null]],
	apple: [['M100 62 C70 40 30 56 35 102 C40 152 75 182 100 166 C125 182 160 152 165 102 C170 56 130 40 100 62 Z', RED], ['M100 62 C100 46 105 36 113 28', null], ['M106 46 C121 26 146 29 151 36 C141 51 121 53 106 46 Z', MINT]],
	orange: [[circle(100, 104, 64), ORANGE], ['M100 40 C110 25 130 22 138 28 C130 42 112 45 100 40 Z', MINT], ['M80 90 L82 92 M118 120 L120 122 M96 130 L98 132', null]],
	egg: [['M100 28 C62 28 46 100 50 130 C55 166 80 182 100 182 C120 182 145 166 150 130 C154 100 138 28 100 28 Z', '#ffffff']],
	carrot: [['M58 80 C72 60 100 62 112 78 L162 172 C152 180 140 178 132 170 Z', ORANGE], ['M72 74 C56 48 50 32 58 20 M84 68 C84 42 90 26 100 18 M96 72 C104 52 118 42 132 40', null, 9], ['M90 100 L104 96 M104 126 L120 120', null, 5]],
	tree: [['M88 118 L112 118 L116 186 L84 186 Z', '#b0703c'], ['M100 18 C60 18 40 54 50 80 C24 90 30 136 70 130 C80 146 120 146 130 130 C170 136 176 90 150 80 C160 54 140 18 100 18 Z', MINT]],
	rainbow: [['M18 160 A82 82 0 0 1 182 160', null, 14], ['M36 160 A64 64 0 0 1 164 160', null, 14], ['M54 160 A46 46 0 0 1 146 160', null, 14], ['M72 160 A28 28 0 0 1 128 160', null, 14]],
	butterfly: [['M100 100 C70 38 18 48 34 96 C44 122 80 116 100 100 Z', PINK], ['M100 100 C130 38 182 48 166 96 C156 122 120 116 100 100 Z', PURPLE], ['M100 106 C74 116 48 142 68 162 C84 172 98 142 100 106 Z', YELLOW], ['M100 106 C126 116 152 142 132 162 C116 172 102 142 100 106 Z', SKY], ['M100 70 L100 152', null, 10], ['M100 72 C95 54 85 44 76 40 M100 72 C105 54 115 44 124 40', null]],
	snowman: [[circle(100, 58, 28), '#ffffff'], [circle(100, 130, 46), '#ffffff'], ['M100 56 L126 62 L100 66 Z', ORANGE], ['M90 50 L91 51 M110 50 L111 51 M100 112 L101 113 M100 132 L101 133', null, 9]],
	snow: [['M40 30 L41 31 M150 22 L151 23 M90 60 L91 61 M170 80 L171 81 M30 110 L31 111 M120 120 L121 121 M60 170 L61 171 M160 160 L161 161', null, 12]],
	paw: [['M100 108 C68 108 58 150 80 162 C95 170 105 170 120 162 C142 150 132 108 100 108 Z', PINK], [circle(62, 84, 15), PINK], [circle(88, 62, 15), PINK], [circle(112, 62, 15), PINK], [circle(138, 84, 15), PINK]],
	dog: [['M60 72 C60 40 140 40 140 72 C150 112 130 152 100 152 C70 152 50 112 60 72 Z', '#e0a868'], ['M62 60 C38 55 28 92 44 112 C55 102 60 86 62 72 Z', '#8b5a2b'], ['M138 60 C162 55 172 92 156 112 C145 102 140 86 138 72 Z', '#8b5a2b'], ['M82 88 L83 89 M118 88 L119 89', null, 12], ['M92 112 C92 104 108 104 108 112 C108 118 92 118 92 112 Z', INK], ['M100 118 C98 128 88 130 84 124 M100 118 C102 128 112 130 116 124', null]],
	cat: [['M50 92 L56 34 L86 64 C95 61 105 61 114 64 L144 34 L150 92 C155 132 130 160 100 160 C70 160 45 132 50 92 Z', '#c9c3d6'], ['M80 96 L81 97 M120 96 L121 97', null, 12], ['M95 112 L105 112 L100 118 Z', PINK], ['M58 116 L84 119 M58 130 L84 125 M142 116 L116 119 M142 130 L116 125', null, 4]],
	chefhat: [['M60 112 C34 106 30 70 56 66 C56 40 86 30 100 46 C114 30 146 40 144 66 C170 70 166 106 140 112 L140 152 L60 152 Z', '#ffffff'], ['M60 132 L140 132', null]],
	cake: [['M40 110 L160 110 L160 170 L40 170 Z', PINK], ['M40 112 C50 128 60 128 70 112 C80 128 90 128 100 112 C110 128 120 128 130 112 C140 128 150 128 160 112', null, 8], ['M95 74 L105 74 L105 110 L95 110 Z', SKY], ['M100 46 C109 60 109 70 100 72 C91 70 91 60 100 46 Z', YELLOW]],
	pancake: [['M34 150 C34 132 166 132 166 150 C166 168 34 168 34 150 Z', '#e8a95b'], ['M40 124 C40 106 160 106 160 124 C160 142 40 142 40 124 Z', '#efb86b'], ['M46 98 C46 80 154 80 154 98 C154 116 46 116 46 98 Z', '#f5c47c'], ['M80 90 C90 100 100 84 112 96 C118 112 126 104 128 92', null, 9]],
	oven: [['M30 40 L170 40 L170 170 L30 170 Z', '#d7d2e8'], ['M48 76 L152 76 L152 152 L48 152 Z', YELLOW], ['M50 58 L51 59 M70 58 L71 59 M150 58 L151 59', null, 10]],
	stetho: [['M66 28 L66 88 C66 124 134 124 134 88 L134 28', null, 9], ['M100 120 L100 148 C100 176 140 176 150 152', null, 9], [circle(152, 140, 16), SKY]],
	hand: [['M72 182 L72 102 C72 94 84 94 84 102 L84 62 C84 52 98 52 98 62 L98 52 C98 42 112 42 112 52 L112 60 C112 50 126 50 126 60 L126 112 L137 97 C144 87 157 94 150 106 L127 152 C120 172 107 182 92 182 Z', '#f6c79c']],
	feather: [['M100 192 C98 140 102 90 100 26', null, 7], ['M100 26 C56 48 52 122 100 164 C148 122 144 48 100 26 Z', '#19a974'], ['M100 66 C78 72 76 110 100 120 C124 110 122 72 100 66 Z', '#2563eb'], ['M100 82 C91 86 91 104 100 108 C109 104 109 86 100 82 Z', INK]],
	house: [['M40 102 L100 46 L160 102 L160 172 L40 172 Z', YELLOW], ['M28 110 L100 42 L172 110', null, 10], ['M88 172 L88 132 L112 132 L112 172 Z', '#b0703c'], ['M56 118 L76 118 L76 138 L56 138 Z', SKY]],
	bag: [['M48 92 L152 92 L162 172 L38 172 Z', PINK], ['M74 92 C74 50 126 50 126 92', null, 9], ['M92 120 L108 120 L108 134 L92 134 Z', YELLOW]],
	book: [['M100 60 C80 45 45 45 25 55 L25 160 C45 150 80 150 100 165 C120 150 155 150 175 160 L175 55 C155 45 120 45 100 60 Z', '#ffffff'], ['M100 60 L100 165', null], ['M42 80 L82 76 M42 100 L82 96 M118 76 L158 80 M118 96 L158 100', null, 4]],
	crown: [['M34 150 L44 68 L74 108 L100 52 L126 108 L156 68 L166 150 Z', YELLOW], [circle(100, 128, 9), PINK], [circle(64, 132, 7), SKY], [circle(136, 132, 7), MINT]],
	bowl: [['M24 92 L176 92 C176 140 140 170 100 170 C60 170 24 140 24 92 Z', SKY], ['M60 92 C70 70 90 86 100 70 C112 86 130 70 140 92', null, 8]],
	idiyappam: [['M22 128 C22 104 178 104 178 128 C178 152 22 152 22 128 Z', '#ffffff'], ['M50 116 C62 92 74 132 88 104 C100 82 112 128 124 102 C136 82 146 122 152 112 M56 124 C68 110 80 134 94 116 C108 100 118 132 132 116', null, 6]],
	plate: [['M22 130 C22 106 178 106 178 130 C178 154 22 154 22 130 Z', '#ffffff'], ['M56 128 C56 116 144 116 144 128', null, 4]],
	mud: [['M30 140 C20 110 60 96 90 108 C110 86 160 92 168 120 C190 136 170 172 130 166 C100 180 50 176 30 140 Z', '#9b6a3c'], [circle(80, 124, 8), '#7a4f28'], [circle(130, 140, 10), '#7a4f28']],
	phone: [['M70 24 L130 24 C138 24 142 30 142 38 L142 162 C142 170 138 176 130 176 L70 176 C62 176 58 170 58 162 L58 38 C58 30 62 24 70 24 Z', INK], ['M68 42 L132 42 L132 150 L68 150 Z', SKY], ['M78 62 L118 62 C122 62 124 64 124 68 L124 80 C124 84 122 86 118 86 L90 86 L82 94 L82 86 L78 86 C74 86 72 84 72 80 L72 68 C72 64 74 62 78 62 Z', '#ffffff']],
	pencil: [['M40 160 L50 130 L140 40 L160 60 L70 150 Z', YELLOW], ['M40 160 L50 130 L70 150 Z', '#f5d7b0'], ['M140 40 L160 60 L172 48 L152 28 Z', PINK]],
	cloud: [['M50 140 C20 140 18 100 48 98 C48 66 92 58 104 84 C116 64 156 70 152 102 C182 104 180 140 150 140 Z', '#ffffff']],
	balloon: [['M100 30 C66 30 50 58 54 86 C58 116 84 138 100 140 C116 138 142 116 146 86 C150 58 134 30 100 30 Z', PINK], ['M100 140 C96 158 108 170 100 190', null, 5]],
	music: [['M70 150 C70 136 98 134 98 150 C98 164 70 164 70 150 Z', PURPLE], ['M98 150 L98 50 L150 38 L150 128', null, 9], ['M122 128 C122 114 150 112 150 128 C150 142 122 142 122 128 Z', PURPLE]],
	zzz: [['M40 60 L80 60 L40 100 L80 100 M100 90 L130 90 L100 120 L130 120 M144 116 L166 116 L144 138 L166 138', null, 9]],
};
const RAINBOW = [RED, ORANGE, YELLOW, MINT, '#9be15d', SKY, PURPLE];

const Doodle: React.FC<{name: string; f: number; size?: number; draw?: number; delay?: number; id: string; colors?: string[]}> = ({name, f, size = 220, draw = 16, delay = 0, id, colors}) => {
	const parts = DOODLES[name] || DOODLES.star;
	const t = f - delay;
	return (
		<svg width={size} height={size} viewBox="0 0 200 200" style={{overflow: 'visible'}}>
			<Crayon id={id} f={f} amt={4} />
			<g filter={`url(#${id})`} strokeLinecap="round" strokeLinejoin="round">
				{parts.map(([d, fill, sw], i) => {
					const k = interpolate(t, [i * 3, i * 3 + draw], [1, 0], {...clamp, easing: Easing.inOut(Easing.quad)});
					const fo = interpolate(t, [i * 3 + draw * 0.6, i * 3 + draw + 4], [0, 1], clamp);
					const stroke = name === 'rainbow' ? RAINBOW[i] : colors?.[i] || INK;
					return (
						<g key={i}>
							{fill ? <path d={d} fill={fill} opacity={fo} /> : null}
							<path d={d} fill="none" stroke={stroke} strokeWidth={sw ?? 7} pathLength={1} strokeDasharray="1 1" strokeDashoffset={k} />
						</g>
					);
				})}
			</g>
		</svg>
	);
};

// motion for a placed doodle
const motion = (anim: string, f: number, dur: number, seed: number) => {
	const o = env(f, dur, 4, 8);
	const s = pop(f, 0, 10);
	if (anim === 'fall') {
		const y = interpolate(f, [0, 14, 20, 25], [-700, 0, -60, 0], {...clamp, easing: Easing.in(Easing.quad)});
		return {opacity: o, transform: `translateY(${y}px) rotate(${interpolate(f, [0, 25], [-30, 0], clamp)}deg)`};
	}
	if (anim === 'wave') return {opacity: o, transform: `scale(${s}) rotate(${Math.sin(f / 3.2) * 18}deg)`, transformOrigin: '50% 90%'};
	if (anim === 'bob') return {opacity: o, transform: `scale(${s}) translateY(${Math.sin((f + seed * 9) / 9) * 12}px) rotate(${Math.sin((f + seed * 5) / 14) * 6}deg)`};
	if (anim === 'spin') return {opacity: o, transform: `scale(${s}) rotate(${f * 3}deg)`};
	return {opacity: o, transform: `scale(${s}) rotate(${Math.sin((f + seed * 7) / 11) * 5}deg)`};
};

// ---------- DOODLE(S): one or more hand-drawn doodles at x, y ----------
const Doodles: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const items = p.items || [{name: p.name, x: p.x, y: p.y, size: p.size, anim: p.anim}];
	return (
		<AbsoluteFill>
			{items.map((d: any, i: number) => {
				const lf = f - (d.delay || 0);
				if (lf < 0) return null;
				const size = d.size || 240;
				return (
					<div key={i} style={{position: 'absolute', left: d.x - size / 2, top: d.y - size / 2, width: size, height: size, ...motion(d.anim || p.anim || 'draw', lf, dur - (d.delay || 0), i + 1)}}>
						<Doodle name={d.name} f={lf} size={size} id={`${gid}d${i}`} />
					</div>
				);
			})}
		</AbsoluteFill>
	);
};

// ---------- STICKER: a round, tilted meme sticker with a white die-cut edge ----------
const Sticker: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const size = p.size || 104;
	const s = pop(f, 0, 8);
	const o = interpolate(f, [dur - 7, dur], [1, 0], clamp);
	const wob = Math.sin(f / 8) * 1.5;
	const bg = col(p.color, PINK);
	const fg = p.ink || (bg === YELLOW || bg === MINT || bg === SKY ? INK : '#ffffff');
	return (
		<AbsoluteFill>
			<div style={{position: 'absolute', left: p.x, top: p.y, transform: `translate(-50%,-50%) rotate(${(p.tilt ?? -5) + wob}deg) scale(${s})`, opacity: o}}>
				<div style={{background: bg, border: '12px solid #fff', borderRadius: 999, padding: `${size * 0.18}px ${size * 0.55}px ${size * 0.1}px`, boxShadow: '0 10px 0 rgba(43,29,74,.25), 0 18px 40px rgba(0,0,0,.18)',
					font: `800 ${size}px ${ROUND}`, color: fg, whiteSpace: 'nowrap', letterSpacing: 2, lineHeight: 1.05, textAlign: 'center'}}>
					{p.text}
					{p.sub ? <div style={{font: `700 ${size * 0.42}px ${ROUND}`, letterSpacing: 3, marginTop: -4, opacity: 0.92}}>{p.sub}</div> : null}
				</div>
				{p.doodle ? (
					<div style={{position: 'absolute', right: -size * 0.9, top: -size * 0.95, width: size * 1.7, height: size * 1.7, transform: `rotate(${12 + Math.sin(f / 6) * 8}deg)`}}>
						<Doodle name={p.doodle} f={f - 4} size={size * 1.7} id={`${gid}sd`} />
					</div>
				) : null}
			</div>
		</AbsoluteFill>
	);
};

// ---------- NAME tag: a big sticker label (DURAI · HOST / YAZHU · 6 · CREATOR OF YAAZHINI TALKS) ----------
const Name: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const s = pop(f, 0, 10);
	const o = interpolate(f, [dur - 8, dur], [1, 0], clamp);
	const bg = col(p.color, PURPLE);
	return (
		<AbsoluteFill>
			<div style={{position: 'absolute', left: p.x, top: p.y, transform: `translate(-50%,-50%) rotate(${p.tilt ?? -3}deg) scale(${s})`, opacity: o, textAlign: 'center'}}>
				<div style={{display: 'inline-block', background: bg, border: '12px solid #fff', borderRadius: 40, padding: '6px 54px 0', boxShadow: '0 10px 0 rgba(43,29,74,.25)',
					font: `400 118px ${MARKER}`, color: '#fff', letterSpacing: 6}}>{p.name}</div>
				{p.role ? (
					<div style={{marginTop: 10, transform: `rotate(${(p.tilt ?? -3) * -1.3}deg)`}}>
						<span style={{display: 'inline-block', background: YELLOW, border: '8px solid #fff', borderRadius: 999, padding: '6px 34px 2px', font: `800 46px ${ROUND}`, color: INK, letterSpacing: 3,
							opacity: interpolate(f, [8, 14], [0, 1], clamp)}}>{p.role}</span>
					</div>
				) : null}
				{p.doodle ? (
					<div style={{position: 'absolute', left: -150, top: -120, width: 190, height: 190}}>
						<Doodle name={p.doodle} f={f - 6} size={190} id={`${gid}nd`} />
					</div>
				) : null}
			</div>
		</AbsoluteFill>
	);
};

// notebook paper: cream page, blue lines, red margin, punched holes
const Paper: React.FC<{tint?: string}> = ({tint}) => (
	<AbsoluteFill style={{background: tint || PAPER}}>
		<svg width={W} height={H} style={{position: 'absolute'}}>
			{Array.from({length: 17}, (_, i) => (
				<line key={i} x1={0} x2={W} y1={150 + i * 80} y2={150 + i * 80} stroke="#9cc8f0" strokeWidth={4} opacity={0.6} />
			))}
			<line x1={300} x2={300} y1={0} y2={H} stroke="#ff8fa3" strokeWidth={6} opacity={0.8} />
			{[260, 720, 1180].map((y) => (
				<circle key={y} cx={130} cy={y} r={42} fill="#f1e6cf" />
			))}
		</svg>
	</AbsoluteFill>
);

// letters that bounce in one by one, each a different crayon colour
const Bouncy: React.FC<{text: string; f: number; size: number; delay?: number; font?: string; colors?: string[]; step?: number}> = ({text, f, size, delay = 0, font = MARKER, colors, step = 2}) => {
	const cs = colors || [PINK, PURPLE, ORANGE, SKY, MINT, RED];
	let k = 0;
	return (
		<div style={{display: 'flex', justifyContent: 'center', flexWrap: 'wrap'}}>
			{text.split('').map((ch, i) => {
				if (ch === ' ') return <span key={i} style={{width: size * 0.32}} />;
				const j = k++;
				const s = pop(f, delay + j * step, 7);
				const y = Math.sin((f + j * 6) / 10) * size * 0.03;
				return (
					<span key={i} style={{display: 'inline-block', font: `400 ${size}px ${font}`, color: cs[j % cs.length], transform: `translateY(${y}px) scale(${s}) rotate(${((j * 37) % 11) - 5}deg)`,
						textShadow: '0 6px 0 rgba(43,29,74,.18)', lineHeight: 1.1}}>{ch}</span>
				);
			})}
		</div>
	);
};

// ---------- CHAPTER page (over a black card clip) ----------
const Chapter: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const size = Math.min(210, 2000 / Math.max(6, p.title.length * 0.72)); // 0.62 let "CARTOONS AND COLOURS" wrap its last letter
	const turn = interpolate(f, [0, 10], [92, 0], {...clamp, easing: ease});
	const out = interpolate(f, [dur - 8, dur], [0, -92], {...clamp, easing: Easing.in(Easing.quad)});
	const ds: string[] = p.doodles || ['star', 'heart'];
	const spots = [[520, 300], [2120, 330], [470, 1150], [2150, 1130], [1280, 1230]];
	return (
		<AbsoluteFill style={{perspective: 2400}}>
			<AbsoluteFill style={{transformOrigin: 'left center', transform: `rotateY(${turn + out}deg)`}}>
				<Paper />
				{ds.slice(0, 5).map((d, i) => (
					<div key={i} style={{position: 'absolute', left: spots[i][0] - 140, top: spots[i][1] - 140, width: 280, height: 280, ...motion('bob', f - 6 - i * 4, dur, i)}}>
						<Doodle name={d} f={f - 6 - i * 4} size={280} id={`${gid}c${i}`} />
					</div>
				))}
				<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', paddingLeft: 120}}>
					<div style={{transform: `scale(${pop(f, 3, 9)}) rotate(-4deg)`, marginBottom: 30}}>
						<div style={{background: YELLOW, borderRadius: 999, border: `8px solid ${INK}`, padding: '8px 46px 0', font: `800 58px ${ROUND}`, color: INK, letterSpacing: 6}}>
							{p.kicker ?? `CHAPTER ${p.n}`}
						</div>
					</div>
					<div style={{maxWidth: 2000}}>
						<Bouncy text={p.title} f={f} size={size} delay={6} />
					</div>
					{p.sub ? (
						<div style={{marginTop: 24, font: `700 64px ${ROUND}`, color: INK, opacity: interpolate(f, [18, 26], [0, 1], clamp), transform: `translateY(${interpolate(f, [18, 26], [20, 0], {...clamp, easing: ease})}px)`}}>
							{p.sub}
						</div>
					) : null}
				</AbsoluteFill>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

// ---------- TITLE: the show card "Talks with YAZHU" (over a black card clip) ----------
const Title: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const zoomIn = interpolate(f, [0, 12], [0.6, 1], {...clamp, easing: ease});
	const leave = interpolate(f, [dur - 10, dur], [1, 0], clamp);
	const ring = [['star', 420, 280], ['heart', 2140, 300], ['rainbow', 470, 1120], ['butterfly', 2120, 1110], ['pencil', 1280, 1240], ['sun', 1280, 170], ['music', 820, 1220], ['balloon', 1760, 1200]] as const;
	return (
		<AbsoluteFill style={{opacity: leave}}>
			<Paper tint="#fff4f9" />
			{ring.map(([d, x, y], i) => (
				<div key={i} style={{position: 'absolute', left: x - 150, top: y - 150, width: 300, height: 300, ...motion('bob', f - 4 - i * 3, dur, i)}}>
					<Doodle name={d} f={f - 4 - i * 3} size={300} id={`${gid}t${i}`} />
				</div>
			))}
			<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: `scale(${zoomIn})`}}>
				<div style={{font: `800 110px ${ROUND}`, color: PURPLE, letterSpacing: 8, transform: `rotate(-4deg) scale(${pop(f, 4, 9)})`, marginBottom: -30}}>{p.top ?? 'Talks with'}</div>
				<Bouncy text={p.title ?? 'YAZHU'} f={f} size={360} delay={10} step={4} />
				<div style={{marginTop: 10, transform: `scale(${pop(f, 30, 10)}) rotate(2deg)`}}>
					<div style={{background: PINK, color: '#fff', border: '10px solid #fff', borderRadius: 999, padding: '10px 50px 2px', font: `800 62px ${ROUND}`, letterSpacing: 4, boxShadow: '0 10px 0 rgba(43,29,74,.2)'}}>
						{p.sub ?? 'A KIDS PODCAST'}
					</div>
				</div>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

// ---------- WIPE: crayon scribbles cover the screen (fully at the middle), then clear ----------
const Wipe: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const {width: W, height: H} = useVideoConfig();
	const half = dur / 2;
	const cs = p.colors || [PINK, YELLOW, PURPLE];
	const zig = (k: number) => {
		let d = `M${-300} ${-200 + k * 60}`;
		for (let i = 0; i < 14; i++) d += ` L${i % 2 ? -300 : W + 300} ${-100 + k * 60 + i * 130}`;
		return d;
	};
	return (
		<AbsoluteFill>
			<svg width={W} height={H}>
				<Crayon id={`${gid}w`} f={f} amt={14} />
				<g filter={`url(#${gid}w)`}>
					{cs.map((c: string, k: number) => {
						const a = interpolate(f, [k * 2, half], [1, 0], {...clamp, easing: Easing.inOut(Easing.quad)});
						const b = interpolate(f, [half + k * 2, dur], [0, -1], {...clamp, easing: Easing.inOut(Easing.quad)});
						return <path key={k} d={zig(k)} fill="none" stroke={c} strokeWidth={300} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={f < half ? a : b} />;
					})}
				</g>
			</svg>
		</AbsoluteFill>
	);
};

// ---------- RAINBOW: a crayon rainbow drawing band by band as she names the colours ----------
const Rainbow: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const at: number[] = p.at || [0, 12, 24, 36, 48];
	const names: string[] = p.names || ['RED', 'ORANGE', 'YELLOW', 'GREEN', 'LIGHT GREEN'];
	const cs = [RED, ORANGE, YELLOW, MINT, '#9be15d', SKY, PURPLE];
	const R = p.r || 380;
	const o = env(f, dur, 4, 10);
	return (
		<AbsoluteFill style={{opacity: o}}>
			<svg width={W} height={H} style={{position: 'absolute'}}>
				<Crayon id={`${gid}r`} f={f} amt={6} />
				<g filter={`url(#${gid}r)`} strokeLinecap="round">
					{at.map((t0, i) => {
						const r = R - i * 46;
						const k = interpolate(f, [t0, t0 + 10], [1, 0], {...clamp, easing: Easing.out(Easing.quad)});
						return <path key={i} d={`M${p.x - r} ${p.y} A${r} ${r} 0 0 1 ${p.x + r} ${p.y}`} fill="none" stroke={cs[i]} strokeWidth={42} pathLength={1} strokeDasharray="1 1" strokeDashoffset={k} />;
					})}
				</g>
			</svg>
			{p.labels && at.map((t0, i) => (
				<div key={i} style={{position: 'absolute', left: p.x - R - 40 + i * 0, top: p.y + 20 + i * 62, transform: `scale(${pop(f, t0 + 4, 9)})`, transformOrigin: 'left center',
					font: `800 50px ${ROUND}`, color: cs[i], WebkitTextStroke: '10px #fff', paintOrder: 'stroke fill'}}>{names[i]}</div>
			))}
		</AbsoluteFill>
	);
};

// ---------- RECIPE card: steps tick in on the right (cake, pancake) ----------
const Recipe: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const steps: {text: string; at: number}[] = p.steps || [];
	const slide = interpolate(f, [0, 14], [700, 0], {...clamp, easing: ease});
	const leave = interpolate(f, [dur - 10, dur], [0, 760], {...clamp, easing: Easing.in(Easing.quad)});
	const w = p.w || 760;
	return (
		<AbsoluteFill>
			<div style={{position: 'absolute', left: p.x - w / 2, top: p.y, width: w, transform: `translateX(${slide + leave}px) rotate(2deg)`}}>
				<div style={{background: '#fff', borderRadius: 34, border: `8px solid ${INK}`, boxShadow: '0 14px 0 rgba(43,29,74,.22)', overflow: 'hidden'}}>
					<div style={{background: col(p.color, PINK), padding: '18px 30px 8px', display: 'flex', alignItems: 'center', gap: 16}}>
						<div style={{width: 100, height: 100, marginTop: -6}}><Doodle name={p.doodle || 'cake'} f={f} size={100} id={`${gid}rc`} /></div>
						<div style={{font: `800 62px ${ROUND}`, color: '#fff', letterSpacing: 2}}>{p.title}</div>
					</div>
					<div style={{padding: '18px 34px 26px', backgroundImage: 'repeating-linear-gradient(transparent 0 71px, #cfe3f7 71px 75px)'}}>
						{steps.map((st, i) => {
							const on = f >= st.at;
							return (
								<div key={i} style={{display: 'flex', alignItems: 'center', gap: 18, height: 75, opacity: on ? 1 : 0.0, transform: `translateX(${on ? interpolate(f, [st.at, st.at + 8], [60, 0], {...clamp, easing: ease}) : 60}px)`}}>
									<div style={{width: 54, height: 54, borderRadius: 54, background: [PINK, PURPLE, ORANGE, SKY, MINT, RED][i % 6], color: '#fff', font: `800 36px ${ROUND}`, display: 'flex', alignItems: 'center', justifyContent: 'center', paddingTop: 4}}>{i + 1}</div>
									<div style={{font: `700 44px ${ROUND}`, color: INK, whiteSpace: 'nowrap'}}>{st.text}</div>
								</div>
							);
						})}
					</div>
				</div>
			</div>
		</AbsoluteFill>
	);
};

// ---------- VOWELS: A E I O U bounce in as she says them ----------
const Vowels: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const at: number[] = p.at || [0, 8, 16, 24, 32];
	const letters = p.letters || ['A', 'E', 'I', 'O', 'U'];
	const o = interpolate(f, [dur - 8, dur], [1, 0], clamp);
	const cs = [PINK, ORANGE, YELLOW, MINT, PURPLE];
	return (
		<AbsoluteFill style={{opacity: o}}>
			<div style={{position: 'absolute', left: p.x, top: p.y, transform: 'translate(-50%,-50%)', display: 'flex', gap: 26}}>
				{letters.map((L: string, i: number) => {
					const s = pop(f, at[i], 6);
					const hop = f > at[i] ? Math.max(0, Math.sin(((f - at[i]) / 30) * Math.PI * 2.2)) * -16 : 0;
					return (
						<div key={i} style={{width: 170, height: 170, borderRadius: 40, background: cs[i], border: '10px solid #fff', boxShadow: '0 10px 0 rgba(43,29,74,.22)', transform: `scale(${s}) translateY(${hop}px) rotate(${(i % 2 ? 6 : -6)}deg)`,
							display: 'flex', alignItems: 'center', justifyContent: 'center', font: `800 120px ${ROUND}`, color: i === 2 ? INK : '#fff', paddingTop: 14}}>{L}</div>
					);
				})}
			</div>
		</AbsoluteFill>
	);
};

// ---------- NAMEPLATE: a desk nameplate (YAZHU · CEO) ----------
const Nameplate: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const drop = interpolate(f, [0, 10, 14, 18], [-500, 0, -24, 0], {...clamp, easing: Easing.in(Easing.quad)});
	const o = interpolate(f, [dur - 8, dur], [1, 0], clamp);
	return (
		<AbsoluteFill style={{opacity: o}}>
			<div style={{position: 'absolute', left: p.x, top: p.y, transform: `translate(-50%,-50%) translateY(${drop}px)`}}>
				<div style={{position: 'absolute', left: '50%', top: -150, width: 190, height: 190, marginLeft: -95, transform: `rotate(${Math.sin(f / 7) * 8}deg)`}}>
					<Doodle name="crown" f={f - 10} size={190} id={`${gid}cr`} />
				</div>
				<div style={{background: 'linear-gradient(#4b2e83,#2b1d4a)', borderRadius: 18, border: `10px solid ${YELLOW}`, padding: '16px 70px 6px', textAlign: 'center', boxShadow: '0 16px 0 rgba(43,29,74,.3)'}}>
					<div style={{font: `800 104px ${ROUND}`, color: '#fff', letterSpacing: 10, lineHeight: 1}}>{p.text}</div>
					<div style={{font: `800 46px ${ROUND}`, color: YELLOW, letterSpacing: 14}}>{p.sub}</div>
				</div>
				<div style={{margin: '0 auto', width: '112%', marginLeft: '-6%', height: 34, background: '#b0703c', borderRadius: 10, border: `6px solid ${INK}`}} />
			</div>
		</AbsoluteFill>
	);
};

// ---------- SECRET: a small "TOP SECRET" stamp while a private name is bleeped ----------
const Secret: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const k = interpolate(f, [0, 5], [2, 1], {...clamp, easing: Easing.in(Easing.cubic)});
	const o = Math.min(interpolate(f, [0, 3], [0, 1], clamp), interpolate(f, [dur - 6, dur], [1, 0], clamp));
	return (
		<div style={{position: 'absolute', left: p.x, top: p.y, opacity: o, transform: `translate(-50%,-50%) rotate(${p.tilt ?? -8}deg) scale(${k})`}}>
			<div style={{border: `9px solid ${PURPLE}`, borderRadius: 22, padding: '10px 30px 2px', background: 'rgba(255,255,255,.94)', font: `800 64px ${ROUND}`, color: PURPLE, letterSpacing: 6, whiteSpace: 'nowrap'}}>
				{p.text || 'TOP SECRET'}
			</div>
		</div>
	);
};

// ---------- CROWD: the sleeping audience wakes up and cheers ----------
const Crowd: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const wake = p.wake ?? Math.round(dur * 0.45);
	const awake = f >= wake;
	const o = env(f, dur, 6, 8);
	const cs = [PINK, SKY, YELLOW, MINT, PURPLE, ORANGE];
	return (
		<AbsoluteFill style={{opacity: o}}>
			<div style={{position: 'absolute', left: 0, right: 0, bottom: p.bottom ?? 170, height: 300, transform: `translateY(${interpolate(f, [0, 10], [320, 0], {...clamp, easing: ease})}px)`}}>
				<svg width={W} height={300} viewBox={`0 0 ${W} 300`} style={{overflow: 'visible'}}>
					<Crayon id={`${gid}cw`} f={f} amt={4} />
					<g filter={`url(#${gid}cw)`}>
						{cs.map((c, i) => {
							const x = 260 + i * 400;
							const jump = awake ? Math.abs(Math.sin((f - wake + i * 4) / 4)) * -40 : Math.sin((f + i * 10) / 18) * 4;
							return (
								<g key={i} transform={`translate(${x}, ${170 + jump})`}>
									<path d="M-110 130 C-110 40 110 40 110 130 Z" fill={c} stroke={INK} strokeWidth={7} />
									<circle cx={0} cy={-10} r={62} fill="#f6c79c" stroke={INK} strokeWidth={7} />
									{awake ? (
										<>
											<path d="M-26 -20 L-25 -19 M26 -20 L27 -19" stroke={INK} strokeWidth={12} strokeLinecap="round" />
											<path d="M-24 10 C-12 30 12 30 24 10 Z" fill={INK} />
											<path d={`M-80 40 L-130 ${-60 + Math.sin(f / 2 + i) * 20} M80 40 L130 ${-60 + Math.cos(f / 2 + i) * 20}`} stroke="#f6c79c" strokeWidth={26} strokeLinecap="round" />
										</>
									) : (
										<path d="M-36 -16 C-28 -8 -16 -8 -10 -16 M10 -16 C16 -8 28 -8 36 -16 M-10 20 L10 20" stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />
									)}
								</g>
							);
						})}
					</g>
				</svg>
				{!awake
					? cs.map((_, i) => (
							<div key={i} style={{position: 'absolute', left: 300 + i * 400, top: -60 - ((f + i * 12) % 40) * 2, opacity: 1 - ((f + i * 12) % 40) / 40, font: `800 70px ${ROUND}`, color: PURPLE}}>z</div>
						))
					: null}
			</div>
		</AbsoluteFill>
	);
};

// ---------- BADGE: COMING UP / OOPS (bloopers) tag in a corner ----------
const Badge: React.FC<P> = ({p, dur}) => {
	const f = useCurrentFrame();
	const o = env(f, dur, 6, 6);
	const right = p.corner === 'tr';
	const bg = col(p.color, PINK);
	return (
		<div style={{position: 'absolute', top: 64, [right ? 'right' : 'left']: 80, opacity: o, transform: `scale(${pop(f, 0, 9)}) rotate(${right ? 3 : -3}deg)`, transformOrigin: right ? 'right top' : 'left top'}}>
			<div style={{display: 'flex', alignItems: 'center', gap: 18, background: bg, border: '10px solid #fff', borderRadius: 999, padding: '10px 40px 4px', boxShadow: '0 8px 0 rgba(43,29,74,.22)'}}>
				<div style={{width: 26, height: 26, borderRadius: 26, background: '#fff', opacity: Math.floor(f / 12) % 2 ? 0.4 : 1, marginTop: -4}} />
				<div style={{font: `800 58px ${ROUND}`, letterSpacing: 6, color: '#fff'}}>{p.text}</div>
			</div>
		</div>
	);
};

// ---------- FEATHERS: peacock feathers swaying at the lower corners during the song ----------
const Feathers: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const o = env(f, dur, 20, 20);
	const spots: [number, number, number, number][] = p.spots || [[150, 1240, -24, 420], [330, 1300, -8, 340], [2410, 1240, 24, 420], [2230, 1300, 8, 340]];
	return (
		<AbsoluteFill style={{opacity: o}}>
			{spots.map(([x, y, r, s], i) => (
				<div key={i} style={{position: 'absolute', left: x - s / 2, top: y - s, width: s, height: s, transformOrigin: '50% 100%', transform: `rotate(${r + Math.sin((f + i * 20) / 22) * 6}deg)`}}>
					<Doodle name="feather" f={f - i * 6} size={s} draw={24} id={`${gid}f${i}`} />
				</div>
			))}
		</AbsoluteFill>
	);
};

// ---------- END card (over a black card clip) ----------
const End: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const leave = interpolate(f, [dur - 18, dur], [1, 0], clamp);
	const ring = [['heart', 420, 300], ['star', 2140, 290], ['butterfly', 460, 1120], ['rainbow', 2100, 1120], ['balloon', 1280, 1230]] as const;
	return (
		<AbsoluteFill style={{opacity: leave}}>
			<Paper tint="#fff4f9" />
			{ring.map(([d, x, y], i) => (
				<div key={i} style={{position: 'absolute', left: x - 150, top: y - 150, width: 300, height: 300, ...motion('bob', f - 4 - i * 3, dur, i)}}>
					<Doodle name={d} f={f - 4 - i * 3} size={300} id={`${gid}e${i}`} />
				</div>
			))}
			<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', marginTop: -60}}>
				<Bouncy text={p.title ?? 'THANK YOU YAZHU!'} f={f} size={200} delay={4} />
				<div style={{marginTop: 34, display: 'flex', gap: 30, opacity: interpolate(f, [30, 40], [0, 1], clamp)}}>
					{(p.chips || ['LIKE', 'SHARE', 'SUBSCRIBE']).map((t: string, i: number) => (
						<div key={i} style={{transform: `scale(${pop(f, 30 + i * 6, 8)}) rotate(${i % 2 ? 3 : -3}deg)`, background: [PINK, PURPLE, RED][i % 3], color: '#fff', border: '10px solid #fff', borderRadius: 999,
							padding: '8px 46px 0', font: `800 70px ${ROUND}`, letterSpacing: 4, boxShadow: '0 10px 0 rgba(43,29,74,.2)'}}>{t}</div>
					))}
				</div>
				<div style={{marginTop: 40, font: `700 58px ${ROUND}`, color: INK, opacity: interpolate(f, [50, 62], [0, 1], clamp)}}>{p.foot ?? 'See you in the next video!'}</div>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

// ---------- REEL TITLE: show name + the Reel's title on a notebook-paper tag, at the top of a vertical Reel ----------
const ReelTitle: React.FC<P & {gid: string}> = ({p, dur, gid}) => {
	const f = useCurrentFrame();
	const leave = interpolate(f, [dur - 9, dur], [0, -700], {...clamp, easing: Easing.in(Easing.quad)});
	const size = p.size || 92;
	const words: string[] = (p.title || '').split(' ');
	const cs = [PINK, PURPLE, ORANGE, SKY, MINT, RED];
	let k = 0;
	return (
		<AbsoluteFill>
			<div style={{position: 'absolute', left: p.x, top: p.y, transform: `translate(-50%,-50%) translateY(${leave}px) scale(${pop(f, 0, 10)}) rotate(-2deg)`, width: p.w || 940}}>
				<div style={{background: PAPER, borderRadius: 34, border: `8px solid ${INK}`, boxShadow: '0 14px 0 rgba(43,29,74,.25)', padding: '58px 40px 30px', textAlign: 'center',
					backgroundImage: 'repeating-linear-gradient(transparent 0 62px, #cfe3f7 62px 66px)'}}>
					<div style={{display: 'flex', justifyContent: 'center', flexWrap: 'wrap', columnGap: size * 0.32}}>
						{words.map((wd, i) => (
							<div key={i} style={{display: 'flex', whiteSpace: 'nowrap'}}>
								{wd.split('').map((ch, j) => {
									const n = k++;
									const s = pop(f, 6 + n * 1.5, 7);
									return (
										<span key={j} style={{display: 'inline-block', font: `400 ${size}px ${MARKER}`, color: cs[n % cs.length], lineHeight: 1.12,
											transform: `translateY(${Math.sin((f + n * 6) / 10) * 3}px) scale(${s}) rotate(${((n * 37) % 11) - 5}deg)`, textShadow: '0 5px 0 rgba(43,29,74,.15)'}}>{ch}</span>
									);
								})}
							</div>
						))}
					</div>
				</div>
				<div style={{position: 'absolute', left: '50%', top: 0, transform: `translate(-50%,-55%) rotate(3deg) scale(${pop(f, 3, 9)})`}}>
					<div style={{background: PURPLE, color: '#fff', border: '8px solid #fff', borderRadius: 999, padding: '6px 34px 0', font: `800 40px ${ROUND}`, letterSpacing: 5, whiteSpace: 'nowrap',
						boxShadow: '0 8px 0 rgba(43,29,74,.22)'}}>{p.kicker || 'TALKS WITH YAZHU'}</div>
				</div>
				{p.doodle ? (
					<div style={{position: 'absolute', right: -40, bottom: -70, width: 170, height: 170, transform: `rotate(${10 + Math.sin(f / 6) * 8}deg)`}}>
						<Doodle name={p.doodle} f={f - 8} size={170} id={`${gid}td`} />
					</div>
				) : null}
			</div>
		</AbsoluteFill>
	);
};

const KINDS: Record<string, React.FC<any>> = {
	doodle: Doodles, sticker: Sticker, name: Name, chapter: Chapter, title: Title, wipe: Wipe, rainbow: Rainbow, recipe: Recipe, vowels: Vowels,
	nameplate: Nameplate, secret: Secret, crowd: Crowd, badge: Badge, feathers: Feathers, end: End, rtitle: ReelTitle,
};

export type GfxItem = {id: string; kind: string; frames: number; p: any};
export type GfxReel = {items: GfxItem[]; frames: number};

export const YazhuGfx: React.FC<{data: GfxReel}> = ({data}) => {
	const ready = useKidFonts();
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
						{it.p.scale ? (
								<AbsoluteFill style={{transform: `scale(${it.p.scale})`, transformOrigin: `${it.p.x}px ${it.p.y}px`}}>
									<K p={it.p} dur={it.frames} gid={it.id} />
								</AbsoluteFill>
							) : (
								<K p={it.p} dur={it.frames} gid={it.id} />
							)}
					</Sequence>
				);
			})}
		</AbsoluteFill>
	);
};
