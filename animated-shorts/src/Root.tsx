import React from "react";
import { Composition } from "remotion";
import { Episode, ShotStill, totalFrames } from "./ep1/Episode";
import { LongEpisode, longFrames } from "./ep1/Long";
import { Ep2Episode, Ep2ShotStill, ep2TotalFrames } from "./ep2/Episode";
import { Ep2FastTest } from "./ep2/FastTest";
import { Ep3Episode, Ep3ShotStill, ep3TotalFrames } from "./ep3/Episode";
import { Ep4Episode, Ep4ShotStill, Ep4Thumbnail, ep4TotalFrames } from "./ep4/Episode";
import { Ep5Episode, Ep5ShotStill, Ep5Thumbnail, ep5TotalFrames } from "./ep5/Episode";
import { ChannelAvatar, ChannelBanner, V5Showcase } from "./branding/BrandKit";

export const Root: React.FC = () => (
  <>
    <Composition id="Short" component={Episode} width={1080} height={1920} fps={30} durationInFrames={totalFrames(30)} defaultProps={{ captions: true, music: true }} />
    <Composition id="Long" component={LongEpisode} width={1920} height={1080} fps={30} durationInFrames={longFrames(30)} />
    <Composition id="Short16x9" component={Episode} width={1920} height={1080} fps={30} durationInFrames={totalFrames(30)} defaultProps={{ captions: false, music: true }} />
    <Composition id="Shot" component={ShotStill} width={1080} height={1920} fps={30} durationInFrames={300} defaultProps={{ id: 1 }} />
    <Composition id="Ep2Short" component={Ep2Episode} width={1080} height={1920} fps={30} durationInFrames={ep2TotalFrames(30)} defaultProps={{ captions: true, music: true }} />
    <Composition id="Ep2Shot" component={Ep2ShotStill} width={1080} height={1920} fps={30} durationInFrames={300} defaultProps={{ id: 1 }} />
    <Composition id="Ep2FastTest" component={Ep2FastTest} width={1080} height={1920} fps={30} durationInFrames={300} />
    <Composition id="Ep3Short" component={Ep3Episode} width={1080} height={1920} fps={30} durationInFrames={ep3TotalFrames(30)} defaultProps={{ captions: true, music: true }} />
    <Composition id="Ep3Shot" component={Ep3ShotStill} width={1080} height={1920} fps={30} durationInFrames={60} defaultProps={{ shot: 1, beat: 0 }} />
    <Composition id="Ep4Short" component={Ep4Episode} width={1080} height={1920} fps={30} durationInFrames={ep4TotalFrames(30)} defaultProps={{ captions: true, music: true }} />
    <Composition id="Ep4Shot" component={Ep4ShotStill} width={1080} height={1920} fps={30} durationInFrames={60} defaultProps={{ shot: 1, beat: 0 }} />
    <Composition id="Ep4Thumbnail" component={Ep4Thumbnail} width={1080} height={1920} fps={30} durationInFrames={30} />
    <Composition id="Ep5Short" component={Ep5Episode} width={1080} height={1920} fps={30} durationInFrames={ep5TotalFrames(30)} defaultProps={{ captions: true, music: true }} />
    <Composition id="Ep5Shot" component={Ep5ShotStill} width={1080} height={1920} fps={30} durationInFrames={60} defaultProps={{ shot: 1, beat: 0 }} />
    <Composition id="Ep5Thumbnail" component={Ep5Thumbnail} width={1080} height={1920} fps={30} durationInFrames={30} />
    <Composition id="ChannelAvatar" component={ChannelAvatar} width={1080} height={1080} fps={30} durationInFrames={30} />
    <Composition id="ChannelBanner" component={ChannelBanner} width={2560} height={1440} fps={30} durationInFrames={30} />
    <Composition id="V5Showcase" component={V5Showcase} width={1080} height={1920} fps={30} durationInFrames={30} />
  </>
);
