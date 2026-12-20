import React from 'react';
import {Composition} from 'remotion';
import {BdayPosterIntro, BdayArunIntro} from './BdayIntro';
import {BdayGfx} from './BdayGfx';
import {BdayTeaser} from './BdayTeaser';
import {BdayThumb, BdayThumbB, BdayThumbC, BdayThumbD, BdayThumbE, BdayThumbF, BdayThumbG} from './BdayThumb';
import bdayTeaser from './bday_teaser.json';
import bdayWish from './bday_wish.json';
import bdayReels from './bday_reels.json';
import bdayEpGfx from './bday_ep_gfx.json';
import yazhuEpGfx from './yazhu_ep_gfx.json';
import yazhuReelGfx from './yazhu_reel_gfx.json';
import yazhuDemo from './yazhu_demo.json';
import {YazhuGfx} from './YazhuGfx';
import bdayCards from './bday_cards.json';
import {Main} from './Main';
import {Reel5} from './Reel5';
import {Story} from './Story';
import {MensSample, MENS_FRAMES} from './MensSample';
import {MensDay} from './MensDay';
import {SalaryReel} from './SalaryReel';
import {DuraiReel} from './DuraiReel';
import durai01 from './durai01.json';
import durai02 from './durai02.json';
import {CameraRoll} from './CameraRoll';
import {StreetPoster} from './StreetPoster';
import {Viewfinder} from './Viewfinder';
import safety from './safety.json';
import rewind6 from './rewind6.json';
import {LedgerReel} from './LedgerReel';
import buffett from './buffett.json';
import {MathClass} from './MathClass';
import {CuteClass} from './CuteClass';
import {DiaryClass} from './DiaryClass';
import sameface from './sameface.json';
import aiclass from './aiclass.json';
import mathsSub from './maths_sub.json';
import mathsAdd from './maths_add.json';
import salary from './salary.json';
import {SongReel} from './SongReel';
import song from './song.json';
import {PodStory} from './PodStory';
import appa from './appa.json';
import {CleanStory} from './CleanStory';
import {LunchGfx, LunchGfx1440} from './LunchGfx';
import lunchP1Gfx from './lunch_p1_gfx.json';
import lunchP2Gfx from './lunch_p2_gfx.json';
import tripGfx from './trip_gfx.json';
import {ComicGfx, ComicGfx1440} from './ComicGfx';
import comicSample from './comic_sample.json';
import comicSample2 from './comic_sample2.json';
import farewell1Gfx from './farewell1_gfx.json';
import morningP1Gfx from './morning_p1_gfx.json';
import morningIgGfx from './morning_p1ig_gfx.json';
import morningP2Gfx from './morning_p2ig_gfx.json';
import farewell2Gfx from './farewell2_gfx.json';
import farewell3Gfx from './farewell3_gfx.json';
import appaClean from './appa_clean.json';
import appaV2 from './appa_v2.json';
import chaat from './chaat.json';
import mensday90 from './mensday90.json';
import mensday150 from './mensday150.json';
import ramayana from './ramayana.json';
import ramayana2 from './ramayana2.json';
import ramayana3 from './ramayana3.json';
import ramayana5 from './ramayana5.json';
import chittu from './chittu.json';
import juice from './juice.json';
import jar from './jar.json';
import dhoni from './dhoni.json';
import stylelab from './stylelab.json';
import diwali2 from './diwali2.json';
import data from './data.json';
import deepavali from './deepavali.json';
import doom from './doom.json';
import {DoomReel} from './DoomReel';

export const Root: React.FC = () => (
	<>
	<Composition id="AppaClean" component={CleanStory} defaultProps={{data: appaClean as any}} fps={30} width={1080} height={1920} durationInFrames={appaClean.frames} />
	<Composition id="AppaV2" component={CleanStory} defaultProps={{data: appaV2 as any}} fps={30} width={1080} height={1920} durationInFrames={appaV2.frames} />
	<Composition id="LunchGfx" component={LunchGfx} defaultProps={{data: lunchP1Gfx as any}} fps={30} width={1920} height={1080} durationInFrames={Math.max(1, lunchP1Gfx.frames)} />
	<Composition id="LunchGfx1440" component={LunchGfx1440} defaultProps={{data: lunchP1Gfx as any}} fps={30} width={2560} height={1440} durationInFrames={Math.max(1, lunchP1Gfx.frames)} />
	<Composition id="LunchGfx2-1440" component={LunchGfx1440} defaultProps={{data: lunchP2Gfx as any}} fps={30} width={2560} height={1440} durationInFrames={Math.max(1, lunchP2Gfx.frames)} />
	<Composition id="MorningP1Gfx" component={ComicGfx} defaultProps={{data: morningP1Gfx as any}} fps={30} width={1920} height={1080} durationInFrames={Math.max(1, morningP1Gfx.frames)} />
	<Composition id="MorningIgGfx" component={ComicGfx} defaultProps={{data: morningIgGfx as any}} fps={30} width={1920} height={1080} durationInFrames={Math.max(1, morningIgGfx.frames)} />
	<Composition id="MorningP2Gfx" component={ComicGfx} defaultProps={{data: morningP2Gfx as any}} fps={30} width={1920} height={1080} durationInFrames={Math.max(1, morningP2Gfx.frames)} />
	<Composition id="TripGfx" component={LunchGfx} defaultProps={{data: tripGfx as any}} fps={30} width={1920} height={1080} durationInFrames={Math.max(1, tripGfx.frames)} />
	<Composition id="ComicSample" component={ComicGfx} defaultProps={{data: comicSample as any}} fps={30} width={1920} height={1080} durationInFrames={comicSample.frames} />
	<Composition id="ComicSample2" component={ComicGfx1440} defaultProps={{data: comicSample2 as any}} fps={30} width={2560} height={1440} durationInFrames={comicSample2.frames} />
	<Composition id="Farewell1Gfx" component={ComicGfx1440} defaultProps={{data: farewell1Gfx as any}} fps={30} width={2560} height={1440} durationInFrames={Math.max(1, farewell1Gfx.frames)} />
	<Composition id="Farewell2Gfx" component={ComicGfx1440} defaultProps={{data: farewell2Gfx as any}} fps={30} width={2560} height={1440} durationInFrames={Math.max(1, farewell2Gfx.frames)} />
	<Composition id="Farewell3Gfx" component={ComicGfx1440} defaultProps={{data: farewell3Gfx as any}} fps={30} width={2560} height={1440} durationInFrames={Math.max(1, farewell3Gfx.frames)} />
	<Composition id="Chaat" component={CleanStory} defaultProps={{data: chaat as any}} fps={30} width={1080} height={1920} durationInFrames={chaat.frames} />
	<Composition id="Appa" component={PodStory} defaultProps={{data: appa as any}} fps={30} width={1080} height={1920} durationInFrames={appa.frames} />
	<Composition id="MensDay150" component={MensDay} defaultProps={{data: mensday150 as any}} fps={30} width={1080} height={1920} durationInFrames={mensday150.frames} />
	<Composition id="MensDay90" component={MensDay} defaultProps={{data: mensday90 as any}} fps={30} width={1080} height={1920} durationInFrames={mensday90.frames} />
	<Composition id="MensSample" component={MensSample} fps={30} width={1080} height={1920} durationInFrames={MENS_FRAMES} />
	<Composition id="Diwali2" component={Story} defaultProps={{data: diwali2}} fps={30} width={1080} height={1920} durationInFrames={Math.round(diwali2.total * 30)} />
	<Composition id="Dhoni" component={Story} defaultProps={{data: dhoni}} fps={30} width={1080} height={1920} durationInFrames={Math.round(dhoni.total * 30)} />
	<Composition id="Jar" component={Story} defaultProps={{data: jar}} fps={30} width={1080} height={1920} durationInFrames={Math.round(jar.total * 30)} />
	<Composition id="Juice" component={Story} defaultProps={{data: juice}} fps={30} width={1080} height={1920} durationInFrames={Math.round(juice.total * 30)} />
	<Composition id="StyleLab" component={Story} defaultProps={{data: stylelab}} fps={30} width={1080} height={1920} durationInFrames={Math.round(stylelab.total * 30)} />
	<Composition id="Chittu" component={Story} defaultProps={{data: chittu}} fps={30} width={1080} height={1920} durationInFrames={Math.round(chittu.total * 30)} />
	<Composition id="Ramayana5" component={Story} defaultProps={{data: ramayana5}} fps={30} width={1080} height={1920} durationInFrames={Math.round(ramayana5.total * 30)} />
	<Composition id="Ramayana3"component={Story} defaultProps={{data: ramayana3}} fps={30} width={1080} height={1920} durationInFrames={Math.round(ramayana3.total * 30)} />
	<Composition id="Ramayana2" component={Story} defaultProps={{data: ramayana2}} fps={30} width={1080} height={1920} durationInFrames={Math.round(ramayana2.total * 30)} />
	<Composition id="Ramayana" component={Story} defaultProps={{data: ramayana}} fps={30} width={1080} height={1920} durationInFrames={Math.round(ramayana.total * 30)} />
	<Composition id="Deepavali" component={Story} defaultProps={{data: deepavali}} fps={30} width={1080} height={1920} durationInFrames={Math.round(deepavali.total * 30)} />
	<Composition id="Reel5" component={Reel5} fps={30} width={1080} height={1920} durationInFrames={Math.round(data.total * 30)} />
	<Composition id="SameFace" component={DiaryClass} defaultProps={{data: sameface as any}} fps={30} width={1080} height={1920} durationInFrames={sameface.frames} />
	<Composition id="AiClass" component={CuteClass} defaultProps={{data: aiclass as any}} fps={30} width={1080} height={1920} durationInFrames={aiclass.frames} />
	<Composition id="MathsSub" component={MathClass} defaultProps={{data: mathsSub as any}} fps={30} width={1080} height={1920} durationInFrames={mathsSub.frames} />
	<Composition id="MathsAdd" component={MathClass} defaultProps={{data: mathsAdd as any}} fps={30} width={1080} height={1920} durationInFrames={mathsAdd.frames} />
			<Composition id="Buffett" component={LedgerReel} defaultProps={{data: buffett as any}} fps={30} width={1080} height={1920} durationInFrames={buffett.frames} />
			<Composition id="Safety" component={Viewfinder} defaultProps={{data: safety as any}} fps={30} width={1080} height={1920} durationInFrames={safety.frames} />
			<Composition id="DoomReel" component={DoomReel} defaultProps={{data: doom as any}} fps={30} width={1080} height={1920} durationInFrames={doom.frames} />
			<Composition id="Rewind6" component={StreetPoster} defaultProps={{data: rewind6 as any}} fps={30} width={1080} height={1920} durationInFrames={rewind6.frames} />
			<Composition id="Durai02" component={CameraRoll} defaultProps={{data: durai02 as any}} fps={30} width={1080} height={1920} durationInFrames={durai02.frames} />
			<Composition id="Durai01" component={DuraiReel} defaultProps={{data: durai01 as any}} fps={30} width={1080} height={1920} durationInFrames={durai01.frames} />
	<Composition id="Salary" component={SalaryReel} defaultProps={{data: salary as any}} fps={30} width={1080} height={1920} durationInFrames={salary.frames} />
	<Composition id="Song" component={SongReel} defaultProps={{data: song as any}} fps={30} width={1080} height={1920} durationInFrames={song.frames} />
	<Composition
		id="Reel"
		component={Main}
		fps={30}
		width={1080}
		height={1920}
		durationInFrames={Math.round(data.total * 30)}
	/>
		<Composition id="BdayCards" component={BdayGfx} defaultProps={{data: bdayCards as any}} fps={30} width={2560} height={1440} durationInFrames={bdayCards.frames} />
	<Composition id="BdayThumb" component={BdayThumb} fps={30} width={2560} height={1440} durationInFrames={1} />
	<Composition id="BdayThumbB" component={BdayThumbB} fps={30} width={2560} height={1440} durationInFrames={1} />
	<Composition id="BdayThumbC" component={BdayThumbC} fps={30} width={2560} height={1440} durationInFrames={1} />
	<Composition id="BdayThumbD" component={BdayThumbD} fps={30} width={2560} height={1440} durationInFrames={1} />
	<Composition id="BdayThumbE" component={BdayThumbE} fps={30} width={2560} height={1440} durationInFrames={1} />
	<Composition id="BdayThumbF" component={BdayThumbF} fps={30} width={2560} height={1440} durationInFrames={1} />
	<Composition id="BdayThumbG" component={BdayThumbG} fps={30} width={2560} height={1440} durationInFrames={1} />
	<Composition id="BdayTeaser" component={BdayTeaser} defaultProps={{data: bdayTeaser as any}} fps={30} width={1080} height={1920} durationInFrames={bdayTeaser.frames} />
	<Composition id="BdayWish" component={BdayTeaser} defaultProps={{data: bdayWish as any, kind: 'wish' as const}} fps={30} width={1080} height={1920} durationInFrames={bdayWish.frames} />
	{(bdayReels as any[]).map((r) => (
		<Composition key={r.id} id={`BdayStory-${r.id}`} component={BdayTeaser} defaultProps={{data: r, kind: 'story' as const}} fps={30} width={1080} height={1920} durationInFrames={r.frames} />
	))}
	<Composition id="BdayGfx" component={BdayGfx} defaultProps={{data: bdayEpGfx as any}} fps={30} width={2560} height={1440} durationInFrames={Math.max(1, bdayEpGfx.frames)} />
	<Composition id="YazhuGfx" component={YazhuGfx} defaultProps={{data: yazhuEpGfx as any}} fps={30} width={2560} height={1440} durationInFrames={Math.max(1, yazhuEpGfx.frames)} />
	<Composition id="YazhuReelGfx" component={YazhuGfx} defaultProps={{data: yazhuReelGfx as any}} fps={30} width={1080} height={1920} durationInFrames={Math.max(1, yazhuReelGfx.frames)} />
	<Composition id="YazhuDemo" component={YazhuGfx} defaultProps={{data: yazhuDemo as any}} fps={30} width={2560} height={1440} durationInFrames={yazhuDemo.frames} />
	<Composition id="BdayPosterIntro" component={BdayPosterIntro} fps={30} width={2560} height={1440} durationInFrames={450} />
	<Composition id="BdayArunIntro" component={BdayArunIntro} fps={30} width={2560} height={1440} durationInFrames={256} />
	</>
);
