// Resolve resources from one site-relative storage map, even on deeply nested pages.
const root = new URL('./', import.meta.url);
let settings;
export async function asset(file) {
  settings ??= fetch(new URL('storage.json', root)).then(response => {
    if (!response.ok) throw new Error('保存先設定を取得できません。');
    return response.json();
  });
  const bases = await settings;
  if (!Object.hasOwn(bases,file.store) || !file.path || /[:?#\\]/.test(file.path) ||
      file.path.split('/').some(part => !part || part === '.' || part === '..')) throw new Error('素材のパスを確認してください。');
  const base = new URL(bases[file.store],root);
  return new URL(file.path.split('/').map(encodeURIComponent).join('/'),base).href;
}
export function mediaButton(file) {
  const button = document.createElement('button');
  button.type = 'button'; button.textContent = file.title;
  button.addEventListener('click', async () => {
    if (button.disabled) return;
    button.disabled = true;
    const dialog = document.createElement('dialog');
    const title = document.createElement('h2');
    title.textContent = file.title;
    title.id = 'media-title'; dialog.setAttribute('aria-labelledby',title.id);
    dialog.style.cssText = 'width:min(94vw,960px);max-height:92dvh;overflow:auto';
    const close = document.createElement('button');
    close.type = 'button'; close.textContent = '閉じる ×';
    close.onclick = () => dialog.close();
    dialog.append(close,title); document.body.append(dialog); dialog.showModal();
    dialog.addEventListener('close', () => {
      dialog.querySelectorAll('audio,video').forEach(media => media.pause());
      dialog.remove(); button.disabled = false; button.focus();
    },{once:true});
    try {
      const url = await asset(file);
      if (!dialog.open) return;
      const tags = {photo:'img',video:'video',audio:'audio',pdf:'iframe'};
      if (!Object.hasOwn(tags,file.kind)) throw new Error('素材形式を確認してください。');
      const node = document.createElement(tags[file.kind]);
      node.style.cssText = 'display:block;width:100%;max-height:65dvh;object-fit:contain;margin:1rem 0';
      if (file.kind === 'photo') node.alt = file.alt || file.title;
      if (file.kind === 'video' || file.kind === 'audio') {
        node.controls = true; node.preload = 'metadata'; node.autoplay = false;
        if (file.kind === 'video') node.playsInline = true;
        if (file.captions) {
          const track = document.createElement('track');
          track.kind = 'captions'; track.srclang = 'ja'; track.label = '日本語';
          track.src = await asset(file.captions); track.default = true; node.append(track);
        }
      }
      if (file.kind === 'pdf') {node.title = file.title; node.style.height = '60dvh';}
      const link = document.createElement('a');
      link.href = url; link.target = '_blank'; link.rel = 'noopener';
      link.textContent = '元のファイルを別のタブで開く';
      node.addEventListener('error', () => { const p = document.createElement('p'); p.textContent = '読み込めませんでした。保存先を確認してください。'; dialog.append(p); });
      if (dialog.open) {node.src = url; dialog.append(node,link);}
    } catch(error) { const p = document.createElement('p'); p.textContent = error.message; dialog.append(p); }
  });
  return button;
}
