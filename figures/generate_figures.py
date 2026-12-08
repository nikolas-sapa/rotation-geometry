from pathlib import Path
import math

OUT=Path(__file__).parent
BLUE='#006bff'; DARK='#111827'; MUTED='#6b7280'; LIGHT='#e5e7eb'; BG='#ffffff'; TEAL='#47a447'; RED='#ea001d'; NAVY='#1e3a8a'
FONT="Geist Sans, system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"

def write(name,body,w=1200,h=700):
    svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<rect width="100%" height="100%" fill="{BG}"/>
{body}
</svg>'''
    (OUT/name).write_text(svg)

def text(x,y,s,size=24,weight=500,fill=DARK,anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{s}</text>'

def circle_points(cx,cy,r,n):
    return [(cx+r*math.cos(2*math.pi*i/n-math.pi/2),cy+r*math.sin(2*math.pi*i/n-math.pi/2)) for i in range(n)]

def ring(cx,cy,r,n,selected,label,sublabel):
    pts=circle_points(cx,cy,r,n)
    out=[text(cx,cy-r-38,label,28,700,DARK,'middle'),text(cx,cy-r-10,sublabel,17,500,MUTED,'middle'),f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LIGHT}" stroke-width="2"/>']
    for i,(x,y) in enumerate(pts):
        sel=i in selected
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{10 if sel else 5}" fill="{BLUE if sel else "#cbd5e1"}"/>')
    out.append(f'<path d="M {cx+r+28} {cy-30} A {r+38} {r+38} 0 0 1 {cx+r+8} {cy+42}" fill="none" stroke="{TEAL}" stroke-width="4" stroke-linecap="round" marker-end="url(#arrow)"/>')
    return '\n'.join(out)

# Hero figure.
n=16
hero=f'''<defs><marker id="arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M 0 0 L 10 5 L 0 10 z" fill="{TEAL}"/></marker></defs>
{text(600,64,'Rotations repeat structure. Geometry decides whether repetitions help.',34,750,DARK,'middle')}
{text(600,96,'Illustrative 16-position ring. Blue positions are guessed; the ring is then rotated.',18,500,MUTED,'middle')}
{ring(330,390,155,n,{0,1,2,3},'Clustered geometry','rotations strongly overlap')}
{ring(870,390,155,n,{0,5,10,15},'Spread geometry','rotations overlap much less')}
{text(600,640,'The same number of guesses can produce radically different rotational diversity.',22,650,DARK,'middle')}'''
write('hero-rotation.svg',hero)

# Exact toy bar chart.
vals=[('Worst periodic set',0.440559,RED),('Independence estimate',0.859372,MUTED),('Best exact set',0.965035,BLUE)]
bars=[]
for i,(lab,val,col) in enumerate(vals):
    y=210+i*110;width=760*val
    bars += [text(170,y+8,lab,22,650,DARK),f'<rect x="430" y="{y-24}" width="{width:.1f}" height="46" rx="8" fill="{col}"/>',text(430+width-12,y+8,f'{val:.3f}',22,700,'#ffffff','end')]
body=f'''{text(600,72,'Exact toy enumeration: coordinate geometry changes the answer',34,750,DARK,'middle')}
{text(600,105,'All 1,820 coordinate sets and all 8,008 secrets. n=16, h=6, ζ=4, hit threshold 0.',18,500,MUTED,'middle')}
{''.join(bars)}
{text(430,590,'Fixed search-space size. Only the positions changed.',20,600,DARK)}
{text(430,624,'Best sets have nearly flat cyclic autocorrelation; worst sets are rotation-periodic.',18,500,MUTED)}'''
write('exact-toy-results.svg',body)

# Attack-scale grouped comparison.
groups=[('n=1024, ζ=256, threshold 4',[('contiguous',0.0032,RED),('random',0.0652,MUTED),('optimized',0.0653,BLUE)]),('n=1024, ζ=256, threshold 5',[('contiguous',0.0110,RED),('random',0.2613,MUTED),('optimized',0.2649,BLUE)]),('n=1024, ζ=128, threshold 1',[('contiguous',0.0900,RED),('random',0.8004,MUTED),('optimized',0.8077,BLUE)])]
parts=[text(600,62,'Attack-like scale: bad geometry fails, random is already close',34,750,DARK,'middle'),text(600,95,'Paired Monte Carlo. Optimized gains are statistically detectable but small.',18,500,MUTED,'middle')]
for gi,(title,rows) in enumerate(groups):
    y0=170+gi*165
    parts.append(text(110,y0-24,title,21,700,DARK))
    for j,(lab,val,col) in enumerate(rows):
        x=390+j*240;w=150*val/0.85
        parts += [f'<rect x="{x}" y="{y0}" width="{w:.1f}" height="34" rx="7" fill="{col}"/>',text(x,y0+58,lab,16,600,MUTED),text(x+w+8,y0+24,f'{val:.3f}',17,700,col)]
parts += [text(105,635,'Key result: contiguous windows collapse; random and optimized curves nearly coincide.',20,650,DARK),text(105,667,'Best observed optimized gain: about 0.02 bits of repeat-cost proxy.',18,500,MUTED)]
write('attack-scale-comparison.svg',''.join(parts))

# Mechanism flow.
boxes=[(70,250,250,130,'1. Cyclic autocorrelation','How much shifted guess sets overlap'),(475,250,250,130,'2. Exact pair-hit law','Overlap-dependent joint hit probability q(c)'),(880,250,250,130,'3. Bonferroni objective','Minimize weighted overlap collisions')]
parts=[text(600,70,'Mechanism: autocorrelation controls the leading dependence term',34,750,DARK,'middle'),text(600,104,'Higher-order union terms remain more complex; autocorrelation is not the whole story.',18,500,MUTED,'middle')]
for x,y,w,hgt,title,sub in boxes:
    parts += [f'<rect x="{x}" y="{y}" width="{w}" height="{hgt}" rx="18" fill="#f8fafc" stroke="{LIGHT}" stroke-width="2"/>',text(x+w/2,y+48,title,21,700,BLUE,'middle'),text(x+w/2,y+82,sub,16,500,DARK,'middle')]
parts += [f'<path d="M 330 315 L 455 315" stroke="{BLUE}" stroke-width="5" marker-end="url(#arr)"/>',f'<path d="M 735 315 L 860 315" stroke="{BLUE}" stroke-width="5" marker-end="url(#arr)"/>',f'<defs><marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M 0 0 L 10 5 L 0 10 z" fill="{BLUE}"/></marker></defs>',text(600,500,'Result: optimizer works, but attack-scale gains compress to roughly 0.01–0.03 bits.',23,700,DARK,'middle'),text(600,538,'The large danger is bad geometry, not failure of random geometry.',19,500,MUTED,'middle')]
write('autocorrelation-mechanism.svg',''.join(parts))

# Scorecard.
cards=[('Exact counterexamples','YES',TEAL),('Independence exact?','NO',RED),('Random geometry near-optimal?','YES',TEAL),('New practical break?','NO',RED),('Methodological paper viable?','YES',TEAL)]
parts=[text(600,72,'Research scorecard',36,750,DARK,'middle'),text(600,106,'Strong correction. Small practical upside.',19,500,MUTED,'middle')]
for i,(lab,val,col) in enumerate(cards):
    x=90+(i%3)*350;y=170+(i//3)*190
    parts += [f'<rect x="{x}" y="{y}" width="300" height="135" rx="20" fill="#f8fafc" stroke="{LIGHT}" stroke-width="2"/>',text(x+150,y+52,lab,20,650,DARK,'middle'),text(x+150,y+103,val,32,800,col,'middle')]
parts.append(text(600,640,'Publishable framing: estimator correction, exact mathematics, reproducible diagnostics.',21,650,DARK,'middle'))
write('research-scorecard.svg',''.join(parts))

# Animated SVG using SMIL. Illustrative only.
parts=[text(600,62,'Rotation amplification, animated',34,750,DARK,'middle'),text(600,95,'The blue marker rotates. Clustered guesses repeatedly align; spread guesses decorrelate.',18,500,MUTED,'middle')]
for cx,sel,label in [(330,{0,1,2,3,4},'clustered'),(870,{0,5,10,15,20},'spread')]:
    pts=circle_points(cx,365,145,24)
    parts.append(text(cx,165,label,24,700,DARK,'middle'))
    for i,(x,y) in enumerate(pts):
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{9 if i in sel else 4}" fill="{BLUE if i in sel else "#cbd5e1"}"/>')
    parts.append(f'<g transform="rotate(0 {cx} 365)"><circle cx="{cx}" cy="{365-145}" r="13" fill="{TEAL}"><animateTransform attributeName="transform" type="rotate" from="0 {cx} 365" to="360 {cx} 365" dur="5s" repeatCount="indefinite"/></circle></g>')
write('animated-rotation.svg',''.join(parts))
print('figures generated')
