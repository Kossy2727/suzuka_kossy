const menu = document.querySelector('#menu-dialog');
const opener = document.querySelector('#menu-open');
opener.addEventListener('click', () => menu.showModal());
document.querySelector('#credit')?.addEventListener('click', () => document.querySelector('#credit-dialog').showModal());
for (const dialog of document.querySelectorAll('dialog')) {
  dialog.querySelector('[data-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('click', e => {
    if (e.target === dialog) {
      const box = dialog.getBoundingClientRect();
      if (e.clientX < box.left || e.clientX > box.right || e.clientY < box.top || e.clientY > box.bottom) dialog.close();
    }
  });
}
menu.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
  menu.close();
  if (link.hash && link.pathname === location.pathname) {
    const section = document.getElementById(link.hash.slice(1));
    if (section) { section.tabIndex = -1; section.focus({preventScroll:true}); }
  }
}));
// Only the matching embedded document may report its own height.
window.addEventListener('message', e => {
  if (e.origin !== location.origin || e.data?.type !== 'archive:height') return;
  const frame = [...document.querySelectorAll('iframe.module')].find(item => item.contentWindow === e.source);
  if (frame && Number.isFinite(e.data.height)) frame.style.height = Math.min(12000, Math.max(80, e.data.height)) + 'px';
});
