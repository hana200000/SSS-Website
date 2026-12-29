// Direct MP4 links and the transcript work without this enhancement.
// Defer source selection until play. No playback state or analytics are stored.
(() => {
  'use strict';
  const section = document.getElementById('film');
  const jump = document.querySelector('a.pf-watch');
  if (!section || !jump) return;
  const find = selector => section.querySelector(selector);
  const player = find('.pf-player');
  const video = find('video');
  const cover = find('.pf-start');
  const bar = find('.pf-controls');
  const toggle = find('.pf-toggle');
  const seek = find('.pf-seek');
  const time = find('.pf-time');
  const full = find('.pf-full');
  const cc = find('.pf-cc');
  const captions = find('.pf-captions');
  const waiting = find('.pf-wait');
  const notice = find('.pf-failure');
  const text = find('.pf-text');
  const files = [
    ['video/webm; codecs="vp9"', video.dataset.webm],
    ['video/mp4', video.dataset.mp4]
  ].filter(([type]) => video.canPlayType(type)).map(([, url]) => url);
  if (!files.length) return;

  let index = 0;
  let attempt = 0;
  let timer;
  let resumeAt = 0;
  const format = n => '0:' + String(Math.floor(n)).padStart(2, '0');
  function label(el, name) {
    el.title = name;
    el.setAttribute('aria-label', name);
  }
  function updateButton() {
    const on = !video.paused && !video.ended;
    toggle.classList.toggle('is-playing', on);
    label(toggle, on ? toggle.dataset.pause : video.ended ? toggle.dataset.replay : toggle.dataset.play);
  }
  function progress() {
    const end = Number.isFinite(video.duration) ? video.duration : 23;
    const current = video.ended ? end : Math.min(end, video.currentTime);
    const clock = format(current) + ' / ' + format(end);
    if (time.textContent !== clock) {
      time.textContent = clock;
      seek.setAttribute('aria-valuetext', clock);
    }
    seek.value = String(Math.floor(current));
    if (captions) {
      for (const line of captions.children) {
        const visible = current >= Number(line.dataset.start) && current < Number(line.dataset.end);
        line.classList.toggle('is-current', visible);
      }
    }
  }
  function settled() {
    clearTimeout(timer);
    waiting.hidden = true;
  }
  function stalled() {
    if (video.paused || video.ended || !notice.hidden) return;
    clearTimeout(timer);
    waiting.hidden = false;
    // Some players never emit "waiting" for an unresponsive first request.
    const request = attempt;
    timer = setTimeout(() => {
      if (request !== attempt) return;
      if (!video.paused && video.readyState < 3) fallback();
      else settled();
    }, 8000);
  }
  function fail() {
    attempt++;
    settled();
    video.pause();
    video.removeAttribute('src');
    video.load();
    notice.hidden = false;
    text.open = true;
    bar.hidden = true;
    cover.hidden = false;
    player.classList.remove('pf-ready');
    if (captions) captions.hidden = true;
    // Keep the direct file available even when the embedded decoder fails.
    if (document.fullscreenElement === player) document.exitFullscreen().catch(() => {});
    if (player.contains(document.activeElement) || document.activeElement === document.body) {
      text.querySelector('summary').focus({preventScroll:true});
    }
  }
  function fallback() {
    if (!notice.hidden || !video.src) return;
    if (index + 1 >= files.length) { fail(); return; }
    resumeAt = video.currentTime || resumeAt;
    index++;
    play(true);
  }
  function play(load) {
    const request = ++attempt;
    if (load) {
      video.src = files[index];
      waiting.hidden = false;
    }
    if (video.ended) video.currentTime = 0;
    const active = video.play();
    if (video.readyState < 3) stalled();
    if (active) active.catch(err => {
      if (request !== attempt || err.name === 'AbortError') return;
      if (err.name === 'NotAllowedError') fail();
      else fallback();
    });
  }
  function start(e) {
    if (e.ctrlKey || e.altKey || e.metaKey || e.shiftKey || e.button !== 0 || !notice.hidden) return;
    e.preventDefault();
    const first = !video.src;
    if (first) {
      cover.hidden = true;
      bar.hidden = false;
      player.classList.add('pf-ready');
      if (captions) captions.hidden = false;
    }
    const bounds = player.getBoundingClientRect();
    if (e.currentTarget === jump || bounds.bottom > innerHeight || bounds.top < 0) {
      if (section.offsetHeight < innerHeight - 100) {
        section.scrollIntoView({block:'start',behavior:'instant'});
      } else {
        player.scrollIntoView({block:'center',behavior:'instant'});
      }
    }
    toggle.focus({preventScroll:true});
    if (video.paused || video.ended) play(first);
  }
  function togglePlay() {
    if (!notice.hidden) return;
    if (video.paused || video.ended) play(false);
    else video.pause();
  }
  function fullscreen() {
    const inside = document.fullscreenElement === player;
    label(full, inside ? full.dataset.leave : full.dataset.enter);
    full.classList.toggle('is-full', inside);
  }
  function nativeCaptions(on) {
    if (!cc || !video.textTracks.length) return;
    video.textTracks[0].mode = on && !captions.hidden ? 'showing' : 'disabled';
  }

  jump.addEventListener('click', start);
  cover.addEventListener('click', start);
  toggle.addEventListener('click', togglePlay);
  video.addEventListener('click', togglePlay);
  video.addEventListener('error', () => { if (video.error) fallback(); });
  video.addEventListener('loadedmetadata', () => {
    if (resumeAt) { video.currentTime = resumeAt; resumeAt = 0; }
    progress();
  });
  video.addEventListener('waiting', stalled);
  video.addEventListener('play', updateButton);
  video.addEventListener('playing', () => { if (video.readyState >= 3) settled(); updateButton(); });
  video.addEventListener('pause', () => { if (video.paused) settled(); updateButton(); });
  video.addEventListener('ended', () => { settled(); updateButton(); progress(); });
  video.addEventListener('timeupdate', progress);
  video.addEventListener('seeked', progress);
  seek.addEventListener('input', () => {
    const value = Number(seek.value);
    if (video.readyState) video.currentTime = value;
    else resumeAt = value;
    progress();
  });
  if (cc) {
    nativeCaptions(false);
    cc.addEventListener('click', () => {
      captions.hidden = !captions.hidden;
      cc.setAttribute('aria-pressed', String(!captions.hidden));
      progress();
    });
    video.addEventListener('webkitbeginfullscreen', () => nativeCaptions(true));
    video.addEventListener('webkitendfullscreen', () => nativeCaptions(false));
  }
  if ((document.fullscreenEnabled && player.requestFullscreen) || video.webkitEnterFullscreen) {
    full.hidden = false;
    full.addEventListener('click', async () => {
      try {
        if (document.fullscreenElement === player) await document.exitFullscreen();
        else if (document.fullscreenEnabled && player.requestFullscreen) await player.requestFullscreen();
        else video.webkitEnterFullscreen();
      } catch {
        // An embedded webview may deny fullscreen. Keep the inline controls usable.
        toggle.focus({preventScroll:true});
        full.hidden = true;
      }
    });
    document.addEventListener('fullscreenchange', fullscreen);
  }
  updateButton();
  fullscreen();
})();
