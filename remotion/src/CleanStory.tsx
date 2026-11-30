import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Img, cancelRender, continueRender, delayRender, staticFile, useCurrentFrame} from 'remotion';

// Clean caption Reel after references/nithin.mp4: one right-aligned block at the top right. A thin white lead
// line appears first, then the punch line snaps in under it in heavy golden-yellow capitals; the next line
// replaces both. No pops, no motion on the text, hard jump cuts between a wide and a tight frame.
// Data comes from <name>.json (engine/mensday_build.py), beats of type "line". Lines with quote: true (a poem,
// a quotation) are set in Playfair Display Italic so they read as someone else's words. A shot with zoomTo
// pushes in slowly across its length instead of holding still.
const FPS = 30;
const GOLD = '#F6C915';
const pad = (n: number) => String(n).padStart(5, '0');

const useFonts = () => {
	const [handle] = useState(() => delayRender('fonts'));
	const [ready, setReady] = useState(false);
	useEffect(() => {
		Promise.all([
			new FontFace('Montserrat', `url(${staticFile('fonts/Montserrat-ExtraBold.ttf')})`, {weight: '800'}),
			new FontFace('PlayfairI', `url(${staticFile('fonts/PlayfairDisplay-Italic-Variable.ttf')})`, {weight: '400 900', style: 'italic'}),
		].map((f) => f.load().then((x) => document.fonts.add(x))))
			// the lead line uses the system's Segoe UI Light; wait for it so the first frame is not a fallback
			.then(() => document.fonts.load('600 50px "Segoe UI"'))
			.then(() => setReady(true))
			.catch((e) => cancelRender(e));
	}, []);
	useEffect(() => {
		if (ready) continueRender(handle);
	}, [ready, handle]);
	return ready;
};
const fit = (text: string, max: number, width: number, font = '800 100px Montserrat') => {
	const ctx = document.createElement('canvas').getContext('2d') as CanvasRenderingContext2D;
	ctx.font = font;
	return Math.min(max, (width / ctx.measureText(text).width) * 100);
};

type Shot = {from: number; to: number; zoom: number; zoomTo?: number; oy?: number};
export type CleanData = {total: number; frames: number; seq: string; shots: Shot[]; beats: any[]};


// each line sits on its own tight black plate, so white and gold read on any background (the poster wall is busy);
// the plates cover only the text, the footage is never darkened
const PLATE = 'rgba(0,0,0,0.86)';
const Line: React.FC<{b: any; frame: number}> = ({b, frame}) => {
	const showWord = frame >= Math.round(b.wordAt * FPS);
	const q = !!b.quote;
	const size = !b.word ? 0 : q ? fit(b.word, b.max ?? 112, 920, 'italic 800 100px PlayfairI') : fit(b.word, b.max ?? 104, 920);
	return (
		<div style={{position: 'absolute', right: 48, top: b.y ?? 200, display: 'flex', flexDirection: 'column', alignItems: 'flex-end', gap: 8, maxWidth: 984}}>
			<div style={{fontFamily: q ? 'PlayfairI' : '"Segoe UI", sans-serif', fontStyle: q ? 'italic' : 'normal', fontWeight: q ? 500 : 600, fontSize: q ? 54 : 50, lineHeight: 1.18, color: 'white', background: PLATE, padding: '4px 18px 7px', borderRadius: 8}}>
				{b.lead}
			</div>
			{b.word ? <div style={{fontFamily: q ? 'PlayfairI' : 'Montserrat', fontStyle: q ? 'italic' : 'normal', fontWeight: 800, fontSize: size, lineHeight: 1.08, color: GOLD, letterSpacing: '-0.01em', whiteSpace: 'nowrap', background: PLATE,
				padding: `${size * 0.04}px ${size * 0.18}px ${size * 0.08}px`, borderRadius: 10, visibility: showWord ? 'visible' : 'hidden'}}>
				{b.word}
			</div> : null}
		</div>
	);
};

// the closing question: a centred plate in the lower half (above a Follow button), same plates and colours
const Cta: React.FC<{b: any}> = ({b}) => (
	<div style={{position: 'absolute', left: 60, right: 60, top: b.y ?? 1300, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 8, textAlign: 'center'}}>
		<div style={{fontFamily: '"Segoe UI", sans-serif', fontWeight: 600, fontSize: 46, lineHeight: 1.2, color: 'white', background: PLATE, padding: '6px 20px 9px', borderRadius: 8}}>
			{b.lead}
		</div>
		<div style={{fontFamily: 'Montserrat', fontWeight: 800, fontSize: 74, lineHeight: 1.08, color: GOLD, background: PLATE, padding: '4px 22px 8px', borderRadius: 10, whiteSpace: 'nowrap'}}>
			{b.word}
		</div>
	</div>
);

export const CleanStory: React.FC<{data: CleanData}> = ({data}) => {
	const frame = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	const shot = data.shots.find((s) => frame >= s.from && frame < s.to) ?? data.shots[data.shots.length - 1];
	const push = shot.zoomTo ? (frame - shot.from) / Math.max(shot.to - shot.from - 1, 1) : 0;
	const zoom = shot.zoom + ((shot.zoomTo ?? shot.zoom) - shot.zoom) * push;
	const cta = data.beats.find((b) => b.type === 'cta' && frame >= Math.round(b.start * FPS) && frame < Math.round(b.end * FPS));
	const line = data.beats.find((b) => b.type === 'line' && frame >= Math.round(b.start * FPS) && frame < Math.round(b.end * FPS));
	return (
		<AbsoluteFill style={{background: 'black', overflow: 'hidden'}}>
			<div style={{position: 'absolute', inset: 0, transformOrigin: `540px ${shot.oy ?? 820}px`, transform: `scale(${zoom})`}}>
				<Img src={staticFile(`seq/${data.seq}/${pad(frame)}.jpg`)} style={{position: 'absolute', left: 0, top: 0, width: 1080, height: 1920}} />
			</div>
			{line ? <Line b={line} frame={frame} /> : null}
			{cta ? <Cta b={cta} /> : null}
		</AbsoluteFill>
	);
};
