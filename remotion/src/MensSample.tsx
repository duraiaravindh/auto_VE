import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, interpolate, spring, staticFile, useCurrentFrame} from 'remotion';
import {Doodle, TornPaper, WordCaption} from './Styles';

// Men's Day sample (11 s). Mixes the three references:
// Video-97320: big word behind the head, scribble ovals with an orange key word and a doodle, torn paper.
// Video-868: one white word at a time, RGB smear whip.  It's just a matter of priority: small white lead line,
// big yellow word at the top right. Everything is drawn in code; nothing is copied from a reference.
const FPS = 30;
const ORANGE = '#FF6A1A';
const YELLOW = '#FFD21F';
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const pad = (n: number) => String(n).padStart(5, '0');
export const MENS_FRAMES = 318;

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

// Order for the hook: the four rules first (they open on frame 0), then the opening line as the reveal.
// Shots in output frames; the three rules punch in further each time, then the whip resets wide.
const SHOTS = [
	{from: 0, to: 57, zoom: 1.0},
	{from: 57, to: 104, zoom: 1.15},
	{from: 104, to: 158, zoom: 1.22},
	{from: 158, to: 220, zoom: 1.0},
	{from: 220, to: MENS_FRAMES, zoom: 1.0},
];
const WHIP = 158; // RGB smear into "anyone"
const TORN = 220; // torn paper into the reveal; cutouts exist from here on
const WORD_IN = 225; // CHILD / HOOD lands on "chinna"

const RULES = [
	{start: 0, end: 1.9, icon: 'fear', lines: [{text: 'Boys', at: 0}, {text: "shouldn't", at: 0.37}, {text: 'be scared', at: 0.99, key: true}]},
	{start: 1.9, end: 3.467, icon: 'tear', lines: [{text: 'Boys', at: 1.93}, {text: "shouldn't", at: 2.19}, {text: 'cry', at: 2.69, key: true}]},
	{start: 3.467, end: 5.267, icon: 'shield', lines: [{text: 'Boys must', at: 3.51}, {text: 'always', at: 4.19}, {text: 'be brave', at: 4.61, key: true}]},
];
const REVEAL_WORDS = [
	{text: 'Since childhood,', start: 7.39, end: 8.77},
	{text: "we've all grown up hearing these words", start: 8.77, end: 10.6},
];

// topic tag for the first seconds, so a viewer knows at once what this is about
const TopicTag: React.FC<{frame: number}> = ({frame}) => {
	const inK = 1; // on screen from frame 0
	const outK = interpolate(frame, [WHIP - 6, WHIP], [1, 0], clamp);
	return (
		<div style={{position: 'absolute', top: 150, left: 0, width: 1080, display: 'flex', justifyContent: 'center', opacity: Math.min(inK, outK), transform: `translateY(${(1 - inK) * -30}px)`}}>
			<div style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 34, letterSpacing: '0.08em', color: 'white', background: 'rgba(15,10,8,.55)', padding: '12px 30px', borderRadius: 40,
				border: `2px solid ${ORANGE}`, boxShadow: '0 6px 18px rgba(0,0,0,.35)'}}>
				INTERNATIONAL MEN'S DAY
			</div>
		</div>
	);
};

const BehindWord: React.FC<{f: number}> = ({f}) => {
	if (f < 4) return null;
	const k = interpolate(f, [4, 13], [0, 1], {...clamp, easing: (x) => 1 - Math.pow(1 - x, 3)});
	// two stacked lines, as big as the width allows; the head only covers the bottom edge of HOOD
	const size = Math.min(fit('CHILD', 'PoppinsBlack', 900, 330, 1000), fit('HOOD', 'PoppinsBlack', 900, 330, 1000));
	const bottom = 760; // bottom of HOOD's capitals; the crown of the head is near 700
	const line = (text: string, top: number) => (
		<div style={{position: 'absolute', left: 0, width: 1080, top, textAlign: 'center', fontFamily: 'PoppinsBlack', fontWeight: 900, fontSize: size, lineHeight: 1, letterSpacing: '-0.03em'}}>
			<span style={{background: `linear-gradient(180deg, #FFE066 0%, #FFB21A 45%, ${ORANGE} 100%)`, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'}}>{text}</span>
		</div>
	);
	const hoodTop = bottom - 0.85 * size;
	return (
		<div style={{position: 'absolute', inset: 0, opacity: k, transformOrigin: '540px 500px', transform: `scale(${1.3 - 0.3 * k})`,
			filter: `blur(${(1 - k) * 18}px) drop-shadow(0 0 3px rgba(60,20,0,.55)) drop-shadow(0 6px 16px rgba(0,0,0,.45))`}}>
			{line('CHILD', hoodTop - 0.82 * size)}
			{line('HOOD', hoodTop)}
		</div>
	);
};

const OvalStack: React.FC<{t: number; rule: (typeof RULES)[number]}> = ({t, rule}) => {
	const y = 1440, ry = 180;
	const key = rule.lines.find((l) => l.key)!;
	return (
		<AbsoluteFill>
			<div style={{position: 'absolute', left: 140, width: 800, top: y - ry, height: ry * 2, display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center'}}>
				{rule.lines.filter((l) => t >= l.at - 0.02).map((l, i) => {
					// the first word is already full size on frame 0, the first thing a viewer sees
					const pop = l.at === 0 ? 1 : spring({frame: (t - l.at) * FPS, fps: FPS, config: {damping: 12, stiffness: 260, mass: 0.5}});
					const size = l.key ? fit(l.text, 'PoppinsBlack', 900, 132, 600) : fit(l.text, 'PoppinsXB', 800, 82, 520);
					return (
						<div key={i} style={{fontFamily: l.key ? 'PoppinsBlack' : 'PoppinsXB', fontWeight: l.key ? 900 : 800, fontSize: size, lineHeight: 0.95, letterSpacing: '-0.02em',
							color: l.key ? ORANGE : 'white', textShadow: '0 3px 8px rgba(0,0,0,.7)', marginTop: i ? -size * 0.06 : 0, transform: `scale(${interpolate(pop, [0, 1], [0.6, 1])})`}}>
							{l.text}
						</div>
					);
				})}
			</div>
			{t >= key.at ? <Doodle name={rule.icon} f={(t - key.at) * FPS} y={1720} scale={0.95} accent={ORANGE} /> : null}
		</AbsoluteFill>
	);
};

const TopPunch: React.FC<{t: number}> = ({t}) => {
	const leadAt = 5.27, wordAt = 5.6;
	if (t < leadAt) return null;
	const lf = (t - leadAt) * FPS, wf = (t - wordAt) * FPS;
	const size = fit('ANYONE!', 'Montserrat', 800, 190, 900);
	const pop = interpolate(wf, [0, 3, 6], [1.18, 0.97, 1], clamp);
	return (
		<div style={{position: 'absolute', right: 56, top: 190, textAlign: 'right'}}>
			<div style={{fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 44, color: 'white', textShadow: '0 2px 6px rgba(0,0,0,.75)', opacity: interpolate(lf, [0, 3], [0, 1], clamp),
				transform: `translateY(${interpolate(lf, [0, 5], [14, 0], clamp)}px)`}}>
				and shouldn't expect help from
			</div>
			{wf >= 0 ? (
				<div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: size, lineHeight: 1.02, color: YELLOW, letterSpacing: '-0.01em', marginTop: -4,
					textShadow: '0 4px 10px rgba(0,0,0,.55), 0 0 30px rgba(0,0,0,.35)', transform: `scale(${pop})`, transformOrigin: 'right center'}}>
					ANYONE!
				</div>
			) : null}
		</div>
	);
};

export const MensSample: React.FC = () => {
	const frame = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = frame / FPS;
	const shot = SHOTS.find((s) => frame >= s.from && frame < s.to) ?? SHOTS[SHOTS.length - 1];
	const local = frame - shot.from;
	const punch = interpolate(local, [0, 5], [1.05, 1], {...clamp, easing: (x) => 1 - Math.pow(1 - x, 3)});
	const creep = 1 + (0.03 * local) / (shot.to - shot.from);
	const settle = interpolate(frame, [0, 7], [1.12, 1], {...clamp, easing: (x) => 1 - Math.pow(1 - x, 3)}); // motion on frame 0
	const zoom = shot.zoom * (shot.from ? punch : settle) * creep;
	// RGB smear whip into "anyone": the picture slides, blurs sideways and splits red from cyan
	const w = Math.max(0, 1 - Math.abs(frame + 0.5 - WHIP) / 4);
	const slide = (frame < WHIP ? -1 : 1) * w * 150;
	const rule = RULES.find((r) => t >= r.start && t < r.end);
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
			<div style={{position: 'absolute', inset: 0, transformOrigin: '540px 900px', transform: `translateX(${slide}px) scale(${zoom})`,
				filter: w > 0 ? `url(#whip) brightness(${1 + 0.2 * w})` : undefined}}>
				<Img src={staticFile(`seq/mens/${pad(frame)}.jpg`)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920}} />
				{frame >= TORN ? (
					<>
						<BehindWord f={frame - WORD_IN + 4} />
						<Img src={staticFile(`seq/mens_cut/${pad(frame)}.png`)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1080}} />
					</>
				) : null}
			</div>
			{frame >= TORN ? <WordCaption t={t} phrases={REVEAL_WORDS} top={1290} lower /> : null}
			{rule ? <OvalStack t={t} rule={rule} /> : null}
			{frame < WHIP ? <TopicTag frame={frame} /> : null}
			{frame >= WHIP && frame < TORN ? <TopPunch t={t} /> : null}
			{frame >= TORN ? <TornPaper f={frame - TORN} seed="mens" /> : null}
		</AbsoluteFill>
	);
};
