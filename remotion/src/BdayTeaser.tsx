import React from 'react';
import {AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, Easing} from 'remotion';
import {Fire, Flash, Gold, Plate, measure, shake, useFonts} from './BdayIntro';

// Instagram teaser (1080x1920) for the HAPPY BIRTHDAY RAJINIKANTH SIR podcast: Arun's strongest lines cut on flashes,
// split screen: Durai (host) on top, Arun (guest) below, name tags, the caption on the gold seam between them with
// the key word in gold, a compact gold title over the top, then a fire end card pointing to the full episode on YouTube.
// Clips and caption timings come from stories/bday-v1/make_teaser.py (bday_teaser.json). No emojis, no sparkles.

type Line = {from: number; to: number; text: string};
type Clip = {src: string; frames: number; lines: Line[]; key: string};
type Data = {clips: Clip[]; end: number; frames: number; title?: string; dir?: string};

const ease = Easing.bezier(0.16, 1, 0.3, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;
const W = 1080;

const Caption: React.FC<{line: Line; f: number; gold: string}> = ({line, f, gold}) => {
	const l = f - line.from;
	const s = interpolate(l, [0, 5], [1.25, 1], {...clamp, easing: ease});
	const o = interpolate(l, [0, 3], [0, 1], clamp);
	const words = line.text.split(' ');
	return (
		<div style={{position: 'absolute', left: 50, right: 50, top: 860, height: 200, display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: o, transform: `scale(${s})`}}>
			<div style={{background: 'rgba(0,0,0,.86)', borderRadius: 18, textWrap: 'balance' as any, padding: '18px 30px', textAlign: 'center', font: '800 62px/1.18 Montserrat',
				color: '#fff', maxWidth: 960, boxShadow: '0 12px 40px rgba(0,0,0,.45)'}}>
				{words.map((w, i) => {
					const hit = w.replace(/[^A-Za-z]/g, '').toUpperCase() === gold;
					return <span key={i} style={{color: hit ? '#ffcf3f' : '#fff', textShadow: hit ? '0 0 22px rgba(255,140,0,.7)' : 'none'}}>{w}{i < words.length - 1 ? ' ' : ''}</span>;
				})}
			</div>
		</div>
	);
};

const Title: React.FC<{f: number; wish?: boolean; story?: string}> = ({f, wish, story}) => {
	const k = interpolate(f, [2, 12], [0, 1], {...clamp, easing: ease});
	const t = f / 30;
	const name = story ?? (wish ? 'THALAIVA' : 'RAJINIKANTH SIR');
	const size = Math.min(wish ? 104 : 92, ((W - 260) / measure(name, '100px Anton', 4)) * 100);
	return (
		<div style={{position: 'absolute', left: 0, right: 0, top: 36, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
			<div style={{font: '700 34px Cinzel', letterSpacing: 9, color: '#ffe3a0', background: 'rgba(8,4,2,.86)', padding: '3px 18px 1px', borderRadius: 6, opacity: k, marginBottom: 8}}>{story ? 'VIBE WITH DEE PODCAST' : 'HAPPY BIRTHDAY'}</div>
			<Plate w={story ? Math.min(W - 120, measure(name, `${size}px Anton`, 4) + 160) : wish ? 640 : W - 220} h={size * 1.4} k={k} fire={0.7} t={t}>
				<div style={{marginTop: 8, opacity: k}}><Gold text={name} font="Anton" size={size} spacing={4} sweep={interpolate(f % 150, [20, 60], [-10, 115], clamp)} /></div>
			</Plate>
		</div>
	);
};

const Tag: React.FC<{name: string; role: string; top: number; f: number}> = ({name, role, top, f}) => {
	const k = interpolate(f, [4, 14], [0, 1], {...clamp, easing: ease});
	return (
		<div style={{position: 'absolute', left: 40, top, display: 'flex', alignItems: 'stretch', opacity: k, transform: `translateX(${(1 - k) * -40}px)`,
			boxShadow: '0 8px 24px rgba(0,0,0,.45)'}}>
			<div style={{background: 'linear-gradient(180deg,#ffe08a,#e8a92c)', color: '#1c0b00', font: '400 40px Anton', letterSpacing: 2, padding: '4px 16px 2px'}}>{name}</div>
			<div style={{background: 'rgba(8,4,2,.9)', color: '#fff', font: '800 24px Montserrat', letterSpacing: 5, padding: '0 16px', display: 'flex', alignItems: 'center'}}>{role}</div>
		</div>
	);
};

const Half: React.FC<{src: string; top: boolean; z: number}> = ({src, top, z}) => (
	<div style={{position: 'absolute', left: 0, top: top ? 0 : 960, width: W, height: 960, overflow: 'hidden'}}>
		<div style={{position: 'absolute', left: 0, top: top ? 0 : -960, width: W, height: 1920, transform: `scale(${z})`, transformOrigin: `50% ${top ? 26 : 74}%`}}>
			<OffthreadVideo src={staticFile(src)} muted={!top} style={{width: '100%', height: '100%'}} />
		</div>
	</div>
);

const ClipView: React.FC<{c: Clip; first: boolean; wish?: boolean}> = ({c, first, wish}) => {
	const f = useCurrentFrame();
	const z = interpolate(f, [0, c.frames], [1.0, 1.05]);
	const line = c.lines.find((x) => f >= x.from && f < x.to);
	return (
		<AbsoluteFill style={{background: '#000'}}>
			<Half src={c.src} top z={z} />
			<Half src={c.src} top={false} z={z} />
			<div style={{position: 'absolute', left: 0, right: 0, top: 956, height: 8, background: 'linear-gradient(90deg,#7a4a06,#ffd56a,#7a4a06)', boxShadow: '0 0 24px rgba(255,140,0,.7)'}} />
			<Tag name="DURAI" role="HOST" top={770} f={first ? f : 99} />
			<Tag name="ARUN" role="GUEST" top={1080} f={first ? f : 99} />
			{line ? <Caption line={line} f={f} gold={c.key} /> : null}
			<Flash f={f} at={0} len={wish ? 10 : 6} peak={wish ? 0.4 : 0.75} color="#fff3d6" />
		</AbsoluteFill>
	);
};

const EndCard: React.FC<{n: number; wish?: boolean; story?: boolean}> = ({n, wish, story}) => {
	const f = useCurrentFrame();
	const t = f / 30;
	const enter = interpolate(f, [0, 10], [1.2, 1], {...clamp, easing: ease});
	const slam = (at: number) => ({
		transform: `scale(${interpolate(f, [at, at + 6], [2, 1], {...clamp, easing: ease})})`,
		opacity: interpolate(f, [at, at + 2], [0, 1], clamp),
		filter: `blur(${interpolate(f, [at, at + 4], [8, 0], clamp)}px)`,
	});
	const big = wish ? 'THALAIVA' : 'RAJINIKANTH SIR';
	const rs = Math.min(wish ? 210 : 150, ((W - 140) / measure(big, '100px Anton', 4)) * 100);
	return (
		<AbsoluteFill style={{background: '#050100', transform: shake(f, [[0, 0.8], [24, 0.5]])}}>
			<div style={{position: 'absolute', left: 0, right: 0, bottom: 0, height: 760}}>
				<Fire t={t} w={160} h={110} height={0.9} power={interpolate(f, [0, 40, n], [0.8, 1.0, 1.05], clamp)} style={{mixBlendMode: 'screen'}} />
			</div>
			<div style={{position: 'absolute', left: 150, top: 130, width: 780, height: 858, transform: `scale(${enter})`, overflow: 'hidden',
				boxShadow: '0 0 0 6px #e8a92c, 0 0 110px rgba(255,120,0,.6)'}}>
				<Img src={staticFile('bday/throne.jpg')} style={{width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 0%'}} />
			</div>
			<div style={{position: 'absolute', left: 0, right: 0, top: 1040, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
				<div style={{...slam(8)}}><Gold text="HAPPY BIRTHDAY" font="Cinzel" weight={800} size={92} depth={0.03} sweep={interpolate(f, [30, 70], [-10, 115], clamp)} /></div>
				<div style={{marginTop: 6, ...slam(24)}}><Gold text={big} font="Anton" size={rs} spacing={4} glow={0.8} sweep={interpolate(f, [40, 80], [-10, 115], clamp)} /></div>
				{wish || story ? <div style={{marginTop: 4, font: '800 38px Montserrat', letterSpacing: 9, color: '#fff', opacity: interpolate(f, [34, 44], [0, 1], clamp), textShadow: '0 3px 12px rgba(0,0,0,.9)'}}>{story ? 'OUR FIRST PODCAST \u00b7 VIBE WITH DEE' : 'WITH LOVE, VIBE WITH DEE'}</div> : null}
				<div style={{marginTop: 30, opacity: interpolate(f, [40, 52], [0, 1], clamp), transform: `translateY(${interpolate(f, [40, 54], [24, 0], {...clamp, easing: ease})}px)`}}>
					<Plate w={860} h={96} k={interpolate(f, [40, 52], [0, 1], {...clamp, easing: ease})}>
						<div style={{font: '800 40px Montserrat', letterSpacing: 6, color: '#fff'}}>FULL PODCAST ON YOUTUBE</div>
					</Plate>
				</div>
				<div style={{marginTop: 18, font: '800 30px Montserrat', letterSpacing: 10, color: '#ffd98a', opacity: interpolate(f, [56, 66], [0, 1], clamp),
					textShadow: '0 3px 12px rgba(0,0,0,.9)'}}>LINK IN BIO</div>
			</div>
			<Flash f={f} at={0} len={9} peak={1} />
			<Flash f={f} at={24} len={5} peak={0.45} color="#ffcf80" />
		</AbsoluteFill>
	);
};

export const BdayTeaser: React.FC<{data: Data; kind?: 'teaser' | 'wish' | 'story'}> = ({data, kind = 'teaser'}) => {
	const story = kind === 'story';
	const wish = kind === 'wish';
	const soft = wish || story;
	const dir = story ? (data.dir as string) : wish ? 'bday/wish' : 'bday/teaser';
	const f = useCurrentFrame();
	const ready = useFonts();
	if (!ready) return null;
	let at = 0;
	const starts = data.clips.map((c) => {
		const s = at;
		at += c.frames;
		return s;
	});
	const endAt = at;
	return (
		<AbsoluteFill style={{background: '#000'}}>
			{data.clips.map((c, i) => (
				<Sequence key={i} from={starts[i]} durationInFrames={c.frames}>
					<ClipView c={c} first={i === 0} wish={soft} />
				</Sequence>
			))}
			{f < endAt ? <Title f={f} wish={wish} story={story ? data.title : undefined} /> : null}
			<Sequence from={endAt} durationInFrames={data.end}>
				<EndCard n={data.end} wish={wish} story={story} />
			</Sequence>
			{/* sound: the clips carry their own voice; original music bed under everything, slams on the cuts */}
			<Audio src={staticFile(soft ? `${dir}/music.wav` : `${dir}/massbed.wav`)} volume={(fr) => interpolate(fr, [0, 6, endAt - 4, endAt + 2, data.frames - 30, data.frames], soft ? [0, 0.12, 0.12, 0.5, 0.5, 0] : [0, 0.16, 0.16, 0.55, 0.55, 0], clamp)} />
			{soft ? null : starts.slice(1).map((s, i) => (
				<Sequence key={`s${i}`} from={s} durationInFrames={54}>
					<Audio src={staticFile(`${dir}/slam.wav`)} volume={0.32} />
				</Sequence>
			))}
			<Sequence from={endAt} durationInFrames={78}>
				<Audio src={staticFile(story ? `${dir}/end.wav` : `${dir}/${wish ? 'swell' : 'bigslam'}.wav`)} volume={wish ? 0.5 : 0.6} />
			</Sequence>
		</AbsoluteFill>
	);
};
