import React from 'react';
import {Img} from 'remotion';

// ChatGPT mobile app look (light mode) for the AI Class Reels: white screen, "ChatGPT" top bar with a chevron,
// the rounded "Ask anything" composer with +, mic and the black voice / send button, grey user bubbles, the
// "Creating image" placeholder and the voice-mode orb. Scaled ~2x so it reads on a phone. Text and shapes only:
// no OpenAI logo (the app's own top bar is just the word "ChatGPT").

export const G = {
	bg: '#FFFFFF', text: '#0D0D0D', sub: '#8F8F8F', line: '#E5E5E5', bubble: '#F4F4F4', blue: '#0285FF',
	font: '"Segoe UI", "Helvetica Neue", Arial, sans-serif',
};

const S = 2; // UI scale

export const Icon = {
	plus: (size = 26 * S, col = G.text) => (
		<svg width={size} height={size} viewBox="0 0 24 24"><path d="M12 5 V19 M5 12 H19" stroke={col} strokeWidth={1.9} strokeLinecap="round" /></svg>
	),
	mic: (size = 24 * S, col = G.text) => (
		<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={col} strokeWidth={1.8} strokeLinecap="round">
			<rect x={9} y={3} width={6} height={11} rx={3} /><path d="M5.5 11 a6.5 6.5 0 0 0 13 0 M12 17.5 V21" />
		</svg>
	),
	wave: (size = 22 * S, col = '#fff', t = 0, live = false) => (
		<svg width={size} height={size} viewBox="0 0 24 24">
			{[5, 9.5, 14.5, 19].map((x, i) => {
				const h = live ? 4 + 12 * Math.abs(Math.sin(t * 8 + i * 1.3)) : [6, 12, 9, 5][i];
				return <path key={i} d={`M${x} ${12 - h / 2} V${12 + h / 2}`} stroke={col} strokeWidth={2.4} strokeLinecap="round" />;
			})}
		</svg>
	),
	up: (size = 22 * S, col = '#fff') => (
		<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={col} strokeWidth={2.4} strokeLinecap="round" strokeLinejoin="round">
			<path d="M12 19 V5 M6 11 L12 5 L18 11" />
		</svg>
	),
	chevron: (size = 14 * S, col = G.sub) => (
		<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={col} strokeWidth={2.6} strokeLinecap="round" strokeLinejoin="round">
			<path d="M6 9 L12 15 L18 9" />
		</svg>
	),
	menu: (size = 24 * S, col = G.text) => (
		<svg width={size} height={size} viewBox="0 0 24 24" stroke={col} strokeWidth={1.9} strokeLinecap="round"><path d="M4 9 H20 M4 15 H14" /></svg>
	),
	newchat: (size = 24 * S, col = G.text) => (
		<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={col} strokeWidth={1.8} strokeLinecap="round" strokeLinejoin="round">
			<path d="M12 4 H6 a2 2 0 0 0 -2 2 V18 a2 2 0 0 0 2 2 H18 a2 2 0 0 0 2 -2 V12 M17.5 3.5 L20.5 6.5 L12 15 H9 V12 Z" />
		</svg>
	),
	check: (size = 22 * S) => (
		<svg width={size} height={size} viewBox="0 0 24 24"><circle cx={12} cy={12} r={11} fill={G.blue} stroke="#fff" strokeWidth={2} />
			<path d="M7 12.5 L10.5 16 L17 9" stroke="#fff" strokeWidth={2.4} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>
	),
	camera: (size = 22 * S, col = G.text) => (
		<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={col} strokeWidth={1.8} strokeLinejoin="round">
			<path d="M4 8 H8 L9.5 5.5 H14.5 L16 8 H20 V19 H4 Z" /><circle cx={12} cy={13} r={3.5} /></svg>
	),
	photos: (size = 22 * S, col = G.text) => (
		<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={col} strokeWidth={1.8} strokeLinejoin="round">
			<rect x={3.5} y={4.5} width={17} height={15} rx={2.5} /><circle cx={9} cy={10} r={1.8} /><path d="M4 18 L10 13 L14 16 L17 13.5 L20.5 16.5" /></svg>
	),
	file: (size = 22 * S, col = G.text) => (
		<svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={col} strokeWidth={1.8} strokeLinejoin="round">
			<path d="M6 3.5 H14 L19 8.5 V20.5 H6 Z M14 3.5 V8.5 H19" /></svg>
	),
};

// White app screen with the top bar. `children` fill the area under the bar.
export const Screen: React.FC<{w: number; h: number; children: React.ReactNode; style?: React.CSSProperties; bar?: boolean}> =
	({w, h, children, style, bar = true}) => (
		<div style={{position: 'relative', width: w, height: h, background: G.bg, borderRadius: 44, overflow: 'hidden',
			border: `3px solid ${G.line}`, boxShadow: '0 18px 44px rgba(0,0,0,0.28)', fontFamily: G.font, color: G.text, ...style}}>
			{bar && (
				<div style={{position: 'absolute', left: 0, right: 0, top: 0, height: 78, display: 'flex', alignItems: 'center',
					justifyContent: 'space-between', padding: '0 30px'}}>
					{Icon.menu(46)}
					<div style={{display: 'flex', alignItems: 'center', gap: 6}}>
						<span style={{fontSize: 36, fontWeight: 600, letterSpacing: -0.3}}>ChatGPT</span>
						{Icon.chevron(26)}
					</div>
					{Icon.newchat(44)}
				</div>
			)}
			<div style={{position: 'absolute', left: 0, right: 0, top: bar ? 78 : 0, bottom: 0}}>{children}</div>
		</div>
	);

// Ring that flashes round a button when she presses it.
export const Tap: React.FC<{k: number; size: number}> = ({k, size}) =>
	k <= 0 || k >= 1 ? null : (
		<div style={{position: 'absolute', left: '50%', top: '50%', width: size, height: size, borderRadius: size,
			border: `6px solid ${G.blue}`, transform: `translate(-50%,-50%) scale(${1 + k * 0.9})`, opacity: 1 - k}} />
	);

// The composer: [+] Ask anything ... [mic] [voice or send]. `attach` shows a photo chip inside the box.
export const Composer: React.FC<{
	w: number; text?: string; caret?: boolean; attach?: string; send?: boolean; t?: number;
	ring?: 'plus' | 'voice' | 'send'; tapK?: number; live?: boolean;
}> = ({w, text = '', caret, attach, send, t = 0, ring, tapK = 0, live}) => {
	const btn = 64;
	const ringStyle = (on: boolean): React.CSSProperties => (on ? {boxShadow: `0 0 0 6px ${G.blue}55, 0 0 0 10px ${G.blue}`} : {});
	return (
		<div style={{width: w, borderRadius: 40, background: G.bg, border: `2.5px solid ${G.line}`, boxShadow: '0 4px 16px rgba(0,0,0,0.08)',
			padding: attach ? '16px 18px 14px' : '14px 18px', display: 'flex', flexDirection: 'column', gap: 12, fontFamily: G.font}}>
			{attach && (
				<div style={{position: 'relative', width: 96, height: 96, borderRadius: 18, overflow: 'hidden', border: `2px solid ${G.line}`}}>
					<Img src={attach} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
				</div>
			)}
			<div style={{display: 'flex', alignItems: 'center', gap: 14}}>
				<div style={{position: 'relative', width: btn, height: btn, borderRadius: btn, display: 'flex', alignItems: 'center', justifyContent: 'center',
					border: `2px solid ${G.line}`, ...ringStyle(ring === 'plus')}}>
					{Icon.plus(40)}{ring === 'plus' && <Tap k={tapK} size={btn} />}
				</div>
				<div style={{flex: 1, fontSize: 38, color: text ? G.text : G.sub, whiteSpace: 'nowrap', overflow: 'hidden'}}>
					{text || 'Ask anything'}
					{caret && <span style={{color: G.blue, opacity: Math.floor(t * 2.5) % 2 ? 0 : 1}}>|</span>}
				</div>
				{!send && Icon.mic(42, G.text)}
				<div style={{position: 'relative', width: btn, height: btn, borderRadius: btn, background: '#000', display: 'flex',
					alignItems: 'center', justifyContent: 'center', ...ringStyle(ring === 'voice' || ring === 'send')}}>
					{send ? Icon.up(36) : Icon.wave(38, '#fff', t, live)}
					{(ring === 'voice' || ring === 'send') && <Tap k={tapK} size={btn} />}
				</div>
			</div>
		</div>
	);
};

// Right-aligned grey user message, optionally with a photo above it.
export const UserMsg: React.FC<{text: string; photo?: string; size?: number}> = ({text, photo, size = 34}) => (
	<div style={{display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 8, fontFamily: G.font}}>
		{photo && <Img src={photo} style={{width: 110, height: 110, borderRadius: 20, objectFit: 'cover'}} />}
		<div style={{background: G.bubble, borderRadius: 30, padding: '12px 24px', fontSize: size, color: G.text, maxWidth: 520}}>{text}</div>
	</div>
);

// "Creating image" placeholder that sharpens into the picture as k goes 0 -> 1.
export const MakingImage: React.FC<{k: number; t: number; size: number; children: React.ReactNode}> = ({k, t, size, children}) => {
	const done = k >= 1;
	const shimmer = (t * 0.9) % 1;
	return (
		<div style={{display: 'flex', flexDirection: 'column', gap: 10, fontFamily: G.font}}>
			<div style={{fontSize: 30, fontWeight: 500, color: done ? G.text : 'transparent', backgroundClip: 'text', WebkitBackgroundClip: 'text',
				backgroundImage: done ? 'none' : `linear-gradient(90deg, ${G.sub} ${shimmer * 100 - 30}%, #d0d0d0 ${shimmer * 100}%, ${G.sub} ${shimmer * 100 + 30}%)`}}>
				{done ? 'Image created' : 'Creating image'}
			</div>
			<div style={{position: 'relative', width: size, height: size, borderRadius: 24, overflow: 'hidden', background: '#EDEDED'}}>
				<div style={{position: 'absolute', inset: 0, filter: `blur(${(1 - k) * 22}px)`, opacity: 0.25 + 0.75 * k}}>{children}</div>
				{!done && <div style={{position: 'absolute', left: 0, right: 0, top: `${k * 100}%`, bottom: 0, backdropFilter: 'blur(14px)',
					background: 'rgba(237,237,237,0.55)'}} />}
			</div>
		</div>
	);
};

// Voice mode orb: soft cloudy sphere. Blue by default; `tint` swaps the colour.
export const VoiceOrb: React.FC<{size: number; t: number; tint?: string; k?: number}> = ({size, t, tint = '#64B5FF', k = 1}) => {
	const r = 1 + 0.04 * Math.sin(t * 3.2);
	return (
		<div style={{width: size, height: size, borderRadius: size, transform: `scale(${k * r})`, overflow: 'hidden', position: 'relative',
			background: `radial-gradient(circle at 50% 35%, #ffffff 0%, ${tint} 70%)`, boxShadow: `0 0 40px ${tint}88`}}>
			<div style={{position: 'absolute', inset: '-20%', background: `radial-gradient(circle at ${50 + 20 * Math.sin(t * 1.3)}% ${60 + 15 * Math.cos(t * 1.1)}%, #ffffffcc 0%, transparent 45%)`}} />
			<div style={{position: 'absolute', inset: '-20%', background: `radial-gradient(circle at ${40 + 18 * Math.cos(t * 0.9)}% ${30 + 14 * Math.sin(t * 1.6)}%, ${tint} 0%, transparent 40%)`, opacity: 0.6}} />
		</div>
	);
};
