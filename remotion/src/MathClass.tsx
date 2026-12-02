import React, {useEffect, useState} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, spring, staticFile, useCurrentFrame} from 'remotion';

// Maths class Reel (stories/addition-v1): a transparent 1080x1920 overlay laid over the cut take by FFmpeg.
// A notebook-paper board at the top (the ceiling area, clear of her face) builds each sum as she explains it:
// number boxes, tally lines drawn one by one, the strike-out, counting, the answer dropping into its box.
// English subtitles sit on black plates just under the board. Every time comes from addition_gfx.json
// (stories/addition-v1/build.py), already mapped to the cut timeline, so picture, words and graphics share a clock.
// Text-only stickers; no emojis or drawn faces.

const FPS = 30;
const NAVY = '#1E2A4A';
const CORAL = '#FF5A5F';
const GREEN = '#14A86E';
const YELLOW = '#FFD23F';
const PAPER = '#FFF9EC';
const BOARD = {x: 40, y: 60, w: 1000, h: 548};
const ROW_Y = [168, 304];
const ANS_Y = 452;
const COL_X = 236;
const BOX = 112;
const LINE_X0 = 380;
const LINE_DX = 58;
const SUB_TOP = 640;

type Cue = {t: number; kind: string; [k: string]: any};
type Sub = {a: number; b: number; text: string; style: string};
export type MathData = {frames: number; fps: number; subs: Sub[]; gfx: Cue[]; cuts: number[]};

const useFonts = () => {
	const [handle] = useState(() => delayRender('fonts'));
	useEffect(() => {
		Promise.all([
			new FontFace('Baloo', `url(${staticFile('fonts/Baloo2-Variable.ttf')})`, {weight: '400 800'}),
			new FontFace('PoppinsB', `url(${staticFile('fonts/Poppins-Bold.ttf')})`, {weight: '700'}),
			new FontFace('PoppinsX', `url(${staticFile('fonts/Poppins-ExtraBold.ttf')})`, {weight: '800'}),
		].map((f) => f.load().then((x) => document.fonts.add(x))))
			.then(() => continueRender(handle))
			.catch((e) => cancelRender(e));
	}, [handle]);
};

const clamp = (x: number) => Math.max(0, Math.min(1, x));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

// ------------------------------------------------------------------ scenes from cues
type Board = {
	type: 'board'; mode: 'sub' | 'add'; from: number; to: number;
	boxes: {t: number; value: string; fixT?: number; fixValue?: string}[];
	lines: {t: number; n: number; gap: number}[];
	pulses: {row: number; t: number}[];
	slotT?: number; arrowT?: number; strike?: {t: number; index: number}; pulseLine?: {t: number; index: number};
	count?: {t: number; n: number; gap: number}; flashT?: number; answer?: {t: number; value: string};
	eq?: {t: number; text: string}; hmmT?: number; mergeT?: number;
};
type Title = {type: 'title'; from: number; to: number; topics: string[]; pulses: {which: string; t: number}[]};
type Recap = {type: 'recap'; from: number; to: number; rows: {which: string; t: number; textT?: number}[]; okayT?: number};
type End = {type: 'end'; from: number; to: number; byeT?: number};
type Scene = Board | Title | Recap | End;

const parse = (gfx: Cue[]): Scene[] => {
	const out: Scene[] = [];
	let cur: any = null;
	for (const c of gfx) {
		switch (c.kind) {
			case 'title_on': cur = {type: 'title', from: c.t, to: 1e9, topics: c.topics ?? ['sub', 'add'], pulses: []}; out.push(cur); break;
			case 'title_pulse': cur.pulses.push({which: c.which, t: c.t}); break;
			case 'title_off': cur.to = c.t; break;
			case 'board': cur = {type: 'board', mode: c.mode, from: c.t, to: 1e9, boxes: [], lines: [], pulses: []}; out.push(cur); break;
			case 'box': cur.boxes[c.row] = {t: c.t, value: c.value}; break;
			case 'fix': cur.boxes[c.row].fixT = c.t; cur.boxes[c.row].fixValue = c.value; break;
			case 'answer_slot': cur.slotT = c.t; break;
			case 'pulse': cur.pulses.push({row: c.row, t: c.t}); break;
			case 'lines': cur.lines[c.row] = {t: c.t, n: c.n, gap: c.gap}; break;
			case 'arrow': cur.arrowT = c.t; break;
			case 'strike': cur.strike = {t: c.t, index: c.index}; break;
			case 'pulse_line': cur.pulseLine = {t: c.t, index: c.index}; break;
			case 'count': cur.count = {t: c.t, n: c.n, gap: c.gap}; break;
			case 'header_flash': cur.flashT = c.t; break;
			case 'answer': cur.answer = {t: c.t, value: c.value}; break;
			case 'equation': cur.eq = {t: c.t, text: c.text}; break;
			case 'hmm': cur.hmmT = c.t; break;
			case 'merge': cur.mergeT = c.t; break;
			case 'board_off': cur.to = c.t; break;
			case 'recap': cur = {type: 'recap', from: c.t, to: 1e9, rows: []}; out.push(cur); break;
			case 'recap_row': cur.rows.push({which: c.which, t: c.t}); break;
			case 'recap_text': cur.rows.find((r: any) => r.which === c.which).textT = c.t; break;
			case 'okay': cur.okayT = c.t; break;
			case 'recap_off': cur.to = c.t; break;
			case 'next': cur = {type: 'end', from: c.t, to: 1e9}; out.push(cur); break;
			case 'bye': cur.byeT = c.t; break;
		}
	}
	return out;
};

// ------------------------------------------------------------------ timing helpers bound to the frame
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

// enter by dropping in, leave by lifting out over the last 0.25 s before the cut
const panelMotion = (c: Clock, from: number, to: number) => {
	const inK = c.sp(from, 14, 140);
	const outK = c.ease(to - 0.25, 0.25);
	return {transform: `translateY(${(1 - inK) * -680 - outK * 120}px)`, opacity: 1 - outK};
};

const paper: React.CSSProperties = {
	position: 'absolute', left: BOARD.x, top: BOARD.y, width: BOARD.w, height: BOARD.h, borderRadius: 30,
	background: `linear-gradient(90deg, transparent 74px, #F3A9A9 74px, #F3A9A9 78px, transparent 78px),
		repeating-linear-gradient(180deg, transparent 0px, transparent 43px, #CFE0F0 43px, #CFE0F0 45px), ${PAPER}`,
	boxShadow: '0 16px 44px rgba(0,0,0,0.28)', border: `5px solid ${NAVY}`, overflow: 'hidden',
};

const Sticker: React.FC<{x: number; y: number; text: string; bg: string; color?: string; size?: number; tilt?: number; k: number; out?: number}> =
	({x, y, text, bg, color = '#fff', size = 44, tilt = -6, k, out = 0}) => (
		<div style={{position: 'absolute', left: x, top: y, transform: `translate(-50%,-50%) rotate(${tilt}deg) scale(${k * (1 - out)})`,
			background: bg, color, fontFamily: 'Baloo', fontWeight: 800, fontSize: size, padding: '6px 26px 2px', borderRadius: 18,
			border: `4px solid ${NAVY}`, boxShadow: `5px 6px 0 ${NAVY}`, whiteSpace: 'nowrap', letterSpacing: 1}}>{text}</div>
	);

const Badge: React.FC<{sign: string; color: string; size: number}> = ({sign, color, size}) => (
	<div style={{width: size, height: size, borderRadius: size, background: color, color: '#fff', border: `4px solid ${NAVY}`,
		display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Baloo', fontWeight: 800, fontSize: size * 0.82,
		lineHeight: 1, paddingTop: size * 0.08, boxSizing: 'border-box'}}>{sign}</div>
);

// ------------------------------------------------------------------ title (the hook)
const TitleCard: React.FC<{s: Title; c: Clock}> = ({s, c}) => {
	const chip = (which: string, label: string, sign: string, color: string, y: number, delay: number, size = 1) => {
		const k = c.sp(s.from + delay, 12, 160);
		const b = Math.max(...s.pulses.filter((p) => p.which === which).map((p) => c.bump(p.t, 0.5)), 0);
		return (
			<div style={{position: 'absolute', left: 540, top: y, transform: `translate(-50%,-50%) scale(${size * k * (1 + 0.12 * b)}) rotate(${which === 'sub' ? -2 : 2}deg)`,
				display: 'flex', alignItems: 'center', gap: 22, background: '#fff', border: `6px solid ${NAVY}`, borderRadius: 30,
				padding: '14px 40px 10px 18px', boxShadow: `8px 9px 0 ${NAVY}`}}>
				<Badge sign={sign} color={color} size={104} />
				<span style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 104, color, lineHeight: 1, paddingTop: 10,
					WebkitTextStroke: `3px ${NAVY}`}}>{label}</span>
			</div>
		);
	};
	const kick = c.sp(s.from + 0.1, 12, 160);
	return (
		<div style={{position: 'absolute', inset: 0, ...panelMotion(c, s.from, s.to)}}>
			<div style={{position: 'absolute', left: 540, top: 118, transform: `translate(-50%,-50%) scale(${kick}) rotate(-3deg)`,
				background: YELLOW, color: NAVY, fontFamily: 'Baloo', fontWeight: 800, fontSize: 54, padding: '6px 34px 0',
				borderRadius: 16, border: `5px solid ${NAVY}`, boxShadow: `6px 7px 0 ${NAVY}`, whiteSpace: 'nowrap'}}>TODAY'S MATHS CLASS</div>
			{s.topics.length === 2 ? (
				<>
					{chip('sub', 'SUBTRACTION', '−', CORAL, 292, 0.35)}
					{chip('add', 'ADDITION', '+', GREEN, 472, 0.6)}
				</>
			) : s.topics[0] === 'sub' ? chip('sub', 'SUBTRACTION', '−', CORAL, 350, 0.35, 1.04) : chip('add', 'ADDITION', '+', GREEN, 350, 0.35, 1.3)}
		</div>
	);
};

// ------------------------------------------------------------------ the board
const NumBox: React.FC<{x: number; y: number; value: string; k: number; pulse: number; fill?: string; dashed?: boolean; color: string}> =
	({x, y, value, k, pulse, fill = '#fff', dashed, color}) => (
		<div style={{position: 'absolute', left: x - BOX / 2, top: y - BOX / 2, width: BOX, height: BOX, borderRadius: 20,
			border: `6px ${dashed ? 'dashed' : 'solid'} ${NAVY}`, background: fill, boxSizing: 'border-box',
			transform: `scale(${k * (1 + 0.18 * pulse)})`, boxShadow: pulse > 0 ? `0 0 ${36 * pulse}px ${YELLOW}` : `4px 5px 0 ${NAVY}`,
			display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: 'Baloo', fontWeight: 800,
			fontSize: value.length > 1 ? 70 : 86, color, lineHeight: 1, paddingTop: 10}}>{value}</div>
	);

const BoardCard: React.FC<{s: Board; c: Clock}> = ({s, c}) => {
	const sub = s.mode === 'sub';
	const col = sub ? CORAL : GREEN;
	const flash = c.bump(s.flashT, 0.6);
	const pulseOf = (row: number) => Math.max(0, ...s.pulses.filter((p) => p.row === row).map((p) => c.bump(p.t, 0.5)));
	const n0 = s.lines[0]?.n ?? 0;
	const merge = c.sp(s.mergeT, 16, 120);

	// tally lines: [{x, y, drawn, row, i}]
	const lines: {x: number; y: number; k: number; row: number; i: number}[] = [];
	s.lines.forEach((L, row) => {
		if (!L) return;
		for (let i = 0; i < L.n; i++) {
			let x = LINE_X0 + i * LINE_DX;
			let y = ROW_Y[row];
			if (row === 1 && s.mergeT !== undefined) {
				x = lerp(x, LINE_X0 + (n0 + i) * LINE_DX, merge);
				y = lerp(y, ROW_Y[0], merge);
			}
			lines.push({x, y, k: c.ease(L.t + i * L.gap, 0.16), row, i});
		}
	});
	// the order lines are counted in: subtraction skips the struck line; addition counts the merged row
	const counted = lines.filter((l) => !(s.strike && l.row === 0 && l.i === s.strike.index));
	const countAt = (j: number) => (s.count ? s.count.t + j * s.count.gap : undefined);

	const box1 = s.boxes[1];
	const fixing = box1?.fixT !== undefined && c.t >= box1.fixT;
	const swap = box1?.fixT !== undefined ? c.sp(box1.fixT + 0.3, 10, 180) : 0;
	const scribble = c.ease(box1?.fixT, 0.25);

	const strikeLine = s.strike ? lines.find((l) => l.row === 0 && l.i === s.strike!.index) : undefined;
	const strikeK = c.ease(s.strike?.t, 0.22);
	const arrowK = c.ease(s.arrowT, 0.4);
	const arrowOut = s.strike ? c.ease(s.strike.t + 0.9, 0.3) : 0;

	return (
		<div style={{position: 'absolute', inset: 0, ...panelMotion(c, s.from, s.to)}}>
			<div style={paper}>
				{/* header */}
				<div style={{position: 'absolute', left: 104, top: 20, display: 'flex', alignItems: 'center', gap: 16,
					transform: `scale(${1 + 0.12 * flash})`, transformOrigin: 'left center'}}>
					<Badge sign={sub ? '−' : '+'} color={col} size={70} />
					<span style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 64, color: flash > 0.1 ? col : NAVY, lineHeight: 1, paddingTop: 8}}>
						{sub ? 'SUBTRACTION' : 'ADDITION'}
					</span>
				</div>
				{/* boxes, operator, underline, answer */}
				{s.boxes[0] && <NumBox x={COL_X} y={ROW_Y[0]} value={s.boxes[0].value} k={c.sp(s.boxes[0].t)} pulse={pulseOf(0)} color={NAVY} />}
				{box1 && (
					<>
						<div style={{position: 'absolute', left: 96, top: ROW_Y[1] - 58, fontFamily: 'Baloo', fontWeight: 800, fontSize: 96,
							color: col, lineHeight: 1, transform: `scale(${c.sp(box1.t)})`}}>{sub ? '−' : '+'}</div>
						<NumBox x={COL_X} y={ROW_Y[1]} value={fixing && swap > 0.5 ? box1.fixValue! : box1.value}
							k={c.sp(box1.t)} pulse={pulseOf(1) + (fixing ? c.bump(box1.fixT! + 0.3, 0.5) : 0)} color={NAVY} />
						{fixing && swap < 0.5 && (
							<svg style={{position: 'absolute', left: COL_X - 60, top: ROW_Y[1] - 60}} width={120} height={120}>
								<path d="M18 22 L102 98 M102 22 L18 98" stroke={CORAL} strokeWidth={12} strokeLinecap="round" fill="none"
									strokeDasharray={240} strokeDashoffset={240 * (1 - scribble)} />
							</svg>
						)}
					</>
				)}
				{s.slotT !== undefined && (
					<>
						<div style={{position: 'absolute', left: 96, top: 378, height: 7, borderRadius: 4, background: NAVY,
							width: 236 * c.ease(s.slotT, 0.3)}} />
						<NumBox x={COL_X} y={ANS_Y} value={c.seen(s.answer?.t) ? s.answer!.value : ''}
							k={c.sp(s.slotT, 14, 160)} pulse={c.bump(s.answer?.t, 0.6)} dashed={!c.seen(s.answer?.t)}
							fill={c.seen(s.answer?.t) ? '#FFE993' : 'rgba(255,255,255,0.6)'} color={col} />
					</>
				)}
				{/* tally lines */}
				{lines.map((l, j) => {
					const struck = s.strike && l.row === 0 && l.i === s.strike.index;
					const dim = struck ? 1 - 0.6 * c.ease(s.strike!.t + 0.15, 0.2) : 1;
					const cj = counted.indexOf(l);
					const isCounted = cj >= 0 && c.seen(countAt(cj));
					const pl = struck && s.pulseLine ? c.bump(s.pulseLine.t, 0.5) : 0;
					return (
						<div key={j} style={{position: 'absolute', left: l.x - 8, top: l.y - 52, width: 16, height: 104, borderRadius: 8,
							background: isCounted ? col : '#2B3A67', opacity: dim, transformOrigin: 'top center',
							transform: `scaleY(${l.k}) rotate(${(j % 3) - 1}deg) scale(${1 + 0.2 * pl})`}} />
					);
				})}
				{/* strike-out */}
				{strikeLine && c.seen(s.strike!.t) && (
					<svg style={{position: 'absolute', left: strikeLine.x - 50, top: strikeLine.y - 60}} width={100} height={120}>
						<path d="M8 104 L92 16" stroke={CORAL} strokeWidth={13} strokeLinecap="round" fill="none"
							strokeDasharray={130} strokeDashoffset={130 * (1 - strikeK)} />
					</svg>
				)}
				{/* arrow from the 1 to the line it takes away */}
				{strikeLine && s.arrowT !== undefined && c.seen(s.arrowT) && arrowOut < 1 && (
					<svg style={{position: 'absolute', left: 0, top: 0, opacity: 1 - arrowOut}} width={BOARD.w} height={BOARD.h}>
						<path d={`M ${COL_X + 66} ${ROW_Y[1] + 10} Q ${strikeLine.x - 40} ${ROW_Y[1] + 60} ${strikeLine.x} ${ROW_Y[0] + 74}`}
							stroke={YELLOW} strokeWidth={22} strokeLinecap="round" fill="none" pathLength={1} strokeDasharray={1}
							strokeDashoffset={1 - arrowK} />
						<path d={`M ${COL_X + 66} ${ROW_Y[1] + 10} Q ${strikeLine.x - 40} ${ROW_Y[1] + 60} ${strikeLine.x} ${ROW_Y[0] + 74}`}
							stroke={NAVY} strokeWidth={9} strokeLinecap="round" fill="none" pathLength={1} strokeDasharray={1}
							strokeDashoffset={1 - arrowK} />
						{arrowK >= 1 && (
							<path d={`M ${strikeLine.x - 22} ${ROW_Y[0] + 92} L ${strikeLine.x} ${ROW_Y[0] + 66} L ${strikeLine.x + 20} ${ROW_Y[0] + 96}`}
								stroke={NAVY} strokeWidth={9} strokeLinecap="round" strokeLinejoin="round" fill="none" />
						)}
					</svg>
				)}
				{/* counting numbers under the lines */}
				{s.count && counted.slice(0, s.count.n).map((l, j) => {
					const k = c.sp(countAt(j), 10, 200);
					if (k <= 0) return null;
					return (
						<div key={`n${j}`} style={{position: 'absolute', left: l.x - 24, top: ROW_Y[0] + 58, width: 48, height: 48, borderRadius: 48,
							background: col, color: '#fff', border: `3px solid ${NAVY}`, transform: `scale(${k})`, display: 'flex',
							alignItems: 'center', justifyContent: 'center', fontFamily: 'Baloo', fontWeight: 800, fontSize: 34, lineHeight: 1,
							paddingTop: 5, boxSizing: 'border-box'}}>{j + 1}</div>
					);
				})}
				{/* the finished sum */}
				{s.eq && c.seen(s.eq.t) && (
					<div style={{position: 'absolute', left: 720, top: ANS_Y, transform: `translate(-50%,-50%) scale(${c.sp(s.eq.t, 10, 170)}) rotate(-3deg)`,
						background: NAVY, color: '#fff', fontFamily: 'Baloo', fontWeight: 800, fontSize: 84, padding: '6px 40px 0',
						borderRadius: 24, boxShadow: `6px 7px 0 ${col}`, whiteSpace: 'nowrap', lineHeight: 1.1}}>
						{s.eq.text.split('=')[0]}= <span style={{color: YELLOW}}>{s.eq.text.split('=')[1].trim()}</span>
					</div>
				)}
			</div>
			{/* stickers above the paper */}
			{box1?.fixT !== undefined && c.t < box1.fixT + 1.8 && (
				<Sticker x={BOARD.x + 470} y={BOARD.y + ROW_Y[1]} text="OOPS! 2" bg={CORAL} k={c.sp(box1.fixT, 9, 200)}
					out={c.ease(box1.fixT + 1.55, 0.25)} tilt={-7} size={52} />
			)}
			{s.hmmT !== undefined && c.t < s.hmmT + 1.7 && (
				<Sticker x={BOARD.x + 820} y={BOARD.y + 70} text="HMM..." bg={YELLOW} color={NAVY} k={c.sp(s.hmmT, 9, 200)}
					out={c.ease(s.hmmT + 1.45, 0.25)} tilt={6} />
			)}
		</div>
	);
};

// ------------------------------------------------------------------ recap and goodbye
const RecapCard: React.FC<{s: Recap; c: Clock}> = ({s, c}) => {
	const one = s.rows.length === 1;
	const row = (i: number, sign: string, color: string, word: string, rest: string, key: string) => {
		const r = s.rows[i];
		const k = c.sp(r.t, 12, 170);
		const tk = c.sp(r.textT, 13, 160);
		const y = one ? 175 : 150 + i * 190;
		return (
			<div key={i} style={{position: 'absolute', left: 104, top: y, transform: one ? 'scale(1.18)' : undefined, transformOrigin: 'left top'}}>
				<div style={{display: 'flex', alignItems: 'center', gap: 18, transform: `scale(${k})`, transformOrigin: 'left center'}}>
					<Badge sign={sign} color={color} size={82} />
					<span style={{fontFamily: 'Baloo', fontWeight: 800, fontSize: 80, color, lineHeight: 1, paddingTop: 10, WebkitTextStroke: `2px ${NAVY}`}}>{word}</span>
				</div>
				<div style={{marginTop: one ? 14 : 6, marginLeft: one ? 8 : 100, fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 42, color: NAVY,
					opacity: tk, transform: `translateX(${(1 - tk) * -30}px)`}}>
					{rest} <span style={{background: YELLOW, padding: '0 12px', borderRadius: 8}}>{key}</span>
				</div>
			</div>
		);
	};
	return (
		<div style={{position: 'absolute', inset: 0, ...panelMotion(c, s.from, s.to)}}>
			<div style={paper}>
				<div style={{position: 'absolute', left: 104, top: 26, fontFamily: 'Baloo', fontWeight: 800, fontSize: 64, color: NAVY, lineHeight: 1, paddingTop: 8}}>
					SO, REMEMBER!
				</div>
				{s.rows.map((r, i) => r.which === 'add'
					? row(i, '+', GREEN, 'ADDITION', 'count everything', 'TOGETHER')
					: row(i, '−', CORAL, 'SUBTRACTION', 'count them', 'SEPARATELY'))}
			</div>
			{s.okayT !== undefined && (
				<Sticker x={BOARD.x + 830} y={BOARD.y + 64} text="OKAY?" bg={YELLOW} color={NAVY} k={c.sp(s.okayT, 9, 200)} tilt={7} size={56} />
			)}
		</div>
	);
};

const EndCard: React.FC<{s: End; c: Clock}> = ({s, c}) => {
	const k = c.sp(s.from, 12, 160);
	const bye = c.sp(s.byeT, 7, 180);
	const wob = s.byeT !== undefined && c.t > s.byeT ? Math.sin((c.t - s.byeT) * 7) * 4 : 0;
	return (
		<div style={{position: 'absolute', inset: 0}}>
			<div style={{position: 'absolute', left: 540, top: 150, transform: `translate(-50%,-50%) scale(${k}) rotate(-3deg)`,
				background: YELLOW, color: NAVY, fontFamily: 'Baloo', fontWeight: 800, fontSize: 56, padding: '8px 36px 0', borderRadius: 18,
				border: `5px solid ${NAVY}`, boxShadow: `6px 7px 0 ${NAVY}`, whiteSpace: 'nowrap'}}>SEE YOU IN THE NEXT VIDEO</div>
			{s.byeT !== undefined && (
				<div style={{position: 'absolute', left: 540, top: 380, transform: `translate(-50%,-50%) scale(${bye}) rotate(${wob}deg)`,
					fontFamily: 'Baloo', fontWeight: 800, fontSize: 230, color: CORAL, lineHeight: 1, WebkitTextStroke: `8px ${NAVY}`,
					textShadow: `10px 12px 0 ${NAVY}`}}>BYE!</div>
			)}
		</div>
	);
};

// ------------------------------------------------------------------ subtitles
const Subtitle: React.FC<{subs: Sub[]; c: Clock}> = ({subs, c}) => {
	const s = subs.find((x) => c.t >= x.a && c.t < x.b);
	if (!s) return null;
	const k = c.ease(s.a, 0.12);
	const parts = s.text.split('**');
	const off = s.style === 'off';
	return (
		<div style={{position: 'absolute', left: 0, right: 0, top: SUB_TOP, display: 'flex', justifyContent: 'center',
			opacity: k, transform: `translateY(${(1 - k) * 10}px)`}}>
			<div style={{maxWidth: 960, textAlign: 'center', background: 'rgba(0,0,0,0.86)', borderRadius: 18, padding: '12px 28px 10px',
				fontFamily: 'PoppinsB', fontWeight: 700, fontSize: 50, lineHeight: 1.28, color: off ? '#E4E4E4' : '#fff',
				fontStyle: off ? 'italic' : 'normal'}}>
				{parts.map((p, i) => (i % 2 ? <span key={i} style={{color: YELLOW}}>{p}</span> : <span key={i}>{p}</span>))}
			</div>
		</div>
	);
};

export const MathClass: React.FC<{data: MathData}> = ({data}) => {
	useFonts();
	const c = useClock();
	const scenes = React.useMemo(() => parse(data.gfx), [data]);
	return (
		<AbsoluteFill>
			{scenes.filter((s) => c.t >= s.from && c.t < s.to).map((s, i) => {
				if (s.type === 'title') return <TitleCard key={i} s={s} c={c} />;
				if (s.type === 'board') return <BoardCard key={i} s={s} c={c} />;
				if (s.type === 'recap') return <RecapCard key={i} s={s} c={c} />;
				return <EndCard key={i} s={s} c={c} />;
			})}
			<Subtitle subs={data.subs} c={c} />
		</AbsoluteFill>
	);
};
