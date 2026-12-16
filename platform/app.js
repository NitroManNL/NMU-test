'use strict';
const $=q=>document.querySelector(q), root=$('#root');
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const eur=c=>Number(c/100).toLocaleString('nl-NL',{style:'currency',currency:'EUR'}),date=t=>new Date(t*1000).toLocaleString('nl-NL',{dateStyle:'short',timeStyle:'short'});
const route=()=>location.hash.slice(1)||'overzicht';
let prefill=Object.fromEntries(new URLSearchParams(location.search)),S,noticeTimer,pending='',sort='total';
const toast=(text,error=false)=>{clearTimeout(noticeTimer);let t=$('#toast');t.hidden=false;t.textContent=text;t.className=error?'err':'';noticeTimer=setTimeout(()=>t.hidden=true,5500)};
async function api(action,data){
 const r=await fetch('/api/'+action,data?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}:{});
 const result=await r.json().catch(()=>({detail:'De server is niet bereikbaar.'}));
 if(!r.ok){if(r.status===401&&S){S=null;render()}throw Error(result.detail)}
 return result
}
const logo='<a class="brand" href="/"><svg class="logo" viewBox="0 0 42 38"><path d="M1 36V10L11 3v26zM14 3l14 10v22L14 25zM31 9l10-7v26l-10 7z"/></svg>NMU</a>';
const link=(to,text,cls='')=>`<a href="#${to}" class="${cls}">${esc(text)}</a>`;
const btn=(action,id,text,confirm='')=>`<button type="button" data-do="${action}" data-id="${id}" data-ask="${esc(confirm)}">${esc(text)}</button>`;
const input=(label,name,type='text',value='',props='required')=>`<label>${label}<input type="${type}" name="${name}" value="${esc(value)}" ${props}></label>`;
const num=(label,key,value='',min=1,max=1000000,step=1)=>input(label,key,'number',value,`min="${min}" max="${max}" step="${step}" required`);
const amount=(label,key,value=0)=>num(label+' (€)',key,value,0,1000000,'0.01');
const tick=(label,key,value='on',on=false)=>`<label class="tick"><input name="${key}" type="checkbox" value="${esc(value)}" ${on?'checked':''}>${esc(label)}</label>`;
const select=(label,key,opts,sel)=>`<label>${label}<select name="${key}">${opts.map(v=>{const [k,t]=Array.isArray(v)?v:[v,v];return `<option value="${esc(k)}" ${k===sel?'selected':''}>${esc(t)}</option>`}).join('')}</select></label>`;
const form=(a,html,submit,id='')=>`<form data-action="${a}" data-id="${id}"><div class="fields">${html}</div><button class="primary">${submit}</button></form>`;
const card=(title,body)=>`<section class="card">${title?'<h2>'+esc(title)+'</h2>':''}${body}</section>`;
const line=(a,b='')=>`<div class="line row spread"><div>${a}</div><div class="row">${b}</div></div>`;
const empty=t=>`<div class="empty">${t}</div>`;
const tag=(t,good=false)=>`<span class="tag ${good?'ok':''}">${esc(t)}</span>`;
const stats=list=>'<div class="stats">'+list.map(([k,v])=>`<div class="stat"><small>${esc(k)}</small><strong>${esc(v)}</strong></div>`).join('')+'</div>';
const head=(title,sub='')=>`<h1>${esc(title)}</h1><p>${esc(sub)}</p>`;
const money=c=>'<span class="money">'+eur(c)+'</span>';
const terms=tick('Ik gebruik uitsluitend testgegevens en ga akkoord met deze lokale pilot.','terms');
function gate(){
 const [page,token]=route().split('/'), email=input('Zakelijk e-mailadres','email','email'),pw=input('Wachtwoord · minimaal 12 tekens','password','password','','minlength="12" maxlength="128" required');
 let content;
 if(token&&['invite','verify','reset'].includes(page)){
   content=head('Account activeren')+form('activate',(page==='verify'?'':pw)+(page==='invite'?terms:''),'Bevestigen')
 }else if(page==='registreren')content=head('Bedrijf aanmelden','Eén profiel om werk uit te besteden én aan te nemen.')+form('register',input('Bedrijfsnaam','business')+input('KVK-nummer','kvk','text','','pattern="[0-9]{8}" required')+input('Jouw naam','name')+email+pw+terms,'Account maken')+link('login','Al geregistreerd? Inloggen');
 else if(page==='herstel')content=head('Toegang herstellen')+form('forgot',email,'Nieuwe link aanvragen')+link('login','Terug naar inloggen');
 else content=head('Mijn NMU','Log in om je aanvragen, offertes en planning te beheren.')+form('login',email+pw+input('2FA-code indien ingesteld','code','text','','inputmode="numeric" maxlength="6"'),'Inloggen')+'<div class="row spread">'+link('registreren','Bedrijf aanmelden')+link('herstel','Wachtwoord vergeten?')+'</div>';
 root.innerHTML='<div class="gate">'+logo+card('',content)+'<p class="hint">Lokale pilot · Gebruik fictieve gegevens. Activatielinks staan in de testpostbus van de ontwikkelaar.</p></div>'
}
const menu=[
 ['overzicht','Overzicht','M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z'],
 ['aanvragen','Uitbesteden','M4 3h16v18H4z M8 8h8M8 12h8M8 16h4'],
 ['werk','Werk vinden','M3 7h18v13H3z M8 7V4h8v3 M3 12h18M10 12v2h4v-2'],
 ['orders','Opdrachten','M3 7l9-4 9 4v10l-9 4-9-4z M3 7l9 5 9-5M12 12v9'],
 ['bibliotheek','Onderdelen','M2 5h8l2 3h10v12H2z'],
 ['machines','Machinepark','M3 20V4h4v8l7-4v4l7-4v12z M8 16h1M14 16h1'],
 ['flex','NMU Flex','M4 5h16v16H4z M4 10h16 M8 3v4M16 3v4'],
 ['berichten','Berichten','M3 4h18v13H9l-6 4z M7 9h10M7 13h6'],
 ['bedrijf','Bedrijf en team','M4 21V3h12v18M16 9h5v12H2 M8 7h4M8 11h4M8 15h4']
];
const status={draft:'Concept',open:'Open',closed:'Gesloten',awarded:'Gegund',confirmed:'Bevestigd',production:'In productie',shipped:'Verzonden',done:'Ontvangen',booked:'Geboekt'};
const seller=r=>!r.own, own=r=>r.own, ordered=r=>r.order;
const won=r=>r.offers.find(i=>i.won)?.bid;
const total=(list,fn)=>list.reduce((v,r)=>v+fn(r),0);
function rows(rs){
 return rs.map(r=>line(link(r.id,r.title)+'<small>'+esc(r.parts.map(p=>p.tech).join(' · '))+' · '+esc(r.deadline)+'</small>',tag(status[r.order?.state||r.state],!!r.order)+ (r.order?money(won(r).total):tag(r.offers.filter(i=>i.bid).length+' offertes')))).join('')||empty('Hier verschijnen je aanvragen zodra je aan de slag gaat.')
}
function overview(page){
 const all=S.requests,buys=all.filter(own),jobs=all.filter(seller),orders=all.filter(ordered),income=total(jobs.filter(ordered),r=>won(r).total);
 if(page==='aanvragen')return head('Uitbesteden','Kies een aanvraag om fabrikanten uit te nodigen en offertes te vergelijken.')+card('Mijn aanvragen',rows(buys))+card('Bewaarde offertes',buys.flatMap(r=>r.offers.filter(i=>i.bid?.saved).map(i=>line(link(r.id,r.title+' · Fabrikant '+i.alias),money(i.bid.total)))).join('')||empty('Bewaar een offerte bij het vergelijken.'));
 if(page==='werk')return head('Werk vinden','Je ontvangt uitnodigingen voor bewerkingen die bij je machines passen.')+stats([['Uitgenodigd',S.sales.invited],['Offertes',S.sales.quoted],['Gewonnen',S.sales.won],['Conversie',S.sales.quoted?Math.round(S.sales.won*100/S.sales.quoted)+'%':'–'],['Beoordeling',S.performance.score?Number(S.performance.score).toFixed(1)+'/5':'–'],['Orderwaarde',eur(income)]])+card('Uitnodigingen en offertes',rows(jobs))+link('machines','Machinepark beheren →','btn');
 if(page==='orders')return head('Opdrachten','Volg productie, verzending en ontvangst.')+card('Uitbesteed',rows(orders.filter(own)))+card('Aangenomen',rows(orders.filter(seller)));
 return head('Welkom, '+S.user.name.split(' ')[0],S.company.name+' · '+new Date().toLocaleDateString('nl-NL',{weekday:'long',day:'numeric',month:'long'}))+stats([['Open aanvragen',buys.filter(r=>r.state==='open').length],['Uitnodigingen',jobs.filter(r=>!r.offers[0].bid).length],['Opdrachten',orders.length],['Werk aangenomen',eur(income)],['Flex-korting ontvangen',eur(total(orders.filter(own),r=>won(r).saving))]])+
 '<div class="cols">'+card('Werk uitbesteden',rows(buys.slice(0,4))+link('aanvragen','Alle aanvragen →'))+card('Werk vinden',S.machines.length?rows(jobs.slice(0,4))+link('werk','Alle uitnodigingen →'):empty('Voeg een machine toe om in beeld te komen bij passende aanvragen.')+link('machines','Machine toevoegen →'))+'</div>'+card('Recente berichten',notices(4))
}
function notices(max=100){return S.notices.slice(0,max).map(n=>line(link(n.target||'overzicht',n.subject)+'<small>'+esc(n.body)+'</small>',(n.seen?'':tag('Nieuw'))+esc(date(n.created)))).join('')||empty('Je hebt nog geen meldingen.')}
const dims=(p={})=>select('Bewerking','tech',S.tech,p.tech||prefill.tech)+num('Lengte of diameter (mm)','x',p.x,1,100000)+num('Breedte of draailengte (mm)','y',p.y,1,100000)+num('Hoogte of plaatdikte (mm)','z',p.z?p.z/100:1,0.01,10000,0.01);
function part(p={}){
 return '<fieldset class="part"><legend>Onderdeel</legend><div class="fields">'+input('Artikel of omschrijving','item','text',p.item)+input('Revisie','revision','text',p.revision||'A')+num('Aantal','qty',p.qty||1)+select('Materiaal','material',S.metals,p.material)+dims(p)+input('Toleranties, legering, afwerking','specs','text',p.specs,'maxlength="1200"')+input('Tekeningen · tot 10 MB per bestand','files','file','','multiple accept=".pdf,.step,.stp,.dxf,.dwg,.xlsx,.csv"')+'</div><button type="button" data-remove>Regel verwijderen</button></fieldset>'
}
function create(){
 const p=S.requests.filter(own).flatMap(r=>r.parts).find(p=>p.id===pending);pending='';
 return head('Nieuwe aanvraag','Deel geen bedrijfsgegevens in omschrijvingen, bestanden of metadata.')+card('',`<form data-action="new"><div class="fields">${input('Projectnaam','title','text',p?.item)+input('Uiterste leverdatum','deadline','date','','required min="'+S.today+'"')+select('Planning','planning',[['Standard','Standard'],['Flex','NMU Flex'],['Express','Express']],prefill.plan)+input('Vereist certificaat (optioneel)','cert','text','','')+tick('Eerst geheimhouding laten bevestigen','nda')}</div>
 <p class="hint">Geef voor plaatwerk lengte, breedte en plaatdikte op. Bij draaien tellen alleen diameter en lengte mee. Voeg bij een herhaalorder de juiste bestanden opnieuw toe.</p>
 <div id="parts">${part(p)}</div><div class="row spread"><button type="button" data-add>+ Onderdeel</button><button class="primary">Opslaan en fabrikanten zoeken →</button></div></form>`)
}
function machines(){
 return head('Machinepark','Vul het maximale bereik in. Bij draaien tellen alleen diameter en lengte mee.')+card('Mijn machines',S.machines.map(m=>line('<b>'+esc(m.name)+'</b> · '+esc(m.tech)+'<small>'+esc(m.materials)+' · '+size(m)+' · '+m.minimum+'–'+m.maximum+' stuks</small>',owner()?btn('retire',m.id,'Archiveren','Vrije uren op deze machine sluiten. Doorgaan?'):'')).join('')||empty('Nog geen machines toegevoegd.'))+(owner()?card('Machine toevoegen',form('machine',input('Interne machinenaam','name')+dims()+num('Min. serie','minimum',1)+num('Max. serie','maximum',500)+'<div class="wide row">'+S.metals.map(m=>tick(m,'materials',m)).join('')+'</div>','Machine opslaan')):'')
}
const size=p=>(p.tech==='CNC draaien'?'Ø '+p.x+' × '+p.y:p.x+' × '+p.y+' × '+p.z/100)+' mm';
const owner=()=>S.user.role==='owner';
function calendar(){
 let first=new Date(S.today);first.setUTCDate(first.getUTCDate()+(8-first.getUTCDay())%7);
 const weeks=Array.from({length:12},(_,i)=>new Date(+first+i*604800000).toISOString().slice(0,10));
 return head('NMU Flex','Bied vrije uren per productieweek aan. Bij gunning reserveert NMU de volledige aangeboden periode.')+card('Beschikbare uren','<div class="calendar">'+weeks.map(w=>{const hours=total(S.calendar.filter(f=>f.week===w&&f.state==='open'),f=>f.hours);return `<div class="${hours?'filled':''}"><small>Vanaf ${w.slice(5).split('-').reverse().join('-')}</small><b>${hours} uur</b></div>`}).join('')+'</div>')+
 (owner()?card('Vrije uren aanbieden',S.machines.length?form('capacity',select('Machine','machine',S.machines.map(m=>[m.id,m.name+' · '+m.tech]))+select('Week vanaf','week',weeks)+num('Uren','hours',16,1,168)+num('Korting op de order (%)','discount',10,0,30,0.01)+'<div id="price" class="wide hint"></div>','Aanbod bewaren'):link('machines','Voeg eerst een machine toe →')):'')+card('Mijn planning',S.calendar.map(f=>line(esc(f.name)+' · '+f.week+'<small>'+f.hours+' uur · '+f.discount/100+'% korting</small>',tag(status[f.state])+(owner()&&f.week>=S.today&&f.state!=='booked'?btn('toggleFlex',f.id,f.state==='open'?'Sluiten':'Heropenen'):''))).join('')||empty('Nog geen aanbod.'))
}
function library(){
 const html=S.requests.filter(own).flatMap(r=>r.parts.map(p=>line('<b>'+esc(p.item)+'</b> · '+esc(p.revision)+'<small>'+esc(p.tech)+' · '+p.qty+' stuks · '+date(r.created)+'</small>'+r.offers.filter(i=>i.bid).map(i=>'<small>Offerte '+i.alias+' · '+eur(i.bid.units[p.id])+' per stuk '+(i.won?'· Gegund':'')+'</small>').join(''),link(r.id,'Aanvraag')+'<button data-repeat="'+p.id+'">Opnieuw aanvragen</button>'))).join('');
 return head('Onderdelen en prijzen','Stukprijzen vóór instellen, transport en eventuele korting. Bedragen zijn exclusief btw.')+card('Revisies en prijshistorie',html||empty('Je onderdelen verschijnen hier na het opslaan van een aanvraag.'))
}
function detail(r){
 const id=r.id,open=r.state==='open',supplier=!r.own,locked=supplier&&r.nda&&!r.offers[0].accepted;
 let html=head(r.title,(r.own?'Uitbesteden':'Werk vinden')+' · '+r.deadline+' · NMU '+r.planning)+tag(status[r.order?.state||r.state],!!r.order);
 if(r.cert)html+=' '+tag('Vereist · '+r.cert);
 if(r.nda)html+=' '+tag('Geheimhouding');
 if(r.order){
 const o=r.order,c=r.contact;
 html+=card('Opdracht · '+status[o.state],line(esc(c.name)+' · KVK '+esc(c.kvk)+'<small>'+esc(c.email)+'</small>',money(won(r).total))+
 (supplier&&['confirmed','production'].includes(o.state)?btn('advance',o.id,o.state==='confirmed'?'Productie starten':'Verzending bevestigen'):r.own&&o.state==='shipped'?btn('advance',o.id,'Ontvangst bevestigen'):o.rating?tag(o.rating+'/5')+' '+esc(o.review):r.own&&o.state==='done'?form('review',num('Beoordeling','rating',5,1,5)+input('Toelichting','review','text','',''),'Beoordelen',o.id):''))
 }
 html+=card('Onderdelen',r.parts.map(p=>line((locked?'':('<b>'+esc(p.item)+' · '+esc(p.revision)+'</b><br>'))+esc(p.tech)+' · '+esc(p.material)+' · '+p.qty+' stuks'+(locked?'':'<small>'+size(p)+' · '+esc(p.specs)+'</small>'),(p.files||[]).map((f,n)=>'<a href="/api/file/'+f.id+'">Tekening '+(n+1)+' · '+f.ext.toUpperCase()+'</a>').join(''))).join(''));
 if(locked)return html+card('Geheimhouding','<p>Ik gebruik deze gegevens alleen voor deze aanvraag en deel ze niet met derden. Deze pilotbevestiging is bedoeld voor fictieve gegevens.</p>'+btn('nda',r.offers[0].id,'Akkoord en openen','Geheimhouding bevestigen namens je bedrijf?')+' '+btn('decline',r.offers[0].id,'Afwijzen'));
 if(r.state==='draft'){
  html+=card('Wie wil je uitnodigen?',r.offers.length?form('send',r.offers.map(i=>tick('Fabrikant '+i.alias+(i.flex?' · NMU Flex':'')+(i.rating?' · '+i.rating+'/5':'')+(i.certs?' · '+i.certs:''),'invites',i.id)).join(''),'Geselecteerde fabrikanten uitnodigen',id):empty('Geen match. Controleer of een ander bedrijf alle onderdelen kan maken.'))+'<div class="row">'+btn('match',id,'Opnieuw zoeken')+btn('cancel',id,'Concept sluiten','Concept sluiten?')+'</div>';
  return html
 }
 if(r.own&&open)html+=card('Offertes vergelijken', '<div class="row spread">'+select('Sorteren op','sort',[['total','Laagste totaalprijs'],['delivery','Vroegste levering']],sort)+btn('cancel',id,'Aanvraag sluiten','Alle uitnodigingen intrekken?')+'</div>');
 const offers=[...r.offers].sort((a,b)=>a.bid&&b.bid?(a.bid[sort]>b.bid[sort]?1:-1):Number(!!b.bid)-Number(!!a.bid));
 for(const i of offers){
  let body=tag(i.declined?'Afgewezen':i.won?'Gegund':i.bid?'Offerte ontvangen':r.nda&&!i.accepted?'Wacht op geheimhouding':'Uitgenodigd',!!i.won);
  if(i.accepted)body+=' '+tag('Geheimhouding bevestigd');
  if(i.rating)body+=' '+tag(i.rating+'/5');
  if(i.bid){
   const b=i.bid;if(r.own)body+=' '+btn('bookmark',b.id,b.saved?'★ Bewaard':'☆ Offerte bewaren');
   body+=stats([['Totaal excl. btw',eur(b.total)],['Levering',b.delivery],['Geldig t/m',b.valid]])+r.parts.map(p=>line(esc(p.item)+' · '+p.qty+' × '+eur(b.units[p.id]),eur(p.qty*b.units[p.id]))).join('')+line('Instellen en transport',eur(b.setup)+' + '+eur(b.shipping))+line('NMU Flex · '+b.discount/100+'% korting',eur(b.saving))+'<p>'+esc(b.conditions)+'</p>';
   if(open&&r.own)body+=b.valid<S.today?tag('Verlopen'):btn('award',i.id,'Offerte kiezen','Opdracht gunnen en bedrijfsgegevens uitwisselen?')
  }else if(open&&supplier){
   body+=form('bid',r.parts.map(p=>amount('Stukprijs '+esc(p.item),p.id,'')).join('')+amount('Instelkosten','setup')+amount('Transport','shipping')+input('Leverdatum','delivery','date',r.deadline,'required min="'+S.today+'" max="'+r.deadline+'"')+input('Geldig t/m','valid','date',S.today,'required min="'+S.today+'"')+(r.planning==='Flex'?select('Productieweek','capacity',[['','Geen Flex-korting'],...r.options.map(x=>[x.flexid,x.week+' · '+x.hours+' uur · '+x.discount/100+'% korting'])]):'')+input('Voorwaarden','conditions','text','','maxlength="800"')+'<div id="price" class="wide hint"></div>','Offerte indienen',i.id)+btn('decline',i.id,'Afwijzen','Uitnodiging afwijzen?')
  }
  body+=i.messages.map(m=>'<div class="msg '+(m.own?'mine':'')+'"><small>'+(m.own?'Jouw bedrijf':'Andere partij')+' · '+date(m.created)+'</small><div>'+esc(m.body)+'</div></div>').join('');
  if((open||i.won)&&!i.declined&&(!r.nda||i.accepted))body+='<form data-action="message" data-id="'+i.id+'">'+input('Bericht · deel geen contactgegevens','body')+'<button>Sturen</button></form>';
  html+=card(r.own?'Fabrikant '+i.alias:'Mijn offerte',body)
 }
 return html
}
function company(){
 const c=S.company,key=Array.from(crypto.getRandomValues(new Uint8Array(32)),v=>'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'[v%32]).join('');
 return head(c.name,'KVK '+c.kvk+' · '+({'0':'KVK-controle open','1':'Naam en nummer komen overeen','-1':'Controleer bedrijfsnaam en KVK-nummer'}[c.verified]))+
 (owner()?card('Bedrijfsprofiel',form('profile',input('Bedrijfsnaam','name','text',c.name)+input('Certificaten, gescheiden door komma’s','certs','text',c.certs,'')+tick('Beschikbaar voor nieuwe aanvragen','available','on',c.available),'Opslaan'))+
 card('Medewerkers',S.team.map(m=>line(esc(m.name)+'<small>'+esc(m.email)+'</small>',m.role==='owner'?tag('Eigenaar'):btn('toggleUser',m.id,m.active?'Blokkeren':'Herstellen'))).join('')+form('team',input('Naam','name')+input('E-mail','email','email'),'Medewerker uitnodigen')):'')+
 card('Tweestapsverificatie',(S.twofactor?'Voer je huidige code in om uit te schakelen.':'<p>Voeg deze sleutel handmatig toe aan je authenticator-app (tijdgebonden).</p><code>'+key+'</code>')+form('otp',input('Zescijferige code','code')+'<input type="hidden" name="key" value="'+(S.twofactor?'':key)+'">',S.twofactor?'Uitschakelen':'Inschakelen'))+btn('logout','','Uitloggen')
}
function admin(){
 const a=S.admin;
 return head('Platformbeheer','Alleen voor beheerders')+stats(['Bedrijven','Aanvragen','Offertes','Orders'].map((k,i)=>[k,a.counts[i]]).concat([['Orderwaarde',eur(a.volume)],['Zonder match',a.unmatched],['E-mailwachtrij',a.queue]]))+
 card('Bedrijven',a.companies.map(c=>line(esc(c.name)+' · '+c.kvk,c.id===S.company.id?'':btn('toggleCompany',c.id,c.active?'Blokkeren':'Herstellen','Toegang wijzigen?'))).join(''))+card('Activiteiten',a.events.map(e=>line(esc(e.action),date(e.created))).join(''))
}
function render(){
 if(!S||/^(verify|invite|reset)\//.test(route())){gate();return}
 let p=route(),r=S.requests.find(v=>v.id===p);
 const screens={nieuw:create,bedrijf:company,machines,flex:calendar,bibliotheek:library,berichten:()=>head('Berichten')+btn('seen','','Alles als gelezen markeren')+card('Meldingen',notices())};
 if(S.admin)screens.beheer=admin;
 const active=r?r.own?'aanvragen':'werk':p;
 const nav=menu.map(([k,t,d])=>`<a href="#${k}" class="${active===k?'on':''}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>${t}</a>`).join('');
 const screen=r?detail(r):Object.hasOwn(screens,p)?screens[p]():overview(p);
 root.innerHTML=`<aside class="rail">${logo}<nav>${nav}${S.admin?link('beheer','Platformbeheer'):''}</nav><footer><b>${esc(S.company.name)}</b><small>${esc(S.user.email)}</small>${btn('logout','','Uitloggen')}</footer></aside>
 <div class="page"><div class="inner"><div class="row spread bar"><small>Mijn NMU / lokale pilot</small><div class="row">${link('berichten','Meldingen ('+S.notices.filter(n=>!n.seen).length+')')}${link('nieuw','+ Nieuwe aanvraag','btn primary')}</div></div>${screen}</div></div>`;
 $('.rail nav a.on')?.scrollIntoView({block:'nearest',inline:'nearest'});
 document.title=($('h1')?.textContent||'Overzicht')+' · Mijn NMU';
 calculate()
}
function calculate(){
 let pr=$('#price');if(!pr)return;
 const f=pr.closest('form'),d=Object.fromEntries(new FormData(f)),r=S.requests.find(x=>x.id===route());
 let pct=Number(d.discount),gross=100000;
 if(f.dataset.action==='bid'){
  pct=(r.options.find(x=>x.flexid===d.capacity)?.discount||0)/100;
  gross=cents(d.shipping)+cents(d.setup)+total(r.parts,p=>p.qty*cents(d[p.id]))
 }
 let saving=Math.round(gross*Math.round(pct*100)/10000);
 pr.textContent=(r?'Orderprijs ':'Rekenvoorbeeld ')+eur(gross)+' · Korting '+eur(saving)+' · Totaal '+eur(gross-saving)+' excl. btw'
}
const cents=n=>Math.round(Number(n)*100);
async function files(f){
 let arr=[];
 for(const file of f.files){
  if(file.size>10485760)throw Error('Maximaal 10 MB per bestand.');
  const url=await new Promise((ok,no)=>{const reader=new FileReader();reader.onload=()=>ok(reader.result);reader.onerror=no;reader.readAsDataURL(file)});
  arr.push({ext:file.name.split('.').pop().toLowerCase(),data:url.split(',')[1]})
 }
 return arr
}
function dimensions(d){d.z=cents(d.z);return d}
async function submit(f){
 const a=f.dataset.action,fd=new FormData(f),d=Object.fromEntries(fd);
 d.id=f.dataset.id;
 if(a==='activate')[d.purpose,d.token]=route().split('/');
 for(const k of ['terms','available','nda'])if(k in d)d[k]=true;
 if(a==='machine'){d.materials=fd.getAll('materials');dimensions(d)}
 if(a==='new'){
   if([...f.querySelectorAll('[type=file]')].flatMap(x=>[...x.files]).reduce((n,x)=>n+x.size,0)>20971520)throw Error('Maximaal 20 MB samen.');
   d.parts=[];
   for(const set of f.querySelectorAll('.part')){
    const item=Object.fromEntries([...set.querySelectorAll('input,select')].map(e=>[e.name,e.value]));
    item.files=await files(set.querySelector('[type=file]'));
    d.parts.push(dimensions(item))
   }
   for(const k of Object.keys(d.parts[0]))delete d[k]
 }
 if(a==='capacity')d.discount=cents(d.discount);
 if(a==='send')d.invites=fd.getAll('invites');
 if(a==='bid'){
  const r=S.requests.find(x=>x.id===route());d.units={};
  for(const p of r.parts)d.units[p.id]=cents(d[p.id]);
  d.shipping=cents(d.shipping);d.setup=cents(d.setup)
 }
 await act(a,d)
}
async function act(a,d){
 const result=await api(a,d);
 if(a==='new')prefill={};
 if(['logout','activate','register','forgot'].includes(a)){
  S=null;history.replaceState(null,'','/app#login');render();if(result.message)toast(result.message);return
 }
 S=await api('state');
 let next=a==='new'?result.id:a==='decline'?'werk':a==='login'&&!['nieuw','flex'].includes(route())?'overzicht':route();
 history.replaceState(null,'','#'+next);render();toast(a==='login'?'Ingelogd':'Opgeslagen');
 if(['new','login','send','award'].includes(a))window.scrollTo(0,0)
}
async function run(b,fn){if(b)b.disabled=true;try{await fn()}catch(err){toast(err.message,true)}finally{if(b)b.disabled=false}}
root.onsubmit=e=>{e.preventDefault();run(e.submitter,()=>submit(e.target))};
root.oninput=calculate;
root.onchange=e=>{if(e.target.name==='sort'){sort=e.target.value;render()}};
root.onclick=e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.dataset.do&&(!b.dataset.ask||confirm(b.dataset.ask)))run(b,()=>act(b.dataset.do,{id:b.dataset.id}));
 if(b.hasAttribute('data-add'))$('#parts').insertAdjacentHTML('beforeend',part());
 if(b.hasAttribute('data-remove')&&$('#parts').children.length>1)b.closest('fieldset').remove();
 if(b.dataset.repeat){pending=b.dataset.repeat;location.hash='nieuw'}
};
async function load(){
 try{S=await api('state')}catch(err){S=null;if(!err.message.includes('Log opnieuw'))toast(err.message,true)}
 render();window.scrollTo(0,0)
}
window.onhashchange=load;load();
