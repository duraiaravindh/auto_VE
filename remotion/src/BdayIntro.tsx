import React, {useEffect, useLayoutEffect, useRef, useState} from 'react';
import {AbsoluteFill, Easing, Img, cancelRender, continueRender, delayRender, interpolate, staticFile, useCurrentFrame} from 'remotion';

// "Mass" intros for the HAPPY BIRTHDAY RAJINIKANTH SIR podcast (bday-v1), 2560x1440 @ 30 fps.
// BdayPosterIntro: the user's poster-wall pan cut on the beat -> Thalapathi panel -> blackout -> throne poster + title.
// BdayArunIntro: Arun anna at his desk, speed-ramped into slow motion as he turns; name slam on eye contact.
// Fire is procedural value-noise (no stock overlay); embers are orange and sit near the fire only (no white
// sparkles: the user called those "snow"). Footage is shown as filmed (HDR converted to BT.709 at extraction).
// Sound is made separately by stories/bday-v1/make_audio.py on the same frame numbers.

const W = 2560;
const H = 1440;
const ease = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const pad5 = (n: number) => String(n).padStart(5, '0');

const fonts: [string, string, FontFaceDescriptors?][] = [
	['Anton', 'fonts/Anton-Regular.ttf'],
	['Cinzel', 'fonts/Cinzel-Variable.ttf', {weight: '400 900'}],
	['Montserrat', 'fonts/Montserrat-ExtraBold.ttf', {weight: '800'}],
];
export const useFonts = () => {
	const [handle] = useState(() => delayRender('fonts'));
	const [ready, setReady] = useState(false);
	useEffect(() => {
		Promise.all(fonts.map(([family, file, o]) => new FontFace(family, `url(${staticFile(file)})`, o).load().then((f) => document.fonts.add(f))))
			.then(() => document.fonts.load('700 100px "Nirmala UI"', 'தலைவர்'))
			.then(() => setReady(true))
			.catch((e) => cancelRender(e));
	}, []);
	useEffect(() => {
		if (ready) continueRender(handle);
	}, [ready, handle]);
	return ready;
};

// ---------- noise, fire, embers ----------
export const hash = (i: number, j: number) => {
	const h = Math.sin(i * 127.1 + j * 311.7) * 43758.5453;
	return h - Math.floor(h);
};
const vnoise = (x: number, y: number) => {
	const i = Math.floor(x), j = Math.floor(y);
	const fx = x - i, fy = y - j;
	const u = fx * fx * (3 - 2 * fx), v = fy * fy * (3 - 2 * fy);
	const a = hash(i, j), b = hash(i + 1, j), c = hash(i, j + 1), d = hash(i + 1, j + 1);
	return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
};
const fbm = (x: number, y: number) => {
	let s = 0, a = 0.5, f = 1;
	for (let o = 0; o < 4; o++) {
		s += a * vnoise(x * f, y * f);
		f *= 2.03;
		a *= 0.5;
	}
	return s / 0.9375;
};

type FireProps = {t: number; w: number; h: number; height: number; power: number; mask?: (u: number) => number; style?: React.CSSProperties; cols?: number};
export const Fire: React.FC<FireProps> = ({t, w, h, height, power, mask, style, cols = 9}) => {
	const ref = useRef<HTMLCanvasElement>(null);
	useLayoutEffect(() => {
		const c = ref.current;
		if (!c) return;
		const ctx = c.getContext('2d') as CanvasRenderingContext2D;
		const img = ctx.createImageData(w, h);
		const s = w / cols;
		for (let y = 0; y < h; y++) {
			const v = y / (h - 1);
			const base0 = Math.min(1, Math.max(0, (v - (1 - height)) / height));
			for (let x = 0; x < w; x++) {
				const k = (y * w + x) * 4;
				const base = base0 * (mask ? mask(x / (w - 1)) : 1);
				if (base <= 0) {
					img.data[k + 3] = 0;
					continue;
				}
				const nx = x / s, ny = y / s + t * 2.4;
				const nv = 0.65 * fbm(nx, ny) + 0.35 * fbm(nx * 2.1 + 5, ny * 2.1 + t * 1.5);
				const heat = Math.min(1, Math.max(0, base * 1.35 * power - (1 - nv) * 0.95));
				img.data[k] = Math.min(255, heat * 3 * 255);
				img.data[k + 1] = Math.min(255, Math.max(0, heat * 3 - 1) * 0.85 * 255);
				img.data[k + 2] = Math.min(255, Math.max(0, heat * 3 - 2.1) * 255);
				img.data[k + 3] = Math.min(255, heat * 2.4 * 255);
			}
		}
		ctx.putImageData(img, 0, 0);
	});
	return <canvas ref={ref} width={w} height={h} style={{position: 'absolute', width: '100%', height: '100%', filter: 'blur(3px)', ...style}} />;
};

export const Embers: React.FC<{t: number; n: number; x0: number; x1: number; top: number; seed?: number; opacity?: number}> = ({t, n, x0, x1, top, seed = 1, opacity = 1}) => (
	<>
		{Array.from({length: n}, (_, i) => {
			const r1 = hash(i, seed), r2 = hash(i + 7, seed * 3), r3 = hash(i + 13, seed * 5), r4 = hash(i + 29, seed * 7);
			const speed = 0.18 + 0.3 * r2;
			const life = (t * speed + r3) % 1;
			const y = H + 20 - life * (H + 20 - top);
			const x = x0 + r1 * (x1 - x0) + Math.sin(t * (1.5 + r4) + i) * 30 * life;
			const size = 3 + r4 * 6;
			return (
				<div key={i} style={{position: 'absolute', left: x, top: y, width: size, height: size, borderRadius: size,
					background: `hsl(${22 + r2 * 20}, 100%, ${58 + r1 * 12}%)`, boxShadow: `0 0 ${10 + size * 2}px ${size / 2}px rgba(255,110,0,.75)`,
					opacity: Math.sin(life * Math.PI) * opacity}} />
			);
		})}
	</>
);

// ---------- gold metallic text ----------
export const GOLD = 'linear-gradient(180deg,#fff8dc 0%,#ffe08a 20%,#f4b833 44%,#a8620a 57%,#f3c955 76%,#fff2bf 100%)';
export const Gold: React.FC<{text: string; font: string; weight?: number; size: number; spacing?: number; sweep?: number; depth?: number; glow?: number; stroke?: number}> = ({text, font, weight = 400, size, spacing = 0, sweep = -1, depth = 0.035, glow = 0.55, stroke = 0.03}) => {
	const d = Math.max(2, Math.round(size * depth));
	const common: React.CSSProperties = {font: `${weight} ${size}px ${font}`, letterSpacing: spacing, whiteSpace: 'nowrap', lineHeight: 1.05, display: 'inline-block'};
	const sw = sweep >= 0 ? `linear-gradient(105deg, rgba(255,255,255,0) ${sweep - 9}%, rgba(255,255,255,.95) ${sweep}%, rgba(255,255,255,0) ${sweep + 9}%), ` : '';
	return (
		<div style={{position: 'relative', display: 'inline-block'}}>
			<div style={{...common, color: '#1c0b00', WebkitTextStroke: `${Math.round(size * stroke)}px #1c0b00`,
				textShadow: `0 ${d}px 0 #6b3c00, 0 ${2 * d}px 0 #3d2200, 0 ${3 * d}px ${d}px rgba(0,0,0,.6), 0 0 ${size * 0.4}px rgba(255,110,0,${glow})`}}>{text}</div>
			<div style={{...common, position: 'absolute', left: 0, top: 0, backgroundImage: `${sw}${GOLD}`, WebkitBackgroundClip: 'text', backgroundClip: 'text', color: 'transparent'}}>{text}</div>
		</div>
	);
};

export const measure = (text: string, font: string, spacing = 0) => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = font;
	return ctx.measureText(text).width + spacing * text.length;
};

export const shake = (f: number, hits: [number, number][]) => {
	let x = 0, y = 0, r = 0;
	for (const [h, a] of hits) {
		const d = f - h;
		if (d < 0 || d > 16) continue;
		const k = a * Math.exp(-d * 0.28);
		x += (hash(d, h) - 0.5) * 2 * 38 * k;
		y += (hash(d + 3, h) - 0.5) * 2 * 30 * k;
		r += (hash(d + 9, h) - 0.5) * 2 * 0.7 * k;
	}
	return `translate(${x}px, ${y}px) rotate(${r}deg)`;
};

export const Flash: React.FC<{f: number; at: number; len?: number; peak?: number; color?: string}> = ({f, at, len = 7, peak = 1, color = '#fff'}) => {
	const o = interpolate(f, [at, at + len], [peak, 0], clamp);
	return f >= at && o > 0 ? <AbsoluteFill style={{background: color, opacity: o}} /> : null;
};

// a black slanted plate that wipes in, with gold edge lines
export const Plate: React.FC<{w: number; h: number; k: number; children?: React.ReactNode; fire?: number; t?: number}> = ({w, h, k, children, fire = 0, t = 0}) => (
	<div style={{position: 'relative', width: w, height: h}}>
		<div style={{position: 'absolute', inset: 0, transform: `skewX(-12deg) scaleX(${k})`, transformOrigin: 'left center', background: 'rgba(8,4,2,.92)',
			borderTop: '5px solid #e8a92c', borderBottom: '5px solid #e8a92c', boxShadow: '0 20px 60px rgba(0,0,0,.55)', overflow: 'hidden'}}>
			{fire > 0 ? <Fire t={t} w={180} h={70} height={0.75} power={fire} cols={7} style={{mixBlendMode: 'screen', opacity: 0.95}} /> : null}
		</div>
		<div style={{position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center'}}>{children}</div>
	</div>
);

const Footage: React.FC<{src: string; zoom: number; ox: number; oy: number; tx?: number; blur?: number; filter?: string}> = ({src, zoom, ox, oy, tx = 0, blur = 0, filter = ''}) => (
	<AbsoluteFill style={{overflow: 'hidden'}}>
		<Img src={src} style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transformOrigin: `${ox}px ${oy}px`,
			transform: `translateX(${tx}px) scale(${zoom})`, filter: `${blur > 0 ? `blur(${blur}px) ` : ''}${filter}`}} />
	</AbsoluteFill>
);

// =================== POSTER INTRO (450 frames) ===================
const SHOTS = [100, 190, 250, 400, 430, 510, 560, 600, 700, 760, 820, 870]; // poster-wall frames (1-based) each 15-frame cut starts at
const WORDS = ['ONE NAME', 'ONE STYLE', 'ONE SUPERSTAR'];
const posterFrame = (n: number) => staticFile(`seq/bday_posters/${pad5(Math.max(1, Math.min(930, Math.round(n))))}.jpg`);

export const BdayPosterIntro: React.FC = () => {
	const f = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = f / 30;
	const hits: [number, number][] = [[60, 1], [120, 0.7], [180, 0.8], [240, 0.8], [294, 1.3], [330, 0.9], [345, 0.8], [420, 0.9]];
	const shk = shake(f, hits);
	const out = interpolate(f, [436, 450], [1, 0], clamp);

	let scene: React.ReactNode = null;
	if (f < 60) {
		// DECEMBER 12 on black, fire rising from the floor
		const sp = interpolate(f, [8, 60], [70, 26], {...clamp, easing: ease});
		scene = (
			<AbsoluteFill style={{background: '#000'}}>
				<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 700, opacity: interpolate(f, [0, 50], [0.2, 0.9], clamp)}}>
					<Fire t={t} w={256} h={70} height={0.9} power={interpolate(f, [0, 60], [0.55, 0.85], clamp)} style={{mixBlendMode: 'screen'}} />
				</div>
				<Embers t={t} n={22} x0={200} x1={2360} top={500} seed={2} opacity={0.8} />
				<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', transform: `scale(${interpolate(f, [0, 60], [1, 1.07], clamp)})`}}>
					<div style={{opacity: interpolate(f, [8, 22], [0, 1], clamp), marginTop: -60}}>
						<Gold text="DECEMBER 12" font="Cinzel" weight={700} size={170} spacing={sp} sweep={interpolate(f, [26, 58], [-10, 115], clamp)} />
					</div>
					<div style={{font: '800 46px Montserrat', letterSpacing: 18, color: '#f3d9a4', marginTop: 34, opacity: interpolate(f, [28, 40], [0, 1], clamp),
						transform: `translateY(${interpolate(f, [28, 40], [20, 0], {...clamp, easing: ease})}px)`}}>THE DAY OF THE ONE AND ONLY</div>
				</AbsoluteFill>
			</AbsoluteFill>
		);
	} else if (f < 240) {
		// poster wall, cut on every beat, word slam every bar
		const k = Math.floor((f - 60) / 15), l = (f - 60) % 15, dir = k % 2 ? -1 : 1;
		const zoom = interpolate(l, [0, 14], [1.2, 1.07], {...clamp, easing: ease});
		const wi = Math.floor((f - 60) / 60), wl = (f - 60) % 60;
		const word = WORDS[wi];
		const size = 230;
		const tw = measure(word, `${size}px Anton`, 6);
		const pk = interpolate(wl, [0, 6, 52, 59], [0, 1, 1, 0], {...clamp, easing: ease});
		scene = (
			<AbsoluteFill style={{background: '#000'}}>
				<Footage src={posterFrame(SHOTS[k] + 2 * l)} zoom={zoom} ox={1280 + dir * 300} oy={720} tx={l < 4 ? dir * (4 - l) * 70 : 0} blur={l < 3 ? (3 - l) * 5 : 0} filter="contrast(1.06) saturate(1.08)" />
				<Flash f={f} at={60 + 15 * k} len={5} peak={k % 4 === 0 ? 0.9 : 0.45} color={k % 4 === 0 ? '#fff' : '#ffd9a0'} />
				<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 520, opacity: 0.85}}>
					<Fire t={t} w={256} h={52} height={0.8} power={0.7} style={{mixBlendMode: 'screen'}} />
				</div>
				<AbsoluteFill style={{alignItems: 'center', justifyContent: 'center', opacity: wl > 52 ? pk : 1}}>
					<div style={{transform: `scale(${interpolate(wl, [52, 59], [1, 0.92], clamp)})`}}>
						<Plate w={tw + 220} h={330} k={pk} fire={0.9} t={t}>
							<div style={{transform: `scale(${interpolate(wl, [0, 7], [1.55, 1], {...clamp, easing: ease})})`, filter: `blur(${interpolate(wl, [0, 4], [8, 0], clamp)}px)`,
								opacity: interpolate(wl, [0, 3], [0, 1], clamp), marginTop: 14}}>
								<Gold text={word} font="Anton" size={size} spacing={6} sweep={interpolate(wl, [10, 40], [-10, 115], clamp)} />
							</div>
						</Plate>
					</div>
				</AbsoluteFill>
			</AbsoluteFill>
		);
	} else if (f < 285) {
		// THALAPATHI panel right, THALAIVAR left, everything accelerating into the blackout
		const l = f - 240;
		const pw = 953, ph = 1325;
		const push = interpolate(l, [0, 6, 44], [1.18, 1, 1.1], {...clamp, easing: ease});
		scene = (
			<AbsoluteFill style={{background: '#050201'}}>
				<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 760}}>
					<Fire t={t} w={256} h={76} height={0.85} power={interpolate(l, [0, 44], [0.8, 1.05], clamp)} mask={(u) => Math.max(0, 1 - u * 1.4)} style={{mixBlendMode: 'screen'}} />
				</div>
				<Embers t={t} n={26} x0={80} x1={1400} top={300} seed={4} />
				<div style={{position: 'absolute', left: 2560 - pw - 150, top: (H - ph) / 2, width: pw, height: ph, transform: `scale(${push})`, transformOrigin: '50% 30%',
					filter: `blur(${interpolate(l, [0, 4], [6, 0], clamp)}px)`, boxShadow: '0 0 0 5px #e8a92c, 0 0 90px rgba(255,120,0,.55)', overflow: 'hidden'}}>
					<Img src={staticFile('bday/thalapathi.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover'}} />
				</div>
				<div style={{position: 'absolute', left: 120, width: 1230, top: 380, textAlign: 'center'}}>
					<div style={{font: '800 50px Montserrat', letterSpacing: 16, color: '#f3d9a4', opacity: interpolate(l, [3, 10], [0, 1], clamp),
						transform: `translateX(${interpolate(l, [3, 12], [-60, 0], {...clamp, easing: ease})}px)`}}>THE ONE AND ONLY</div>
					<div style={{marginTop: 30, transform: `scale(${interpolate(l, [8, 14], [1.7, 1], {...clamp, easing: ease})})`, opacity: interpolate(l, [8, 11], [0, 1], clamp),
						filter: `blur(${interpolate(l, [8, 12], [8, 0], clamp)}px)`}}>
						<Gold text="தலைவர்" font='"Nirmala UI"' weight={700} size={250} sweep={interpolate(l, [16, 40], [-10, 115], clamp)} depth={0.03} />
					</div>
				</div>
				<Flash f={f} at={240} len={6} peak={0.85} />
				<AbsoluteFill style={{background: '#fff', opacity: interpolate(l, [40, 44], [0, 0.85], clamp)}} />
			</AbsoluteFill>
		);
	} else if (f < 294) {
		scene = <AbsoluteFill style={{background: '#000'}} />;
	} else {
		// THRONE reveal + title
		const l = f - 294;
		const pw = 1231, ph = 1354, px = 110;
		const enter = interpolate(l, [0, 8], [1.22, 1], {...clamp, easing: ease});
		const push = interpolate(l, [8, 156], [1, 1.05], clamp);
		const rx = 1400, rw = 1100; // title column
		const rajSize = Math.min(250, ((rw - 120) / measure('RAJINIKANTH', '100px Anton', 0)) * 100);
		const slam = (at: number) => ({
			transform: `scale(${interpolate(f, [at, at + 6], [2.1, 1], {...clamp, easing: ease})})`,
			filter: `blur(${interpolate(f, [at, at + 4], [10, 0], clamp)}px)`,
			opacity: interpolate(f, [at, at + 2], [0, 1], clamp),
		});
		const hb = 'HAPPY BIRTHDAY';
		const pulse = interpolate(f, [420, 424, 436], [1, 1.025, 1], clamp);
		scene = (
			<AbsoluteFill style={{background: '#040100', transform: `scale(${pulse})`}}>
				<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 900}}>
					<Fire t={t} w={256} h={90} height={0.9} power={interpolate(f, [294, 330, 420], [0.75, 1.0, 1.08], clamp)}
						mask={(u) => Math.min(1, Math.max(0.25, (u - 0.38) * 3))} style={{mixBlendMode: 'screen'}} />
				</div>
				<Embers t={t} n={40} x0={1300} x1={2540} top={150} seed={6} />
				<Embers t={t} n={12} x0={0} x1={1400} top={700} seed={9} opacity={0.7} />
				<div style={{position: 'absolute', left: px, top: (H - ph) / 2, width: pw, height: ph, transform: `scale(${enter * push})`, transformOrigin: '45% 25%',
					filter: `blur(${interpolate(l, [0, 5], [9, 0], clamp)}px)`, boxShadow: '0 0 0 6px #e8a92c, 0 0 120px rgba(255,120,0,.6)', overflow: 'hidden'}}>
					<Img src={staticFile('bday/throne.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 0%'}} />
					<div style={{position: 'absolute', inset: 0, background: `linear-gradient(110deg, rgba(255,255,255,0) ${interpolate(l, [6, 40], [-20, 120], clamp) - 12}%, rgba(255,240,200,.45) ${interpolate(l, [6, 40], [-20, 120], clamp)}%, rgba(255,255,255,0) ${interpolate(l, [6, 40], [-20, 120], clamp) + 12}%)`}} />
				</div>
				<div style={{position: 'absolute', left: rx, width: rw, top: 300, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
					<div style={{display: 'flex'}}>
						{hb.split('').map((ch, i) => {
							const at = 306 + i * 1.6;
							return (
								<div key={i} style={{opacity: interpolate(f, [at, at + 4], [0, 1], clamp), transform: `translateY(${interpolate(f, [at, at + 6], [-40, 0], {...clamp, easing: ease})}px)`,
									filter: `blur(${interpolate(f, [at, at + 4], [6, 0], clamp)}px)`, width: ch === ' ' ? 40 : undefined}}>
									{ch === ' ' ? null : <Gold text={ch} font="Cinzel" weight={800} size={104} sweep={interpolate(f, [340, 372], [-40, 160], clamp) - i * 8} depth={0.03} />}
								</div>
							);
						})}
					</div>
					<div style={{marginTop: 18, ...slam(330)}}>
						<Gold text="RAJINIKANTH" font="Anton" size={rajSize} sweep={interpolate(f, [350, 390], [-10, 115], clamp)} glow={0.8} />
					</div>
					<div style={{marginTop: -6, ...slam(345)}}>
						<Gold text="SIR" font="Anton" size={230} spacing={18} sweep={interpolate(f, [365, 400], [-10, 115], clamp)} glow={0.9} />
					</div>
					<div style={{marginTop: 26, height: 5, width: interpolate(f, [362, 376], [0, 760], {...clamp, easing: ease}), background: 'linear-gradient(90deg, rgba(232,169,44,0), #ffd56a, rgba(232,169,44,0))'}} />
					<div style={{marginTop: 26, font: '800 46px Montserrat', letterSpacing: 16, color: '#fff2cf', textShadow: '0 4px 18px rgba(0,0,0,.9)',
						opacity: interpolate(f, [368, 380], [0, 1], clamp), transform: `translateY(${interpolate(f, [368, 382], [24, 0], {...clamp, easing: ease})}px)`}}>OUR FIRST EVER PODCAST</div>
				</div>
				<Flash f={f} at={294} len={9} peak={1} />
				<Flash f={f} at={330} len={5} peak={0.5} color="#ffcf80" />
				<Flash f={f} at={345} len={5} peak={0.45} color="#ffcf80" />
				<Flash f={f} at={420} len={7} peak={0.55} color="#ffb060" />
			</AbsoluteFill>
		);
	}
	return (
		<AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
			<AbsoluteFill style={{transform: shk}}>{scene}</AbsoluteFill>
			<AbsoluteFill style={{background: '#000', opacity: 1 - out}} />
		</AbsoluteFill>
	);
};

// =================== ARUN INTRO (256 frames) ===================
const ARUN_LAST = 363; // 0-based index of the last interpolated frame (90 fps = 3x the 30 fps take)
const arunFrame = (s: number) => staticFile(`seq/bday_arun/${pad5(Math.max(0, Math.min(ARUN_LAST, Math.round(s))) + 1)}.jpg`);
const arunSrc = (f: number) => {
	if (f < 84) return (f - 24) * 3; // real time
	if (f < 96) {
		const x = f - 84;
		return 180 + 3 * x - (x * x) / 12; // ramp 3x -> 1x
	}
	return 204 + (f - 96); // one third speed (slow motion)
};

export const BdayArunIntro: React.FC = () => {
	const f = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = f / 30;
	const shk = shake(f, [[24, 0.4], [138, 1.3], [243, 0.6]]);
	const out = interpolate(f, [244, 256], [1, 0], clamp);
	let scene: React.ReactNode;
	if (f < 24) {
		scene = (
			<AbsoluteFill style={{background: '#000', alignItems: 'center', justifyContent: 'center'}}>
				<Embers t={t} n={14} x0={600} x1={1960} top={600} seed={3} opacity={0.7} />
				<div style={{opacity: interpolate(f, [2, 10, 18, 23], [0, 1, 1, 0], clamp), transform: `scale(${interpolate(f, [0, 24], [0.94, 1.04], clamp)})`}}>
					<Gold text="OUR FIRST GUEST" font="Cinzel" weight={800} size={120} spacing={24} sweep={interpolate(f, [4, 22], [-10, 115], clamp)} />
				</div>
			</AbsoluteFill>
		);
	} else {
		const zoom = f < 84 ? interpolate(f, [24, 84], [1.03, 1.07], clamp)
			: f < 138 ? interpolate(f, [84, 138], [1.07, 1.18], {...clamp, easing: Easing.in(Easing.quad)})
			: interpolate(f, [138, 141, 147, 256], [1.18, 1.235, 1.2, 1.24], {...clamp, easing: ease});
		const l = f - 138;
		const nameSize = 330;
		const nw = measure('ARUN', `${nameSize}px Anton`, 16);
		const pk = interpolate(l, [0, 5], [0, 1], {...clamp, easing: ease});
		scene = (
			<AbsoluteFill style={{background: '#000'}}>
				<Footage src={arunFrame(arunSrc(f))} zoom={zoom} ox={880} oy={420} />
				{f >= 138 ? (
					<>
						<Embers t={t} n={18} x0={1250} x1={2300} top={250} seed={8} opacity={0.9} />
						<div style={{position: 'absolute', left: 1330, top: 330}}>
							<div style={{font: '800 46px Montserrat', letterSpacing: 14, color: '#fff', textAlign: 'center', marginBottom: 18, textShadow: '0 3px 12px rgba(0,0,0,.6)',
								opacity: interpolate(l, [6, 14], [0, 1], clamp), transform: `translateY(${interpolate(l, [6, 16], [20, 0], {...clamp, easing: ease})}px)`}}>
								<span style={{background: 'rgba(8,4,2,.9)', padding: '10px 26px', borderLeft: '6px solid #e8a92c'}}>OUR FIRST GUEST</span>
							</div>
							<Plate w={nw + 200} h={360} k={pk} fire={interpolate(l, [0, 20], [1.15, 0.9], clamp)} t={t}>
								<div style={{transform: `scale(${interpolate(l, [0, 7], [2.2, 1], {...clamp, easing: ease})})`, filter: `blur(${interpolate(l, [0, 4], [10, 0], clamp)}px)`,
									opacity: interpolate(l, [0, 2], [0, 1], clamp), marginTop: 18}}>
									<Gold text="ARUN" font="Anton" size={nameSize} spacing={16} sweep={interpolate(l, [12, 46], [-10, 115], clamp)} glow={0.85} />
								</div>
							</Plate>
							<div style={{margin: '22px auto 0', height: 5, width: interpolate(l, [10, 24], [0, nw + 120], {...clamp, easing: ease}),
								background: 'linear-gradient(90deg, rgba(232,169,44,0), #ffd56a, rgba(232,169,44,0))'}} />
						</div>
					</>
				) : null}
				<Flash f={f} at={24} len={6} peak={0.7} />
				<Flash f={f} at={138} len={8} peak={1} />
				<Flash f={f} at={243} len={6} peak={0.4} color="#ffb060" />
			</AbsoluteFill>
		);
	}
	return (
		<AbsoluteFill style={{background: '#000', overflow: 'hidden'}}>
			<AbsoluteFill style={{transform: shk}}>{scene}</AbsoluteFill>
			<AbsoluteFill style={{background: '#000', opacity: 1 - out}} />
		</AbsoluteFill>
	);
};
