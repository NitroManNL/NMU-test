(()=>{
 const root=document.documentElement;
 const args=new URLSearchParams(location.search);
 const mini=args.has('klein');
 const theme=()=>'ab';
 function select(k,init=false){
  if(!['ab','a','b','c'].includes(k))k='b';
  root.dataset.stijl=k;
  const logo=k==='ab'?'a':k;
  root.classList.toggle('miniatuur',mini);
  document.querySelectorAll('.brand').forEach(el=>{
   const dark=!!el.closest('footer,.rail')||k==='a';
   const image=document.createElement('img');
   image.className='beeldmerk';
   image.src='identiteit/NMU-'+logo.toUpperCase()+(dark?'-wit':'')+'.svg';
   image.alt='NMU';el.replaceChildren(image)
  });
  const ico=document.querySelector('link[rel=icon]');
  if(ico)ico.href='identiteit/beeldmerk-'+logo+'.svg';
  const slider=document.getElementById('reveal');
  if(slider){
   document.querySelectorAll('img.drawing').forEach((img,j)=>img.src='identiteit/'+k+j+'.svg');
   if(!slider.dataset.manueel){
    slider.value=({ab:73,a:100,b:69,c:100})[k];
    slider.dispatchEvent(new Event('input',{bubbles:true}));
   }
   if(init)slider.addEventListener('input',event=>{if(event.isTrusted)slider.dataset.manueel='1'})
  }
 }
 root.dataset.stijl=theme();
 window.kiesStijl=k=>select(k);
 document.addEventListener('DOMContentLoaded',()=>select(theme(),true));
 window.addEventListener('pageshow',()=>select(theme()));
})();
