// Loaded only from the local management origin. The session key lives in memory.
window.management = (() => {
  let state, confirmation, timer, busy = false;
  const el = id => document.getElementById(id);
  const dirty = () => JSON.stringify(initial) !== JSON.stringify(draft);
  function mark() {
    el('draft-state').textContent = dirty() ? '未保存の入力があります。' : state?.saved ? '保存済みの下書きがあります。' : '制作フォルダの設定を表示しています。';
    el('confirmation').hidden = true;
    confirmation = null;
  }
  function requireSaved() {
    if (dirty()) throw Error('未保存の入力があります。先に「下書きを保存」するか、変更を取り消してください。');
  }
  async function post(action, data={}) {
    const response = await fetch('/'+action,{method:'POST',headers:{
      'Content-Type':'application/json','X-Desk-Session':state.token
    },body:JSON.stringify({revision:state.revision,...data})});
    const result = await response.json();
    if(!response.ok) throw Error(result.error || '操作に失敗しました。');
    return result;
  }
  function applyState(next) {
    state = next;
    initial = clone(state.data); draft = clone(initial); paint();
    el('location').textContent = '制作フォルダ　'+state.root+'　／　main '+state.head.slice(0,7);
    const list=el('backups');
    list.replaceChildren(...next.backups.map(id=>new Option(
      id.replace(/^(\d{4})(\d{2})(\d{2})-(\d{2})(\d{2})(\d{2})-(\d{6})-.+$/, '$1/$2/$3 $4:$5:$6.$7'),id)));
    el('restore').disabled = !next.backups.length;
    el('discard').disabled = !next.saved;
    el('recheck').hidden = !next.pending;
    document.querySelector('header a').href=state.baseUrl;
    document.querySelector('a[href="lab.html"]')?.setAttribute('data-lab','');
    document.querySelector('[data-lab]').href=state.lab;
    const url=state.draftUrl||state.baseUrl;
    el('open-preview').href=url; document.querySelector('iframe').src=url;
    mark();
  }
  function lock(value) {
    busy=value;
    if (el('form')) el('form').inert=value;
    if (el('desk')) el('desk').inert=value;
  }
  async function reload() {
    const res=await fetch('/state');
    const data=await res.json();
    if(!res.ok) throw Error(data.error);
    applyState(data);
  }
  async function poll() {
    clearTimeout(timer);
    timer=null;
    try {
      const res=await fetch('/job');
      if(!res.ok) throw Error();
      const job=await res.json();
      status(job.message);
      if(job.busy) {timer=setTimeout(poll,1800);return;}
      await reload(); lock(false);
      status(job.message);
    } catch {
      lock(false); el('recheck').hidden=false;
      status('管理室に接続できません。公開結果は未確認です。管理室を開き直してください。');
    }
  }
  const actions={
    async 'save-draft'() {
      if(!el('form').reportValidity())return;
      const result=await post('save',{data:draft});applyState(result.state);status(result.message);
    },
    async sync() {requireSaved();const r=await post('sync');applyState(r.state);status(r.message);},
    async review() {
      requireSaved();const result=await post('review');confirmation=result.confirmation;
      el('diff').textContent=Object.values(result.diff).join('\n');
      const includesCode = result.base !== result.remote;
      el('confirmation').hidden=false;
      status(includesCode ? '初回の機能更新を含みます。企画・年譜・管理室の差分を確認してください。'
        : '公開先は Kossy2727/suzuka_kossy の main です。差分を確認してください。');
    },
    async publish() {
      requireSaved();if(!confirmation)throw Error('公開差分を再確認してください。');
      await post('publish',{confirmation});el('confirmation').hidden=true;await poll();
    },
    async recheck() {requireSaved();await post('recheck');await poll();},
    async restore() {
      requireSaved();if(!confirm('選択したバックアップを下書きに復元しますか？ 現在の状態も退避します。'))return;
      const r=await post('restore',{id:el('backups').value});applyState(r.state);status(r.message);
    },
    async discard() {
      requireSaved();if(!confirm('下書きを退避して制作版に戻しますか？ バックアップから復元できます。'))return;
      const r=await post('discard');applyState(r.state);status(r.message);
    },
    async stop() {
      requireSaved();if(!confirm('このPCの管理室を終了しますか？'))return;
      await post('stop');document.querySelector('main').textContent='管理室を終了しました。このタブを閉じてください。';
    },
    async 'cancel-publish'() {el('confirmation').hidden=true;confirmation=null;}
  };
  return {
    async load() {
      const r=await fetch('/state');state=await r.json();
      if(!r.ok)throw Error(state.error);return state.data;
    },
    async preview(data) {return post('preview',{data});},
    async importEvents(json,existing) {return post('event-import',{json,existing});},
    resetPreview() {return state.draftUrl||state.baseUrl;},
    mark,
    connect() {
      const extra=document.createElement('details');
      const summary=document.createElement('summary');summary.textContent='設定ファイルの入出力（任意）';
      el('form').append(extra);extra.append(summary,document.querySelector('.import'),el('exports'));
      el('desk').before(el('status'));
      applyState(state);
      window.timelineEditor?.connect();
      el('form').addEventListener('input',mark);
      el('form').addEventListener('click',()=>setTimeout(mark,0));
      window.addEventListener('beforeunload',event=>{if(dirty()){event.preventDefault();event.returnValue='';}});
      for(const [id,run] of Object.entries(actions)) {
        el(id).onclick=async()=>{
          if(busy)return;
          lock(true);
          try {await run();}catch(error){status(error.message || '操作に失敗しました。');}
          finally {if(!timer)lock(false);}
        };
      }
      if(state.job.busy){lock(true);poll();}else if(state.pending)status('前回の公開結果は未確認です。「配信結果を再確認」を利用できます。');
    }
  };
})();
