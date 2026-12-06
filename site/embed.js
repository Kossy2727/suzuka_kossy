if (window.parent !== window) {
  const notify = () => parent.postMessage({type:'archive:height', height:Math.ceil(document.body.getBoundingClientRect().height)}, location.origin);
  new ResizeObserver(notify).observe(document.body);
  addEventListener('load', notify);
}
