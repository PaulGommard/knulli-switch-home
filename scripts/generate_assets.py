"""Generate original UI vector sources and short original navigation tones."""
from pathlib import Path
import math, struct, wave
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'theme/es-theme-switch2-personal/assets';OUT.mkdir(parents=True,exist_ok=True)
VECTORS=ROOT/'theme/vector-sources';VECTORS.mkdir(exist_ok=True)
BG='#efefef';INK='#252929';BLUE='#009cdd'
def svg(width,height,body):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">{body}</svg>'
handheld='<rect x="0" y="0" width="30" height="15" rx="3" fill="#252929"/><rect x="6" y="2" width="18" height="11" fill="#efefef"/><circle cx="3" cy="5" r="1" fill="#efefef"/><circle cx="27" cy="10" r="1" fill="#efefef"/>'
# Original round avatar; users can import a personal one separately.
(OUT/'avatar.svg').write_text(svg(64,64,'<circle cx="32" cy="32" r="31" fill="#008fdd"/><circle cx="32" cy="24" r="10" fill="white"/><path d="M12 53a20 19 0 0 1 40 0" fill="white"/>'), encoding='utf-8')
gear='<g fill="none" stroke="#858b8c" stroke-width="2.1" stroke-linejoin="round"><path d="M20 3h8l1 5 5 3 5-2 4 7-4 4v6l4 4-4 7-5-2-5 3-1 5h-8l-1-5-5-3-5 2-4-7 4-4v-6l-4-4 4-7 5 2 5-3Z"/><circle cx="24" cy="23" r="7"/></g>'
power='<g fill="none" stroke="#858b8c" stroke-width="2.2" stroke-linecap="round"><path d="M24 10v15"/><path d="M15 16a15 15 0 1 0 18 0"/></g>'
footer=f'<line x1="27" y1="433" x2="613" y2="433" stroke="#c6cccc"/><g transform="translate(27 449)">{handheld}</g>'
for name,library in [('home-chrome',False),('library-chrome',True)]:
 body=f'<rect width="640" height="480" fill="{BG}"/>'+footer
 if not library:
  body+='<circle cx="301" cy="389" r="24" fill="white"/><circle cx="355" cy="389" r="24" fill="white"/>'
  body+=f'<g transform="translate(277 365)">{gear}</g><g transform="translate(331 365)">{power}</g>'
 body+='<g font-family="sans-serif" font-size="12" fill="#252929">'
 if library:body+='<text x="487" y="462">B Retour</text><text x="566" y="462">A OK</text>'
 else:body+='<text x="505" y="462">+ Options</text><text x="566" y="462">A OK</text>'
 body+='</g>'
 (VECTORS/(name+'.svg')).write_text(svg(640,480,body), encoding='utf-8')
(VECTORS/'selection.svg').write_text(svg(96,96,f'<rect x="2" y="2" width="92" height="92" rx="5" fill="none" stroke="{BLUE}" stroke-width="4"/>'), encoding='utf-8')
(VECTORS/'dock-selection.svg').write_text(svg(96,96,f'<circle cx="48" cy="48" r="45" fill="none" stroke="{BLUE}" stroke-width="2.5"/>'), encoding='utf-8')
for name,selected in [('library',False),('library-selected',True)]:
 body='<rect width="384" height="384" fill="#efefef"/><circle cx="192" cy="192" r="167" fill="white"'
 body+=' stroke="#009cdd" stroke-width="5"/>' if selected else '/>'
 for x in [153,195]:
  for y in [153,195]:body+=f'<rect x="{x}" y="{y}" width="33" height="33" fill="none" stroke="#788485" stroke-width="5"/>'
 (VECTORS/(name+'.svg')).write_text(svg(384,384,body), encoding='utf-8')
(VECTORS/'fallback.svg').write_text(svg(384,384,'<rect width="384" height="384" rx="10" fill="#dde8ed"/><rect x="95" y="90" width="194" height="175" rx="24" fill="#fff"/><path d="M142 158h51m-26-25v51" stroke="#009cdd" stroke-width="12" stroke-linecap="round"/><circle cx="238" cy="145" r="8" fill="#009cdd"/><circle cx="258" cy="170" r="8" fill="#009cdd"/><path d="M110 300h164" stroke="#94adb8" stroke-width="8" stroke-linecap="round"/>'), encoding='utf-8')
body='<rect width="640" height="480" fill="black"/><g transform="translate(280 155)"><rect width="80" height="90" rx="18" fill="none" stroke="white" stroke-width="5"/><path d="M22 31h24m-12-12v24" stroke="white" stroke-width="4" stroke-linecap="round"/><circle cx="57" cy="58" r="5" fill="white"/></g><text x="320" y="285" text-anchor="middle" fill="white" font-family="sans-serif" font-size="26" letter-spacing="4">SWITCH HOME</text><text x="320" y="312" text-anchor="middle" fill="#aaa" font-family="sans-serif" font-size="12" letter-spacing="3">FOR KNULLI</text>'
(VECTORS/'startup.svg').write_text(svg(640,480,body), encoding='utf-8')
# Not recordings from any console. These are original short sine tones.
for name,notes in [('focus',[(880,.025)]),('confirm',[(780,.04),(1040,.06)]),('back',[(650,.035),(440,.05)]),('launch',[(660,.05),(880,.05),(1320,.10)])]:
 data=bytearray()
 for freq,duration in notes:
  count=int(duration*48000)
  for i in range(count):
   fade=min(1,i/100,(count-i)/300);value=int(math.sin(2*math.pi*freq*i/48000)*.10*32767*max(0,fade));data.extend(struct.pack('<hh',value,value))
 with wave.open(str(OUT/(name+'.wav')),'wb') as f:f.setparams((2,2,48000,0,'NONE','not compressed'));f.writeframes(data)
print('Original vector UI and navigation tones generated.')
