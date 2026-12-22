# Arma index.html = plantilla.html + confirmación Celestial (contrato de boda-bere-y-carlos) + fecha límite + nombre actual
import re,json,io
H='C:/Users/aleja/';P=H+'boda-fernanda-y-alan/';U='https://boda-fernanda-y-alan.vercel.app'
rd=lambda f:io.open(f,encoding='utf-8').read()
t=rd(P+'_src/plantilla.html')
try: h,j=rd(P+'_src/rsvp.html'),rd(P+'_src/rsvp.js')
except FileNotFoundError:
  b=rd(H+'boda-bere-y-carlos/index.html')
  a=b.index('<p class="rsvp2-hi"');h=b[a:b.index('</section>',a)]
  h=re.sub(r'<div class="orn".*?</div></div>','',h);h=re.sub(r'<div class="orn"[^\n]*\n','\n',h).replace('1 de febrero de 2027','26 de marzo de 2027').replace('class="rsvp2-btn"','class="btn rsvp2-btn"')
  a=b.index("    var PANEL_API='https://panel-invitados-qr");e=b.index('/* ── ITINERARIO GLOW',a)
  j=b[a:e].rstrip();j=j[:j.rindex('}')].rstrip()
  j="(function(){\n    var rsvpParams=new URLSearchParams(window.location.search),rsvpParaRaw=(rsvpParams.get('para')||'').trim();\n"+j
  j=j.replace('https://boda-bere-y-carlos.vercel.app',U).replace("['#1e632f','#1e632f','#63a35b','#8C6A2E','#E9D7A0','#f7e7ce']","['#D4AF37','#a57c1e','#fee4a8','#F7E7CE','#FFFFFF','#d9b865']").replace('#1f2a1c','#3d2c10').replace("'✦ '+","").replace("+' ✦'","").replace(" para ti ✦'"," para ti'")
  io.open(P+'_src/rsvp.html','w',encoding='utf-8').write(h);io.open(P+'_src/rsvp.js','w',encoding='utf-8').write(j)
n=rd(H+'boda-nicole-y-leslie/index.html');a=n.index('<script>/* ELYSIUM NOMBRE ACTUAL');n=n[a:n.index('</script>',a)+9]
c=dict(url=U,base='2027-03-26',tz='America/Mexico_City',viejas=[['26 de marzo de 2027','{d} de {mes} de {a}'],['26 de marzo','{d} de {mes}']])
l='<!-- ELYSIUM FECHA LÍMITE v1 -->\n<script>window.ELY_LIMITE='+json.dumps(c,ensure_ascii=False)+'</script>\n<script>'+rd(H+'.claude/skills/invitaciones-elysium/references/celestial/ely_limite.js')+'</script>'
for k,v in {'<!--NOMBRE_ACTUAL-->':n,'<!--RSVP_HTML-->':h,'<!--RSVP_JS-->':'<script>\n'+j+'\n</script>','<!--LIMITE-->':l}.items():
  assert t.count(k)==1,k;t=t.replace(k,v)
io.open(P+'index.html','w',encoding='utf-8',newline='\n').write(t);print(len(t))
