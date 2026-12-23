/* Public demo only. A configured registration link opens a separate HTTPS service. */
(()=>{
'use strict';
const endpoint='';
const code=['cnc-milling','cnc-turning','laser','sheet'];
const names=[['CNC-frezen','CNC milling'],['CNC-draaien','CNC turning'],['Lasersnijden','Laser cutting'],['Plaatbewerking','Sheet metal']];
const en=()=>document.documentElement.lang==='en',T=(a,b)=>en()?b:a;
const key=role=>'nmu:23:'+role;
function get(role){
 try{
  const x=JSON.parse(sessionStorage.getItem(key(role)));
  if(x&&Number.isInteger(x.index)&&names[x.index]&&['yes','later','unknown'].includes(x.when))return x;
 }catch{}
 return null;
}
function coverage(){
 const maker=get('maker'),buyer=get('buyer');
 return '<section id="coverage23" class="card" translate="no"><small>'+T('DEMO · ALLEEN DIT TABBLAD','DEMO · THIS TAB ONLY')+'</small><h2>'+T('Opbouw van het netwerk','Network development')+'</h2><p>'+T('Oefenprofielen en interesse per bewerking. Er zijn geen echte aanmeldingen of geverifieerde fabrikanten gekoppeld.','Sample profiles and interest by process. No real registrations or verified manufacturers are connected.')+'</p><div class="table23"><table><thead><tr>'+
 T('<th>Bewerking</th><th>Profielen</th><th>Ruimte</th><th>Inkopers</th><th>Aanvragen</th>','<th>Process</th><th>Profiles</th><th>Available</th><th>Buyers</th><th>Requests</th>')+'</tr></thead><tbody>'+
 names.map((pair,i)=>'<tr><th>'+T(...pair)+'</th><td>'+Number(maker?.index===i)+'</td><td>'+Number(maker?.index===i&&maker.when==='yes')+'</td><td>'+Number(buyer?.index===i)+'</td><td>'+T('Gesloten','Closed')+'</td></tr>').join('')+
 '</tbody></table></div><p>'+T('We streven naar 20 bedrijven en minimaal 3 actieve fabrikanten per bewerking. Alleen de server kan aanvragen vrijgeven.','We aim for 20 companies and at least 3 active manufacturers per process. Only the server can enable requests.')+'</p></section>';
}
window.NMUPilot={coverage};
function refreshOverview(){
 const panel=document.getElementById('coverage23');
 if(panel)panel.outerHTML=coverage();
}
document.addEventListener('nmu:language',refreshOverview);
window.addEventListener('pageshow',refreshOverview);
document.addEventListener('DOMContentLoaded',()=>{
 const $=s=>document.querySelector(s),modal=$('#entry23');
 if(!modal)return;
 const view=$('#entryContent'),start=$('#recruit23'),brief=$('#demo23');
 let role='maker',index=-1,when='unknown',saved=false,step=0;
 const name=i=>T(...names[i]);
 const labels=()=>[T('Nu ruimte','Available now'),T('Later ruimte','Available later'),T('Nog onbekend','Not sure')];
 function render(){
  const maker=role==='maker';
  const live=endpoint.startsWith('https://');
  const label=maker?T('Voor fabrikanten','For manufacturers'):T('Voor opdrachtgevers','For buyers');
  const methods=names.map((p,i)=>'<button type="button" data-pick="'+i+'" aria-pressed="'+(i===index)+'"><img alt="" src="identiteit/mini'+i+'.webp">'+name(i)+'</button>').join('');
  const button=(a,title,main=false)=>'<button type="button" data-step="'+a+'" class="btn '+(main?'accent':'')+'">'+title+'</button>';
  let html='<div class="tag23">'+label+' · '+(live?'Pilot':'Demo')+'</div>';
  if(step===0){
   html+='<h2 id="entryTitle">'+(maker?T('Jouw machines. Nieuwe opdrachtgevers.','Your machines. New customers.'):T('Blijf op de hoogte','Stay informed'))+'</h2><p>'+
    (maker?T('Kies je belangrijkste bewerking. Je bepaalt zelf op welke aanvragen je straks reageert. De pilot is gratis en vrijblijvend.','Choose your main process. You decide which requests to respond to. The pilot is free and carries no obligation.'):T('Welke bewerking wil je uitbesteden? We openen aanvragen zodra er voldoende geschikte fabrikanten zijn.','Which process do you need? Requests will open when enough suitable manufacturers are available.'))+'</p><div class="pick23">'+methods+'</div>';
   if(maker&&!live)html+='<label>'+T('Ruimte voor extra werk','Capacity for new jobs')+'<select id="when23">'+['yes','later','unknown'].map((v,i)=>'<option value="'+v+'" '+(v===when?'selected':'')+'>'+labels()[i]+'</option>').join('')+'</select></label>';
   html+='<p class="notice23">'+(live?T('Laat je zakelijke e-mailadres achter op de aparte registratiepagina. Je plaatst geen order.','Add your business email on the separate registration page. No order is placed.'):T('Dit is een demo. De inschrijving is nog gesloten. Je keuze blijft in dit tabblad.','This is a demo. Registration is not open yet. Your choice stays in this tab.'))+'</p>';
   if(live)html+='<a id="live23" class="btn accent">'+T('Naar registratie','Continue to registration')+'</a>';
   else html+=button('save',maker?T('Oefenprofiel bewaren','Save sample profile'):T('Interesse simuleren','Simulate interest'),true);
   if(saved)html+=button('delete',T('Keuze wissen','Delete selection'));
   html+='<small role="alert" id="error23"></small>';
  }else{
   html+='<h2 id="entryTitle">'+T('Oefenkeuze bewaard','Demo selection saved')+'</h2><p><strong>'+name(index)+'</strong>'+(maker?' · '+labels()[['yes','later','unknown'].indexOf(when)]:'')+'</p><p>'+T('Er is niets verstuurd. Je bent niet aangemeld en ontvangt geen e-mail.','Nothing was sent. You have not registered and will not receive email.')+'</p>'+
    button('continue',maker?T('Werk je demoprofiel uit','Complete your demo profile'):T('Probeer een aanvraag','Try a sample request'),true)+button('change',T('Keuze aanpassen','Edit selection'));
  }
  view.innerHTML=html;
  update();
 }
 function update(){
  const save=$('#entry23 [data-step=save]');if(save)save.disabled=index<0;
  const link=$('#live23');
  if(link){
   if(index<0){link.removeAttribute('href');link.setAttribute('aria-disabled','true');return}
   const url=new URL(endpoint);
   const source=new URLSearchParams(location.search).get('source');
   url.search=new URLSearchParams({lang:en()?'en':'nl',role,method:code[index],source:source==='linkedin'?'linkedin':role==='maker'?'makers':'pilot'});
   link.href=url.href;link.removeAttribute('aria-disabled');
  }
 }
 view.onclick=e=>{
  const b=e.target.closest('button');if(!b)return;
  if(b.dataset.pick!==undefined){
   index=Number(b.dataset.pick);
   view.querySelectorAll('[data-pick]').forEach(x=>x.setAttribute('aria-pressed',String(x===b)));update();return;
  }
  switch(b.dataset.step){
   case 'save':
    if(!names[index])return;
    when=$('#when23')?.value||'unknown';
    try{sessionStorage.setItem(key(role),JSON.stringify({index,when}))}
    catch{$('#error23').textContent=T('Opslag in dit tabblad is geblokkeerd.','Storage is blocked in this tab.');return}
    saved=true;step=1;break;
   case 'change':step=0;break;
   case 'delete':
    try{sessionStorage.removeItem(key(role))}catch{return}
    saved=false;index=-1;when='unknown';break;
   case 'continue':{
    modal.close();
    if(role==='maker'){
     const choice=document.querySelectorAll('.pilotMethods input')[index];
     if(choice&&!choice.checked)choice.click();
     const capacity=$('#capacity');
     if(capacity&&!capacity.selectedIndex&&when!=='unknown'){
      capacity.selectedIndex=when==='yes'?1:3;
      capacity.dispatchEvent(new Event('change',{bubbles:true}));
     }
     location.hash='aansluiten';
    }else{
     const choice=$('#samples [data-item="'+index+'"]');
     if(choice?.getAttribute('aria-pressed')!=='true')choice?.click();
     location.hash='demo';
    }
    return;
   }
   default:return;
  }
  render();$('#entryClose').focus();
 };
 function refresh(){
  const hash=location.hash;
  const demo=hash==='#demo';
  start.hidden=demo;brief.hidden=!demo;
  $('#recruitText').hidden=demo;$('#demoText').hidden=!demo;
  if(demo&&matchMedia('(min-width:801px)').matches)$('#briefText').focus({preventScroll:true});
  if(!['#deelnemen','#interesse'].includes(hash)){
   if(modal.open)modal.close();return;
  }
  role=hash==='#deelnemen'?'maker':'buyer';
  const item=get(role);
  saved=!!item;index=item?.index??-1;when=item?.when||'unknown';step=0;
  render();if(!modal.open)modal.showModal();
 }
 $('#entryClose').onclick=()=>modal.close();
 modal.addEventListener('close',()=>{
  if(['#deelnemen','#interesse'].includes(location.hash))history.replaceState(null,'',location.pathname+location.search+'#home');
 });
 window.addEventListener('hashchange',refresh);
 document.addEventListener('nmu:language',()=>{if(modal.open){when=$('#when23')?.value||when;render()}});
 refresh();
});
})();
