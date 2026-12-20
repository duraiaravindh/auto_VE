import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, staticFile} from 'remotion';
import {Embers, Fire, Gold, measure, useFonts} from './BdayIntro';

// YouTube thumbnail (render as a still at 2560x1440, export 1280x720) for HAPPY BIRTHDAY RAJINIKANTH SIR.
// The user's throne poster in the centre with a fire glow, Durai (host) left and Arun (guest) right cut out from the
// take (thumb_people.png, U2-Net human mask), "WHY RAJINI?" in gold across the bottom. No emojis. The bottom-right
// corner (YouTube's time stamp) holds no text.

const W = 2560;
const H = 1440;
const PW = 3300; // thumb_people.png size
const PH = 1660;

// one person from the cut-out: source box [x0, x1) of thumb_people.png, drawn at scale s with its left edge at x
const Person: React.FC<{x0: number; x1: number; x: number; top: number; s: number}> = ({x0, x1, x, top, s}) => (
	<div style={{position: 'absolute', left: x, top, width: (x1 - x0) * s, height: PH * s, overflow: 'hidden',
		filter: 'drop-shadow(0 0 26px rgba(255,120,0,.65)) drop-shadow(0 18px 30px rgba(0,0,0,.6))'}}>
		<Img src={staticFile('bday/thumb_people.png')} style={{position: 'absolute', left: -x0 * s, top: 0, width: PW * s, height: PH * s,
			filter: 'contrast(1.08) saturate(1.15) brightness(1.04)'}} />
	</div>
);

export const BdayThumb: React.FC = () => {
	const ready = useFonts();
	if (!ready) return null;
	const size = Math.min(300, (1500 / measure('WHY RAJINI?', '100px Anton', 6)) * 100);
	const s = 0.84;
	return (
		<AbsoluteFill style={{background: 'radial-gradient(60% 75% at 50% 40%, #6a1d04 0%, #2a0b02 45%, #070201 80%)', overflow: 'hidden'}}>
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 700}}>
				<Fire t={3.3} w={256} h={80} height={0.85} power={1.0} style={{mixBlendMode: 'screen'}} />
			</div>
			<Embers t={2.1} n={34} x0={600} x1={1960} top={200} seed={5} />
			{/* the throne poster, centre */}
			<div style={{position: 'absolute', left: 860, top: 70, width: 840, height: 924, transform: 'rotate(-2deg)', overflow: 'hidden',
				boxShadow: '0 0 0 8px #e8a92c, 0 0 140px 20px rgba(255,120,0,.7)'}}>
				<Img src={staticFile('bday/throne.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 0%', filter: 'contrast(1.06) saturate(1.1)'}} />
			</div>
			{/* Durai (host) left, Arun (guest) right */}
			<Person x0={0} x1={1500} x={-250} top={250} s={s} />
			<Person x0={1720} x1={3300} x={1600} top={240} s={s} />
			{/* top chip */}
			<div style={{position: 'absolute', left: 0, right: 0, top: 26, display: 'flex', justifyContent: 'center'}}>
				<div style={{background: 'rgba(8,4,2,.9)', border: '4px solid #e8a92c', padding: '8px 30px 6px', font: '800 52px Montserrat', letterSpacing: 10, color: '#fff'}}>
					OUR FIRST PODCAST
				</div>
			</div>
			{/* the question */}
			<div style={{position: 'absolute', left: 0, right: 0, top: 1040, display: 'flex', justifyContent: 'center', transform: 'rotate(-2deg)'}}>
				<Gold text="WHY RAJINI?" font="Anton" size={size} spacing={6} glow={0.9} depth={0.04} stroke={0.05} />
			</div>
		</AbsoluteFill>
	);
};

// ---------- other designs (same still size). B: Arun big + question. C: bright, both laughing. D: poster-led. ----------
const Cut: React.FC<{src: string; w: number; h: number; x: number; top: number; s: number; glow?: string}> = ({src, w, h, x, top, s, glow = 'rgba(255,120,0,.6)'}) => (
	<Img src={staticFile(src)} style={{position: 'absolute', left: x, top, width: w * s, height: h * s,
		filter: `contrast(1.08) saturate(1.15) brightness(1.04) drop-shadow(0 0 24px ${glow}) drop-shadow(0 16px 28px rgba(0,0,0,.55))`}} />
);
const Chip: React.FC<{text: string; size?: number; bg?: string; color?: string; border?: string}> = ({text, size = 52, bg = 'rgba(8,4,2,.92)', color = '#fff', border = '#e8a92c'}) => (
	<div style={{display: 'inline-block', background: bg, border: `4px solid ${border}`, padding: '8px 28px 6px', font: `800 ${size}px Montserrat`, letterSpacing: size * 0.16, color}}>{text}</div>
);

export const BdayThumbB: React.FC = () => {
	if (!useFonts()) return null;
	const s1 = 330;
	return (
		<AbsoluteFill style={{background: 'radial-gradient(70% 80% at 70% 45%, #7a2405 0%, #2c0b02 50%, #060201 85%)', overflow: 'hidden'}}>
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 620}}>
				<Fire t={5.1} w={256} h={80} height={0.8} power={0.9} style={{mixBlendMode: 'screen'}} />
			</div>
			<Embers t={4.2} n={30} x0={100} x1={2400} top={300} seed={9} />
			<Cut src="bday/thumb_arun.png" w={1750} h={1910} x={1020} top={30} s={1.06} />
			<div style={{position: 'absolute', left: 90, top: 70}}><Chip text="OUR FIRST PODCAST" size={46} /></div>
			<div style={{position: 'absolute', left: 70, top: 170, transform: 'rotate(-3deg)', transformOrigin: 'left top'}}>
				<Gold text="WHY" font="Anton" size={s1} spacing={4} glow={0.9} depth={0.04} stroke={0.05} />
				<div style={{marginTop: -30}}><Gold text="RAJINI?" font="Anton" size={s1} spacing={4} glow={0.9} depth={0.04} stroke={0.05} /></div>
			</div>
			<div style={{position: 'absolute', left: 90, top: 960}}>
				<div style={{display: 'inline-block', background: '#ffcf3f', color: '#150800', font: '800 74px Montserrat', padding: '10px 30px 6px', transform: 'skewX(-10deg)', boxShadow: '0 14px 40px rgba(0,0,0,.6)'}}>
					A LIFELONG FAN ANSWERS
				</div>
			</div>
		</AbsoluteFill>
	);
};

export const BdayThumbC: React.FC = () => {
	if (!useFonts()) return null;
	const stroke: React.CSSProperties = {WebkitTextStroke: '14px #120700', paintOrder: 'stroke fill', textShadow: '0 12px 0 #120700, 0 18px 30px rgba(0,0,0,.5)'};
	return (
		<AbsoluteFill style={{background: 'radial-gradient(circle at 50% 62%, #fff3b0 0%, #ffc531 30%, #ff8a00 70%, #d95400 100%)', overflow: 'hidden'}}>
			<AbsoluteFill style={{background: 'repeating-conic-gradient(from 0deg at 50% 62%, rgba(255,255,255,.22) 0deg 7deg, rgba(255,255,255,0) 7deg 15deg)'}} />
			<div style={{position: 'absolute', left: 1080, top: 520, width: 400, height: 440, transform: 'rotate(-4deg)', overflow: 'hidden', boxShadow: '0 0 0 8px #fff, 0 0 0 14px #120700, 0 24px 50px rgba(0,0,0,.45)'}}>
				<Img src={staticFile('bday/throne.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 0%'}} />
			</div>
			<Cut src="bday/thumb_laugh.png" w={3840} h={1960} x={60} top={300} s={0.64} glow="rgba(255,255,255,.35)" />
			<div style={{position: 'absolute', left: 0, right: 0, top: 30, textAlign: 'center', transform: 'rotate(-2deg)'}}>
				<div style={{font: '400 150px Anton', color: '#fff', letterSpacing: 4, lineHeight: 1.05, ...stroke}}>WHY DO WE LOVE</div>
				<div style={{font: '400 210px Anton', color: '#ffe23a', letterSpacing: 6, lineHeight: 1.0, ...stroke}}>RAJINI SO MUCH?</div>
			</div>
		</AbsoluteFill>
	);
};

export const BdayThumbD: React.FC = () => {
	if (!useFonts()) return null;
	return (
		<AbsoluteFill style={{background: '#080302', overflow: 'hidden'}}>
			<div style={{position: 'absolute', left: 1020, top: 0, width: 1540, height: H, overflow: 'hidden'}}>
				<Img src={staticFile('bday/throne.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 12%', filter: 'contrast(1.06) saturate(1.12)'}} />
				<div style={{position: 'absolute', inset: 0, background: 'linear-gradient(90deg, #080302 0%, rgba(8,3,2,.85) 12%, rgba(8,3,2,0) 34%)'}} />
			</div>
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 520}}>
				<Fire t={7.7} w={256} h={80} height={0.7} power={0.85} style={{mixBlendMode: 'screen'}} />
			</div>
			<Embers t={6.3} n={22} x0={0} x1={1300} top={500} seed={13} />
			<div style={{position: 'absolute', left: 80, top: 90}}>
				<div style={{font: '800 92px Montserrat', color: '#fff', letterSpacing: 18, textShadow: '0 6px 20px rgba(0,0,0,.8)'}}>HAPPY BIRTHDAY</div>
				<div style={{marginTop: -10}}><Gold text="THALAIVA" font="Anton" size={300} spacing={6} glow={0.95} depth={0.04} stroke={0.05} /></div>
			</div>
			<Person x0={0} x1={3300} x={-30} top={640} s={0.5} />
			<div style={{position: 'absolute', left: 100, top: 1300}}><Chip text="OUR FIRST PODCAST FT. ARUN" size={44} /></div>
		</AbsoluteFill>
	);
};

// ---------- round 3: E poster-filled letters, F theatre marquee, G pop-art comic ----------
const EXTRA: [string, string][] = [['Bangers', 'fonts/Bangers-Regular.ttf'], ['AlfaSlab', 'fonts/AlfaSlabOne-Regular.ttf']];
const useExtra = () => {
	const [h] = useState(() => delayRender('extra fonts'));
	const [ok, setOk] = useState(false);
	useEffect(() => {
		Promise.all(EXTRA.map(([f, u]) => new FontFace(f, `url(${staticFile(u)})`).load().then((x) => document.fonts.add(x)))).then(() => setOk(true)).catch((e) => cancelRender(e));
	}, []);
	useEffect(() => { if (ok) continueRender(h); }, [ok, h]);
	return ok;
};

export const BdayThumbE: React.FC = () => {
	const a = useFonts(), b = useExtra();
	if (!a || !b) return null;
	const size = (2460 / measure('RAJINI', '100px Anton', 0)) * 100;
	const word: React.CSSProperties = {font: `400 ${size}px Anton`, lineHeight: 1, whiteSpace: 'nowrap'};
	return (
		<AbsoluteFill style={{background: 'radial-gradient(80% 90% at 50% 30%, #4a1203 0%, #170501 60%, #050100 100%)', overflow: 'hidden'}}>
			<div style={{position: 'absolute', left: 0, right: 0, top: -10, textAlign: 'center'}}>
				<div style={{position: 'relative', display: 'inline-block'}}>
					<div style={{...word, color: 'transparent', WebkitTextStroke: '22px #e8a92c', filter: 'drop-shadow(0 0 40px rgba(255,130,0,.8))'}}>RAJINI</div>
					<div style={{...word, position: 'absolute', left: 0, top: 0, color: 'transparent', backgroundImage: `url(${staticFile('bday/throne.jpg')})`,
						backgroundSize: '100% auto', backgroundPosition: '50% 8%', WebkitBackgroundClip: 'text', backgroundClip: 'text', filter: 'contrast(1.15) saturate(1.2) brightness(1.1)'}}>RAJINI</div>
				</div>
			</div>
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 560}}>
				<Fire t={9.4} w={256} h={80} height={0.7} power={0.85} style={{mixBlendMode: 'screen'}} />
			</div>
			<Person x0={0} x1={3300} x={190} top={560} s={0.66} />
			<div style={{position: 'absolute', left: 0, right: 0, top: 1240, display: 'flex', justifyContent: 'center'}}>
				<div style={{background: '#ffcf3f', color: '#150800', font: '400 118px Anton', letterSpacing: 6, padding: '4px 44px 0', transform: 'skewX(-10deg) rotate(-1.5deg)', boxShadow: '0 16px 50px rgba(0,0,0,.65)'}}>
					WHY DO WE LOVE HIM?
				</div>
			</div>
		</AbsoluteFill>
	);
};

const Bulbs: React.FC<{w: number; h: number; gap: number}> = ({w, h, gap}) => {
	const pts: [number, number][] = [];
	for (let x = gap / 2; x < w; x += gap) pts.push([x, 0], [x, h]);
	for (let y = gap / 2 + gap; y < h - gap / 2; y += gap) pts.push([0, y], [w, y]);
	return <>{pts.map(([x, y], i) => (
		<div key={i} style={{position: 'absolute', left: x - 13, top: y - 13, width: 26, height: 26, borderRadius: 13,
			background: 'radial-gradient(circle at 40% 35%, #fffbe6 0%, #ffd45a 45%, #e88a00 100%)', boxShadow: '0 0 22px 8px rgba(255,190,60,.75)'}} />
	))}</>;
};

export const BdayThumbF: React.FC = () => {
	const a = useFonts(), b = useExtra();
	if (!a || !b) return null;
	const MW = 1900, MH = 640;
	return (
		<AbsoluteFill style={{background: 'radial-gradient(90% 70% at 50% 100%, #5a0d14 0%, #22050a 45%, #08020a 100%)', overflow: 'hidden'}}>
			{[[-10, 18], [2570, -18]].map(([x, r], i) => (
				<div key={i} style={{position: 'absolute', left: x - 260, top: -200, width: 520, height: 1900, transformOrigin: '50% 100%', transform: `rotate(${r}deg)`,
					background: 'linear-gradient(0deg, rgba(255,240,200,0) 0%, rgba(255,235,190,.28) 60%, rgba(255,240,200,.05) 100%)', filter: 'blur(18px)', clipPath: 'polygon(42% 100%, 58% 100%, 100% 0, 0 0)'}} />
			))}
			<div style={{position: 'absolute', left: (W - MW) / 2, top: 40, width: MW, height: MH}}>
				<div style={{position: 'absolute', inset: 0, background: 'linear-gradient(180deg,#1a0a04,#0a0402)', border: '10px solid #c98a1c', borderRadius: 26, boxShadow: '0 0 0 6px #5a3500, 0 30px 80px rgba(0,0,0,.7), inset 0 0 80px rgba(255,150,0,.25)'}} />
				<Bulbs w={MW} h={MH} gap={95} />
				<div style={{position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center'}}>
					<div style={{font: '800 64px Montserrat', letterSpacing: 16, color: '#ffcf3f', marginBottom: 6}}>FIRST DAY FIRST SHOW</div>
					<div style={{font: '400 250px AlfaSlab', color: '#fff', lineHeight: 1, letterSpacing: 4, textShadow: '0 0 14px #fff, 0 0 40px #ff4d2e, 0 0 90px #ff2a00'}}>RAJINI</div>
					<div style={{font: '800 58px Montserrat', letterSpacing: 12, color: '#fff', marginTop: 14}}>OUR FIRST PODCAST</div>
				</div>
			</div>
			<Cut src="bday/thumb_laugh.png" w={3840} h={1960} x={-200} top={560} s={0.78} glow="rgba(255,180,80,.45)" />
		</AbsoluteFill>
	);
};

export const BdayThumbG: React.FC = () => {
	const a = useFonts(), b = useExtra();
	if (!a || !b) return null;
	const ink = '#111';
	return (
		<AbsoluteFill style={{background: '#ffd21f', overflow: 'hidden'}}>
			<AbsoluteFill style={{backgroundImage: 'radial-gradient(circle, #ff5a1f 0 9px, transparent 10px)', backgroundSize: '34px 34px', opacity: 0.55,
				WebkitMaskImage: 'radial-gradient(70% 90% at 75% 50%, rgba(0,0,0,0) 30%, #000 85%)'}} />
			<AbsoluteFill style={{background: 'repeating-conic-gradient(from 0deg at 72% 55%, rgba(255,255,255,.35) 0deg 5deg, rgba(255,255,255,0) 5deg 12deg)'}} />
			{/* comic panel with the poster, top right */}
			<div style={{position: 'absolute', left: 2060, top: 50, width: 430, height: 473, transform: 'rotate(5deg)', border: `12px solid ${ink}`, background: '#fff', padding: 10, boxShadow: '14px 14px 0 #111'}}>
				<Img src={staticFile('bday/throne.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 0%'}} />
			</div>
			{/* Durai (host) left and Arun (guest) right, same scale so the two read as equals */}
			<div style={{position: 'absolute', left: -70, top: 400, filter: 'drop-shadow(6px 0 0 #111) drop-shadow(-6px 0 0 #111) drop-shadow(0 6px 0 #111) drop-shadow(0 -6px 0 #111) drop-shadow(18px 18px 0 rgba(0,0,0,.85))'}}>
				<div style={{width: (1480 - 100) * 0.92, height: 1660 * 0.92, overflow: 'hidden', position: 'relative'}}>
					<Img src={staticFile('bday/thumb_people.png')} style={{position: 'absolute', left: -100 * 0.92, top: 0, width: 3300 * 0.92, height: 1660 * 0.92, filter: 'contrast(1.1) saturate(1.18) brightness(1.04)'}} />
				</div>
			</div>
			<div style={{position: 'absolute', left: 1298, top: 300, filter: 'drop-shadow(6px 0 0 #111) drop-shadow(-6px 0 0 #111) drop-shadow(0 6px 0 #111) drop-shadow(0 -6px 0 #111) drop-shadow(18px 18px 0 rgba(0,0,0,.85))'}}>
				<Img src={staticFile('bday/thumb_arun.png')} style={{width: 1750 * 0.92, height: 1910 * 0.92, filter: 'contrast(1.12) saturate(1.2)'}} />
			</div>
			{/* speech bubble with Arun's own line from the episode */}
			<div style={{position: 'absolute', left: 60, top: 40, width: 1240}}>
				<div style={{position: 'relative', background: '#fff', border: `12px solid ${ink}`, borderRadius: '50%', padding: '56px 80px 64px', textAlign: 'center', boxShadow: '14px 14px 0 #111'}}>
					<div style={{font: '400 118px Bangers', letterSpacing: 4, color: ink, lineHeight: 0.95}}>THAT NAME CARRIES<br /><span style={{color: '#e3261b', fontSize: 150}}>SO MUCH POWER!</span></div>
				</div>
			</div>
			{/* the page and the occasion */}
			<div style={{position: 'absolute', left: 1370, top: 60, transform: 'rotate(4deg)', display: 'flex', flexDirection: 'column', alignItems: 'center', filter: 'drop-shadow(12px 12px 0 #111)'}}>
				<div style={{background: '#111', color: '#ffd21f', font: '400 78px Bangers', letterSpacing: 5, padding: '6px 30px 0', border: '8px solid #111'}}>OUR FIRST PODCAST</div>
				<div style={{background: '#e3261b', color: '#fff', font: '400 104px Bangers', letterSpacing: 6, padding: '4px 34px 0', border: `10px solid ${ink}`, marginTop: -4}}>VIBE WITH DEE</div>
			</div>
			<svg width={W} height={H} style={{position: 'absolute', left: 0, top: 0}}>
				<polygon points="930,430 1120,390 1790,915" fill="#fff" />
				<polyline points="930,455 1790,915 1120,412" fill="none" stroke="#111" strokeWidth={12} strokeLinejoin="round" />
			</svg>
			<div style={{position: 'absolute', left: 0, right: 0, top: 1290, display: 'flex', justifyContent: 'center', transform: 'rotate(-2deg)'}}>
				<div style={{display: 'inline-block', background: '#e3261b', border: `10px solid ${ink}`, color: '#fff', font: '400 96px Bangers', letterSpacing: 6, padding: '2px 34px 0', boxShadow: '12px 12px 0 #111'}}>
					HAPPY BIRTHDAY THALAIVA
				</div>
			</div>
		</AbsoluteFill>
	);
};
