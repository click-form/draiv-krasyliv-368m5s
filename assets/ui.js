(function(){
if(window.__siteUiV4)return;window.__siteUiV4=true;window.__siteUiReady=true;
function setMenu(open){var m=document.getElementById('sx-mobile');var b=document.querySelector('.sx-burger');if(!m||!b)return;m.hidden=!open;b.setAttribute('aria-expanded',String(open));}
document.addEventListener('click',function(e){
 var t=e.target;if(!t||!t.closest)return;
 var bg=t.closest('.sx-burger');
 if(bg){e.preventDefault();e.stopImmediatePropagation();setMenu(bg.getAttribute('aria-expanded')!=='true');return;}
 if(t.closest('#sx-mobile a'))setMenu(false);
},true);
document.addEventListener('keydown',function(e){if(e.key==='Escape')setMenu(false);});
window.addEventListener('resize',function(){if(window.innerWidth>900)setMenu(false);});
function init(){setMenu(false);}
if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',function(){setTimeout(init,0);});}else{setTimeout(init,0);}
})(); (function(){if(window.__sxLb)return;window.__sxLb=true;function box(){var b=document.querySelector('.sx-lightbox');if(b)return b;b=document.createElement('div');b.className='sx-lightbox';b.hidden=true;b.setAttribute('role','dialog');b.setAttribute('aria-modal','true');var x=document.createElement('button');x.type='button';x.className='sx-lightbox-close';x.setAttribute('aria-label','Закрити');x.textContent=String.fromCharCode(215);b.appendChild(x);b.appendChild(document.createElement('img'));document.body.appendChild(b);return b;}function openLb(src,alt){var b=box();var i=b.querySelector('img');i.src=src;i.alt=alt||'';b.hidden=false;document.body.style.overflow='hidden';}function closeLb(){var b=document.querySelector('.sx-lightbox');if(b&&!b.hidden){b.hidden=true;document.body.style.overflow='';}}document.addEventListener('click',function(e){var t=e.target;if(!t||!t.closest)return;if(t.closest('.sx-lightbox')){e.preventDefault();closeLb();return;}var img=t.closest('main img');if(!img)return;e.preventDefault();openLb(img.currentSrc||img.src,img.alt);});document.addEventListener('keydown',function(e){if(e.key==='Escape')closeLb();});})(); (function(){if(window.__sxTheme)return;window.__sxTheme=true;var K='sx-theme';function get(){try{return localStorage.getItem(K);}catch(e){return null;}}function put(v){try{localStorage.setItem(K,v);}catch(e){}}var cur=get()==='dark'?'dark':'light';function apply(t){cur=t;document.documentElement.setAttribute('data-theme',t);var b=document.querySelector('.sx-theme');if(b){b.textContent=t==='dark'?String.fromCharCode(9728):String.fromCharCode(9790);b.setAttribute('aria-label',t==='dark'?'Світла тема':'Темна тема');}}function mount(){if(document.querySelector('.sx-theme'))return;var b=document.createElement('button');b.type='button';b.className='sx-theme';var host=document.querySelector('.sx-tools');if(host){host.insertBefore(b,host.firstChild);}else{b.className+=' sx-float';document.body.appendChild(b);}b.addEventListener('click',function(){var n=cur==='dark'?'light':'dark';put(n);apply(n);});apply(cur);}apply(cur);if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',mount);}else{mount();}Array.prototype.forEach.call(document.querySelectorAll('img'),function(im){im.decoding='async';});var h=document.querySelector('.hero-figure img');if(h){h.loading='eager';h.setAttribute('fetchpriority','high');}})(); 
(function(){
function initBasket(){
 const root=document.querySelector('[data-basket]');
 if(location.hash==='#menuText'&&document.getElementById('menuViewToggle')?.getAttribute('aria-expanded')==='false'){
 setTimeout(()=>{const b=document.getElementById('menuViewToggle');if(b?.getAttribute('aria-expanded')==='false')b.click()},0)
 }
 if(!root||root.dataset.ready)return;
 root.dataset.ready='yes';
 const get=id=>document.getElementById('kb-'+id);
 const rows=JSON.parse(get('data').textContent);
 const key='basket.v2:'+new URL('.',location.href).pathname;
 let state={items:{},guests:2,sets:2},active=null;
 const valid=(v,min=1,max=99)=>Number.isInteger(v)&&v>=min&&v<=max;
 function load(){
 try{
 const raw=JSON.parse(localStorage.getItem(key)||'{}');
 state.items={};
 for(const row of rows)if(valid(raw.items?.[row.label]))state.items[row.label]=raw.items[row.label];
 if(valid(raw.guests,1,20))state.guests=raw.guests;
 if(valid(raw.sets,0))state.sets=raw.sets;
 }catch{get('warning').hidden=false}
 get('guests').value=state.guests;get('sets').value=state.sets;
 render();
 }
 function save(){try{localStorage.setItem(key,JSON.stringify(state))}catch{get('warning').hidden=false}render()}
 function button(text,label,action){const b=document.createElement('button');b.type='button';b.textContent=text;b.setAttribute('aria-label',label);b.onclick=action;return b}
 function render(){
 const list=get('list');list.replaceChildren();let total=0;
 const seen=new Set();
 for(const row of rows){
 const q=state.items[row.label];if(!q||seen.has(row.label))continue;
 seen.add(row.label);total+=q;
 const li=document.createElement('li'),label=document.createElement('span');
 label.textContent=row.label;
 if(get('onsite')){li.append(label,document.createTextNode(' × '+q));list.append(li);continue}
 const edit=button('× '+q,'Змінити кількість: '+row.name,()=>editRow(row,true));
 const del=button('Видалити','Видалити: '+row.name,()=>{delete state.items[row.label];get('status').textContent='';save()});
 li.append(label,edit,del);list.append(li)
 }
 get('count').textContent=String(total);
 get('empty').hidden=total>0||!!get('call')?.checked||!!get('onsite')?.checked;
 get('summary').textContent='Порцій: '+total+' · Гостей: '+state.guests+' · Комплектів: '+state.sets;
 }
 const dialog=get('dialog'),qty=get('qty');
 function editRow(row,editing){
 if(!row)return;
 active={row,editing};
 const prev=state.items[row.label]||0;
 if(!editing&&prev===99)active.editing=true;
 get('title').textContent=row.name;
 get('confirm').textContent=active.editing?'Зберегти':'Додати в кошик';
 qty.max=active.editing?99:99-prev;
 qty.value=active.editing?prev:1;
 dialog.showModal()
 }
 if(dialog){
 get('cancel').onclick=()=>dialog.close();
 get('minus').onclick=()=>qty.stepDown();
 get('plus').onclick=()=>qty.stepUp();
 get('form').onsubmit=e=>{
 e.preventDefault();if(!active||!qty.reportValidity())return;
 const {row,editing}=active;
 const sum=(editing?0:state.items[row.label]||0)+qty.valueAsNumber;
 if(!valid(sum))return;
 state.items[row.label]=sum;save();dialog.close();
 get('status').textContent=row.name+' · У кошику: '+sum;
 const b=document.querySelector('[data-kb="'+row.i+'"]');
 if(b){const t=b.querySelector('span');if(t){t.textContent='Додано ✓';setTimeout(()=>{t.textContent='Додати'},1300)}}
 };
 document.querySelectorAll('[data-kb]').forEach(b=>b.onclick=()=>editRow(rows.find(x=>x.i===Number(b.dataset.kb)),false));
 }
 const chips=document.querySelectorAll('[data-category]');
 chips.forEach(b=>b.onclick=()=>{
 chips.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));
 document.querySelectorAll('[data-dish]').forEach(x=>x.hidden=b.dataset.category!=='Усі'&&!rows.some(r=>r.parent===Number(x.dataset.dish)&&r.group===b.dataset.category))
 });
 for(const k of ['guests','sets']){
 const input=get(k);
 input.oninput=()=>{if(input.validity.valid){state[k]=input.valueAsNumber;save()}};
 input.onchange=()=>{if(!input.validity.valid)input.value=state[k]};
 }
 const call=get('call'),onsite=get('onsite');
 const form=document.getElementById('demo-reservation');
 if(form&&call){
 const pickup=get('pickup'),guests=get('guests'),submit=form.querySelector('.reserve-submit'),title=document.querySelector('.reserve-intro h1'),intro=document.querySelector('.reserve-intro p');
 const swap=(el,alt,on)=>{if(!el)return;if(!el.dataset.before)el.dataset.before=el.innerHTML;if(on)el.textContent=alt;else el.innerHTML=el.dataset.before};
 function syncCall(){
 const take=!!pickup?.checked;form.dataset.pickup=take?'yes':'no';if(take)call.checked=onsite.checked=false;call.disabled=onsite.disabled=guests.disabled=take;guests.closest('label').hidden=take;
 swap(title,'Замовлення із собою',take);swap(intro,'Оберіть дату й час отримання. Столик не бронюється.',take);swap(submit,'Замовити із собою',take);
 if(take)root.querySelector('details').open=true;
 if(onsite.checked)call.checked=false;
 const on=call.checked||onsite.checked;
 get('onsite-info').hidden=!onsite.checked;
 get('count').hidden=on;
 get('call-info').hidden=!call.checked;
 root.querySelectorAll('.kb-picker,#kb-list,#kb-empty,.kb-link,#kb-status').forEach(el=>{el.hidden=on||(el===get('empty')&&get('list').childElementCount>0)});
 get('summary').hidden=on;
 }
 form.basketPayload=()=>{
 const out={mode:pickup?.checked?'pickup':onsite.checked?'onsite':call.checked?'callback':'menu',cutlery:state.sets};
 if(!call.checked&&!onsite.checked){
 const seen=new Set();
 out.items=rows.filter(r=>state.items[r.label]&&!seen.has(r.label)&&seen.add(r.label)).map(r=>({id:r.i,qty:state.items[r.label]}));
 }
 return out;
 };
 call.addEventListener('change',()=>{if(call.checked)onsite.checked=false;syncCall()});
 onsite.addEventListener('change',syncCall);pickup?.addEventListener('change',()=>{syncCall();document.getElementById('reserve-status').hidden=true});form.addEventListener('submit',ev=>{if(!pickup?.checked)return;const status=document.getElementById('reserve-status');if(!form.basketPayload().items?.length){ev.preventDefault();ev.stopImmediatePropagation();status.hidden=false;status.textContent='Додайте страви в меню для замовлення із собою.';status.scrollIntoView({block:'center'});return}if(!form.dataset.connected){ev.preventDefault();ev.stopImmediatePropagation();status.hidden=false;status.textContent='Демо-форма. Замовлення із собою не надіслано.'}},true);
 form.addEventListener('reset',()=>setTimeout(()=>{state={items:{},guests:2,sets:2};save();get('status').textContent='';syncCall()},0));
 window.addEventListener('pageshow',syncCall);
 window.addEventListener('storage',()=>setTimeout(syncCall,0));
 syncCall()
 }
 window.addEventListener('pageshow',load);
 window.addEventListener('storage',e=>{if(e.key===key)load()});
 load();
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',initBasket);else initBasket()
})();
;(function(){
function start(){
const a=document.getElementById('venue-cart');if(!a)return;
const badge=a.querySelector('b'),key='basket.v2:'+new URL('.',a.href).pathname;
function update(){try{const c=document.getElementById('kb-count');const n=c?Number(c.textContent):Object.values(JSON.parse(localStorage.getItem(key)||'{}').items||{}).reduce((s,v)=>s+(Number.isInteger(v)&&v>0&&v<=99?v:0),0);badge.textContent=String(n||0)}catch{}}
const c=document.getElementById('kb-count');if(c)new MutationObserver(update).observe(c,{childList:true,subtree:true,characterData:true});
update();window.addEventListener('pageshow',update);window.addEventListener('storage',update);
const panel=document.querySelector('#menuText [data-basket] details');
if(!panel)return;
function openCart(){const b=document.getElementById('menuViewToggle');if(b?.getAttribute('aria-expanded')==='false')b.click();panel.open=true;panel.querySelector('summary')?.focus({preventScroll:true});panel.scrollIntoView({block:'center'})}
a.addEventListener('click',e=>{if(e.ctrlKey||e.metaKey||e.shiftKey)return;e.preventDefault();openCart()});
if(location.hash==='#venue-basket')setTimeout(openCart,50)
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start()
})();