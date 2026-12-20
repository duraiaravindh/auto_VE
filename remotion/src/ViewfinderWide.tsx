import React from 'react';
import {AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame} from 'remotion';
import {
	AMBER, Bracket, CHAR, CREAM, Chapter, Count, Data, FPS, Focus, Frames, Head, Hook, Kicker, Pull, Tag, Versus, Window, clamp, ease,
	frameSrc, measure, pad, useFonts,
} from './Viewfinder';

// "Viewfinder" in 16:9 (2560x1440) for the YouTube long version of the safety conversation (Arun and Aravindh).
// Same camera language as the Reel: viewfinder corners, amber focus brackets, focus pulls, shutter blades between chapters,
// cream print cards (Playfair Display + IBM Plex Mono). Picture is the 4K take as 3200x1800 frames:
//   layout 'wide'   both people, zoom ~1-1.12, centred on cx/cy
//   layout 'single' one speaker, placed at fx (0.62 = right third) so the graphics panel has the other side
// Overlays are the Reel's components drawn inside a 1080-wide panel on the free side (o.panel 'left' | 'right').
// Scenes: 'chapter' (full card over the first words of a chapter, subs on), 'title', 'broll' (the user's vertical
// AI illustration as a framed print), 'end' (text left, right half kept clear for YouTube's end-screen elements).
const W = 2560;
const H = 1440;

const Corners: React.FC = () => <Bracket x={46} y={46} w={W - 92} h={H - 92} arm={90} c="rgba(255,255,255,0.7)" th={4} />;

const Blades: React.FC<{f: number}> = ({f}) => {
	const k = f < 0 ? interpolate(f, [-4, 0], [0, 1], clamp) : interpolate(f, [0, 6], [1, 0], {...clamp, easing: (x) => x * x});
	const h = (H / 2) * ease(k);
	return (
		<>
			<div style={{position: 'absolute', left: 0, right: 0, top: 0, height: h, background: CHAR, borderBottom: k > 0.05 ? `4px solid ${AMBER}` : undefined}} />
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: h, background: CHAR, borderTop: k > 0.05 ? `4px solid ${AMBER}` : undefined}} />
		</>
	);
};

// ---------- subtitles: plain English at the bottom, black plates, a *key* word underlined in amber ---------------
const SUB = 60;
const SUB_FONT = `700 ${SUB}px Poppins`;
const MAXW = 2050;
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
const wrap = (text: string): string[] => {
	const n = greedy(text, MAXW).length;
	if (n === 1) return [text];
	let lo = 400;
	let hi = MAXW;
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
	const lines = wrap(p.text.replace(/\*([^*]+)\*/g, (_m: string, g: string) => g.split(' ').map((w) => `*${w}*`).join(' ')));
	const lf = frame - p.start * FPS;
	const k = interpolate(lf, [0, 3], [0, 1], clamp);
	const swipe = interpolate(lf, [3, 9], [0, 100], clamp);
	const LH = 84;
	return (
		<div style={{position: 'absolute', left: 0, width: W, top: 1372 - lines.length * LH, textAlign: 'center', opacity: k}}>
			{lines.map((l, i) => (
				<div key={i} style={{height: LH}}>
					<span style={{display: 'inline-block', background: 'rgba(8,8,8,.84)', borderRadius: 12, padding: '5px 22px 7px', fontFamily: 'Poppins', fontWeight: 700, fontSize: SUB, lineHeight: '72px', color: 'white', whiteSpace: 'nowrap'}}>
						{l.split(/(\*[^*]+\*)/).map((part, j) =>
							part.startsWith('*') ? (
								<span key={j} style={{backgroundImage: `linear-gradient(${AMBER}, ${AMBER})`, backgroundRepeat: 'no-repeat', backgroundSize: `${swipe}% 12%`, backgroundPosition: '0 96%', color: '#FFD796'}}>{part.slice(1, -1)}</span>
							) : (
								<React.Fragment key={j}>{part}</React.Fragment>
							),
						)}
					</span>
				</div>
			))}
		</div>
	);
};

// ---------- scenes ----------------------------------------------------------------------------------------------
const ChapterCard: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	const line = interpolate(f, [4, 20], [0, 1], {...clamp, easing: ease});
	return (
		<AbsoluteFill style={{background: CHAR}}>
			<Bracket x={520} y={430} w={1520} h={520} arm={70} c={AMBER} th={5} />
			<div style={{position: 'absolute', left: 620, top: 520}}>
				<Pull t={t} at={s.start}><div style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 44, letterSpacing: 6, color: AMBER}}>CHAPTER {s.n}</div></Pull>
				<Pull t={t} at={s.start + 0.12}><div style={{fontFamily: 'Serif', fontWeight: 900, fontSize: 150, lineHeight: 1.05, color: CREAM, marginTop: 16}}>{s.title}</div></Pull>
				<div style={{height: 5, width: 900 * line, background: AMBER, marginTop: 26}} />
			</div>
		</AbsoluteFill>
	);
};
const Title: React.FC<{s: any; t: number}> = ({s, t}) => (
	<AbsoluteFill style={{background: CHAR}}>
		<Bracket x={300} y={300} w={1960} h={760} arm={90} c={AMBER} th={6} />
		<div style={{position: 'absolute', left: 0, right: 0, top: 400, textAlign: 'center'}}>
			<Pull t={t} at={s.start}><Kicker text={s.kicker ?? 'a conversation on photoshoot safety'} c={AMBER} /></Pull>
			<Pull t={t} at={s.start + 0.2}><div style={{fontFamily: 'Serif', fontWeight: 900, fontSize: 190, lineHeight: 1, color: CREAM, marginTop: 20}}>{s.title}</div></Pull>
			<Pull t={t} at={s.start + 0.5}><div style={{fontFamily: 'Serif', fontStyle: 'italic', fontWeight: 500, fontSize: 78, color: CREAM, opacity: 0.85, marginTop: 24}}>{s.line}</div></Pull>
			<Pull t={t} at={s.start + 0.9}><div style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 40, letterSpacing: 3, color: AMBER, marginTop: 50}}>{s.credit}</div></Pull>
		</div>
	</AbsoluteFill>
);
const Print: React.FC<{s: any; frame: number; clips: Record<string, number>}> = ({s, frame, clips}) => {
	const f = frame - Math.round(s.start * FPS);
	const n = clips[s.clip] ?? 1;
	const span = Math.max(Math.round((s.end - s.start) * FPS), 1);
	const k = ease(f / 10);
	const ph = 1180;
	const pw = (ph * 9) / 16;
	return (
		<AbsoluteFill style={{background: CHAR}}>
			<div style={{position: 'absolute', left: (W - pw) / 2 - 28, top: 60, width: pw + 56, height: ph + 56, background: CREAM, borderRadius: 4, boxShadow: '0 30px 70px rgba(0,0,0,.5)',
				transform: `rotate(${interpolate(f, [0, span], [-1.2, -0.4], clamp)}deg) translateY(${(1 - k) * 30}px)`, opacity: Math.min(1, k * 1.5)}}>
				<div style={{position: 'absolute', left: 28, top: 28, width: pw, height: ph, overflow: 'hidden'}}>
					<Img src={staticFile(`seq/${s.clip}/${pad(Math.max(0, Math.min(f, n - 1)))}.jpg`)}
						style={{width: pw, height: ph, objectFit: 'cover', transform: `scale(${interpolate(f, [0, span], [1, 1.05], clamp)})`, filter: k < 1 ? `blur(${(1 - k) * 10}px)` : undefined}} />
				</div>
			</div>
			{s.label ? (
				<div style={{position: 'absolute', left: (W + pw) / 2 + 70, top: 80, fontFamily: 'Mono', fontWeight: 500, fontSize: 30, letterSpacing: 4, color: CREAM, opacity: 0.7, textTransform: 'uppercase'}}>{s.label}</div>
			) : null}
		</AbsoluteFill>
	);
};
const End: React.FC<{s: any; t: number}> = ({s, t}) => {
	const f = (t - s.start) * FPS;
	return (
		<AbsoluteFill style={{background: CHAR}}>
			<AbsoluteFill style={{transformOrigin: '25% 50%', transform: `scale(${interpolate(f, [0, 400], [1, 1.04], clamp)})`}}>
				<Bracket x={120} y={250} w={1060} h={900} arm={80} c={AMBER} th={6} />
				<div style={{position: 'absolute', left: 200, top: 340, width: 920}}>
					<Pull t={t} at={s.start + 0.1}><Kicker text={s.kicker ?? 'a gentle reminder'} c={AMBER} /></Pull>
					<Pull t={t} at={s.start + 0.35}><div style={{fontFamily: 'Serif', fontWeight: 900, fontSize: 150, lineHeight: 1, color: CREAM}}>{s.title}</div></Pull>
					<Pull t={t} at={s.start + 0.8}><div style={{fontFamily: 'Serif', fontStyle: 'italic', fontWeight: 500, fontSize: 62, lineHeight: 1.25, color: CREAM, opacity: 0.88, marginTop: 30}}>{s.line}</div></Pull>
					<Pull t={t} at={s.start + 1.4}><div style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 40, color: AMBER, marginTop: 60, lineHeight: 1.4}}>{s.share}</div></Pull>
					<Pull t={t} at={s.start + 1.9}>
						<div style={{marginTop: 50}}>
							<span style={{fontFamily: 'Mono', fontWeight: 500, fontSize: 42, letterSpacing: 2, color: CHAR, background: AMBER, padding: '12px 30px', borderRadius: 3}}>Follow {s.handle}</span>
						</div>
					</Pull>
				</div>
				<div style={{position: 'absolute', left: 200, top: 1210, fontFamily: 'Mono', fontWeight: 400, fontSize: 34, letterSpacing: 2, color: 'rgba(244,239,230,.7)', opacity: interpolate(f, [55, 70], [0, 1], clamp)}}>{s.credit}</div>
			</AbsoluteFill>
		</AbsoluteFill>
	);
};

// ---------- overlays inside a 1080-wide panel on the free side -----------------------------------------------------
const Panel: React.FC<{side: string; scale?: number; children: React.ReactNode}> = ({side, scale = 1, children}) => (
	<div style={{position: 'absolute', top: 30, left: side === 'right' ? W - 1080 - 90 : 90, width: 1080, height: 1300, transform: `scale(${1.12 * scale})`, transformOrigin: side === 'right' ? '100% 0%' : '0% 0%'}}>{children}</div>
);

export const ViewfinderWide: React.FC<{data: Data}> = ({data}) => {
	const frame = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const t = frame / FPS;
	const on = (x: any) => frame >= Math.round(x.start * FPS) && frame < Math.round(x.end * FPS);
	const scenes = data.scenes.map((s) => (s.type === 'end' ? {...s, end: data.total} : s));
	const scene = scenes.find(on);
	const overlays = data.overlays.filter(on);

	const shots = data.shots;
	const si = Math.max(0, shots.findIndex((s) => frame >= s.from && frame < s.to));
	const shot = shots[si];
	const local = frame - shot.from;
	const span = Math.max(shot.to - shot.from, 1);
	const zoom = shot.zoomTo ? interpolate(local, [0, span], [shot.zoom, shot.zoomTo], {...clamp, easing: (x) => x * (2 - x)}) : shot.zoom * (1 + (0.02 * local) / span);
	const settle = shot.from && !shot.focus ? interpolate(local, [0, 6], [1.03, 1], {...clamp, easing: ease}) : 1;
	const blur = shot.focus ? interpolate(local, [0, 16], [16, 0], {...clamp, easing: ease}) : 0;
	const src = frameSrc(data.seq, frame, data.face);
	// a 'single' shot puts the face at fx across the frame (Window centres it, so shift the face point to compensate)
	const fx = shot.layout === 'single' ? shot.fx ?? 0.62 : 0.5;
	const picture = (
		<Window src={src} w={W} h={H} cx={shot.cx - (fx - 0.5) * (W / (3200 * (H / 1800) * zoom * settle))} cy={shot.cy} zoom={zoom * settle} fy={shot.fy ?? 0.42} blur={blur} />
	);
	const side = (o: any) => o.panel ?? (shot.layout === 'single' && (shot.fx ?? 0.62) < 0.5 ? 'right' : 'left');
	const sh = shots.find((s) => s.shutter && frame - s.from >= -4 && frame - s.from < 7);

	return (
		<AbsoluteFill style={{background: CHAR, overflow: 'hidden'}}>
			{!scene ? picture : null}
			{scene?.type === 'chapter' ? <ChapterCard s={scene} t={t} /> : null}
			{scene?.type === 'title' ? <Title s={scene} t={t} /> : null}
			{scene?.type === 'broll' ? <Print s={scene} frame={frame} clips={(data as any).clips ?? {}} /> : null}
			{scene?.type === 'end' ? <End s={scene} t={t} /> : null}
			{!scene ? <Corners /> : null}
			{!scene
				? overlays.map((o, i) => {
						if (o.type === 'chapter') return <div key={i} style={{position: 'absolute', left: 0, top: -96, transform: 'scale(1.3)', transformOrigin: '0 0'}}><Chapter o={o} t={t} /></div>;
						if (o.type === 'tag') return <div key={i} style={{position: 'absolute', left: o.x ?? 120, top: 0, transform: 'scale(1.25)', transformOrigin: '0 0'}}><Tag o={{...o, x: 0}} t={t} /></div>;
						const el =
							o.type === 'head' ? <Head o={o} t={t} /> :
							o.type === 'count' ? <Count o={o} t={t} /> :
							o.type === 'focus' ? <Focus o={o} t={t} /> :
							o.type === 'versus' ? <Versus o={o} t={t} /> :
							o.type === 'frames' ? <Frames o={o} t={t} /> :
							o.type === 'hook' ? <Hook o={o} t={t} /> : null;
						return el ? <Panel key={i} side={side(o)} scale={o.scale}>{el}</Panel> : null;
				  })
				: null}
			{!scene || scene.subs ? <Subs data={data} frame={frame} /> : null}
			{sh ? <Blades f={frame - sh.from} /> : null}
		</AbsoluteFill>
	);
};
