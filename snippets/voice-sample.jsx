export const VoiceSample = ({ excited = false }) => {
  const duration = excited ? 5.09 : 3.88;
  const src = excited ? "/assets/hannah-excited.mp3" : "/assets/hannah.mp3";
  const [playing, setPlaying] = useState(false);
  const [time, setTime] = useState(0);
  const [failed, setFailed] = useState(false);
  const sound = useRef(null);
  const toggle = async () => {
    const clip = sound.current;
    if (!clip.paused) return clip.pause();
    try {
      await clip.play();
      setFailed(false);
    } catch {
      setFailed(true);
    }
  };
  return (
    <section className="ax-sample not-prose" aria-label="Prerecorded voice sample">
      <div className="ax-voice">
        <span className="ax-avatar" aria-hidden="true" />
        <strong>Hannah</strong><span>English</span>
        <span className="ax-mood">{excited ? "Excited" : "Relieved"}</span>
      </div>
      <div className="ax-script">You came back. I thought I’d never see you again.</div>
      <div className="ax-player">
        <button type="button" onClick={toggle} aria-label={playing ? "Pause sample" : "Play sample"}>
          <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" fill="currentColor">
            <path d={playing ? "M6 4h4v16H6zM14 4h4v16h-4z" : "M6 4.7Q6 2.5 8 3.7L20 11Q21.5 12 20 13L8 20.3Q6 21.5 6 19.3Z"}/>
          </svg>
        </button>
        <div className={excited ? "ax-wave ax-excited" : "ax-wave"} aria-hidden="true"><div style={{width: (time / duration * 100) + "%"}} /></div>
        <span>{failed ? "Try again" : "0:0" + Math.max(0, Math.round(duration - time))}</span>
        <audio preload="none" ref={sound} src={src}
          onTimeUpdate={e => setTime(e.currentTarget.ended ? 0 : e.currentTarget.currentTime)}
          onPlay={() => setPlaying(true)} onPause={() => setPlaying(false)}
          onEnded={() => setTime(0)} />
      </div>
    </section>
  );
};
