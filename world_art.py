"""Inline editorial illustrations. All meaning is repeated in adjacent HTML."""
def canvas(content,box="0 0 92 80",cls='w-art'):
    return f'<svg class="{cls}" viewBox="{box}" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round" stroke-linecap="round" aria-hidden="true" focusable="false">{content}</svg>'

INK='#073951'
BLUE='#087271'
LIGHT='#96e2d3'
LIME='#ccf59a'
def solid(d,c='white'):
    return f'<path d="{d}" fill="{c}"/>'
def column(x,y,h,c=LIME,w=11):
    return (f'<g transform="translate({x} {y})">'+solid(f'M{-w} 0v{-h}l{w} {w/2}v{h}z',c)
            +solid(f'M0 {w/2}v{-h}l{w} {-w/2}v{h}z',BLUE)
            +solid(f'M{-w} {-h}l{w} {-w/2} {w} {w/2} {-w} {w/2}z','white')+'</g>')
def badge(which):
    bg='<ellipse cx="44" cy="65" rx="36" ry="8" fill="#d6ebe5" stroke="none"/>'
    if which=='brief':
        obj=solid('M18 17 55 8 69 57 32 67Z',LIGHT)+solid('M27 10 65 13 61 65 23 61Z')+solid('M39 6 54 7 55 16 37 15Z',LIME)+'<path d="m34 26 20 2m-21 7 17 2m-18 7 10 1"/>'
        obj+='<g class="w-lift"><circle cx="59" cy="53" r="16" fill="#c8f498"/><path d="m51 53 6 6 10-12" stroke-width="3"/></g>'
    elif which=='chart':
        obj=column(24,54,14,'white')+column(46,61,28,LIGHT)+column(68,49,33,LIME)
        obj+='<path class="w-stroke" d="m11 33 17-14 9 4L54 8M45 8h9v9"/>'
    elif which=='book':
        obj=solid('M11 49 43 34 80 47 80 58 47 73 11 59Z',BLUE)+solid('M11 49 47 63 80 47 45 32Z',LIGHT)+'<path d="M47 63v10"/>'
        obj+='<g class="w-lift">'+solid('M12 18q16-7 34 6Q61 11 80 16v33Q61 45 46 59 30 46 12 50Z')+solid('M46 24Q61 11 80 16v33Q61 45 46 59Z',LIGHT)+solid('M61 14h9v20l-5-4-4 5Z',LIME)+'<path d="M20 26q9-2 18 4M20 34q8-1 13 3"/></g>'
    else:
        obj='<circle cx="43" cy="40" r="31" fill="#99dfd1"/><circle cx="46" cy="36" r="29" fill="white"/><path d="M46 11v4m0 42v4M21 36h4m42 0h4"/>'
        obj+='<g class="w-turn">'+solid('M30 52 40 30 62 20 52 42Z',LIME)+solid('M30 52 40 30 52 42Z',BLUE)+'<circle cx="46" cy="36" r="3" fill="white"/></g>'
    return canvas(bg+obj)
def feature(n):
    obj='<g stroke-width="1.15" stroke="#10756b" opacity=".22"><path d="M-20 138 168 44 380 150M-12 83 166 172 380 65M0 174 338 5M0 6 352 182" stroke-dasharray="3 7"/><ellipse cx="180" cy="90" rx="138" ry="60" stroke-dasharray="2 8"/></g>'
    if n==0:
        obj+='<g transform="translate(174 85) rotate(-10)">'+solid('M-52-53h88L55-34V62H-52Z',BLUE)+solid('M-45-62h88L62-43V53H-45Z')+solid('M43-62v19h19Z',LIGHT)+'<path d="M-28-37H9M-28-19h71M-28-3h60M-28 13h30" stroke-width="4"/></g>'
        obj+='<g class="w-lift"><circle cx="228" cy="114" r="37" fill="#c4ed9e"/><path d="M212 102a21 21 0 1 1-2 21M210 92l-1 14h14M228 102v13l9 5" stroke-width="4"/></g>'
    elif n==1:
        obj+=solid('M56 100 173 43 301 102 182 163Z','#94daca')
        obj+=column(121,94,26,'white',21)+column(167,111,54,LIGHT,21)+column(216,91,64,LIME,21)
        obj+='<path class="w-stroke" d="M86 54l49-29 18 8 37-20m-16 0h16v15" stroke-width="3.5"/>'
        for i in range(3):obj+=f'<g fill="{LIME}"><path d="M231 {133-i*9}v7a22 8 0 0 0 44 0v-7"/><ellipse cx="253" cy="{133-i*9}" rx="22" ry="8"/></g>'
    else:
        obj+='<path d="M90 98C90 55 170 90 180 66Q180 91 270 86V105" stroke-dasharray="5 7" stroke-width="3" />'
        for dx,dy,cl in [(90,115,LIGHT),(270,115,LIME),(180,63,'white')]:
            obj+=column(dx,dy,34,cl,33)+f'<path d="M{dx-19} {dy-43}l34 17v13" stroke-width="5" stroke="{BLUE}"/>'
        obj+='<g class="w-lift"><circle cx="181" cy="121" r="27" fill="white"/><circle cx="181" cy="121" r="19" fill="#d4f7bd"/><path d="m201 141 17 16" stroke-width="9"/><path d="M181 110v13m0 8h.1" stroke-width="5"/></g>'
    return canvas(obj,"0 0 360 180",'w-scene')

def voyage():
    return canvas('''<g stroke="#ecfff6" opacity=".54" stroke-width="1">
<ellipse cx="420" cy="278" rx="265" ry="225" stroke-dasharray="1 8" stroke-width="3"/>
<circle cx="420" cy="278" r="184" stroke-opacity=".5"/>
<path d="M43 459C155 374 165 241 308 167S602 120 694 25" stroke-dasharray="4 10" stroke-width="2"/>
<path d="M294 535Q325 424 480 422T733 284" stroke-dasharray="4 10" stroke-width="2"/>
</g><path class="w-route" d="M43 459C155 374 165 241 308 167S602 120 694 25" pathLength="1" stroke="#cafa9c" stroke-width="2" stroke-dasharray=".075 1"/>
<g fill="#cafa9c" stroke="#062637"><circle cx="308" cy="167" r="5"/><circle cx="480" cy="422" r="5"/></g>
<g stroke="#cafa9c" stroke-width="1.5"><circle class="w-ping" cx="308" cy="167" r="12"/><circle class="w-ping" cx="480" cy="422" r="12"/></g>''','0 0 720 560','w-voyage')


def diagram(index, lang='en'):
    """Infographics have equivalent numerical prose in all locales. No animation loop."""
    if index==0:
        # 100 due. 98 on time, of which 12 reopened. 86 met both checks.
        body=''
        for j in range(100):
            x=47+14*(j%10)
            y=18+14*(j//10)
            color='#027967' if j<86 else '#e69828' if j<98 else 'none'
            body+=f'<circle cx="{x}" cy="{y}" r="4.7" fill="{color}" stroke="{"#8b5608" if 86<=j<98 else "#166253"}" stroke-width="0.7"/>'
        body+='<g font-size="16" fill="#0a334d" stroke="none"><text x="198" y="56">98</text><text x="198" y="84">− 12</text><text x="198" y="120" font-weight="700">= 86</text></g>'
    elif index==1:
        body='<path d="M33 16V151" stroke="#297260"/><g stroke="none">'
        for j,v in enumerate((9000,3000,6000)):
            y=j*47+20
            color=['#148171','#f2ac42','#0b4360'][j]
            body+=f'<rect x="40" y="{y}" class="w-strip" fill="{color}" width="{v/50:g}" height="30" rx="4"/><text x="{50+v/50:g}" y="{y+21}" fill="#072a3c" font-size="15">{("− " if j==1 else "")+str(v)}</text>'
        body+='</g>'
    else:
        body='<path d="M25 41V27H168V41M179 41V27H272V41" stroke="#15545e" stroke-width="1.5"/>'
        for j in range(20):
            body+=f'<rect x="{25+12.5*j}" y="54" width="9.5" height="63" rx="2" fill="{"#067763" if j<12 else "#e89a30"}" stroke="none"/>'
        body+='<g font-size="16" fill="#103945" stroke="none" text-anchor="middle"><text x="97" y="20">12</text><text x="225" y="20">8</text><text x="30" y="140">1</text><text x="164" y="140">12</text><text x="267" y="140">20</text></g>'
    if lang == 'ar':
        # Only convert the text, leaving chart coordinates and colours untouched.
        import re
        digits = str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩')
        body = re.sub(r'(?<=>)[^<>]+(?=</text>)', lambda m:m[0].translate(digits), body)
    return canvas(body,'0 0 300 165','w-diagram')

