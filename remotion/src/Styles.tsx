import React from 'react';
import {AbsoluteFill, interpolate, random, spring} from 'remotion';

// Additional styles: switched on per story (style.json) or per beat, never by default.
// Word captions and scribble captions follow the Video-868 and Video-97320 references;
// every shape here is drawn in code, so no asset from a reference is reused.
const FPS = 30;
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
export const ACCENT = '#FF7A1A';

// --- word timing -------------------------------------------------------------------------
// Whisper's Tamil-script word times don't map onto Tanglish words, so each phrase's words share
// its time by length. Good to about +-0.15 s; slow or stretched words may lead or lag a little.
export type Word = {text: string; start: number; end: number};
export const phraseWords = (p: {text: string; start: number; end: number}): Word[] => {
	const words = p.text.split(/\s+/).filter(Boolean);
	const weight = words.map((w) => w.replace(/[^\p{L}\p{N}]/gu, '').length + 2);
	const total = weight.reduce((a, b) => a + b, 0);
	let at = p.start;
	return words.map((w, i) => {
		const len = ((p.end - p.start) * weight[i]) / total;
		const out = {text: w, start: at, end: at + len};
		at += len;
		return out;
	});
};

const fitWidth = (text: string, family: string, weight: number, max: number, width: number) => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = `${weight} 100px ${family}`;
	return Math.min(max, (width / ctx.measureText(text).width) * 100);
};

// --- 1. one word at a time (Video-868) ------------------------------------------------------
export const WordCaption: React.FC<{t: number; phrases: any[]; ink?: boolean; top?: number; lower?: boolean}> = ({t, phrases, ink, top = 1250, lower}) => {
	const p = phrases.find((x) => t >= x.start && t < x.end);
	if (!p) return null;
	const words = phraseWords(p);
	const w = words.find((x) => t >= x.start && t < x.end) ?? words[words.length - 1];
	const f = (t - w.start) * FPS;
	const text = lower ? w.text.toLowerCase() : w.text;
	const size = fitWidth(text, 'PoppinsBlack', 900, Math.min(118, (1440 - top) / 1.1), 860);
	return (
		<div style={{position: 'absolute', left: 60, width: 900, top, textAlign: 'center', fontFamily: 'PoppinsBlack', fontWeight: 900, fontSize: size, lineHeight: 1.1, letterSpacing: '-0.02em',
			color: ink ? '#2a2112' : 'white', textShadow: ink ? 'none' : '0 2px 3px rgba(0,0,0,.55), 0 6px 22px rgba(0,0,0,.45)',
			opacity: interpolate(f, [0, 1.5], [0, 1], clamp), transform: `scale(${interpolate(f, [0, 3], [0.86, 1], clamp)})`}}>
			{text}
		</div>
	);
};

// --- 1b. two-tier captions (Jar of Life blueprint) ------------------------------------------
// the spoken line in bold sans at 85% white; story words in warm amber, popping in as they are said
export const KeywordCaption: React.FC<{t: number; phrases: any[]; keys?: string[]; accent?: string; top?: number; ink?: boolean; instant?: boolean}> = ({t, phrases, keys = [], accent = '#F5A623', top = 1270, ink, instant}) => {
	const p = phrases.find((x) => t >= x.start && t < x.end);
	if (!p) return null;
	const words = phraseWords(p);
	const bare = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
	const isKey = (w: string) => keys.some((k) => bare(w) === bare(k) || bare(w) === bare(k) + 's');
	const size = Math.max(44, Math.min(58, fitWidth(p.text, 'Montserrat', 800, 58, 1700)));
	return (
		<div style={{position: 'absolute', left: 70, width: 880, top, textAlign: 'center', fontFamily: 'Montserrat', fontWeight: 800, fontSize: size, lineHeight: 1.18,
			color: ink ? '#2a2112' : 'rgba(255,255,255,.85)', textShadow: ink ? 'none' : '0 2px 4px rgba(0,0,0,.75), 0 0 16px rgba(0,0,0,.55)'}}>
			{words.map((w, i) => {
				const key = isKey(w.text);
				// anchored pieces start on their spoken words, so their key words light up with the piece
				const on = instant ? p.start : w.start;
				const f = (t - on) * FPS;
				const pop = key ? interpolate(f, [0, 3, 6], [0.9, 1.05, 1], clamp) : 1;
				return (
					<span key={i} style={{display: 'inline-block', margin: '0 .14em', color: key && t >= on ? (ink ? '#B8640A' : accent) : undefined, transform: `scale(${pop})`, opacity: key && t < on ? 0.85 : 1}}>
						{w.text}
					</span>
				);
			})}
		</div>
	);
};

// --- 2. scribble circle (Video-97320) -------------------------------------------------------
// a pen loop drawn twice around the words; it draws on, wobbles a little, then stays
export const scribblePath = (cx: number, cy: number, rx: number, ry: number, seed: string) => {
	const pts: string[] = [];
	for (let i = 0; i <= 150; i++) {
		const a = -Math.PI * 0.62 + (i / 150) * Math.PI * 4.1;
		const loop = i / 150;
		const wob = 1 + 0.035 * Math.sin(a * 3 + random(seed) * 6) + 0.05 * loop;
		const x = cx + Math.cos(a) * rx * wob + loop * 18;
		const y = cy + Math.sin(a) * ry * wob - loop * 10 + Math.sin(a * 2) * 6;
		pts.push(`${i ? 'L' : 'M'}${x.toFixed(1)} ${y.toFixed(1)}`);
	}
	return pts.join(' ');
};

export const ScribbleCaption: React.FC<{t: number; phrases: any[]; keys?: string[]; accent?: string; y?: number; ry?: number; chunk?: number}> = ({t, phrases, keys = [], accent = ACCENT, y = 1030, ry = 150, chunk = 3}) => {
	const p = phrases.find((x) => t >= x.start && t < x.end);
	if (!p) return null;
	const words = phraseWords(p);
	const groups: Word[][] = [];
	for (let i = 0; i < words.length; i += chunk) groups.push(words.slice(i, i + chunk));
	const g = groups.find((x) => t >= x[0].start && t < x[x.length - 1].end) ?? groups[groups.length - 1];
	const shown = g.filter((w) => t >= w.start - 0.02);
	const bare = (w: string) => w.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '');
	// the key word is one the story names, else the longest word of the group
	const named = g.find((w) => keys.map(bare).includes(bare(w.text)));
	const key = named ?? g.reduce((a, b) => (bare(b.text).length > bare(a.text).length ? b : a));
	const f = (t - g[0].start) * FPS;
	const draw = interpolate(f, [0, 9], [0, 1], {...clamp, easing: (x) => 1 - Math.pow(1 - x, 2)});
	const seed = `${p.start}${g[0].start}`;
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			<svg width={1080} height={1920} style={{position: 'absolute', inset: 0}}>
				<path d={scribblePath(540, y, 330, ry, seed)} fill="none" stroke="white" strokeWidth={9} strokeLinecap="round" strokeLinejoin="round"
					pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} style={{filter: 'drop-shadow(0 3px 6px rgba(0,0,0,.6))'}} />
			</svg>
			<div style={{position: 'absolute', left: 140, width: 800, top: y - ry, height: ry * 2, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center'}}>
				{shown.map((w, i) => {
					const isKey = w === key;
					const pop = spring({frame: (t - w.start) * FPS, fps: FPS, config: {damping: 12, stiffness: 260, mass: 0.5}});
					const size = (ry / 150) * (isKey ? fitWidth(w.text, 'PoppinsBlack', 900, 118, 560) : fitWidth(w.text, 'PoppinsXB', 800, 76, 520));
					return (
						<div key={i} style={{fontFamily: isKey ? 'PoppinsBlack' : 'PoppinsXB', fontWeight: isKey ? 900 : 800, fontSize: size, lineHeight: 0.92, letterSpacing: '-0.02em',
							color: isKey ? accent : 'white', textShadow: '0 3px 8px rgba(0,0,0,.7)', marginTop: i ? -size * 0.08 : 0, transform: `scale(${interpolate(pop, [0, 1], [0.6, 1])})`}}>
							{w.text}
						</div>
					);
				})}
			</div>
		</AbsoluteFill>
	);
};

// --- 3. stacked hook title (Video-868) --------------------------------------------------------
// each line smaller than the one above, packed tight, with an accent dot; drops in with motion blur
export const StackTitle: React.FC<{lines: string[]; f: number; accent?: string; top?: number; bottom?: number}> = ({lines, f, accent = '#F5C533', top = 230, bottom = 1920}) => {
	const drop = interpolate(f, [0, 8], [1, 0], {...clamp, easing: (x) => 1 - Math.pow(1 - x, 3)});
	// line heights run 1, .62, .38 ... of the first, at 0.84 line height: keep the stack above `bottom`
	const shrink = lines.reduce((a, _, i) => a + Math.pow(0.62, i), 0) * 0.84;
	let size = fitWidth(lines[0], 'PoppinsBlack', 900, Math.min(230, (bottom - top - 20) / shrink), 820);
	return (
		<div style={{position: 'absolute', top, left: 60, width: 900, textAlign: 'center', transform: `translateY(${-drop * 260}px)`, filter: `blur(${drop * 26}px)`, opacity: 1 - drop * 0.6}}>
			{lines.map((line, i) => {
				const s = i === 0 ? size : (size = Math.min(size * 0.62, fitWidth(line, 'PoppinsBlack', 900, 999, 820)));
				return (
					<div key={i} style={{fontFamily: 'PoppinsBlack', fontWeight: 900, fontSize: s, lineHeight: 0.84, letterSpacing: '-0.035em', color: 'white', textShadow: '0 4px 14px rgba(0,0,0,.55)', whiteSpace: 'nowrap'}}>
						{line}
						{i === 0 ? <span style={{display: 'inline-block', width: s * 0.16, height: s * 0.16, borderRadius: '50%', background: accent, marginLeft: s * 0.04}} /> : null}
					</div>
				);
			})}
		</div>
	);
};

// --- 4. doodle icons (Video-97320) ------------------------------------------------------------
// hand-drawn line icons in white with an accent stroke; they draw on like a pen
const ICONS: Record<string, {white: string; accent: string}> = {
	tin: {white: 'M-70 -10 L70 -10 L70 60 L-70 60 Z M-78 -10 L-60 -38 L60 -38 L78 -10', accent: 'M-12 12 L12 12 L12 34 L-12 34 Z M0 12 L0 4'},
	rupee: {white: 'M-60 0 A60 60 0 1 0 60 0 A60 60 0 1 0 -60 0', accent: 'M-22 -28 L24 -28 M-22 -10 L24 -10 M-6 -28 C20 -28 20 6 -6 6 L-22 6 L18 34'},
	calendar: {white: 'M-60 -46 L60 -46 L60 56 L-60 56 Z M-60 -20 L60 -20', accent: 'M-34 -58 L-34 -36 M34 -58 L34 -36 M-30 6 L-14 6 M6 6 L22 6 M-30 30 L-14 30'},
	bag: {white: 'M-56 -20 L56 -20 L66 64 L-66 64 Z', accent: 'M-28 -20 C-28 -66 28 -66 28 -20'},
	cracker: {white: 'M-14 -50 L14 -50 L14 40 L-14 40 Z M-14 -50 L0 -72 L14 -50', accent: 'M0 40 L0 70 M-24 -82 L-36 -96 M24 -82 L36 -96 M0 -88 L0 -106'},
	notebook: {white: 'M-52 -60 L44 -60 L44 60 L-52 60 Z M-36 -60 L-36 60', accent: 'M62 -44 L80 -26 L50 46 L36 52 L38 36 Z'},
	bulb: {white: 'M-40 10 C-70 -30 -40 -76 0 -76 C40 -76 70 -30 40 10 L28 34 L-28 34 Z M-22 50 L22 50 M-14 64 L14 64', accent: 'M-10 30 L-10 -6 L0 -20 L10 -6 L10 30'},
	eye: {white: 'M-80 0 C-40 -50 40 -50 80 0 C40 50 -40 50 -80 0 Z', accent: 'M-22 0 A22 22 0 1 0 22 0 A22 22 0 1 0 -22 0'},
	heart: {white: 'M0 50 C-90 -10 -50 -80 0 -30 C50 -80 90 -10 0 50 Z', accent: 'M-30 -30 C-40 -20 -40 -6 -30 4'},
	comment: {white: 'M-70 -50 L70 -50 L70 30 L-20 30 L-46 58 L-40 30 L-70 30 Z', accent: 'M-40 -20 L40 -20 M-40 2 L18 2'},
	clock: {white: 'M-62 0 A62 62 0 1 0 62 0 A62 62 0 1 0 -62 0', accent: 'M0 0 L0 -40 M0 0 L28 16'},
	tv: {white: 'M-70 -40 L70 -40 L70 50 L-70 50 Z M-30 50 L-40 70 M30 50 L40 70', accent: 'M-24 -40 L-44 -76 M24 -40 L44 -76 M-46 -16 L46 -16 L46 30 L-46 30 Z'},
	gift: {white: 'M-60 -10 L60 -10 L60 60 L-60 60 Z M-68 -34 L68 -34 L68 -10 L-68 -10 Z', accent: 'M0 -34 L0 60 M0 -34 C-30 -70 -50 -40 0 -34 C30 -70 50 -40 0 -34'},
	fear: {white: 'M-60 0 A60 60 0 1 0 60 0 A60 60 0 1 0 -60 0 M-30 32 L-18 24 L-6 32 L6 24 L18 32 L30 24', accent: 'M-22 -18 L-22 -4 M22 -18 L22 -4 M74 -58 C84 -42 88 -30 80 -24 C72 -19 64 -30 74 -58'},
	tear: {white: 'M0 -72 C28 -26 52 4 52 28 A52 52 0 1 1 -52 28 C-52 4 -28 -26 0 -72 Z', accent: 'M-24 26 C-24 10 -16 0 -6 -8'},
	shield: {white: 'M0 -74 L62 -50 L62 2 C62 42 32 64 0 78 C-32 64 -62 42 -62 2 L-62 -50 Z', accent: 'M-26 4 L-6 24 L30 -18'},
	job: {white: 'M-66 -24 L66 -24 L66 50 L-66 50 Z M-66 4 L66 4', accent: 'M-22 -24 L-22 -44 L22 -44 L22 -24 M-8 4 L8 4'},
	house: {white: 'M-66 0 L0 -58 L66 0 M-48 -14 L-48 56 L48 56 L48 -14', accent: 'M-14 56 L-14 18 L14 18 L14 56'},
	car: {white: 'M-76 20 L-76 -6 L-50 -10 L-30 -40 L30 -40 L52 -10 L76 -4 L76 20 Z', accent: 'M-48 22 A14 14 0 1 0 -20 22 A14 14 0 1 0 -48 22 M20 22 A14 14 0 1 0 48 22 A14 14 0 1 0 20 22'},
	ring: {white: 'M-46 20 A46 46 0 1 0 46 20 A46 46 0 1 0 -46 20', accent: 'M-20 -40 L0 -64 L20 -40 L0 -26 Z'},
	ear: {white: 'M-30 -20 C-30 -70 50 -70 50 -14 C50 20 20 26 14 50 C8 74 -24 70 -26 50', accent: 'M-6 -16 C-6 -36 26 -36 26 -12 C26 4 8 6 8 20'},
	phone: {white: 'M-36 -70 L36 -70 L36 70 L-36 70 Z M-10 56 L10 56', accent: 'M-20 -36 L20 -36 L20 -8 L-4 -8 L-14 2 L-12 -8 L-20 -8 Z'},
	person: {white: 'M-36 -30 C-36 -84 36 -84 36 -30 C36 0 -36 0 -36 -30 Z M-62 70 C-62 20 62 20 62 70', accent: 'M40 30 A26 26 0 1 0 92 30 A26 26 0 1 0 40 30 M52 30 L80 30'},
};
export const ICON_NAMES = Object.keys(ICONS);

export const Doodle: React.FC<{name: string; f: number; x?: number; y?: number; scale?: number; accent?: string}> = ({name, f, x = 540, y = 1320, scale = 1, accent = ACCENT}) => {
	const icon = ICONS[name];
	if (!icon) return null;
	const draw = interpolate(f, [2, 14], [0, 1], {...clamp, easing: (v) => 1 - Math.pow(1 - v, 2)});
	const bob = Math.sin(f / 9) * 4;
	const stroke = {fill: 'none', strokeLinecap: 'round' as const, strokeLinejoin: 'round' as const, pathLength: 1, strokeDasharray: 1, strokeDashoffset: 1 - draw};
	return (
		<svg width={1080} height={1920} style={{position: 'absolute', inset: 0, pointerEvents: 'none', filter: 'drop-shadow(0 3px 6px rgba(0,0,0,.55))'}}>
			<g transform={`translate(${x} ${y + bob}) scale(${scale})`}>
				<path d={icon.white} stroke="white" strokeWidth={7} {...stroke} />
				<path d={icon.accent} stroke={accent} strokeWidth={8} {...stroke} />
			</g>
		</svg>
	);
};

// --- 5. torn paper reveal (Video-97320) -------------------------------------------------------
// two sheets of paper split along a ragged edge and pull apart to show the new shot
const tornEdge = (seed: string, x0: number) => {
	const pts: string[] = [];
	for (let y = -40; y <= 1960; y += 34) pts.push(`${(x0 + (random(`${seed}${y}`) - 0.5) * 70).toFixed(0)},${y}`);
	return pts;
};
export const TornPaper: React.FC<{f: number; seed: string}> = ({f, seed}) => {
	if (f > 12) return null;
	const open = interpolate(f, [0, 12], [0.06, 1], {...clamp, easing: (x) => x * x * (3 - 2 * x)});
	const edge = tornEdge(seed, 540);
	const left = `0,-40 ${edge.join(' ')} 0,1960`;
	const right = `1080,-40 ${edge.join(' ')} 1080,1960`;
	const paper = {fill: '#F3EEE3', stroke: 'white', strokeWidth: 10, filter: 'drop-shadow(0 0 18px rgba(0,0,0,.6))'};
	return (
		<svg width={1080} height={1920} style={{position: 'absolute', inset: 0, pointerEvents: 'none'}}>
			<g transform={`translate(${-open * 760} 0) rotate(${-open * 6} 0 960)`}><polygon points={left} {...paper} /></g>
			<g transform={`translate(${open * 760} 0) rotate(${open * 6} 1080 960)`}><polygon points={right} {...paper} /></g>
		</svg>
	);
};

// --- 6. wavy music player card -----------------------------------------------------------------
// an original player card sliced into rows, each pushed by a slow sine wave; with bpm it swells on the beat
export const WavyPlayer: React.FC<{f: number; t: number; total: number; title: string; artist: string; bpm?: number; y?: number; accent?: string}> = ({f, t, total, title, artist, bpm, y = 300, accent = ACCENT}) => {
	const W = 760, H = 210, ROWS = 30;
	const beat = bpm ? Math.exp(-((t * bpm) / 60 % 1) * 5) : 0;
	const amp = 7 + 14 * beat;
	const enter = spring({frame: f, fps: FPS, config: {damping: 14, stiffness: 160, mass: 0.7}});
	const fmt = (s: number) => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
	const card = (
		<div style={{width: W, height: H, borderRadius: 34, background: 'rgba(22,16,12,.82)', border: '2px solid rgba(255,255,255,.14)', boxShadow: '0 18px 50px rgba(0,0,0,.5)', display: 'flex', alignItems: 'center', padding: 26, boxSizing: 'border-box', gap: 26}}>
			<div style={{width: 158, height: 158, borderRadius: 22, flexShrink: 0, background: `linear-gradient(135deg, ${accent}, #F5C533 60%, #8E1F1B)`, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 84, color: 'rgba(255,255,255,.9)'}}>♪</div>
			<div style={{flex: 1, minWidth: 0, fontFamily: 'PoppinsXB', color: 'white'}}>
				<div style={{fontSize: 44, fontWeight: 800, lineHeight: 1.1, whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis'}}>{title}</div>
				<div style={{fontSize: 30, opacity: 0.65, marginTop: 4, whiteSpace: 'nowrap'}}>{artist}</div>
				<div style={{position: 'relative', height: 8, borderRadius: 4, background: 'rgba(255,255,255,.22)', marginTop: 26}}>
					<div style={{position: 'absolute', left: 0, top: 0, bottom: 0, width: `${(t / total) * 100}%`, borderRadius: 4, background: 'white'}} />
					<div style={{position: 'absolute', left: `calc(${(t / total) * 100}% - 11px)`, top: -7, width: 22, height: 22, borderRadius: '50%', background: 'white'}} />
				</div>
				<div style={{display: 'flex', justifyContent: 'space-between', fontSize: 22, opacity: 0.6, marginTop: 10}}><span>{fmt(t)}</span><span>-{fmt(total - t)}</span></div>
			</div>
		</div>
	);
	return (
		<div style={{position: 'absolute', left: (1080 - W) / 2, top: y, width: W, height: H, opacity: enter, transform: `scale(${interpolate(enter, [0, 1], [0.8, 1])})`}}>
			{Array.from({length: ROWS}, (_, r) => {
				const top = (r * H) / ROWS;
				const dx = amp * Math.sin((r / ROWS) * Math.PI * 2 * 1.2 - (t * Math.PI * 2) / 2.2);
				return (
					<div key={r} style={{position: 'absolute', inset: 0, clipPath: `inset(${top}px 0 ${H - top - H / ROWS - 0.6}px 0)`, transform: `translateX(${dx}px)`}}>
						{card}
					</div>
				);
			})}
		</div>
	);
};
