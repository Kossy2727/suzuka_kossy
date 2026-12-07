window.timelineEditor = (() => {
  const years = [2021,2022,2023,2024,2025,2026];
  const node = id => document.getElementById(id);
  let pending;

  function button(text, run) {
    const item=document.createElement('button');
    item.type='button'; item.textContent=text; item.onclick=run;
    return item;
  }

  function redraw() {
    paint();
    window.management.mark();
  }

  function paint(openId) {
    const list=node('events-list');
    if (!list || !draft?.events) return;
    const year=Number(node('events-year').value) || years[0];
    const records=draft.events.filter(row=>row.year===year).sort((a,b)=>
      (a.start || '9999').localeCompare(b.start || '9999') || a.title.localeCompare(b.title));
    node('events-count').textContent=records.length+'件';
    list.replaceChildren();
    for (const row of records) {
      const card=document.createElement('details');
      card.className='item';
      card.open=typeof openId==='string' && row.id===openId;
      const summary=document.createElement('summary');
      const title=()=> summary.textContent=(row.start || '実施日不明')+'　'+(row.title || '新しい行事')+
        (row.visible?'':'（非表示）');
      title(); card.append(summary);
      card.addEventListener('input',title);
      const identity=document.createElement('p');
      identity.textContent='ID '+row.id;
      card.append(identity);
      const field=document.createElement('label');
      const move=document.createElement('select');
      for(const choice of years) move.add(new Option(choice+'年度',choice));
      move.value=row.year;
      move.onchange=()=>{
        row.year=Number(move.value);node('events-year').value=move.value;
        paint(row.id);window.management.mark();
      };
      field.append('年度',move);card.append(field);
      input(card,'行事名','text',row,'title',{required:true});
      input(card,'実施日・開始日（YYYY-MM または YYYY-MM-DD）','text',row,'start',{maxLength:10});
      input(card,'終了日（複数日開催の場合）','text',row,'end',{maxLength:10});
      input(card,'説明文','text',row,'description');
      input(card,'注釈（中止・延期など）','text',row,'note');
      input(card,'公開対象に含める','checkbox',row,'visible');
      for (const article of row.articles || []) {
        const fields=group(card);
        input(fields,'関連記事のHTTPS URL','url',article,'url',{required:true});
        input(fields,'リンクの表示名','text',article,'label');
        input(fields,'記事掲載日（YYYY-MM または YYYY-MM-DD）','text',article,'published',{maxLength:10});
        fields.append(button('関連記事を外す',()=>{
          row.articles.splice(row.articles.indexOf(article),1);paint(row.id);window.management.mark();
        }));
      }
      card.append(button('関連記事を追加',()=>{
        (row.articles ??= []).push({url:'',label:'',published:''});
        paint(row.id);window.management.mark();
      }), button('行事を削除',()=>{
        if (!confirm('この行事を削除しますか？')) return;
        draft.events.splice(draft.events.indexOf(row),1);redraw();
      }));
      list.append(card);
    }
  }

  function clearImport() {
    pending=null;
    node('events-review').hidden=true;
    node('events-import-list').replaceChildren();
  }

  function connect() {
    const selection=node('events-year');
    for (const year of years) selection.add(new Option(year+'年度',year));
    selection.onchange=paint;
    node('new-event').onclick=()=>{
      const row={id:crypto.randomUUID(),year:Number(selection.value),title:'',start:'',end:'',
        description:'',note:'',articles:[],visible:false};
      draft.events.push(row);paint(row.id);window.management.mark();
    };
    const message=text=>node('events-message').textContent=text;
    node('events-import').onchange=async event=>{
      const file=event.target.files[0];
      clearImport();
      if (!file) return;
      try {
        if (file.size>250000) throw Error('JSONを250KB以下に分けてください。');
        const json=(await file.text()).replace(/^\uFEFF/,'');
        const existing=JSON.stringify(draft.events);
        const {added}=await window.management.importEvents(json,draft.events);
        if (!added.length) throw Error('追加する行事がありません。');
        pending={added,existing};
        node('events-summary').textContent=added.length+'件を追加します。公開対象 '+added.filter(row=>row.visible).length+'件';
        for(const row of added){
          const li=document.createElement('li');
          li.textContent=row.year+'年度　'+(row.start||'実施日不明')+'　'+row.title+(row.visible?'':'（非表示）');
          node('events-import-list').append(li);
        }
        node('events-review').hidden=false;
        message('');
      }catch(error){message(error.message);}
      finally{event.target.value='';}
    };
    node('accept-events').onclick=()=>{
      if(!pending) return;
      if(pending.existing!==JSON.stringify(draft.events)) {
        clearImport();message('一覧の内容が変わりました。ファイルを選び直してください。');return;
      }
      const {added}=pending;
      draft.events.push(...added);
      selection.value=added[0].year;
      clearImport();redraw();
      message(added.length+'件を追加しました。「下書きを保存」で記録できます。');
    };
    node('cancel-events').onclick=()=>{clearImport();message('取り込みを取り消しました。');};
    paint();
  }

  return {paint,connect};
})();
