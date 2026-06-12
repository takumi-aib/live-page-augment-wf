/* video-carousel preset — additive interactions (host JS は無改変) */
(function () {
  function ready(fn) {
    if (document.readyState !== 'loading') fn();
    else document.addEventListener('DOMContentLoaded', fn);
  }

  function makeIframeSrc(source, id, hash, opts) {
    opts = opts || {};
    if (source === 'vimeo') {
      const base = 'https://player.vimeo.com/video/' + id + (hash ? '?h=' + hash : '?');
      const params = ['autoplay=1', 'playsinline=1'];
      if (opts.muted) params.push('muted=1');
      if (opts.loop) params.push('loop=1');
      if (opts.background) params.push('controls=0', 'background=1');
      return base + (hash ? '&' : '') + params.join('&');
    } else if (source === 'youtube') {
      return 'https://www.youtube.com/embed/' + id + '?autoplay=1&playsinline=1' + (opts.muted ? '&mute=1' : '');
    }
    return id; // direct mp4 url
  }

  function openModal(source, id, hash, title) {
    const modal = document.createElement('div');
    modal.className = 'VcModal';
    modal.setAttribute('role', 'dialog');
    modal.setAttribute('aria-modal', 'true');
    modal.setAttribute('aria-label', title || '');

    const box = document.createElement('div');
    box.className = 'VcModalBox';

    const closeBtn = document.createElement('button');
    closeBtn.className = 'VcModalClose';
    closeBtn.setAttribute('type', 'button');
    closeBtn.setAttribute('aria-label', '閉じる');
    closeBtn.innerHTML = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M5 5l14 14M19 5L5 19"/></svg>';

    let inner;
    if (source === 'direct_mp4') {
      inner = document.createElement('video');
      inner.className = 'VcModalIframe';
      inner.src = id;
      inner.controls = true;
      inner.autoplay = true;
      inner.playsInline = true;
    } else {
      inner = document.createElement('iframe');
      inner.className = 'VcModalIframe';
      inner.src = makeIframeSrc(source, id, hash);
      inner.setAttribute('allow', 'autoplay; fullscreen; picture-in-picture; clipboard-write; encrypted-media; web-share');
      inner.setAttribute('allowfullscreen', '');
      inner.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin');
    }

    box.appendChild(closeBtn);
    box.appendChild(inner);
    modal.appendChild(box);
    document.body.appendChild(modal);
    const prev = document.body.style.overflow;
    document.body.style.overflow = 'hidden';

    function close() {
      modal.remove();
      document.body.style.overflow = prev;
      document.removeEventListener('keydown', onKey);
    }
    function onKey(e) { if (e.key === 'Escape') close(); }
    closeBtn.addEventListener('click', close);
    modal.addEventListener('click', function (e) { if (e.target === modal) close(); });
    document.addEventListener('keydown', onKey);
    setTimeout(function () { closeBtn.focus(); }, 50);
  }

  ready(function () {
    const sections = document.querySelectorAll('.VcSection');
    sections.forEach(function (section) {
      // Click → modal
      section.querySelectorAll('.VcVideoWrap').forEach(function (wrap) {
        function trigger() {
          const id = wrap.getAttribute('data-video-id');
          const source = wrap.getAttribute('data-video-source') || 'vimeo';
          const hash = wrap.getAttribute('data-video-hash') || '';
          const url = wrap.getAttribute('data-video-url') || '';
          const title = wrap.getAttribute('aria-label') || '';
          if (!id) return;
          // direct_mp4 の場合は data-video-id に URL が入っている想定
          openModal(source, source === 'direct_mp4' ? (url || id) : id, hash, title);
          if (window.dataLayer) {
            window.dataLayer.push({ event: 'vc_video_play', video_id: id });
          }
        }
        wrap.addEventListener('click', trigger);
        wrap.addEventListener('keydown', function (e) {
          if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); trigger(); }
        });
      });

      // PC hover preview
      if (window.matchMedia && window.matchMedia('(hover: hover)').matches) {
        section.querySelectorAll('.VcVideoWrap').forEach(function (wrap) {
          let timer = null;
          wrap.addEventListener('mouseenter', function () {
            if (wrap.querySelector('.VcPreview')) return;
            timer = setTimeout(function () {
              const id = wrap.getAttribute('data-video-id');
              const source = wrap.getAttribute('data-video-source') || 'vimeo';
              const hash = wrap.getAttribute('data-video-hash') || '';
              if (source !== 'vimeo' && source !== 'youtube') return;
              const preview = document.createElement('iframe');
              preview.className = 'VcPreview';
              preview.src = makeIframeSrc(source, id, hash, { muted: true, loop: true, background: true });
              preview.setAttribute('allow', 'autoplay');
              Object.assign(preview.style, {
                position: 'absolute', inset: '0', width: '100%', height: '100%', border: '0', pointerEvents: 'none'
              });
              wrap.appendChild(preview);
            }, 400);
          });
          wrap.addEventListener('mouseleave', function () {
            if (timer) clearTimeout(timer);
            const p = wrap.querySelector('.VcPreview');
            if (p) p.remove();
          });
        });
      }

      // Arrow scroll
      const carousel = section.querySelector('.VcCarousel');
      if (carousel) {
        const prev = section.querySelector('.VcArrow--prev');
        const next = section.querySelector('.VcArrow--next');
        const firstCard = carousel.querySelector('.VcCard');
        const step = firstCard ? firstCard.offsetWidth + 16 : 320;
        if (prev) prev.addEventListener('click', function () { carousel.scrollBy({ left: -step, behavior: 'smooth' }); });
        if (next) next.addEventListener('click', function () { carousel.scrollBy({ left: step, behavior: 'smooth' }); });
      }
    });
  });
})();
