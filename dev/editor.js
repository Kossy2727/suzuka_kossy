const $ = selector => document.querySelector(selector);
let initial, draft;
const clone = value => structuredClone(value);
const status = message => { $('#status').textContent = message; };
const limits = [
  ['brightness','表紙の明るさ',50,150],['position','表紙の横位置',0,100],
  ['titleScale','表紙タイトルの大きさ',75,130],['spacing','企画セクションの余白',60,150]
];
function input(parent, label, type, obj, key, attrs={}) {
  const wrap = document.createElement('label');
  const caption = document.createElement('span'); caption.textContent = label;
  const control = document.createElement('input');
  control.type = type; Object.assign(control,attrs);
  if (type === 'checkbox') control.checked = obj[key]; else control.value = obj[key] ?? '';
  function change() {
    obj[key] = type === 'checkbox' ? control.checked : ['number','range'].includes(type) ? control.valueAsNumber : control.value;
    if(type === 'range') caption.textContent = label+'　'+obj[key]+'%';
  }
  if (type === 'range') change();
  control.oninput = change; wrap.append(caption,control); parent.append(wrap);
}
function group(parent) {
  const item = document.createElement('div'); item.className = 'item'; parent.append(item); return item;
}
function paint() {
  window.timelineEditor?.paint();
  for (const node of document.querySelectorAll('[data-key]')) {
    const key = node.dataset.key;
    if(node.type === 'checkbox') node.checked = draft.site[key]; else node.value = draft.site[key];
    node.oninput = () => draft.site[key] = node.type === 'checkbox' ? node.checked : node.value;
  }
  for(const id of ['sliders','modules','history']) $('#'+id).replaceChildren();
  for(const [key,label,min,max] of limits) input($('#sliders'),label,'range',draft.site,key,{min,max});
  for(const row of draft.modules) {
    const item = group($('#modules'));
    item.append(document.createTextNode(row.id));
    input(item,'掲載する','checkbox',row,'visible');
    input(item,'企画名','text',row,'title',{required:true});
    input(item,'紹介文','text',row,'subtitle');
    input(item,'掲載順（小さい順）','number',row,'order',{required:true,min:-100000,max:100000});
  }
  for(const row of draft.updates) {
    const item = group($('#history'));
    input(item,'更新日','date',row,'date',{required:true});
    input(item,'内容','text',row,'text',{required:true});
    const remove = document.createElement('button'); remove.type = 'button'; remove.textContent = 'この履歴を外す';
    remove.onclick = () => { draft.updates.splice(draft.updates.indexOf(row),1); paint(); }; item.append(remove);
  }
}
async function preview() {
  if(window.management) {
    const result=await window.management.preview(draft);
    $('iframe').src=result.url; $('#open-preview').href=result.url;
    return;
  }
  const response = await fetch('preview',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(draft)});
  const result = await response.json();
  if(!response.ok) throw Error(result.error);
  $('iframe').src = result.url; $('#open-preview').href = result.url;
}
async function start() {
  initial = window.management ? await window.management.load() : await (await fetch('settings')).json();
  draft = clone(initial); paint();
  $('#form').onsubmit = async e => {
    e.preventDefault();
    try { await preview(); status('下書きをプレビューに反映しました。'); } catch(error) {status(error.message);}
  };
  $('#reset').onclick = () => {draft = clone(initial); paint(); const url=window.management?.resetPreview() || '../'; $('iframe').src=url; $('#open-preview').href=url;status('読み込み時の設定に戻しました。');};
  $('#add').onclick = () => {
    const now = new Date();
    const date = new Intl.DateTimeFormat('sv-SE',{timeZone:'Asia/Tokyo'}).format(now);
    draft.updates.unshift({date,text:''}); paint();
  };
  for(const key of ['site','modules','updates','all']) {
    const button = document.createElement('button'); button.type = 'button';
    button.textContent = key === 'all' ? '一括バックアップ' : key+'.json を書き出す';
    button.onclick = async () => {
      try {
        await preview();
        const blob = new Blob([JSON.stringify(key === 'all' ? draft : draft[key],null,2)+'\n'],{type:'application/json'});
        const url = URL.createObjectURL(blob); const a = document.createElement('a');
        a.href=url; a.download=(key==='all'?'archive-settings':key)+'.json'; a.click();
        setTimeout(() => URL.revokeObjectURL(url),5000); status('設定を書き出しました。');
      } catch(error) {status(error.message);}
    };
    $('#exports').append(button);
  }
  $('#import').onchange = async e => {
    const file = e.target.files[0]; if(!file) return;
    const before = clone(draft);
    try {
      const data = JSON.parse(await file.text());
      const key = file.name.split('.')[0];
      if(data.site && data.modules && data.updates) draft = {...data,events:data.events ?? draft.events};
      else if(['site','modules','updates'].includes(key)) draft[key] = data;
      else throw Error('一括設定、site.json、modules.json、updates.json のいずれかを選んでください。');
      await preview(); paint(); status('設定を下書きに読み込みました。');
    } catch(error) {draft=before;paint();status(error.message);}
    e.target.value='';
  };
  window.management?.connect();
}
start().catch(error => status('読み込みに失敗しました。'+error.message));
