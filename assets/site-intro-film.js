(() => {
  const player = document.querySelector('[data-site-film]');
  if (!player) return;
  const video = player.querySelector('video');
  const play = player.querySelector('button');
  const error = player.querySelector('[data-site-film-error]');
  if (!video || !play || !error) return;
  video.playsInline = true;
  video.controls = false;
  play.hidden = false;
  const restore = () => { video.controls = false; play.hidden = false; };
  play.addEventListener('click', () => {
    error.hidden = true;
    const attempt = video.play();
    if (attempt && typeof attempt.catch === 'function') attempt.catch(() => {
      restore();
      error.textContent = 'Film başlatılamadı. Yeniden deneyin.';
      error.hidden = false;
    });
  });
  video.addEventListener('playing', () => {
    const focus = document.activeElement === play;
    video.controls = true;
    play.hidden = true;
    if (focus) video.focus({preventScroll:true});
  });
  video.addEventListener('ended', restore);
})();
