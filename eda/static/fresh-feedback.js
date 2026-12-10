/* Fresh Feedback v1.0.0 — same-origin host adapter, no API secrets. */
document.addEventListener('DOMContentLoaded',()=>{
  for(const root of document.querySelectorAll('[data-fresh-feedback]')){
    const dialog=root.querySelector('dialog'), form=root.querySelector('form'), msg=form.querySelector('textarea'), status=root.querySelector('[role=status]'), submit=form.querySelector('[type=submit]');
    let id=null, pending=false, last=null;
    root.querySelector('[data-feedback-open]').addEventListener('click',()=>dialog.showModal());
    root.querySelector('[data-feedback-close]').addEventListener('click',()=>dialog.close());
    form.addEventListener('submit',async e=>{
      e.preventDefault(); if(pending)return;
      const category=form.elements.category.value, message=msg.value.trim(), value=JSON.stringify({category,message});
      if(message.length<5||message.length>3000)return;
      if(!id||last!==value){id=crypto.randomUUID();last=value;}
      pending=true;submit.disabled=true;status.textContent='Odesílám…';
      try {
        const response=await fetch(form.action,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/json','X-CSRF-Token':root.dataset.csrf},body:JSON.stringify({category,message,source_id:id})});
        const data=await response.json();
        if(!response.ok||data.ok!==true)throw Error();
        msg.value='';id=null;last=null;status.textContent='Děkujeme. Podnět byl uložen u Karla.';
      } catch {status.textContent='Uložení se nepodařilo potvrdit. Text zůstává, můžeš odeslat znovu.';}
      finally {pending=false;submit.disabled=false;}
    });
  }
});
