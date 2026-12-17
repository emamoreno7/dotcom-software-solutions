
function dcMount(){const l=lang==='en'?1:0,deck=document.getElementById('productDeck47');if(deck){deck.innerHTML=searchBetaLink(l)+dcCatalog(l,!served50)}const lab=document.getElementById('lab');if(lab){let node=lab.querySelector('.dcLab');if(!node){node=document.createElement('div');node.className='dcLab';lab.append(node)}node.classList.add('java51');node.innerHTML=`<figure class="java51Frame"><picture><source media="(max-aspect-ratio: 1/1)" srcset="/assets/portfolio/java-qa-portrait.webp"><img src="/assets/portfolio/java-qa-wide.webp" width="1672" height="941" loading="lazy" decoding="async" alt="Java, nuestra QA tester, pendiente de cada desarrollo y despliegue. Composición artística basada en fotografías del estudio."></picture><div class="java51Seal" aria-label="MishiPass, sello simbólico de Java"><svg viewBox="0 0 36 36" width="26" height="26" aria-hidden="true" fill="currentColor"><ellipse cx="9" cy="13" rx="4" ry="5" transform="rotate(-25 9 13)"/><ellipse cx="16" cy="7" rx="4" ry="5"/><ellipse cx="24" cy="8" rx="4" ry="5" transform="rotate(12 24 8)"/><ellipse cx="29" cy="15" rx="4" ry="5" transform="rotate(28 29 15)"/><path d="M18 16c-5 0-6 4-9 7-4 5 1 9 5 7l4-2 5 2c5 2 9-3 5-7-3-3-5-7-10-7Z"/></svg><span><b>PASS</b><i>MishiPass</i></span></div></figure>`;node.querySelector('img').alt=l?'Java, our QA tester, watching over development and deployment. Artistic composition based on studio photographs.':'Java, nuestra QA tester, pendiente de cada desarrollo y despliegue. Composición artística basada en fotografías del estudio.';node.setAttribute('aria-label',l?'Java / Behind the engineering':'Java / Detrás de la ingeniería');}const cover=document.querySelector('#products .sceneCopy47 .lead');if(cover)cover.textContent=l?'Eight platforms. One connected technology ecosystem.':'Ocho plataformas. Un ecosistema tecnológico conectado.';}
const dcOldTranslate=translate;translate=function(){dcOldTranslate();dcMount()};dcMount();
if(!served50){const dialog=document.createElement('dialog');dialog.className='dcDialog';dialog.setAttribute('aria-label','DOTCOM Product');document.body.append(dialog);let previous=null;function showDC(slug){const p=DC_PRODUCTS.find(x=>x.slug===slug);if(!p)return;const l=lang==='en'?1:0;dialog.innerHTML=`<div class="dcDialogBar"><span class="dcKicker">DOTCOM / ${p.name}</span><button type="button" data-dc-close>${l?'Close':'Cerrar'} ✕</button></div>${dcProduct(p,l,true)}`;if(!dialog.open){previous=document.activeElement;dialog.showModal()}dialog.scrollTop=0;dialog.querySelector('button').focus()};dialog.addEventListener('close',()=>{previous?.focus()});document.addEventListener('click',e=>{const a=e.target.closest('[data-dc-product],[data-dc-close],[data-dc-contact]');if(!a)return;e.preventDefault();if(a.dataset.dcProduct)showDC(a.dataset.dcProduct);else if(a.hasAttribute('data-dc-contact')){dialog.close();document.getElementById('discovery').scrollIntoView({behavior:'smooth'})}else dialog.close()});}

// V5.1: keep the original 3D renderer; use an actual core still when WebGL fails.
const fallback51=window.dotcomFallback;
function fallbackCopy51(){if(!hero.classList.contains('fallback45'))return;const es=lang==='es';$('error').style.display='none';$('hint').textContent=es?'EXPLORÁ LAS SEIS DIVISIONES DESDE EL ÍNDICE':'EXPLORE SIX DIVISIONS FROM THE INDEX';$('status').textContent=es?'NÚCLEO / VISTA 2D':'CORE / 2D VIEW';if(current<0)$('contextText').textContent=es?'Seis perspectivas, un sistema conectado. Elegí una división para explorar.':'Six perspectives, one connected system. Choose a division to explore.';}
window.dotcomFallback=()=>{fallback51();document.body.classList.add('fallback');if(!$('stage').querySelector('.coreStill51')){const im=document.createElement('img');im.className='coreStill51';im.src='/assets/core-fallback.webp';im.alt='DOTCOM mechanical core — 2D view';$('stage').prepend(im)}fallbackCopy51()};
const translate51=translate;translate=function(){translate51();fallbackCopy51()};
if(document.body.classList.contains('fallback'))window.dotcomFallback();

function searchBetaLink(en) {
  return '<a class="dcSearchBeta" href="https://dotcom-search-beta.onrender.com/" target="_blank" rel="noopener noreferrer">DOTCOM Search Intelligence <b>BETA</b><small>' +
    (en ? 'By invitation ↗' : 'Por invitación ↗') + '</small></a>';
}
(() => {
  const trigger = document.querySelector('.headright a[href="#products"]');
  if (!trigger || !('showPopover' in HTMLElement.prototype)) return;
  const menu = document.createElement('nav');
  menu.id = 'dcProductMenu';
  menu.popover = 'auto';
  document.body.append(menu);
  trigger.setAttribute('aria-controls',menu.id);
  trigger.setAttribute('aria-expanded','false');
  menu.addEventListener('toggle',()=>trigger.setAttribute('aria-expanded',String(menu.matches(':popover-open'))));
  menu.addEventListener('click',()=>menu.hidePopover());
  menu.addEventListener('keydown',e=>{if(e.key==='Escape') trigger.focus()});
  window.addEventListener('resize',()=>menu.hidePopover());
  trigger.addEventListener('click',e=>{
    if(e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    if(menu.matches(':popover-open')) return menu.hidePopover();
    const en = lang==='en';
    menu.innerHTML = searchBetaLink(en)+'<a href="#products">'+(en?'All products':'Todos los productos')+' ↓</a>';
    menu.setAttribute('aria-label',trigger.textContent);
    menu.showPopover();
    const rect = trigger.getBoundingClientRect();
    menu.style.top = (rect.bottom+14)+'px';
    menu.style.left = Math.max(6,Math.min(rect.left,innerWidth-menu.offsetWidth-8))+'px';
    menu.firstElementChild.focus({preventScroll:true});
  });
})();
