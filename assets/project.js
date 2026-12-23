/* Private to one browser tab. No attachments, contact details or network requests. */
(()=>{
'use strict';
const key='nmu:pilot:20',T=(nl,en)=>document.documentElement.lang==='en'?en:nl;
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const codes=['CNC-frezen','CNC-draaien','Lasersnijden','Plaatbewerking'];
function all(){
 try{const a=JSON.parse(sessionStorage.getItem(key)||'[]');return Array.isArray(a)?a:[]}catch{return []}
}
function save(items){
 try{sessionStorage.setItem(key,JSON.stringify(items));return true}
 catch{alert(T('Opslag in dit tabblad lukt niet. Download je concept.','Tab storage is unavailable. Download your draft.'));return false}
}
let moving=false;
window.addEventListener('pageshow',()=>{moving=false});
function create(fields){
 if(moving)return;
 const list=all();
 if(list.length>=12){alert(T('Wis eerst een oefenproject in Mijn NMU.','Delete a practice project in My NMU first.'));return}
 const p={...fields,id:'NMU-'+Date.now().toString(36).toUpperCase(),log:fields.log||[],stage:fields.stage||(!fields.to.length?'draft':fields.nda?'nda':'request')};
 if(save([p,...list]))moving=true;
 if(moving)location.assign('mijn-nmu.html?inkoper#overzicht');
}
const states={
 clarify:['Vraag over voorstel beantwoorden','Answer proposal question',1],draft:['Concept aanvullen','Complete draft',0],nda:['Geheimhouding beoordelen','Review NDA',1],request:['Aanvraag beoordelen','Review request',1],
 question:['Vraag beantwoorden','Answer question',0],offer:['Voorstel beoordelen','Review proposal',0],accepted:['Revisie en levering bevestigen','Confirm revision and delivery',1],
 confirmed:['Opdracht bevestigd','Order confirmed',1],production:['In productie','In production',1],
 sent:['Ontvangst bevestigen','Confirm receipt',0],done:['Geleverd','Delivered',0],cancelled:['Geannuleerd','Cancelled',0],declined:['Afgewezen','Declined',0]
};
const name=k=>T(...states[k]);
function render(){
 const host=document.getElementById('practice');if(!host)return;
 const list=all(),maker=new URLSearchParams(location.search).has('fabrikant');
 const eligible=list.filter(p=>states[p.stage]&&(!maker||p.to.length));
 host.hidden=!eligible.length;host.translate=false;
 if(!eligible.length){host.replaceChildren();return}
 const p=eligible[0],s=p.stage,own=+maker===states[s][2],closed=['cancelled','done','declined'].includes(s);
 const b=(action,label,cls='primary')=>'<button type="button" class="btn '+cls+'" data-act="'+action+'">'+label+'</button>';
 const a=(href,label)=>'<a class="btn primary" href="'+href+'">'+label+'</a>';
 const input=(n,label,kind='text',value='')=>'<label>'+label+'<input required name="'+n+'" type="'+kind+'" maxlength="200" value="'+esc(value)+'" '+(kind==='number'?'min="0.01" step="0.01" max="99999999"':kind==='date'?'min="'+new Date().toLocaleDateString('sv-SE')+'"':'')+'></label>';
 const repeat=(change=false)=>a('index.html?'+(change?'wijzig':'herhaal')+'='+encodeURIComponent(p.id)+'#offerte',change?T('Aanvraag aanpassen','Edit request'):T('Serie herhalen','Repeat batch'));
 let action='';
 if(closed)action=maker?'':repeat();
 else if(!own)action=a(maker?'?inkoper#overzicht':'?fabrikant#werk',maker?T('Verder als inkoper','Continue as buyer'):T('Verder als fabrikant','Continue as manufacturer'));
 else if(s==='draft')action=repeat(true);
 else if(s==='nda')action=b('agree',T('NDA simuleren en aanvraag openen','Simulate NDA and open request'));
 else if(s==='request'){
  action='<div class="jobFields">'+input('total',T('Totaal incl. transport, excl. btw (€)','Total incl. shipping, excl. VAT (€)'),'number')+input('date',T('Leverdatum','Delivery date'),'date')+'</div>'+
  b('offer',T('Voorbeeldvoorstel doen','Make sample proposal'))+b('ask',T('Technische vraag stellen','Ask a technical question'),'');
 }else if(s==='question')action=input('reply',T('Antwoord voor de fabrikant','Reply to manufacturer'))+b('reply',T('Antwoord vastleggen','Record reply'));
 else if(s==='offer')action=b('choose',T('Voorstel kiezen','Choose proposal'))+b('inquire',T('Vraag stellen','Ask a question'),'editJob');
 else if(s==='clarify')action=input('answer',T('Antwoord over het voorstel','Answer about the proposal'))+b('answer',T('Antwoord vastleggen','Record reply'));
 else if(s==='accepted')action=b('confirm',T('Revisie en levering bevestigen','Confirm revision and delivery'));
 else if(s==='confirmed')action=b('start',T('Productie starten','Start production'));
 else if(s==='production')action=b('ship',T('Als verzonden markeren','Mark as shipped'));
 else if(s==='sent')action=b('receive',T('Ontvangst bevestigen','Confirm receipt'));
 const locked=maker&&s==='nda',tr=x=>esc(window.nmuText?.(x)||x);
 let markup='<div class="jobTop"><strong>'+esc(p.id)+' · '+T('Oefenproject','Practice project')+'</strong>';
 if(eligible.length>1)markup+='<select aria-label="'+T('Project kiezen','Select project')+'">'+eligible.map(x=>'<option value="'+esc(x.id)+'">'+esc(x.id)+'</option>').join('')+'</select>';
 markup+='</div><h2 tabindex="-1">'+name(s)+'</h2><p>'+tr(codes[p.tech]||'Nog niet zeker')+' · '+esc(p.qty)+' '+T('stuks','units')+' · '+T('Revisie','Revision')+' '+esc(p.rev)+'</p>';
 if(!locked){
  markup+='<p>'+[p.desc,p.metal,p.dims].filter(Boolean).map(esc).join(' · ')+'</p>';
  markup+='<p>'+T('Gewenst','Requested')+' · '+esc(p.due||T('Nog te bepalen','Not specified'))+' · '+esc(p.plan)+'</p>';
  if(p.to.length)markup+='<p>'+T('Uitgenodigd','Invited')+' · '+esc(p.to.join(', '))+' &nbsp; '+T('In deze oefening reageert fabrikant ','In this example manufacturer ')+esc(p.to[0])+T('.',' responds.')+'</p>';
  if(p.total)markup+='<p class="jobTerms">'+T('Voorstel','Proposal')+' · '+Number(p.total).toLocaleString(T('nl-NL','en-IE'),{currency:'EUR',style:'currency'})+' · '+esc(p.date||p.weeks+T(' weken',' weeks'))+' · '+T('incl. transport, excl. btw','incl. shipping, excl. VAT')+'</p>';
  if(p.date&&p.due&&/^\d{4}-\d{2}-\d{2}$/.test(p.due)&&p.date>p.due)markup+='<p><b>'+T('Let op, levering na de gevraagde datum.','Delivery is later than requested.')+'</b></p>';
  if(p.nda&&s!=='nda'&&p.agreed)markup+='<small>'+T('Geheimhouding gesimuleerd','Simulated NDA')+'</small>';
  if(p.log.length)markup+='<details class="notes22" open><summary>'+T('Projectberichten','Project messages')+' · '+p.log.length+'</summary>'+p.log.map(entry=>'<p>'+T(...entry.map(esc))+'</p>').join('')+'</details>';
  markup+='<details class="notes22"><summary>'+T('Specificaties en afspraken','Specifications and terms')+'</summary><p>'+T('Revisie ','Revision ')+esc(p.rev)+' · '+esc(p.qty)+' × '+esc(p.desc||'—')+'</p><p>'+[p.metal,p.dims,p.tolerance,p.specs,p.city].filter(Boolean).map(esc).join(' · ')+'</p><p>'+T('Bijlagen blijven op je apparaat. Voeg ze opnieuw toe bij een herhaalorder. De fabrikant bevestigt de maakbaarheid en leverdatum. Bespreek afwijkingen vóór productie.','Attachments stay on your device. Add them again for repeat orders. The manufacturer confirms feasibility and delivery. Discuss changes before production.')+'</p></details>';
 }else markup+='<p>'+T('Details blijven verborgen tot je de geheimhouding in deze oefening accepteert.','Details are hidden until you accept the simulated NDA.')+'</p>';
 if(!locked&&p.history?.length)markup+='<details class="notes22"><summary>'+T('Voortgang bekijken','View history')+'</summary>'+p.history.map(([d,n,e])=>'<p>'+esc(new Date(d).toLocaleString(T('nl-NL','en-GB'),{dateStyle:'short',timeStyle:'short'}))+' · '+esc(T(n,e))+'</p>').join('')+'</details>';
 if(!closed)markup+='<small>'+T('Aan zet','Next')+' · '+(states[s][2]?T('Fabrikant','Manufacturer'):T('Inkoper','Buyer'))+'</small>';
 if(maker&&['nda','request','accepted'].includes(s))action+=b('decline',T('Afwijzen','Decline'),'');
 if(!maker&&['nda','request','question','clarify','offer'].includes(s))action+=repeat(true).replace('btn primary','btn editJob');
 if(!maker&&['draft','nda','request','question','clarify','offer','accepted'].includes(s))action+=b('cancel',T('Annuleren','Cancel'),'');
 markup+='<div class="jobActions">'+action+'</div><small>'+T('Fictief · Alleen in dit tabblad. Geen verzending of betaling. De fabrikant levert en factureert rechtstreeks.','Simulation · This tab only. Nothing sent or charged. The manufacturer delivers and invoices directly.')+'</small>'+b('delete',T('Project wissen','Delete project'),'jobDelete');
 const stages=[['draft','nda','request','question'],['offer','clarify','accepted'],['confirmed','production'],['sent','done']];
 const position=stages.findIndex(group=>group.includes(s));
 const labels=T(['Aanvraag','Voorstel','Productie','Levering'],['Request','Proposal','Production','Delivery']);
 const timeline=position<0?'':'<ol class="journey">'+labels.map((label,i)=>'<li '+(i===position?'aria-current="step"':'')+' class="'+(i<position||s==='done'?'past':i===position?'now':'later')+'">'+label+'</li>').join('')+'</ol>';
 host.innerHTML=markup;
 host.querySelector('.jobTop').insertAdjacentHTML('afterend',timeline);
 const heading=host.querySelector('h2');
 if(!locked&&codes[p.tech]&&Number.isInteger(p.tech)){
  const img=document.createElement('img');
  img.src='identiteit/mini'+p.tech+'.webp';img.className='jobPart';img.alt='';
  heading.before(img);
 }
 host.dataset.stage=s;
 const secondary=host.querySelector('[data-act=cancel],[data-act=decline]');
 if(secondary)secondary.classList.add('quietAction');
 const select=host.querySelector('select');
 if(select)select.onchange=()=>{const item=list.find(x=>x.id===select.value);if(item&&save([item,...list.filter(x=>x!==item)]))render()};
 host.onclick=e=>{
  const btn=e.target.closest('[data-act]');if(!btn)return;
  e.stopPropagation();
  const act=btn.dataset.act,latest=all(),rec=latest.find(x=>x.id===p.id);
  if(!rec||rec.stage!==s)return render();
  if(['cancel','delete','decline'].includes(act)&&!confirm(T('Deze keuze bevestigen?','Confirm this choice?')))return;
  if(act==='delete'){if(save(latest.filter(x=>x.id!==p.id)))render();return}
  if(act==='inquire'){
   const q=prompt(T('Wat wil je over dit voorstel weten?','What would you like to know about this proposal?'));
   if(!q?.trim())return;
   rec.log.push(['Inkoper · '+q.trim().slice(0,200),'Buyer · '+q.trim().slice(0,200)]);
  }
  if(act==='ask'){
   const q=prompt(T('Wat moet de inkoper verduidelijken?','What needs clarification?'),T('Welke maat is kritisch?','Which dimension is critical?'));
   if(!q?.trim())return;
   rec.log.push(['Vraag · '+q.slice(0,200),'Question · '+q.slice(0,200)]);
  }
  if(['offer','reply','answer'].includes(act)){
   for(const f of host.querySelectorAll('input')){
    if(!f.reportValidity()||!f.value.trim())return;
    if(act==='reply'||act==='answer')rec.log.push(['Antwoord · '+f.value,'Reply · '+f.value]);
    else rec[f.name]=f.value;
   }
  }
  if(act==='agree')rec.agreed=true;
  const event={choose:['Voorstel gekozen','Proposal selected'],confirm:['Opdracht bevestigd','Order confirmed'],start:['Productie gestart','Production started'],ship:['Verzonden','Shipped'],receive:['Ontvangst bevestigd','Delivery confirmed'],cancel:['Geannuleerd','Cancelled'],decline:['Afgewezen','Declined']}[act];
  if(event)rec.history=[...(rec.history||[]),[Date.now(),...event]];
  rec.stage=({inquire:'clarify',answer:'offer',ask:'question',reply:'request',agree:'request',offer:'offer',choose:'accepted',confirm:'confirmed',start:'production',ship:'sent',receive:'done',decline:'declined',cancel:'cancelled'})[act];
  if(!rec.stage)return;
  if(save(latest)){render();host.querySelector('h2')?.focus()}
 };
}
window.NMUProject={create,all,render,replace(id,fields){
 const list=all(),p=list.find(x=>x.id===id);
 if(!p||!['draft','nda','request','question','clarify','offer'].includes(p.stage))return false;
 const rev=String.fromCharCode(p.rev.charCodeAt(0)+1);
 if(save([{...fields,id,rev,stage:!fields.to.length?'draft':fields.nda?'nda':'request',log:[['Nieuwe revisie · vorige voorstellen vervallen','New revision · previous proposals void']]},...list.filter(x=>x!==p)]))location.assign('mijn-nmu.html?inkoper#overzicht');
 return true;
}};
document.addEventListener('nmu:language',render);
window.addEventListener('pageshow',render);
})();
// Set only after the standalone registration service has been verified.
document.addEventListener('DOMContentLoaded',()=>{
 const endpoint='';
 const link=document.querySelector('#interestLink');
 if(!link||!endpoint.startsWith('https://'))return;
 const update=()=>{
  const url=new URL(endpoint);
  const route=location.hash;
  const query=new URLSearchParams(location.search);
  const tech=query.get('bewerking');
  const source=['frezen','draaien','laser','plaat','series'][tech]||'pilot';
  const maker=['#aansluiten','#fabrikanten','#flex'].includes(route);
  url.searchParams.set('role',maker?'maker':'buyer');
  if(/^[0-3]$/.test(tech))url.searchParams.set('method',['cnc-milling','cnc-turning','laser','sheet'][tech]);
  url.searchParams.set('source',query.get('source')==='linkedin'?'linkedin':maker?'makers':source);
  url.searchParams.set('lang',document.documentElement.lang==='en'?'en':'nl');
  link.href=url.href;
  link.hidden=false;
 };
 const options=[...document.querySelectorAll('#hint,#join .actions')].map(parent=>{
  const copy=link.cloneNode(true);copy.removeAttribute('id');copy.className='link';parent.append(' · ',copy);return copy;
 });
 const sync=()=>{update();for(const copy of options){copy.href=link.href;copy.hidden=false;copy.textContent=document.documentElement.lang==='en'?'Register interest':'Interesse registreren'}};
 sync();document.addEventListener('nmu:language',sync);window.addEventListener('hashchange',sync);
});
