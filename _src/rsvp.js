(function(){
    var rsvpParams=new URLSearchParams(window.location.search),rsvpParaRaw=(rsvpParams.get('para')||'').trim();
    var PANEL_API='https://panel-invitados-qr.vercel.app/api/confirmar';
    var RSVP_URL='https://boda-fernanda-y-alan.vercel.app';
    var RM=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    function $(id){return document.getElementById(id);}

    var rawP=parseInt(rsvpParams.get('pases'),10);
    var pasesAdultos=(!isNaN(rawP)&&rawP>=1&&rawP<=20)?rawP:1;
    var rawM=parseInt(rsvpParams.get('menores'),10);
    var menores=(!isNaN(rawM)&&rawM>=0&&rawM<=20)?rawM:0;

    var DEADLINE=null;            /* nunca se congela hasta que el panel conteste con una fecha */
    var anulada=false, cerrado=false, estado=null, savedNames=[], activeLabel='Confirmar asistencia';

    var elHi=$('rsvpHi'), elDl=$('rsvpDeadline'), elNote=$('rsvpPasesNote'), elBox=$('rsvpPasesBox'), elNum=$('rsvpPasesNum');
    var elBand=$('rsvpBandeja'), elNameBlk=$('rsvpNameBlock'), elNombre=$('rsvpNombre');
    var btnYes=$('rsvpYes'), btnNo=$('rsvpNo'), elFields=$('rsvpFields'), elMsgBlk=$('rsvpMsgBlock'), elMsg=$('rsvpMsg');
    var btn=$('rsvpConfirmBtn'), btnText=$('rsvpBtnText'), fb=$('rsvpFeedback');
    var elGr=$('rsvpGracias'), grT=$('rsvpGraciasTtl'), grS=$('rsvpGraciasSub'), btnEdit=$('rsvpEditar');
    var qrSec=$('qrSection'), qrGrid=$('qrGrid');
    if(!btn||!elFields) return;

    function setFb(t,err){ fb.textContent=t||''; fb.className='rsvp2-fb'+(err?' err':''); }
    function setBtn(t){ btnText.textContent=t; }
    function totalCampos(){ return pasesAdultos+menores; }

    function paintPases(){
      var partes=[pasesAdultos===1?'1 pase':pasesAdultos+' pases'];
      if(menores>0) partes.push(menores===1?'1 menor':menores+' menores');
      elNote.textContent=partes.join(' + ')+' reservado'+(totalCampos()===1?'':'s')+' para ti';
      elNum.textContent=totalCampos();
      elBox.style.display='';
    }
    paintPases();
    if(rsvpParaRaw){ elHi.textContent=rsvpParaRaw; elHi.style.display=''; }
    else { elNameBlk.style.display=''; }   /* link general sin ?para=: pide el nombre */

    /* ── fecha límite ── */
    function fmtDeadline(d){ return d.toLocaleDateString('es-MX',{day:'numeric',month:'long',year:'numeric'}); }
    function parseDeadline(str){
      if(!str) return null;
      var m=String(str).match(/^(\d{4})-(\d{2})-(\d{2})$/);
      if(m) return new Date(+m[1],+m[2]-1,+m[3],23,59,59,999);
      var d=new Date(str); return isNaN(d.getTime())?null:d;
    }
    function setControls(disabled){
      [btnYes,btnNo,btn,btnEdit,elMsg,elNombre].forEach(function(e){ if(e) e.disabled=disabled; });
      elFields.querySelectorAll('input').forEach(function(i){ i.disabled=disabled; });
    }
    function lock(label){ setControls(true); setBtn(label||'Fecha límite alcanzada'); }
    /* aplica la fecha del panel: congela si ya pasó y DESCONGELA si se amplió o no hay fecha */
    function applyDeadline(){
      if(anulada) return;
      if(DEADLINE && Date.now()>DEADLINE.getTime()){
        cerrado=true; lock();
        setFb('La fecha límite para confirmar ya pasó.',true);
      } else {
        if(cerrado){ cerrado=false; setFb(''); }
        setControls(false);
        setBtn(activeLabel);
      }
    }
    function fijarFecha(str){
      var d=parseDeadline(str);
      if(!d) return;
      DEADLINE=d;
      if(elDl) elDl.textContent='Fecha límite para confirmar: '+fmtDeadline(d);
      applyDeadline();
    }
    function noDisponible(){
      anulada=true; lock('Invitación no disponible');
      setFb('Esta invitación ya no está disponible. Contacta a los novios.',true);
      elGr.style.display='none'; elBand.style.display=''; qrSec.style.display='none';
    }

    /* ── formulario ── */
    function buildFields(){
      var prev=Array.prototype.map.call(elFields.querySelectorAll('input'),function(i){return i.value;});
      elFields.innerHTML='';
      var n=totalCampos();
      for(var i=0;i<n;i++){
        var inp=document.createElement('input');
        inp.type='text'; inp.className='rsvp2-input'; inp.autocomplete='off'; inp.maxLength=60;
        var esMenor=i>=pasesAdultos;
        if(esMenor) inp.placeholder=menores===1?'Nombre y apellido del menor':'Menor '+(i-pasesAdultos+1);
        else inp.placeholder=n===1?'Tu nombre completo':(i===0?'Tu nombre completo':'Acompañante '+i);
        inp.value=prev[i]||savedNames[i]||'';
        inp.setAttribute('aria-label',inp.placeholder);
        elFields.appendChild(inp);
      }
    }
    function selectRsvp(v){
      estado=v;
      btnYes.className='rsvp2-tbtn'+(v==='confirmado'?' on-yes':'');
      btnNo.className='rsvp2-tbtn'+(v==='declino'?' on-no':'');
      btnYes.setAttribute('aria-pressed',v==='confirmado');
      btnNo.setAttribute('aria-pressed',v==='declino');
      if(v==='confirmado'){ buildFields(); elFields.style.display=''; elMsgBlk.style.display='none'; }
      else { elFields.style.display='none'; elMsgBlk.style.display=''; }
    }
    btnYes.addEventListener('click',function(){ if(!anulada&&!cerrado) selectRsvp('confirmado'); });
    btnNo.addEventListener('click',function(){ if(!anulada&&!cerrado) selectRsvp('declino'); });

    function mostrarGracias(est,nombres){
      if(est==='confirmado'){
        grT.textContent='¡Gracias por confirmar!';
        grS.textContent=nombres.length>1?'Confirmamos '+nombres.length+' lugares: '+nombres.join(', ')+'.':(nombres[0]?'Te esperamos, '+nombres[0]+'.':'Te esperamos con mucho cariño.');
      } else {
        grT.textContent='Gracias por avisarnos';
        grS.textContent='Lamentamos que no puedas acompañarnos. Te vamos a extrañar.';
      }
      elBand.style.display='none'; elGr.style.display='';
    }
    btnEdit.addEventListener('click',function(){
      if(anulada||cerrado) return;
      elGr.style.display='none'; elBand.style.display=''; setFb('');
    });

    function confetti(){
      if(RM) return;
      var cols=['#D4AF37','#a57c1e','#fee4a8','#F7E7CE','#FFFFFF','#d9b865'];
      for(var i=0;i<64;i++){
        var c=document.createElement('i'); c.className='rsvp2-confetti';
        c.style.left=Math.random()*100+'vw'; c.style.background=cols[i%cols.length];
        document.body.appendChild(c);
        var a=c.animate([{transform:'translateY(0) rotate(0)',opacity:1},{transform:'translateY('+(innerHeight+40)+'px) translateX('+(Math.random()*120-60)+'px) rotate('+(Math.random()*720)+'deg)',opacity:.85}],
          {duration:2200+Math.random()*1600,delay:Math.random()*400,easing:'cubic-bezier(.2,.6,.4,1)'});
        a.onfinish=(function(el){return function(){el.remove();};})(c);
      }
    }

    /* ── QRs: "Tus códigos de acceso" ── */
    function showQrsPending(){
      qrGrid.innerHTML='';
      var p=document.createElement('p'); p.className='rsvp2-qr-hint';
      p.textContent='Tus códigos de acceso estarán disponibles cuando se acerque el evento. Vuelve a esta página más adelante.';
      qrGrid.appendChild(p); qrSec.style.display='block';
    }
    function paintQrs(qrs,intento){
      if(typeof QRCode==='undefined'){
        if((intento||0)<25) setTimeout(function(){ paintQrs(qrs,(intento||0)+1); },200);
        return;
      }
      qrGrid.innerHTML='';
      qrs.forEach(function(q){
        var card=document.createElement('div'); card.className='rsvp2-qr-card';
        var box=document.createElement('div'); box.className='rsvp2-qr-img';
        var cv=document.createElement('canvas'); box.appendChild(cv); card.appendChild(box);
        QRCode.toCanvas(cv,q.codigo,{width:170,margin:1,color:{dark:'#3d2c10',light:'#FFFFFF'}},function(){});
        var nm=document.createElement('p'); nm.className='rsvp2-qr-name'; nm.textContent=q.nombre_persona||''; card.appendChild(nm);
        if(q.mesa){ var ms=document.createElement('p'); ms.className='rsvp2-qr-mesa'; ms.textContent='Mesa '+q.mesa; card.appendChild(ms); }
        var lb=document.createElement('p'); lb.className='rsvp2-qr-lbl'; lb.textContent='Código de respaldo'; card.appendChild(lb);
        var ct=document.createElement('p'); ct.className='rsvp2-qr-code'; ct.textContent=q.codigo; card.appendChild(ct);
        var dl=document.createElement('button'); dl.type='button'; dl.className='rsvp2-qr-dl'; dl.textContent='Descargar';
        dl.addEventListener('click',function(){
          QRCode.toDataURL(q.codigo,{width:1024,margin:2,color:{dark:'#3d2c10',light:'#FFFFFF'}},function(err,url){
            if(err) return;
            var a=document.createElement('a'); a.href=url;
            a.download='qr-'+String(q.nombre_persona||'invitado').toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')+'.png';
            a.click();
          });
        });
        card.appendChild(dl);
        qrGrid.appendChild(card);
      });
      qrSec.style.display='block';
    }
    function pintarQrsOPendiente(d){
      if(d && d.qrs && d.qrs.length) paintQrs(d.qrs);
      else showQrsPending();     /* qrs_pendientes:true o sin códigos todavía */
    }

    /* ── carga: prellenar desde el panel ── */
    if(rsvpParaRaw){
      fetch(PANEL_API+'?nombre='+encodeURIComponent(rsvpParaRaw)+'&url_boda='+encodeURIComponent(RSVP_URL))
        .then(function(r){ return r.json().then(function(d){ return {status:r.status,d:d}; }); })
        .then(function(res){
          var d=res.d||{};
          if(res.status===404 && (d.error==='invitacion_no_disponible'||d.error==='no_match')){ noDisponible(); return; }
          var inv=d.invitado;
          if(!inv){ if(d.ok) noDisponible(); return; }     /* GET con invitado:null habiendo ?para= */
          if(typeof inv.pases==='number' && inv.pases>=1 && inv.pases<=20){ pasesAdultos=inv.pases; paintPases(); }   /* el panel manda */
          if(d.boda && d.boda.fecha_limite_rsvp) fijarFecha(d.boda.fecha_limite_rsvp);
          if(inv.estado==='confirmado'||inv.estado==='declino'){
            savedNames=(inv.nombres_confirmados||[]).slice();
            if(inv.mensaje && elMsg) elMsg.value=inv.mensaje;
            selectRsvp(inv.estado);
            activeLabel='Actualizar respuesta'; setBtn(activeLabel);
            mostrarGracias(inv.estado,savedNames);
            if(inv.estado==='confirmado') pintarQrsOPendiente(d);
          }
          applyDeadline();
        })
        .catch(function(){});
    }
    /* fecha límite del panel (sobrescribe el texto "por confirmar") */
    fetch(PANEL_API+'?solo_boda=1&url_boda='+encodeURIComponent(RSVP_URL))
      .then(function(r){ return r.json(); })
      .then(function(d){ var b=d&&d.boda; if(b&&b.fecha_limite_rsvp) fijarFecha(b.fecha_limite_rsvp); })
      .catch(function(){});

    /* ── enviar ── */
    btn.addEventListener('click',function(){
      if(anulada||cerrado) return;
      var nombre=rsvpParaRaw||(elNombre?elNombre.value.trim():'');
      if(!nombre){ setFb('Escribe tu nombre completo.',true); if(elNombre) elNombre.focus(); return; }
      if(!estado){ setFb('Elige si asistirás o no.',true); btnYes.focus(); return; }
      var nombres=[];
      if(estado==='confirmado'){
        elFields.querySelectorAll('input').forEach(function(i){ var v=i.value.trim(); if(v) nombres.push(v); });
        if(!nombres.length){ setFb('Escribe al menos un nombre para confirmar.',true); var f0=elFields.querySelector('input'); if(f0) f0.focus(); return; }
      }
      btn.disabled=true; setBtn('Enviando…'); setFb('');
      var body={
        nombre:nombre, url_boda:RSVP_URL, estado:estado,
        pases:pasesAdultos,
        pases_confirmados:estado==='confirmado'?nombres.length:0,
        nombres_confirmados:nombres
      };
      if(estado==='declino') body.mensaje=((elMsg&&elMsg.value)||'').trim().slice(0,500);
      fetch(PANEL_API,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)})
        .then(function(r){ return r.json().then(function(d){ return {status:r.status,d:d||{}}; },function(){ return {status:r.status,d:{}}; }); })
        .then(function(res){
          var d=res.d;
          btn.disabled=false;
          if(res.status===403 && d.error==='rsvp_cerrado'){ cerrado=true; lock(); setFb('La fecha límite para confirmar ya pasó.',true); return; }
          if(res.status===404 && (d.error==='invitacion_no_disponible'||d.error==='no_match')){ noDisponible(); return; }
          if(!d.ok){ setBtn(activeLabel); setFb('No pudimos registrar tu respuesta. Intenta de nuevo.',true); return; }
          savedNames=nombres; activeLabel='Actualizar respuesta'; setBtn(activeLabel); setFb('');
          mostrarGracias(estado,nombres);
          if(estado==='confirmado'){ confetti(); pintarQrsOPendiente(d); }
          else qrSec.style.display='none';
        })
        .catch(function(){ btn.disabled=false; setBtn(activeLabel); setFb('Sin conexión. Verifica tu internet e intenta de nuevo.',true); });
    });
  })();