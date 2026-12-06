// Read scroll position without taking over wheel, touch or keyboard input.
const opening = document.querySelector('.opening');
const limit = value => Math.max(0, Math.min(1, value));
const preference = matchMedia('(prefers-reduced-motion: reduce)');
const prints = [...document.querySelectorAll('.print')];
const canvases = [...document.querySelectorAll('.canvas iframe')];
let scheduled = false;

function updateScenes() {
  scheduled = false;
  const motion = document.body.classList.contains('motion') && !preference.matches;
  const height = document.documentElement.clientHeight;
  if (motion) {
    const progress = limit(scrollY / opening.offsetHeight);
    opening.style.setProperty('--zoom', 1 + progress * .045);
    opening.style.setProperty('--light', 1 - progress * .33);
    opening.style.setProperty('--type-light', 1 - limit(progress * 1.8));
    opening.style.setProperty('--rise', progress * 35 + 'px');
    for (const print of prints) {
      const rect = print.getBoundingClientRect();
      if (rect.top < height && rect.bottom > 0) {
        const entry = limit((height - rect.top) / (height + rect.height));
        print.style.setProperty('--print-zoom', 1.065 - entry * .065);
      }
    }
  }
  for (const frame of canvases) {
    const rect = frame.getBoundingClientRect();
    const progress = limit((height - rect.top) / (height + rect.height));
    frame.contentWindow.postMessage({type:'archive:scene', motion, progress:motion ? progress : 0}, location.origin);
  }
}
function requestUpdate() {
  if (!scheduled) {
    scheduled = true;
    requestAnimationFrame(updateScenes);
  }
}
addEventListener('scroll', requestUpdate, {passive:true});
addEventListener('resize', requestUpdate);
preference.addEventListener('change', requestUpdate);
canvases.forEach(frame => frame.addEventListener('load', requestUpdate));
requestUpdate();
