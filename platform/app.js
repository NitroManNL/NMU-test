'use strict';
const $=q=>document.querySelector(q), root=$('#root');
const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const eur=c=>Number(c/100).toLocaleString('nl-NL',{style:'currency',currency:'EUR'}),date=t=>new Date(t*1000).toLocaleString('nl-NL',{dateStyle:'short',timeStyle:'short'});
const route=()=>location.hash.slice(1)||'overzicht';
let jump='',prefill=Object.fromEntries(new URLSearchParams(location.search)),S,noticeTimer,pending='',sort='total';
const toast=(text,error=false)=>{clearTimeout(noticeTimer);let t=$('#toast');t.hidden=false;t.textContent=text;t.className=error?'err':'';noticeTimer=setTimeout(()=>t.hidden=true,5500)};
async function api(action,data){
 const r=await fetch('/api/'+action,data?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)}:{});
 const result=await r.json().catch(()=>({detail:'De server is niet bereikbaar.'}));
 if(!r.ok){if(r.status===401&&S){S=null;render()}throw Error(result.detail)}
 return result
}
const exampleMode=false;
const logo='<a class="brand" href="/"><svg class="logo" viewBox="0 0 42 38"><path d="M1 36V10L11 3v26zM14 3l14 10v22L14 25zM31 9l10-7v26l-10 7z"/></svg>NMU</a>';
const techLabel=name=>String(name).replace(/^CNC (frezen|draaien)$/,'CNC-$1');
const link=(to,text,cls='')=>`<a href="#${to}" class="${cls}">${esc(text)}</a>`;
const btn=(action,id,text,confirm='')=>`<button type="button" data-do="${action}" data-id="${id}" data-ask="${esc(confirm)}">${esc(text)}</button>`;
const input=(label,name,type='text',value='',props='required')=>`<label>${label}<input type="${type}" name="${name}" value="${esc(value)}" ${props}></label>`;
const num=(label,key,value='',min=1,max=1000000,step=1)=>input(label,key,'number',value,`min="${min}" max="${max}" step="${step}" required`);
const amount=(label,key,value=0)=>num(label+' (€)',key,value,0,1000000,'0.01');
const tick=(label,key,value='on',on=false)=>`<label class="tick"><input name="${key}" type="checkbox" value="${esc(value)}" ${on?'checked':''}>${esc(label)}</label>`;
const select=(label,key,opts,sel)=>`<label>${label}<select name="${key}">${opts.map(v=>{const [k,t]=Array.isArray(v)?v:[v,v];return `<option value="${esc(k)}" ${k===sel?'selected':''}>${esc(['tech','filter'].includes(key)?techLabel(t):t)}</option>`}).join('')}</select></label>`;
const form=(a,html,submit,id='')=>`<form data-action="${a}" data-id="${id}"><div class="fields">${html}</div><button class="primary">${submit}</button></form>`;
const card=(title,body)=>`<section class="card">${title?'<h2>'+esc(title)+'</h2>':''}${body}</section>`;
const line=(a,b='')=>`<div class="line row spread"><div>${a}</div><div class="row">${b}</div></div>`;
const empty=t=>`<div class="empty">${t}</div>`;
const tag=(t,good=false)=>`<span class="tag ${good?'ok':''}">${esc(t)}</span>`;
const stats=list=>'<div class="stats">'+list.map(([k,v])=>`<div class="stat"><small>${esc(k)}</small><strong>${esc(v)}</strong></div>`).join('')+'</div>';
const head=(title,sub='')=>`<h1>${esc(title)}</h1><p>${esc(sub)}</p>`;
const money=c=>'<span class="money">'+eur(c)+'</span>';
const terms=tick('Ik gebruik alleen fictieve gegevens in deze besloten pilot.','terms');
function gate(){
 const [page,token]=route().split('/'), email=input('Zakelijk e-mailadres','email','email'),pw=input('Wachtwoord · minimaal 12 tekens','password','password','','minlength="12" maxlength="128" required');
 let content;
 if(token&&['invite','verify','reset'].includes(page)){
   content=head('Account activeren')+form('activate',(page==='verify'?'':pw)+(page==='invite'?terms:''),'Bevestigen')
 }else if(page==='registreren')content=head('Bedrijf aanmelden','Eén profiel om werk uit te besteden én aan te nemen.')+form('register',input('Bedrijfsnaam','business')+input('KVK-nummer','kvk','text','','pattern="[0-9]{8}" required')+input('Jouw naam','name')+email+pw+terms,'Account maken')+link('login','Al geregistreerd? Inloggen');
 else if(page==='herstel')content=head('Toegang herstellen')+form('forgot',email,'Nieuwe link aanvragen')+link('login','Terug naar inloggen');
 else content=head('Mijn NMU','Log in om je aanvragen, offertes en planning te beheren.')+form('login',email+pw+input('Appcode of herstelcode (bij tweestapsverificatie)','code','text','','autocomplete="one-time-code" maxlength="24" autocapitalize="off" spellcheck="false"'),'Inloggen')+'<div class="row spread">'+link('registreren','Bedrijf aanmelden')+link('herstel','Wachtwoord vergeten?')+'</div>';
 root.innerHTML='<div class="gate">'+logo+card('',content)+'<p class="hint">Besloten pilot · Gebruik alleen fictieve gegevens. Zonder e-mailkoppeling komen activatielinks in de testpostbus terecht.</p></div>'
}
const menu=[
 ['overzicht','Overzicht','M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z'],
 ['acties','Mijn acties','M4 5h16v15H4z M8 12l3 3 6-7'],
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
const offerCount=n=>n===1?'1 offerte':n+' offertes';
function rows(rs){
 return rs.map(r=>line(link(r.id,r.title)+'<small>'+esc(unique(r.parts.map(p=>techLabel(p.tech))).join(' · '))+' · '+esc(dayLabel(r.deadline))+'</small>',tag(status[r.order?.state||r.state],!!r.order)+ (r.order?money(won(r).total):tag(offerCount(r.offers.filter(i=>i.bid).length))))).join('')||empty('Er zijn nog geen aanvragen of opdrachten om te tonen.')
}
const disclosure=(label,inside,open=false)=>'<details '+(open?'open':'')+'><summary>'+esc(label)+'</summary>'+inside+'</details>';
const ratio=n=>n==null?'Nog geen gegevens':n+'%';
function setupSteps(){
 const c=S.company,w=S.workshop;
 const steps=[
 ['Bedrijfsgegevens',c.name&&c.kvk,'bedrijf'],
 ['Productielocatie en doorlooptijd',w.town&&w.lead,'bedrijf'],
 ['Machinepark',S.machines.length,'machines'],
 ['Materiaal en technische kenmerken',S.machines.some(m=>m.materials&&Object.keys(m.attrs).length),'machines'],
 ['Certificaten, indien van toepassing',c.certs,'bedrijf'],
 ['Vrije uren aanbieden, optioneel',S.calendar.some(f=>f.state==='open'&&f.week>=S.today),'flex'],
 ['Beschikbaar voor aanvragen',c.available&&S.machines.length,'bedrijf']
 ];
 const pct=Math.round(100*steps.filter(x=>x[1]).length/steps.length);
 return card('Aan de slag als fabrikant','<div class="row"><progress value="'+pct+'" max="100"></progress><b>'+pct+'% ingevuld</b></div><p>Ook optionele gegevens tellen mee. Je kunt zonder certificaat of Flex-aanbod werken.</p>'+disclosure('Bekijk de zeven stappen',steps.map(([t,ok,k],j)=>line((j+1)+'. '+t,ok?tag('Ingevuld',true):link(k,'Invullen →'))).join(''),!S.machines.length))
}
function qualityInfo(q){
 return line('Beantwoord',ratio(q.answered)+' · '+q.sample+(q.sample===1?' uitnodiging':' uitnodigingen'))+line('Eerste reactie',q.response==null?'Nog geen gegevens':q.response+' uur')+line('Ingetrokken offertes',q.withdrawn)+'<small>Antwoorden zijn offertes of afwijzingen. Open uitnodigingen tellen na 48 uur mee. Deze cijfers beïnvloeden de matchscore niet.</small>'
}
function helpDesk(items,admin=false){
 return card(admin?'Open technische vragen':'Technische ondersteuning',items.map(t=>disclosure(t.topic+' · '+date(t.created)+(t.answer?' · beantwoord':''),'<p>'+esc(t.body)+'</p>'+(admin?form('resolve',input('Antwoord','answer'),'Antwoorden en sluiten',t.id):esc(t.answer||'In behandeling')))).join('')+(admin?(items.length?'':'Geen open vragen.'):'<p>Voor technische problemen. Laat wachtwoorden en klantgegevens weg.</p>'+form('support',select('Onderwerp','topic',['Bestanden','Technische storing','Toegang','Anders'])+input('Wat gaat er mis?','body'),'Vraag versturen')))
}
function adminMetrics(a){
 const m=a.metrics;
 return card('Aandacht nodig',line('Technische vragen',String(a.support.length))+line('Geen offerte na 48 uur',m.stale)+line('Leverdatum voorbij zonder ontvangst',m.late)+line('E-mails ouder dan 24 uur in wachtrij',m.backlog)+line('Bedrijven met ≥ 30 downloads in één uur',m.signals.length)+m.signals.map(x=>line(esc(a.companies.find(c=>c.id===x.company)?.name),x.n+' downloads · controleer activiteit')).join('')+'<small>Een signaal is geen bewijs van misbruik. Een account wordt nooit automatisch geblokkeerd.</small>')+
 stats([['Actieve fabrikanten',m.active],['Onvolledige productieprofielen',m.incomplete],['Geblokkeerd',m.blocked],['Gesloten na de uiterste leverdatum',m.expired],['Terugkerende inkopers',m.repeat],['Gemiddelde orderwaarde',a.counts[3]?eur(a.volume/a.counts[3]):'–']])+helpDesk(a.support,true)
}
function matchLabel(i){
 const m=i.match;
 return m.score+'% match · '+(m.speed?m.lead+' dagen doorlooptijd':'leverdatum te bevestigen')+(m.domestic?' · Productie in Nederland volgens fabrikant':'')+(m.preference==='preferred'?' · voorkeur':'')
}
function extrasForm(p,b){
 const ex=b?.extras?.[p.id],tiers=ex?.tiers||{};
 return '<div class="wide">'+disclosure('Stukprijzen per aantal en materiaal · '+p.item,'<p>Vul desgewenst richtprijzen in voor andere aantallen. Laat instelkosten, transport en korting buiten deze prijzen. Je offerte geldt voor het aangevraagde aantal en materiaal.</p><div class="fields">'+[10,50,100,500].map(q=>input('Per stuk bij '+q+' stuks (€)','tier_'+p.id+'_'+q,'number',tiers[q]?tiers[q]/100:'','step="0.01" min="0.01"')).join('')+select('Materiaalvoorstel','alt_'+p.id,[['','Geen alternatief'],...S.metals.filter(x=>x!==p.material)],ex?.alternative)+'</div>')+'</div>'
}
function priceBreaks(r,b){
 return r.parts.map(p=>{
  const x=b.extras?.[p.id];
  if(!x)return '';
  return Object.entries(x.tiers).map(([q,v])=>line(esc(p.item)+' · '+q+' stuks',eur(v)+' / st.')).join('')+(x.alternative?line('Materiaalvoorstel · '+esc(p.item),esc(x.alternative)):'')
 }).join('')
}
function printQuote(r,i){
 const b=i.bid,doc=document.createElement('article');
 doc.id='quotePrint';
 doc.innerHTML='<header><b>NMU &nbsp; / &nbsp; OFFERTE</b><p>'+esc(r.title)+' · versie '+b.version+' · '+date(b.created)+'</p></header><h2>Fabrikant '+esc(i.alias)+'</h2><p>Geldig t/m '+dayLabel(b.valid)+' · levering '+dayLabel(b.delivery)+'</p>'+
 r.parts.map(p=>line(esc(p.item)+' · rev. '+esc(p.revision)+' · '+esc(p.material)+' · '+size(p)+'<small>'+p.qty+' × '+eur(b.units[p.id])+'</small>',eur(p.qty*b.units[p.id]))).join('')+
 line('Instellen',eur(b.setup))+line('Transport',eur(b.shipping))+line('Flex-korting',eur(b.saving))+line('<b>Totaal excl. btw</b>',money(b.total))+'<p>'+esc(b.conditions)+'</p>'+(priceBreaks(r,b)?'<h3>Indicaties buiten de offerte</h3>'+priceBreaks(r,b):'')+'<p>Pilot · uitsluitend voorbeeldgegevens</p>';
 document.querySelector('#quotePrint')?.remove();document.body.append(doc);window.onafterprint=()=>doc.remove();window.print()
}
function viewer(){
 return disclosure('3D-model bekijken · STL','<p>Kies een lokaal STL-bestand of probeer het voorbeeld. Het model blijft in deze browser. Sleep om te draaien.</p><div class="row"><input aria-label="STL-model" id="stl" type="file" accept=".stl"><button type="button" data-model>Voorbeeld laden</button></div><canvas hidden id="model" width="800" height="460"></canvas><div id="modelTools" hidden>'+input('Zoom','zoom','range',100,'min="40" max="200"')+'<small id="modelStatus"></small></div>')
}
function triangles(buffer){
 const view=new DataView(buffer),n=buffer.byteLength>=84?view.getUint32(80,true):0,points=[];
 if(n&&84+50*n===buffer.byteLength){
  if(n>50000)throw Error('Gebruik een STL met maximaal 50.000 driehoeken.');
  for(let i=0;i<n;i++)for(let j=0;j<3;j++)points.push([0,4,8].map(k=>view.getFloat32(96+50*i+12*j+k,true)))
 }else{
  const text=new TextDecoder().decode(buffer);
  for(const v of text.matchAll(/\bvertex\s+(\S+)\s+(\S+)\s+(\S+)/gi)){
   points.push(v.slice(1).map(Number));if(points.length>150000)throw Error('Te veel driehoeken.')
  }
 }
 if(!points.length||points.length%3||points.some(p=>p.some(v=>!Number.isFinite(v)||Math.abs(v)>1e12)))throw Error('Geen geldig STL-model.');
 return points
}
function showModel(points){
 const el=$('#model'),ctx=el.getContext('2d');
 const min=[Infinity,Infinity,Infinity],max=min.map(v=>-v);
 for(const p of points)p.forEach((v,j)=>{min[j]=Math.min(v,min[j]);max[j]=Math.max(v,max[j])});
 const spans=max.map((v,j)=>v-min[j]),scale=340/Math.max(...spans);
 if(!Number.isFinite(scale))throw Error('Geen volume gevonden.');
 const mesh=points.map(p=>p.map((v,j)=>(v-min[j]-spans[j]/2)*scale));
 let a=.6,b=.86,zoom=1,frame;
 el.hidden=$('#modelTools').hidden=false;
 $('#modelStatus').textContent=points.length/3+' driehoeken · '+spans.map(v=>+v.toFixed(2)).join(' × ')+' modeleenheden';
 function draw(){
  const X=Math.cos(a),Y=Math.sin(a),U=Math.cos(b),V=Math.sin(b);
  const pts=mesh.map(([x,y,z])=>[(x*X-y*Y)*zoom+400,230-((x*Y+y*X)*U+z*V)*zoom,z*U-(x*Y+y*X)*V]);
  const faces=[];
  for(let j=0;j<pts.length;j+=3){
   const [p,q,r]=[pts[j],pts[j+1],pts[j+2]],u=q.map((v,k)=>v-p[k]),v=r.map((w,k)=>w-p[k]);
   const nx=u[1]*v[2]-u[2]*v[1],ny=u[2]*v[0]-u[0]*v[2],nz=u[0]*v[1]-u[1]*v[0];
   faces.push([p[2]+q[2]+r[2],p,q,r,Math.abs((nx*.28+ny*.6+nz*.72)/(Math.hypot(nx,ny,nz)||1))])
  }
  ctx.clearRect(0,0,800,460);
  for(const [,p,q,r,light] of faces.sort((u,v)=>u[0]-v[0])){
   ctx.fillStyle=ctx.strokeStyle='hsl(249,60%,'+(34+light*40)+'%)';
   ctx.beginPath();ctx.moveTo(p[0],p[1]);ctx.lineTo(q[0],q[1]);ctx.lineTo(r[0],r[1]);ctx.closePath();ctx.fill();ctx.stroke()
  }
 }
 function update(){cancelAnimationFrame(frame);frame=requestAnimationFrame(draw)}
 const slider=$('[name=zoom]');slider.value=100;slider.oninput=()=>{zoom=slider.value/100;update()};
 el.onpointerdown=e=>el.setPointerCapture(e.pointerId);
 el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId)){a+=e.movementX*.01;b+=e.movementY*.01;update()}};
 draw()
}
function ring(){
 const result=[],v=(i,r,z)=>[r*Math.cos(i*Math.PI/32),r*Math.sin(i*Math.PI/32),z];
 for(let i=0;i<64;i++){
  const loop=j=>[v(j,40,0),v(j,40,8),v(j,24,8),v(j,24,24),v(j,14,24),v(j,14,0)];
  const p=loop(i),q=loop(i+1);
  for(let k=0;k<6;k++){let l=(k+1)%6;result.push(p[k],q[k],p[l],p[l],q[k],q[l])}
 }
 showModel(result)
}
async function loadList(file){
 if(!file||file.size>100000)throw Error('Kies een CSV van maximaal 100 kB.');
 const [header,...lines]=(await file.text()).trim().split(/\r?\n/);
 if(header.trim()!=='article;name;revision;quantity;process;material;x;y;z'&&header.trim()!=='artikel;naam;revisie;aantal;bewerking;materiaal;x;y;z'||!lines.length||lines.length>30)throw Error('Controleer de kolomkop en gebruik 1–30 regels.');
 const rows=lines.map((l,i)=>{
  const [article,item,revision,n,operation,rawMetal,x,y,z,...extra]=l.split(';').map(v=>v.trim());
  const names={'CNC milling':'CNC frezen','CNC turning':'CNC draaien','Laser cutting':'Lasersnijden','Sheet metal work':'Plaatbewerking'};
  const metals={'Steel':'Staal','Stainless steel':'Rvs','Brass':'Messing','Plastic':'Kunststof','Copper':'Koper'};
  const material=Object.hasOwn(metals,rawMetal)?metals[rawMetal]:rawMetal;
  const tech=Object.hasOwn(names,operation)?names[operation]:operation?.replace(/^CNC-(frezen|draaien)$/,'CNC $1');
  if(extra.length||!item||!revision||!S.tech.includes(tech)||!S.metals.includes(material)||![+x,+y,+n].every(v=>Number.isSafeInteger(v)&&v>0)||!(Number(z)>0&&Number.isFinite(+z)))throw Error('Controleer regel '+(i+2)+'.');
  return part({article,item,revision,qty:+n,tech,material,x:+x,y:+y,z:cents(z),attrs:{}})
 });
 if(confirm(document.documentElement.lang==='en'?'Replace current parts with '+rows.length+' CSV rows?':'Huidige onderdeelregels vervangen door '+rows.length+' CSV-regels?'))$('#parts').innerHTML=rows.join('')
}

// De actielijst gebruikt alleen de aanvragen die de ingelogde gebruiker mag zien.
function workQueue(requests,today){
 const tasks=[];
 for(const r of requests){
   const push=(label,note,when='',kind='')=>tasks.push({id:r.id,title:r.title,label,note,when,kind,own:r.own});
   if(r.order){
     const due=won(r)?.delivery||r.deadline;
     if(r.own&&r.order.state==='shipped')push('Controleer ontvangst','De fabrikant heeft de zending aangemeld.',due,'Levering');
     if(r.own&&r.order.state==='done'&&!r.order.rating)push('Beoordeel levering','Je ontvangst is bevestigd.');
     if(!r.own&&r.order.state==='confirmed')push('Start productie','De inkoper heeft je offerte gekozen.',due,'Levering');
     if(!r.own&&r.order.state==='production')push('Bevestig verzending','De productie loopt.',due,'Levering');
     if(r.own&&['confirmed','production'].includes(r.order.state)&&due<today)push('Vraag een update','Nog geen verzending bevestigd.',due,'Levering');
     continue
   }
   if(!['draft','open'].includes(r.state)||r.deadline<today)continue;
   if(!r.own){
     const i=r.offers[0];
     if(!i||i.declined)continue;
     if(!i.bid)push(r.nda&&!i.accepted?'Bekijk de geheimhoudingsafspraak':'Breng offerte uit',r.parts.map(p=>techLabel(p.tech)).filter((t,j,x)=>x.indexOf(t)===j).join(' · '),r.deadline,'Levering');
     else if(!i.bid.usable)push('Pas je offerte aan','De huidige versie is niet meer beschikbaar.',r.deadline,'Levering');
     continue
   }
   const bids=r.offers.filter(i=>i.bid?.usable);
   const options=r.offers.filter(i=>!i.sent);
   if(bids.length){
     const first=bids.map(i=>i.bid.valid).sort()[0];
     push(bids.length>1?'Vergelijk offertes':'Beoordeel offerte',bids.length>1?bids.length+' offertes vanaf '+eur(Math.min(...bids.map(i=>i.bid.total))):eur(bids[0].bid.total)+' excl. btw',first,'Geldig t/m')
   }else if(r.state==='draft'||options.length&&r.offers.some(i=>i.declined||i.overdue)){
     push(options.length?'Kies fabrikanten':'Controleer je eisen',options.length?options.length+' passende '+(options.length===1?'fabrikant':'fabrikanten')+' beschikbaar':'Nog geen passende fabrikant gevonden.',r.deadline,'Levering')
   }else if(r.offers.some(i=>i.bid&&!i.declined))push('Vraag een nieuwe prijs','Er is geen geldige offerte meer.',r.deadline,'Levering');
   else if(r.offers.length&&r.offers.every(i=>i.declined))push('Bekijk alternatieven','Alle uitgenodigde fabrikanten hebben afgezien van een offerte.',r.deadline,'Levering')
 }
 return tasks.sort((a,b)=>(a.when||'9999').localeCompare(b.when||'9999')||a.title.localeCompare(b.title,'nl'))
}
function taskPanel(requests,full=false){
 const tasks=workQueue(requests,S.today);
 const next=new Date(Date.parse(S.today)+86400000).toISOString().slice(0,10);
 const urgent=tasks.filter(x=>x.when&&x.when<=next).length;
 if(!tasks.length&&!full)return '';
 const content=(full?tasks:tasks.slice(0,3)).map(x=>{
   const due=x.when===S.today?'vandaag':x.when===next?'morgen':dayLabel(x.when);
   const label=x.when?x.kind+' '+due:'Geen einddatum';
   const tone=!x.when||x.when>next?'':x.when<S.today?'past':'soon';
   return '<a class="workItem" href="#'+x.id+'" data-owner="'+(x.own?'buy':'sell')+'" data-soon="'+(tone?'yes':'no')+'">'+
    '<span class="workIcon" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="'+(x.own?'M5 4h14v16H5z M9 9h6 M9 13h4':'M4 20V9l6 4V9l5 4V4h5v16z')+'"/></svg></span>'+
    '<span class="workName"><strong>'+esc(x.title)+'</strong><small>'+esc(x.note)+'</small></span>'+
    '<span class="workDate '+tone+'">'+esc(label)+'</span><span class="workLink">'+esc(x.label)+' <span aria-hidden="true">→</span></span></a>'
 }).join('');
 const filters='<div class="workFilters">'+input('Zoeken','taskQuery','search','','placeholder="Zoek op opdracht of actie"')+
 select('Rol','taskRole',[['all','Alle rollen'],['buy','Inkoper'],['sell','Fabrikant']])+tick('Uiterlijk morgen ('+urgent+')','taskSoon')+'</div>';
 return '<section class="card taskPanel"><div class="row spread"><h2>Open acties <span class="count">'+tasks.length+'</span></h2>'+
 (full?'':link('acties','Alle acties →'))+'</div>'+(full?filters:'')+content+
 (full?'<p class="empty" id="noTasks" '+(tasks.length?'hidden':'')+'>'+(tasks.length?'Geen acties gevonden. Probeer een andere zoekterm of pas je filters aan.':'Je bent bij. Hier verschijnen je volgende acties.')+'</p>':'')+'</section>'
}
function filterTasks(){
 const q=$('[name=taskQuery]').value.toLowerCase(),role=$('[name=taskRole]').value,soon=$('[name=taskSoon]').checked;
 let count=0;
 for(const item of root.querySelectorAll('.workItem')){
   item.hidden=(role!=='all'&&item.dataset.owner!==role)||(soon&&item.dataset.soon!=='yes')||!item.textContent.toLowerCase().includes(q);
   if(!item.hidden)count++
 }
 $('#noTasks').hidden=count>0
}
function mailStatus(a){
 if(!a.delivery)return '';
 const d=a.delivery;
 const mode=d.automatic?(d.configured?'Automatisch':'Controleer configuratie'):'Handmatig';
 return card('Uitgaande e-mail',line('Verzending',tag(mode,d.automatic&&d.configured))+
  line('In wachtrij',String(d.waiting))+line('Wordt verzonden',String(d.sending))+line('Nieuwe poging gepland',String(d.scheduled))+
  line('Gestopt na fout',String(d.failed))+line('Bezorgstatus onbekend',String(d.uncertain))+
  (d.uncertain?'<p>Controleer het verzendlog bij de maildienst voordat je opnieuw verstuurt.</p>':''))
}
function storageStatus(a){
 if(!a.archive)return '';
 const b=a.archive;
 const labels={host:'Via PostgreSQL-host te controleren',off:'Nog niet ingesteld',pending:'Eerste controle gepland',ok:'Herstelcontrole geslaagd',error:'Controle mislukt'};
 return card('Dagelijkse back-up',line('Status',tag(labels[b.state],b.state==='ok'))+
 (b.succeeded?line('Laatst geverifieerd',esc(date(b.succeeded))):'')+
 (b.state==='error'?'<p role="alert">Controleer de archiefmap en sleutels. De server probeert het bij de volgende onderhoudsronde opnieuw.</p>':''))
}

function overview(page){
 const all=S.requests,buys=all.filter(own),jobs=all.filter(seller),orders=all.filter(ordered),income=total(jobs.filter(ordered),r=>won(r).total);
 if(page==='acties')return head('Mijn acties','Bekijk welke aanvragen en opdrachten je aandacht vragen. De eerstvolgende datum staat bovenaan.')+taskPanel(all,true);
 if(page==='aanvragen')return head('Uitbesteden','Kies een aanvraag om fabrikanten uit te nodigen en offertes te vergelijken.')+card('Mijn aanvragen',rows(buys))+card('Bewaarde offertes',buys.flatMap(r=>r.offers.filter(i=>i.bid?.saved).map(i=>line(link(r.id,r.title+' · Fabrikant '+i.alias),money(i.bid.total)))).join('')||empty('Bewaar een offerte bij het vergelijken.'));
 if(page==='werk')return head('Werk vinden','Bekijk uitnodigingen van inkopers en bepaal voor welke aanvragen je een offerte wilt maken.')+taskPanel(jobs)+performance(S.commercial)+card('Reacties en kwaliteit',qualityInfo(S.quality))+card('Uitnodigingen en offertes',rows(jobs))+link('machines','Machinepark beheren →','btn');
 if(page==='orders')return head('Opdrachten','Volg productie, verzending en ontvangst.')+card('Uitbesteed',rows(orders.filter(own)))+card('Aangenomen',rows(orders.filter(seller)));
 return dashboard(all,buys,jobs,orders,income)
}
function dashboard(all,buys,jobs,orders,income){
 const purchased=orders.filter(own),production=S.machines.length>0||jobs.length>0;
 const buying=buys.length||!production;
 const summary=[];
 if(buying)summary.push(['Open aanvragen',buys.filter(r=>r.state==='open').length],
  ['Geldige offertes',total(buys.filter(r=>r.state==='open'),r=>r.offers.filter(i=>i.bid?.usable).length)],
  ['Inkoopwaarde',eur(total(purchased,r=>won(r).total))]);
 if(production)summary.push(['Uitnodigingen',jobs.filter(r=>r.state==='open'&&!r.offers[0].bid).length],['Waarde aangenomen werk',eur(income)]);
 summary.push(['Lopende opdrachten',orders.filter(r=>r.order.state!=='done').length]);
 if(buying&&!production)summary.push(['Flex-korting',eur(total(purchased,r=>won(r).saving))]);
 const buyerCard=card('Mijn aanvragen',rows(buys.slice(0,4))+link('aanvragen','Alle aanvragen →'));
 const sellerCard=card('Werk vinden',rows(jobs.slice(0,4))+link('werk','Alle uitnodigingen →'));
 const intro=head('Welkom, '+S.user.name.split(' ')[0],S.company.name+' · '+new Date(S.today+'T12:00:00').toLocaleDateString('nl-NL',{weekday:'long',day:'numeric',month:'long'}));
 let body='<div class="welcome">'+intro+'</div>'+stats(summary)+taskPanel(all);
 if(buying)body+='<div class="cols">'+buyerCard+purchaseCard(purchased)+'</div>';
 if(production){
  const chart=S.commercial.invited||S.commercial.quotes||S.commercial.orders?trend(S.commercial.trend):empty('Je eerste uitnodigingen en offertes verschijnen hier.');
  body+='<div class="cols">'+sellerCard+card('Verkoop in de afgelopen 30 dagen',chart+link('werk','Bekijk alle resultaten →'))+'</div>'
 }else if(owner())body+=card('',disclosure('Wil je ook produceren?','<p>Voeg je machines en doorlooptijd toe zodat NMU je kan voorstellen bij passende aanvragen.</p>'+link('bedrijf','Naar je productieprofiel →')));
 return body+card('Recente berichten',notices(4))
}
function purchaseCard(orders){
 const sums=new Map(),value=total(orders,r=>won(r).total);
 for(const r of orders){
   const techs=unique(r.parts.map(p=>p.tech));
   const key=techs.length===1?techs[0]:'Combinatie';
   sums.set(key,(sums.get(key)||0)+won(r).total)
 }
 const colors=['#6545ec','#098877','#3674ce','#be5a34','#9961ad'];
 let end=0;
 const stops=[];
 const detail=[...sums].sort((a,b)=>b[1]-a[1]).map(([tech,amount],i)=>{
  const start=end,color=colors[i%colors.length];
  end+=value?100*amount/value:0;
  stops.push(color+' '+start+'% '+end+'%');
  return '<div class="slice"><i style="background:'+color+'"></i><span>'+esc(techLabel(tech))+'</span>'+money(amount)+'</div>';
 }).join('');
 const ring='<div class="ring" aria-hidden="true" style="background:conic-gradient('+(value?stops.join(','):'#ddd 0% 100%')+')"><strong>'+orders.length+'</strong></div>';
 return card('Inkoop per bewerking',detail?'<p>'+orders.length+' '+(orders.length===1?'opdracht':'opdrachten')+' · gegund, excl. btw</p><div class="breakdown">'+ring+'<div>'+detail+'</div></div>'+link('orders','Bekijk opdrachten →'):empty('Zodra je een offerte kiest, zie je hier de inkoopwaarde per bewerking.')+link('nieuw','Maak een aanvraag →'))
}
function notices(max=100){return S.notices.slice(0,max).map(n=>line(link(n.target||'overzicht',n.subject)+'<small>'+esc(n.body)+'</small>',(n.seen?'':tag('Nieuw'))+esc(date(n.created)))).join('')||empty('Je hebt nog geen meldingen.')}
const dayLabel=d=>d?d.slice(0,10).split('-').reverse().join('-'):'–';
const workDate=t=>new Date(t*1000).toLocaleDateString('nl-NL',{day:'numeric',month:'short',year:'numeric'});
const shortDate=d=>new Date(d+'T12:00:00').toLocaleDateString('nl-NL',{day:'numeric',month:'short'});
const unique=values=>[...new Set(values)];
function trend(data){
 const series=[['sent','Uitnodigingen'],['bids','Offertes'],['orders','Opdrachten']];
 const peak=Math.max(1,...data.flatMap(d=>series.map(([k])=>d[k])));
 return '<div class="trend">'+data.map(d=>'<div class="bucket"><div>'+series.map(([k,n])=>'<i class="'+k+'" style="height:'+Math.max(1,d[k]*100/peak)+'%" title="'+n+' '+d[k]+'"><b>'+(d[k]||'')+'</b></i>').join('')+'</div><small>'+esc(d.day)+'</small></div>').join('')+'</div><div class="legend">'+series.map(([k,n])=>'<span><i class="'+k+'"></i>'+n+'</span>').join('')+'</div>'
}
function performance(d,adminView=false){
 const h=adminView?'Handel op NMU':'Resultaten als fabrikant';
 return '<div class="sectionTitle"><h2>'+h+'</h2>'+tag('Afgelopen 30 dagen')+'</div>'+
 stats([['Passende aanvragen',d.matches],['Uitnodigingen',d.invited],['Offertes',d.quotes],['Gewonnen',d.orders],['Conversie',d.conversion==null?'–':d.conversion+'%'],[adminView?'Nieuwe klantrelaties':'Nieuwe klanten',d.customers],['Orderwaarde',eur(d.value)],['Via NMU Flex',eur(d.flex)],['Geboekte Flex-uren',d.hours+' uur'],['Reactietijd',d.response==null?'–':d.response+' uur']])+
 card('Activiteit per vijf dagen',trend(d.trend)+'<details><summary>Hoe berekenen we dit?</summary><p>Elke passende aanvraag telt één keer per fabrikant. Conversie laat zien welk percentage van de offertes tot een opdracht leidde. De reactietijd loopt van de uitnodiging tot de laatste offerte. De opdracht en eventuele Flex-uren tellen mee zodra de inkoper de offerte kiest. Een klant telt als nieuw bij de eerste opdracht tussen beide bedrijven.</p></details>')
}
function specFields(t,p={},machine=false){
 const index=S.tech.indexOf(t),data=t===p.tech?p:{},attrs=data.attrs||{};
 const labels=[['X','Y','Z'],['Diameter','Lengte'],['Plaatlengte','Plaatbreedte','Plaatdikte'],['Plaatlengte','Plaatbreedte','Plaatdikte']][index];
 const sizes=labels.map((n,i)=>num((machine?'Max. ':'')+n+' (mm)','xyz'[i],i===2?(data.z?data.z/100:''):data['xy'[i]],i===2?0.01:1,i===2?10000:100000,i===2?0.01:1)).join('');
 const specific=S.rules[t].map(k=>{
  const [a,b,type,...opts]=S.fields[k],name='attr_'+k,label=machine?b:a;
  if(type==='set')return machine?'<div class="wide"><b>'+b+'</b><div class="row">'+opts.map(v=>tick(v==='Vereist'?'Ja':v,name,v,(attrs[k]||[]).includes(v))).join('')+'</div></div>':select(label,name,[['','Geen eis'],...opts],attrs[k]);
  return input(label,name,'number',attrs[k]??'','min="'+opts[0]+'" max="'+opts[1]+'" step="'+(['bends','axes'].includes(k)?1:0.001)+'"')
 }).join('');
 return sizes+'<div class="wide subheading">Technische kenmerken <small>Optioneel</small></div>'+specific
}
function dims(p={},machine=false){
 const t=p.tech||(S.tech.includes(prefill.tech)?prefill.tech:S.tech[0]);
 return select('Bewerking','tech',S.tech,t)+'<div class="fields nested wide" data-spec>'+specFields(t,p,machine)+'</div>'
}
function attrData(set,machine){
 let attrs={};
 for(const e of set.querySelectorAll('[name^=attr_]')){
   if(!e.value||e.type==='checkbox'&&!e.checked)continue;
   const k=e.name.slice(5);
   if(e.type==='checkbox')(attrs[k]??=[]).push(e.value);else attrs[k]=e.value
 }
 return attrs
}
function specText(p,machine=false){
 return Object.entries(p.attrs||{}).map(([k,v])=>esc(S.fields[k][machine?1:0])+' '+esc(Array.isArray(v)?v.join(', '):v)).join(' · ')
}
function part(p={},retain=false){
 const reuse=(p.files||[]).map((f,i)=>tick('Bestaand bestand '+(i+1)+' (.'+f.ext+') opnieuw gebruiken','reuse',f.id,retain)).join('');
 return '<fieldset class="part"><legend>Onderdeel</legend><div class="fields">'+input('Eigen artikelnummer · privé','article','text',p.article,'maxlength=60')+input('Artikel of omschrijving','item','text',p.item)+input('Revisie','revision','text',p.revision||'A')+num('Aantal','qty',p.qty||1)+select('Materiaal','material',S.metals,p.material)+dims(p)+input('Legering en extra eisen','specs','text',p.specs,'maxlength="1200"')+input('Tekening of 3D-bestand','files','file','','multiple accept=".pdf,.step,.stp,.dxf,.dwg,.xlsx,.csv,.stl"')+'<small class="wide">STL, STEP, DXF, DWG, PDF, CSV of XLSX · 10 MB per bestand. Controleer ook het titelblok en de metadata.</small>'+reuse+'<div class="wide warning" hidden></div></div><button type="button" data-remove>Regel verwijderen</button></fieldset>'
}
function machineForm(m={}){
 return form(m.id?'updateMachine':'machine',input('Interne machinenaam','name','text',m.name)+dims(m,true)+num('Min. serie','minimum',m.minimum||1)+num('Max. serie','maximum',m.maximum||500)+'<div class="wide row">'+S.metals.map(v=>tick(v,'materials',v,m.materials?.split(',').includes(v))).join('')+'</div>','Machine opslaan',m.id)
}
function machines(){
 return head('Machinepark','Geef per machine het werkbereik en de materialen op. Stelt een inkoper een specifieke eis? Dan kan NMU je alleen voorstellen als je profiel laat zien dat je eraan voldoet.')+
 card('Mijn machines',S.machines.map(m=>line('<b>'+esc(m.name)+'</b> · '+esc(techLabel(m.tech))+'<small>'+esc(m.materials.split(',').join(', '))+' · '+size(m)+' · '+m.minimum+'–'+m.maximum+' stuks</small><small>'+specText(m,true)+'</small>',owner()?btn('retire',m.id,'Archiveren','Vrije uren op deze machine sluiten. Doorgaan?'):'')+(owner()?'<details><summary>Machine bewerken</summary>'+machineForm(m)+'</details>':'')).join('')||empty('Nog geen machines toegevoegd.'))+(owner()?card('Machine toevoegen',machineForm()):'')
}
const size=p=>(p.tech==='CNC draaien'?'Ø '+p.x+' × '+p.y:p.x+' × '+p.y+' × '+p.z/100)+' mm';
const owner=()=>S.user.role==='owner';
function calendar(){
 let first=new Date(S.today);first.setUTCDate(first.getUTCDate()+(8-first.getUTCDay())%7);
 const weeks=Array.from({length:12},(_,i)=>new Date(+first+i*604800000).toISOString().slice(0,10));
 const machine=S.machines.find(m=>m.tech===prefill.tech)||S.machines[0];
 const title='Kies een week bij de juiste machine om je vrije uren in te vullen of te wijzigen. Je kunt meerdere offertes uitbrengen. NMU boekt de uren zodra de inkoper je offerte kiest.';
 const grid=S.machines.map(m=>'<tr><th>'+esc(m.name)+'<small>'+esc(techLabel(m.tech))+'</small></th>'+weeks.map(w=>{
   const f=S.calendar.find(x=>x.week===w&&x.machine===m.id),open=f?.state==='open';
   const cls=open?(f.remaining<f.hours?'partial':'free'):f?.state==='booked'?'full':f?'off':'';
   const txt=open?f.remaining+' u':f?status[f.state]:'＋';
   return '<td><button class="'+cls+'" data-week="'+w+'" data-machine="'+m.id+'" aria-label="'+esc(m.name)+' '+w+' '+txt+'" '+(owner()?'':'disabled')+'>'+txt+(open?'<small>'+f.discount/100+'% korting</small>':'')+'</button></td>'
 }).join('')+'</tr>').join('');
 const table='<div class="scroll"><table class="weeks"><thead><tr><th>Machine</th>'+weeks.map(w=>'<th>'+shortDate(w)+'</th>').join('')+'</tr></thead><tbody>'+grid+'</tbody></table></div>';
 const current=S.calendar.filter(f=>f.week>=S.today);
 const planned=current.map(f=>'<details id="week-'+f.id+'"><summary>'+esc(f.name)+' · '+dayLabel(f.week)+' · '+(f.hours-f.remaining)+' / '+f.hours+' uur geboekt · '+status[f.state]+'</summary>'+
 (owner()?form('editFlex',num('Totaal uren','hours',f.hours,Math.max(1,f.hours-f.remaining),168)+num('Korting op nieuwe offertes (%)','discount',f.discount/100,0,30,0.01),'Aanpassen',f.id)+(f.state==='booked'?'':btn('toggleFlex',f.id,f.state==='open'?'Sluiten':'Heropenen')):'')+'</details>').join('');
 return head('NMU Flex','Geef aan wanneer je ruimte hebt voor extra werk. Je bepaalt zelf of je korting geeft.')+stats([['Vrije uren',total(current.filter(f=>f.state==='open'),f=>f.remaining)],['Geboekte uren',total(current,f=>f.hours-f.remaining)],['Flex-orderwaarde · 30 dagen',eur(S.commercial.flex)]])+
 (S.machines.length?card('Planning per machine','<p>'+title+'</p><div class="key8"><span>Vrij</span><span>Deels geboekt</span><span>Vol</span><span>Gesloten</span></div>'+table):card('',link('machines','Voeg eerst een machine toe →')))+
 (owner()&&machine?card('Vrije uren aanbieden',form('capacity',select('Machine','machine',S.machines.map(m=>[m.id,m.name+' · '+techLabel(m.tech)]),machine.id)+select('Productieweek vanaf','week',weeks.map(w=>[w,dayLabel(w)]),weeks[Number(prefill.offset)])+num('Uren per week','hours',prefill.hours||16,1,168)+num('Aantal opeenvolgende weken','repeat',1,1,12)+num('Korting op de order (%)','discount',prefill.discount||10,0,30,0.01)+'<div id="price" class="wide hint"></div>','Aanbod bewaren')):'')+
 card('Aangeboden weken',planned||empty('Nog geen uren gepland.'))
}
function priceChart(points){
 if(!points.length)return empty('Nog geen offertes voor dit onderdeel.');
 const max=Math.max(...points.map(x=>x.value),1);
 return '<div class="historyPlot">'+points.map(x=>'<div><small>'+workDate(x.created)+' · '+esc(x.rev)+' · '+x.qty+' st.</small><div class="track"><div style="width:'+x.value*100/max+'%" class="'+(x.won?'granted':'')+'"></div></div><b>'+eur(x.value)+'</b></div>').join('')+'</div><small>Groen geeft de gekozen offerte aan. Bedragen per stuk, vóór instellen, transport en korting.</small>'
}
function library(){
 const groups=new Map();
 for(const r of S.requests.filter(own))for(const p of r.parts){
  const k=JSON.stringify([p.article||'',p.item.trim().toLowerCase(),p.tech,p.material,r.folder||'']);
  if(!groups.has(k))groups.set(k,[]);
  groups.get(k).push({r,p})
 }
 const list=[...groups.values()].map(g=>{
  const p=g[0].p,points=[];
  const revisions=g.map(({r,p})=>{
   for(const i of r.offers)if(i.bid)points.push({value:i.bid.units[p.id],created:i.bid.created,won:i.won,rev:p.revision,qty:p.qty});
   const files=p.files.map((f,n)=>'<a href="/api/file/'+f.id+'">Bestand '+(n+1)+' · '+f.ext.toUpperCase()+'</a>').join('');
   return line('<b>Revisie '+esc(p.revision)+'</b> · '+p.qty+' stuks · '+workDate(r.created)+'<small>'+size(p)+' · '+esc(p.specs)+'</small>'+(r.contact?'<small>Fabrikant '+esc(r.contact.name)+' · '+reliability(r.offers.find(x=>x.won))+' op tijd</small>':'')+files,link(r.id,'Aanvraag')+'<button data-repeat="'+p.id+'">Opnieuw aanvragen</button>')
  }).join('');
  return '<section class="card libraryItem" data-folder="'+esc(g[0].r.folder)+'" data-tech="'+esc(p.tech)+'"><div class="row spread"><h2>'+esc(p.item)+'</h2>'+tag([g[0].r.folder,p.article].filter(Boolean).join(' · ')||'Los onderdeel')+tag(techLabel(p.tech)+' · '+p.material)+'</div>'+revisions+'<h3>Prijsontwikkeling</h3>'+priceChart(points.sort((a,b)=>a.created-b.created))+'</section>'
 }).join('');
 return head('Onderdelen en prijzen','Zoek op artikel, materiaal, revisie of eerdere fabrikant. Prijsverloop per artikelnaam, bewerking en materiaal.')+
 card('Technische tekening',viewer())+'<div class="fields">'+select('Projectmap','project',[['','Alle mappen'],...unique(S.requests.filter(own).map(r=>r.folder).filter(Boolean))])+input('Zoeken','search','search','','placeholder="Bijv. montageplaat"')+select('Bewerking','filter',[['','Alle bewerkingen'],...S.tech])+'</div><p id="noItems" '+(list?'hidden':'')+'>Geen onderdelen gevonden.</p>'+list
}
function progress(o){
 const flow=['confirmed','production','shipped','done'];
 return '<ol class="progress">'+flow.map((v,k)=>{
   const stamp=o.timeline.find(e=>e.state===v)?.created||(v==='confirmed'?o.created:v==='done'?o.delivered:null);
   return '<li class="'+(k<=flow.indexOf(o.state)?'reached':'')+'"><b>'+status[v]+'</b><small>'+(stamp?date(stamp):'')+'</small></li>'
 }).join('')+'</ol>'
}
function inviteList(r){
 const options=r.offers.filter(i=>!i.sent).sort((a,b)=>b.match.score-a.match.score),n=5-r.offers.filter(i=>i.sent).length;
 if(!n)return '';
 return card(r.state==='draft'?'Wie wil je uitnodigen?':'Andere passende fabrikanten',
 '<p>Je kunt nog '+n+(n===1?' fabrikant':' fabrikanten')+' uitnodigen. '+(exampleMode?'In dit voorbeeld worden geen uitnodigingen verstuurd.':'NMU zoekt elk kwartier naar andere passende fabrikanten.')+'</p><small>Techniek en materiaal 70 punten · passende doorlooptijd +15 · vrije Flex-uren +10 · voorkeur +5. De fabrikant bevestigt de leverdatum.</small>'+
 (options.length?form('send',options.map(i=>tick('Fabrikant '+i.alias+' · '+matchLabel(i)+(i.flex?' · NMU Flex':'')+(i.rating?' · '+i.rating+'/5':'')+(i.certs?' · '+i.certs:''),'invites',i.id)).join(''),'Geselecteerde fabrikanten uitnodigen',r.id):empty('Er zijn nog geen andere passende fabrikanten. Controleer je specificaties of probeer het later opnieuw.'))+
 '<div class="row">'+btn('match',r.id,'Opnieuw zoeken')+(r.state==='draft'?btn('cancel',r.id,'Concept sluiten','Concept sluiten?'):'')+'</div>')
}
const reliability=i=>i.performance.ontime==null?'Nog geen levering':i.performance.ontime+'% ('+i.performance.count+')';
function comparison(r,offers){
 const list=offers.filter(i=>i.bid);
 if(!list.length)return empty('Hier vergelijk je straks de ingediende offertes.');
 const valid=list.filter(i=>i.bid.usable);
 const winner=(i,fn)=>valid.length>1&&i.bid.usable&&fn(i)!=null&&valid.every(j=>i===j||fn(j)==null||fn(i)<fn(j));
 const tableRow=(label,fn)=>'<tr><th>'+esc(label)+'</th>'+list.map(i=>'<td>'+fn(i,i.bid)+'</td>').join('')+'</tr>';
 return '<div class="scroll"><table class="comparison"><thead>'+tableRow('Exclusief btw',i=>'<b>Fabrikant '+i.alias+'</b>')+'</thead><tbody>'+
 tableRow('Kenmerken',i=>[
 !i.bid.usable?tag('Niet beschikbaar'):'',
 winner(i,x=>x.bid.total)?tag('Laagste prijs',true):'',
 winner(i,x=>x.bid.delivery)?tag('Snelste levering',true):'',
 winner(i,x=>x.performance.ontime==null?null:-x.performance.ontime)?tag('Hoogste leverbetrouwbaarheid',true):'',
 i.bid.saving&&winner(i,x=>-x.bid.saving)?tag('Grootste Flex-korting',true):''].join(' '))+
 r.parts.map(p=>tableRow(p.item+' · per stuk',(i,b)=>eur(b.units[p.id]))).join('')+
  r.parts.map(p=>[10,50,100,500].filter(n=>list.some(i=>i.bid.extras?.[p.id]?.tiers[n])).map(n=>tableRow(p.item+' · indicatie bij '+n+' st.',(i,b)=>b.extras?.[p.id]?.tiers[n]?eur(b.extras[p.id].tiers[n]):'–')).join('')).join('')+
 tableRow('Alternatief · ter bespreking',(i,b)=>r.parts.map(p=>esc(b.extras?.[p.id]?.alternative||'–')).join(' / '))+
 tableRow('Reacties',i=>ratio(i.quality.answered))+tableRow('Eerste reactie',i=>i.quality.response==null?'–':i.quality.response+' uur')+
 tableRow('Instellen',(i,b)=>eur(b.setup))+tableRow('Transport',(i,b)=>eur(b.shipping))+
 tableRow('Flex-korting',(i,b)=>eur(b.saving)+' · '+b.discount/100+'%')+tableRow('Totaal',(i,b)=>money(b.total))+
 tableRow('Levering',(i,b)=>dayLabel(b.delivery))+tableRow('Op tijd',reliability)+tableRow('Beoordeling',i=>i.rating?i.rating+'/5':'Geen score')+
 tableRow('Certificaten',i=>esc(i.certs||'Niet opgegeven'))+tableRow('Geldig t/m',(i,b)=>dayLabel(b.valid))+
 tableRow('Details',i=>'<button type="button" data-jump="'+i.id+'">Bekijk offerte</button>')+'</tbody></table></div><small>‘Op tijd’ is het percentage leveringen waarvan de ontvangst uiterlijk op de leverdatum is bevestigd. Het aantal leveringen staat tussen haakjes. Elke fabrikant berekent de Flex-korting over de eigen prijs.</small>'
}
function quotation(r,i){
 const b=i.bid,options=r.options||[],cap=options.find(x=>x.flexid===b?.capacity);
 const content=r.parts.map(p=>amount('Stukprijs '+esc(p.item),p.id,b?b.units[p.id]/100:'')+extrasForm(p,b)).join('')+amount('Instelkosten','setup',(b?.setup||0)/100)+amount('Transport','shipping',(b?.shipping||0)/100)+input('Leverdatum','delivery','date',b?.delivery||r.deadline,'required min="'+S.today+'" max="'+r.deadline+'"')+input('Geldig t/m','valid','date',b?.valid>=S.today?b.valid:S.today,'required min="'+S.today+'"')+
 (options.length?select('Productieweek','capacity',[['','Zonder NMU Flex'],...options.map(x=>[x.flexid,shortDate(x.week)+' · '+x.name+' · '+x.hours+' u · '+x.discount/100+'%'])],cap?.flexid)+
 '<label id="hourField" '+(cap?'':'hidden')+'>Benodigde machine-uren<input name="hours" type="number" min="1" max="'+(cap?.hours||168)+'" value="'+(cap?Math.min(b.hours,cap.hours):1)+'" '+(cap?'required':'disabled')+'></label>':'')+
 input('Voorwaarden','conditions','text',b?.conditions||'','maxlength="800"')+'<input type="hidden" name="version" value="'+(b?.version||0)+'"><div id="price" class="wide hint"></div>';
 const f=form('bid',content,b?'Nieuwe versie indienen':'Offerte indienen',i.id);
 return b?'<details><summary>Offerte aanpassen</summary>'+f+'</details>':f+btn('decline',i.id,'Afwijzen','Uitnodiging afwijzen?')
}
const messageList=i=>i.messages.map(m=>'<div class="msg '+(m.own?'mine':'')+'"><small>'+(m.own?'Jouw bedrijf':'Andere partij')+' · '+date(m.created)+'</small><div>'+esc(m.body)+'</div></div>').join('');
function thread(r,i){
 const can=(r.state==='open'||i.won)&&!i.declined&&(!r.nda||i.accepted);
 return '<div data-thread="'+i.id+'">'+messageList(i)+'</div>'+(can?'<form data-action="message" data-id="'+i.id+'">'+input(i.won?'Bericht':'Bericht · geen contactgegevens','body','text','','maxlength="1500" required')+'<button>Sturen</button></form>':'')
}
function inbox(){
 const items=S.requests.flatMap(r=>r.offers.filter(i=>i.messages.length).map(i=>({r,i,last:i.messages.at(-1)}))).sort((a,b)=>b.last.created-a.last.created);
 return head('Berichten','Gesprekken per aanvraag. Tijdens de selectie blijven bedrijfsgegevens verborgen.')+
 card('Gesprekken',items.map(({r,i,last})=>line('<b>'+esc(r.title)+' · '+(r.own?'Fabrikant '+i.alias:'Opdrachtgever')+'</b><small>'+esc(last.body.slice(0,100))+'</small>',date(last.created)+'<button data-open="'+r.id+'" data-thread-id="'+i.id+'">Openen</button>')).join('')||empty('Start een gesprek vanuit een aanvraag.'))+card('Meldingen',btn('seen','','Alles als gelezen markeren')+notices())
}
function create(draft){
 const p=S.requests.filter(own).flatMap(r=>r.parts).find(p=>p.id===pending);pending='';
 const action=draft?'revise':'new';
 const info=exampleMode?'Dit formulier is een voorbeeld. Gebruik fictieve gegevens. Je kunt hier geen aanvraag opslaan of versturen.':draft?'Alleen jij en je team zien dit concept. Na opslaan zoekt NMU opnieuw naar passende fabrikanten.':'Je kiest straks zelf wie je uitnodigt. Verwijder bedrijfsnamen en contactgegevens uit de tekst, tekeningen, bestandsnamen en bestandseigenschappen.';
 return (draft?link(draft.id,'← Terug naar concept'):'')+head(draft?'Concept aanpassen':'Nieuwe aanvraag',info)+card('',`${exampleMode?'<p class="hint">Wil je zelf een concept downloaden? <a href="./#offerte">Maak een aanvraag op de website →</a></p>':''}<form data-action="${action}" data-id="${draft?.id||''}" data-revision="${draft?.parts[0]?.id||''}"><div class="fields">${input('Projectnaam','title','text',draft?.title??p?.item)+
 input('Projectmap · privé','folder','text',draft?.folder??S.requests.find(r=>r.parts.includes(p))?.folder,'maxlength=80')+
 tick('Productie in Nederland vereist (volgens opgave van de fabrikant)','domestic','on',draft?.domestic)+
 input('Uiterste leverdatum','deadline','date',draft?.deadline||'','required min="'+S.today+'"')+
 select('Planning','planning',[['Standard','Standard'],['Flex','NMU Flex'],['Express','Express']],draft?.planning||prefill.plan)+
 input('Vereist certificaat (optioneel)','cert','text',draft?.cert||'','')+
 tick('Eerst geheimhouding laten bevestigen','nda','on',draft?.nda)}</div>
 <p class="hint">Vul bij plaatwerk de lengte, breedte en plaatdikte in. Bij draaien volstaan diameter en lengte. Vul bij de technische kenmerken alleen eisen in die echt nodig zijn. NMU selecteert alleen machines die daaraan voldoen.</p>
 <details><summary>Stuklijst uit CSV inlezen</summary><p>Gebruik het voorbeeldbestand met maximaal 30 onderdelen. Vul maten in millimeters in en gebruik een punt als decimaalteken. Vul bij CNC-draaien 1 in bij z. Controleer de regels en voeg daarna de tekeningen toe.</p><a download="nmu-stuklijst.csv" href="data:text/csv;charset=utf-8,artikel;naam;revisie;aantal;bewerking;materiaal;x;y;z%0A10;Plaat;A;100;Lasersnijden;Staal;120;80;2.5">Voorbeeldbestand</a><input type="file" id="bom" accept=".csv" aria-label="CSV kiezen"></details><div id="parts">${draft?draft.parts.map(item=>part(item,true)).join(''):part(p)}</div><div class="row spread"><button type="button" data-add>+ Onderdeel</button><button class="primary">${exampleMode?'Opslaan en zoeken (voorbeeld)':'Opslaan en fabrikanten zoeken →'}</button></div></form>`)
}
function detail(r){
 const id=r.id,open=r.state==='open',supplier=!r.own,locked=supplier&&r.nda&&!r.offers[0].accepted;
 let html=head(r.title,(r.own?'Uitbesteden':'Werk vinden')+' · Uiterlijk '+dayLabel(r.deadline)+' · NMU '+r.planning)+tag(status[r.order?.state||r.state],!!r.order);
 if(r.domestic)html+=' '+tag('Productie in Nederland vereist');
 if(r.cert)html+=' '+tag('Vereist · '+r.cert);
 if(r.nda)html+=' '+tag('Geheimhouding');
 if(r.order){
 const o=r.order,c=r.contact;
 html+=card('Opdracht · '+status[o.state],progress(o)+line(esc(c.name)+' · KVK '+esc(c.kvk)+'<small>'+esc(c.email)+'</small>',money(won(r).total))+
 (supplier&&['confirmed','production'].includes(o.state)?btn('advance',o.id,o.state==='confirmed'?'Productie starten':'Verzending bevestigen'):r.own&&o.state==='shipped'?btn('advance',o.id,'Ontvangst bevestigen'):o.rating?tag(o.rating+'/5')+' '+esc(o.review):r.own&&o.state==='done'?form('review',num('Beoordeling','rating',5,1,5)+input('Toelichting','review','text','',''),'Beoordelen',o.id):''))
 }
 if(r.order&&r.own&&owner()){
   const winner=r.offers.find(i=>i.won);
   html+=card('Toekomstige aanvragen',form('preference',select('Leveranciersvoorkeur','preference',[['normal','Geen voorkeur'],['preferred','Voorrang geven'],['exclude','Uitsluiten']],winner.match.preference),'Voorkeur opslaan',winner.id))
 }
 html+=card('Onderdelen',r.parts.map(p=>line((locked?'':('<b>'+esc(p.item)+' · '+esc(p.revision)+'</b><br>'))+esc(techLabel(p.tech))+' · '+esc(p.material)+' · '+p.qty+' stuks'+(locked?'':'<small>'+size(p)+' · '+esc(p.specs)+'</small><small>'+specText(p)+'</small>'),(p.files||[]).map((f,n)=>'<a href="/api/file/'+f.id+'">Tekening '+(n+1)+' · '+f.ext.toUpperCase()+'</a>').join(''))).join(''));
 if(locked)return html+card('Geheimhouding','<p>Ik gebruik deze gegevens alleen voor deze aanvraag en deel ze niet met derden. Deze bevestiging geldt alleen voor de oefening met fictieve gegevens.</p>'+btn('nda',r.offers[0].id,'Akkoord en openen','Geheimhouding bevestigen namens je bedrijf?')+' '+btn('decline',r.offers[0].id,'Afwijzen'));
 if(r.state==='draft')return html+line(link('wijzig/'+r.id,'Concept aanpassen','btn'))+inviteList(r);
 const offers=r.offers.filter(i=>i.sent).sort((a,b)=>a.bid&&b.bid?(a.bid[sort]>b.bid[sort]?1:-1):Number(!!b.bid)-Number(!!a.bid));
 if(r.own&&open)html+=card('Offertes vergelijken', '<div class="row spread">'+select('Sorteren op','sort',[['total','Laagste totaalprijs'],['delivery','Vroegste levering']],sort)+btn('cancel',id,'Aanvraag sluiten','Alle uitnodigingen intrekken?')+'</div>'+comparison(r,offers));
 for(const i of offers){
  let body=tag(i.declined?'Afgewezen':i.won?'Gegund':i.bid?'Offerte ontvangen':r.nda&&!i.accepted?'Wacht op geheimhouding':'Uitgenodigd',!!i.won);
  if(r.own)body+=disclosure(matchLabel(i),qualityInfo(i.quality));
  if(i.overdue&&!i.bid)body+=tag('Geen offerte na 48 uur');
  if(i.accepted)body+=' '+tag('Geheimhouding bevestigd');
  if(i.rating)body+=' '+tag(i.rating+'/5');
  if(i.bid){
   const b=i.bid;if(r.own)body+=' '+btn('bookmark',b.id,b.saved?'★ Bewaard':'☆ Offerte bewaren');
   body+=stats([['Totaal excl. btw',eur(b.total)],['Levering',dayLabel(b.delivery)],['Geldig t/m',dayLabel(b.valid)]])+r.parts.map(p=>line(esc(p.item)+' · '+p.qty+' × '+eur(b.units[p.id]),eur(p.qty*b.units[p.id]))).join('')+line('Instellen en transport',eur(b.setup)+' + '+eur(b.shipping))+line('NMU Flex · '+b.discount/100+'% korting',eur(b.saving))+'<p>'+esc(b.conditions)+'</p>';
   if(priceBreaks(r,b))body+=disclosure('Andere aantallen en materiaalvoorstellen',priceBreaks(r,b)+'<p>Dit zijn richtprijzen. Vraag een nieuwe offerte als je het aantal of het materiaal wijzigt.</p>');
   body+='<button type="button" data-print="'+i.id+'">Afdrukken / PDF</button>';
   if(supplier&&open)body+=btn('withdraw',i.id,'Offerte intrekken','Offerte definitief intrekken?');
   if(b.hours)body+=line('Geplande machine-uren',b.hours+' uur · '+dayLabel(b.week));
   if(b.history.length)body+='<details><summary>Vorige versies ('+b.history.length+')</summary>'+b.history.map(v=>line('Versie '+v.version+' · '+date(v.created),eur(v.total)+' · '+dayLabel(v.delivery))).join('')+'</details>';
   if(open&&r.own&&!i.declined)body+=!b.usable?tag('Niet beschikbaar · vraag een nieuwe offerte'):btn('award',i.id,'Offerte kiezen','Wil je de opdracht voor '+eur(b.total)+' exclusief btw aan deze fabrikant geven? Je kiest versie '+b.version+' en wisselt contactgegevens uit.');
  }
  if(open&&supplier)body+=quotation(r,i);
  if(!i.declined)body+=thread(r,i);
  html+='<div id="thread-'+i.id+'">'+card(r.own?'Fabrikant '+i.alias:'Mijn offerte',body)+'</div>'
 }
 if(open&&r.own)html+=inviteList(r);
 return html
}
// Accountbeheer is alleen beschikbaar op de besloten server.
function accountSecurity(){
 const current=input('Huidig wachtwoord','current','password','','autocomplete="current-password" maxlength="128" required');
 const code=input('Nieuwe code van zes cijfers','code','text','','pattern="[0-9]{6}" maxlength="6" inputmode="numeric" autocomplete="one-time-code" required');
 const pw=form('change_password',current+input('Nieuw wachtwoord','newPassword','password','','minlength="12" maxlength="128" autocomplete="new-password" required')+(S.twofactor?code:''),'Wachtwoord wijzigen');
 const paired=S.twofactor&&!S.recovered;
 let panel;
 if(paired){
   panel=line('Verificatie-app',tag('Actief',true))+line('Ongebruikte herstelcodes',String(S.codesLeft))+
   disclosure('Nieuwe herstelcodes maken','<p>Je bestaande codes vervallen direct. Gebruik een nieuwe code uit je app.</p>'+form('refresh_codes',current+code,'Acht codes maken'))+
   disclosure('Tweestapsverificatie uitschakelen','<p>Hierna kun je alleen met je wachtwoord inloggen.</p>'+form('otp',current+code,'Uitschakelen'))
 }else{
   const key=Array.from(crypto.getRandomValues(new Uint8Array(32)),v=>'ABCDEFGHIJKLMNOPQRSTUVWXYZ234567'[v%32]).join('');
   panel=disclosure(S.recovered?'Vervang je verificatie-app':'Verificatie-app koppelen',
    '<p>Voeg in je verificatie-app een tijdgebonden account voor NMU toe. Gebruik deze persoonlijke sleutel en deel hem met niemand.</p><code class="pairKey">'+key+'</code>'+
    form('otp',current+code+'<input type="hidden" name="key" value="'+key+'">','Koppelen en herstelcodes tonen'),S.recovered);
 }
 return '<div id="accountSecurity">'+card('Inloggen en beveiliging',panel+disclosure('Wachtwoord wijzigen',pw)+
   '<p class="hint">Een appcode werkt één keer. Wacht bij een volgende actie op een nieuwe code.</p>')+'</div>'
}
function showCodes(codes){
 const modal=document.createElement('dialog');
 modal.className='codeDialog';
 modal.setAttribute('aria-labelledby','codesTitle');
 modal.innerHTML='<h2 id="codesTitle">Bewaar je herstelcodes</h2><p>Bewaar deze acht codes in je wachtwoordmanager. Elke code werkt één keer, samen met je wachtwoord. Na het sluiten kun je deze lijst niet opnieuw bekijken.</p>'+
 '<div class="codeGrid">'+codes.map(code=>'<code>'+esc(code)+'</code>').join('')+'</div>'+
 '<div class="row spread"><button type="button" id="copyCodes">Kopieer codes</button><button type="button" class="primary" id="closeCodes">Ik heb ze bewaard</button></div><small role="status"></small>';
 document.body.append(modal);
 modal.querySelector('#copyCodes').onclick=async()=>{
   let status=modal.querySelector('[role=status]');
   try{await navigator.clipboard.writeText(codes.join('\n'));status.textContent='Gekopieerd. Plak de codes in je wachtwoordmanager.'}
   catch{status.textContent='Selecteer de codes om ze handmatig te kopiëren.'}
 };
 modal.querySelector('#closeCodes').onclick=()=>modal.close();
 modal.onclose=()=>{modal.remove();codes.length=0};
 modal.showModal()
}
function company(){
 const c=S.company,w=S.workshop;
 return head(c.name,'KVK '+c.kvk+' · '+({'0':'KVK-gegevens nog niet gecontroleerd','1':'Naam en nummer komen overeen','-1':'Controleer bedrijfsnaam en KVK-nummer'}[c.verified]))+
 (owner()?setupSteps()+card('Bedrijfsprofiel',form('profile',input('Bedrijfsnaam','name','text',c.name)+input('Productieplaats','town','text',w.town,'maxlength=80')+num('Doorlooptijd in dagen (vul 0 in als je het nog niet weet)','lead',w.lead,0,365)+tick('Ik verklaar dat de productie in Nederland plaatsvindt','domestic','on',w.domestic)+tick('Persoonlijk weekoverzicht','digestmail','on',w.digestmail)+tick('Meld nieuwe Flex-capaciteit voor mijn aanvragen','flexmail','on',w.flexmail)+input('Certificaten, gescheiden door komma’s','certs','text',c.certs,'')+tick('Beschikbaar voor nieuwe aanvragen','available','on',c.available),'Opslaan'))+
 card('Medewerkers',S.team.map(m=>line(esc(m.name)+'<small>'+esc(m.email)+'</small>',m.role==='owner'?tag('Eigenaar'):btn('toggleUser',m.id,m.active?'Blokkeren':'Herstellen'))).join('')+form('team',input('Naam','name')+input('E-mail','email','email'),'Medewerker uitnodigen')):'')+
 helpDesk(S.support)+accountSecurity()+btn('logout','','Uitloggen')
}
function admin(){
 const a=S.admin;
 return head('Platformbeheer','Alleen voor beheerders')+stats(['Bedrijven','Aanvragen','Offertes','Orders'].map((k,i)=>[k,a.counts[i]]).concat([['Orderwaarde',eur(a.volume)],['Zonder match',a.unmatched],['E-mailwachtrij',a.queue]]))+
 adminMetrics(a)+(a.archive?'<div class="cols">'+storageStatus(a)+mailStatus(a)+'</div>':'')+performance(a.commercial,true)+card('Bedrijven',a.companies.map(c=>line(esc(c.name)+' · '+c.kvk,c.id===S.company.id?'':btn('toggleCompany',c.id,c.active?'Blokkeren':'Herstellen','Toegang wijzigen?'))).join(''))+card('Activiteiten',a.events.map(e=>line(esc(e.action),date(e.created))).join(''))
}
function render(){
 if(!S||/^(verify|invite|reset)\//.test(route())){gate();return}
 let p=route(),r=S.requests.find(v=>v.id===p);
 const screens={nieuw:create,bedrijf:company,machines,flex:calendar,bibliotheek:library,berichten:inbox};
 if(S.admin)screens.beheer=admin;
 if(p.startsWith('wijzig/')){
   const draft=S.requests.find(v=>v.id===p.slice(7)&&v.own&&v.state==='draft');
   screens[p]=()=>draft?create(draft):head('Concept niet beschikbaar','Alleen onverzonden concepten kunnen worden aangepast.')+link('aanvragen','Terug naar aanvragen')
 }
 const active=r?r.own?'aanvragen':'werk':p==='nieuw'||p.startsWith('wijzig/')?'aanvragen':p;
 const items=S.admin?[...menu,['beheer','Platformbeheer','M12 3 3 7v5q1 7 9 10 8-3 9-10V7z M8 12l3 3 5-6']]:menu;
 const nav=items.map(([k,t,d])=>`<a href="#${k}"${active===k?' class="on" aria-current="page"':''}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${d}"/></svg>${t}</a>`).join('');
 const screen=(S.recovered?'<p class="hint">Je bent ingelogd met een herstelcode. Koppel binnen tien minuten je nieuwe app bij '+link('bedrijf','Bedrijf en team')+'.</p>':'')+(r?detail(r):Object.hasOwn(screens,p)?screens[p]():overview(p));
 root.innerHTML=`<aside class="rail">${logo}<button type="button" class="railToggle" aria-controls="appNav" aria-expanded="false"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 5h18M3 12h18M3 19h18"/></svg>Menu</button><nav id="appNav" aria-label="Mijn NMU">${nav}</nav><footer><b>${esc(S.company.name)}</b><small>${esc(S.user.email)}</small>${btn('logout','','Uitloggen')}</footer></aside>
 <div class="page"><div class="inner"><div class="row spread bar"><small>Mijn NMU / besloten pilot</small><div class="row">${link('berichten','Meldingen ('+S.notices.filter(n=>!n.seen).length+')')}${link('nieuw','+ Nieuwe aanvraag','btn primary')}</div></div>${screen}</div></div>`;
 if(matchMedia('(min-width:931px)').matches)$('.rail nav a.on')?.scrollIntoView({block:'nearest',inline:'nearest'});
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
function dimensions(d){d.z=d.tech==='CNC draaien'?1:cents(d.z);return d}
async function submit(f){
 const a=f.dataset.action,fd=new FormData(f),d=Object.fromEntries(fd);
 d.id=f.dataset.id;
 if(a==='activate')[d.purpose,d.token]=route().split('/');
 for(const k of ['terms','available','nda','domestic','digestmail','flexmail'])if(k in d)d[k]=true;
 if(['machine','updateMachine'].includes(a)){d.attrs=attrData(f,true);d.materials=fd.getAll('materials');dimensions(d)}
 if(a==='new'||a==='revise'){
   if(a==='revise'){
     d.revisionKey=f.dataset.revision;
     if(!confirm(document.documentElement.lang==='en'?'Replace this draft with the current rows and selected files? Nothing will be sent yet.':'Dit concept vervangen door de huidige regels en geselecteerde bestanden? Er wordt nog niets verzonden.'))return
   }
   if([...f.querySelectorAll('[type=file]')].flatMap(x=>[...x.files]).reduce((n,x)=>n+x.size,0)>20971520)throw Error('De bestanden mogen samen maximaal 20 MB zijn. Verwijder een bestand of kies kleinere bestanden.');
   d.parts=[];
   for(const set of f.querySelectorAll('.part')){
    const item=Object.fromEntries([...set.querySelectorAll('input,select')].map(e=>[e.name,e.value]));
    item.attrs=attrData(set,false);
    item.reuse=[...set.querySelectorAll('input[name=reuse]:checked')].map(e=>e.value);
    item.files=await files(set.querySelector('[type=file]'));
    d.parts.push(dimensions(item))
   }
   for(const k of Object.keys(d.parts[0]))delete d[k]
 }
 if(['capacity','editFlex'].includes(a))d.discount=cents(d.discount);
 if(a==='send')d.invites=fd.getAll('invites');
 if(a==='bid'){
  d.version=Number(d.version);const r=S.requests.find(x=>x.id===route());d.units={};
  d.extras={};
  for(const p of r.parts){
   d.units[p.id]=cents(d[p.id]);
   const tiers={};
   for(const n of [10,50,100,500]){const v=d['tier_'+p.id+'_'+n];if(v)tiers[n]=cents(v)}
   d.extras[p.id]={tiers,alternative:d['alt_'+p.id]}
  }
  d.shipping=cents(d.shipping);d.setup=cents(d.setup)
 }
 await act(a,d)
}
async function act(a,d){
 const result=await api(a,d);
 if(result.codes)showCodes(result.codes);
 if(['new','capacity'].includes(a))prefill={};
 if(['logout','activate','register','forgot'].includes(a)){
  S=null;history.replaceState(null,'','/app#login');render();if(result.message)toast(result.message);return
 }
 S=await api('state');
 if(a==='message')jump=d.id;
 let next=result.recovered?'bedrijf':a==='withdraw'?'werk':['new','revise'].includes(a)?result.id:a==='decline'?'werk':a==='login'&&!['nieuw','flex'].includes(route())?'overzicht':route();
 history.replaceState(null,'',(['new','capacity'].includes(a)?'/app':'')+'#'+next);render();reveal();toast(a==='login'?'Ingelogd':'Opgeslagen');
 if(result.recovered||['otp','refresh_codes','change_password'].includes(a))$('#accountSecurity')?.scrollIntoView({block:'start'});
 else if(['new','revise','login','send','award'].includes(a))window.scrollTo(0,0)
}
async function run(b,fn){if(b)b.disabled=true;try{await fn()}catch(err){toast(err.message,true)}finally{if(b)b.disabled=false}}
root.onsubmit=e=>{e.preventDefault();run(e.submitter,()=>submit(e.target))};
function reveal(){
 if(jump){document.getElementById('thread-'+jump)?.scrollIntoView({block:'start'});jump=''}
}
function filterParts(){
 const q=$('[name=search]').value.toLowerCase(),t=$('[name=filter]').value,folder=$('[name=project]').value;
 let count=0;
 for(const box of root.querySelectorAll('.libraryItem')){
  box.hidden=!!((folder&&folder!==box.dataset.folder)||(t&&box.dataset.tech!==t)||!box.textContent.toLowerCase().includes(q));
  if(!box.hidden)count++
 }
 $('#noItems').hidden=count>0;
}
root.oninput=e=>{if(e.target.name==='taskQuery')filterTasks();if(e.target.name==='search')filterParts();calculate()};
root.onchange=e=>{
 const x=e.target,f=x.form;
 if(x.id==='bom'){run(null,()=>loadList(x.files[0]));return}
 if(x.id==='stl'){run(null,async()=>{const f=x.files[0];if(!f||f.size>10485760)throw Error('Kies een STL van maximaal 10 MB.');showModel(triangles(await f.arrayBuffer()))});return}
 if(['taskRole','taskSoon'].includes(x.name))filterTasks();
 if(x.name==='sort'){sort=x.value;render()}
 if(x.name==='filter'||x.name==='project')filterParts();
 if(x.name==='tech'){
  const group=x.closest('.part')||f;
  group.querySelector('[data-spec]').innerHTML=specFields(x.value,{},!x.closest('.part'))
 }
 if(x.name==='capacity'){
  const selected=S.requests.find(r=>r.id===route()).options.find(o=>o.flexid===x.value);
  const a=f.elements.hours;
  $('#hourField').hidden=a.disabled=!selected;
  if(selected){a.max=selected.hours;a.required=true;a.value=Math.min(Number(a.value)||1,selected.hours)}
  calculate()
 }
 if(x.name==='files'){
   const warn=x.closest('.part').querySelector('.warning');
   const name=S.company.name.toLowerCase();
   warn.hidden=![...x.files].some(file=>file.name.toLowerCase().includes(name)||/@|www[.]|[.]nl\b|[.]com\b/i.test(file.name));
   warn.textContent='Mogelijk herkenbare bedrijfsgegevens in de bestandsnaam. Controleer ook het bestand zelf. NMU gebruikt een neutrale downloadnaam.'
 }
};
root.addEventListener('keydown',e=>{
 if(e.key==='Escape'&&$('.railToggle[aria-expanded=true]')){
  $('.railToggle').setAttribute('aria-expanded','false');
  $('.railToggle').focus();
 }
});
root.addEventListener('click',e=>{
 const button=$('.railToggle');
 if(!button)return;
 if(button.contains(e.target)){
  button.setAttribute('aria-expanded',String(button.getAttribute('aria-expanded')!=='true'));
 }else if(!e.target.closest('#appNav')||e.target.closest('a')){
  button.setAttribute('aria-expanded','false');
 }
});
root.onclick=e=>{
 const b=e.target.closest('button');if(!b)return;
 if(b.hasAttribute('data-model')){ring();return}
 if(b.dataset.print){const r=S.requests.find(x=>x.id===route());printQuote(r,r.offers.find(i=>i.id===b.dataset.print));return}
 if(b.dataset.do==='award'){b.dataset.version=S.requests.find(r=>r.id===route()).offers.find(i=>i.id===b.dataset.id).bid.version}
 if(b.dataset.do&&(!b.dataset.ask||confirm(b.dataset.ask)))run(b,()=>act(b.dataset.do,{id:b.dataset.id,version:Number(b.dataset.version||1)}));
 if(b.hasAttribute('data-add'))$('#parts').insertAdjacentHTML('beforeend',part());
 if(b.hasAttribute('data-remove')&&$('#parts').children.length>1)b.closest('fieldset').remove();
 if(b.dataset.jump){jump=b.dataset.jump;reveal()}
 if(b.dataset.open){jump=b.dataset.threadId;location.hash=b.dataset.open}
 if(b.dataset.week){
   const f=S.calendar.find(x=>x.machine===b.dataset.machine&&x.week===b.dataset.week);
   if(f){const box=$('#week-'+f.id);box.open=true;box.scrollIntoView({block:'center'})}
   else{const form=$('form[data-action=capacity]');form.elements.machine.value=b.dataset.machine;form.elements.week.value=b.dataset.week;form.elements.hours.focus();form.scrollIntoView({block:'center'})}
 }
 if(b.dataset.repeat){pending=b.dataset.repeat;location.hash='nieuw'}
};
async function load(){
 try{S=await api('state')}catch(err){S=null;if(!err.message.includes('Log opnieuw'))toast(err.message,true)}
 render();window.scrollTo(0,0);reveal()
}
// Vernieuw uitsluitend het gesprek, zonder invoer of prijsvelden te overschrijven.
let busy=false;
setInterval(async()=>{
 const key=route(),state=S;
 if(!state||document.hidden||busy||!root.querySelector('[data-thread]'))return;
 busy=true;
 try{
  const fresh=await api('state');
  if(S!==state||key!==route())return;
  const r=fresh.requests.find(x=>x.id===key);
  if(!r){S=fresh;render();return}
  for(const i of r.offers){
   const box=root.querySelector('[data-thread="'+i.id+'"]');
   if(box&&box.children.length!==i.messages.length)box.innerHTML=messageList(i)
  }
 }catch(e){if(!S)toast(e.message,true)}finally{busy=false}
},15000);
window.onhashchange=load;load();
