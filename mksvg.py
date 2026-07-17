#!/usr/bin/env python3
# Self-contained "terminal window" neofetch SVG.
# Every colored run is its OWN single-run <text> placed at an absolute column x,
# with its own textLength -> perfect grid alignment on any SVG renderer, no clip.
import html
import os
S=os.path.dirname(os.path.abspath(__file__))+"/"

BG="#1a1b26"; BAR="#16161e"; BORDER="#2c3050"
FG="#c0caf5"; DIM="#3b4261"; PORTRAIT="#cdd6f4"
BLUE="#7aa2f7"; PURPLE="#bb9af7"; GREEN="#9ece6a"; RED="#f7768e"
CYAN="#7dcfff"; YELLOW="#e0af68"; ORANGE="#ff9e64"; TITLEDIM="#565f89"

FS=15; CW=FS*0.60; LH=FS*1.32
PAD=26; BAR_H=38; GAP=28

art=[l.rstrip("\n") for l in open(S+"art.txt").read().split("\n")]
while art and not art[-1].strip(): art.pop()
while art and not art[0].strip(): art.pop(0)
def ink(l):                      # fraction of "solid" glyphs (not space/dot/faint)
    s=[c for c in l if c!=" "]
    return sum(c not in ".,:'`" for c in s)/max(1,len(l))
while art and ink(art[-1])<0.10: art.pop()   # drop faint lower-shirt rows
ART_W=max(len(l) for l in art)

def sg(t,c=FG,b=False): return (t,c,b)
def key(main,sub=None):
    k=[sg(main,BLUE)]
    if sub: k.append(sg("."+sub,PURPLE))
    k.append(sg(":",FG)); return k
NAME=[sg("andrew",GREEN,True),sg("@",FG),sg("park",BLUE,True)]
def info(k,v): return ("info",k,v)

rows=[
  ("name",),
  info(key("OS"),        [sg("macOS Tahoe 26.5.1")]),
  info(key("Uptime"),    [sg("20 years, 1 month, 25 days")]),
  info(key("IDE"),       [sg("VSCode 1.129")]),
  ("blank",),
  info(key("Languages","Programming"), [sg("Python, C++, Julia, Java")]),
  info(key("Languages","Computer"),    [sg("HTML, CSS, JSON, LaTeX")]),
  info(key("Languages","Real"),        [sg("English, French, Korean")]),
  ("blank",),
  info(key("Hobbies","Software"),      [sg("Quant modeling, Sports analytics, Election forecasting")]),
  ("blank",),
  ("sect","Contact"),
  info(key("Email","Personal"), [sg("andrewjparkus@gmail.com",CYAN)]),
  info(key("Email","School"),   [sg("andrewpark.us@duke.edu",CYAN)]),
  info(key("LinkedIn"),         [sg("andrewparkus",CYAN)]),
  info(key("Discord"),          [sg("chron1",CYAN)]),
  info(key("Twitter"),          [sg("andrewparkus",CYAN)]),
  info(key("Instagram"),        [sg("andrewparkus",CYAN)]),
  ("blank",),
  ("sect","GitHub Stats"),
  info(key("Repos"),   [sg("8")]),
  info(key("Commits"), [sg("252",ORANGE)]),
  info(key("Lines of Code"), [sg("420,459  (",FG),sg("1,420,543++",GREEN),
                              sg(", ",FG),sg("1,000,084--",RED),sg(")",FG)]),
]
def slen(s): return sum(len(t) for t,_,_ in s)
TW=max(slen(r[1])+slen(r[2]) for r in rows if r[0]=="info")+4

# turn each row into an ordered list of segments totalling exactly TW chars
def segments(r):
    if r[0]=="name":
        return NAME+[sg(" ")]+[sg("─"*(TW-12),DIM)]
    if r[0]=="sect":
        lab=" "+r[1]+" "; return [sg(lab,YELLOW,True),sg("─"*(TW-len(lab)),DIM)]
    if r[0]=="info":
        k,v=r[1],r[2]; nd=max(1,TW-slen(k)-slen(v)-3)
        return [sg(" ")]+k+[sg(" "),sg("."*nd,DIM),sg(" ")]+v
    return None

art_h=len(art)*LH; stat_h=len(rows)*LH
top=BAR_H+PAD
art_y0=top; stat_y0=top          # top-aligned, like the reference
sx=PAD+ART_W*CW+GAP
W=int(sx+TW*CW+PAD)+2
H=int(top+max(art_h,stat_h)+PAD+LH)+2

def esc(t): return html.escape(t,quote=True)
def run(x,y,t,c,b=False):
    w=' font-weight="700"' if b else ''
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{c}"{w} textLength="{len(t)*CW:.1f}" '
            f'lengthAdjust="spacingAndGlyphs" xml:space="preserve">{esc(t)}</text>')
def emit_row(xbase,y,segs):
    out=[]; col=0
    for t,c,b in segs:
        if t.strip(): out.append(run(xbase+col*CW,y,t,c,b))
        col+=len(t)
    return out

o=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
   f'font-family="ui-monospace,\'SF Mono\',\'Cascadia Code\',\'JetBrains Mono\',Menlo,Consolas,monospace" font-size="{FS}">']
o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="11" fill="{BG}" stroke="{BORDER}" stroke-width="1.5"/>')
o.append(f'<path d="M1,12 A11,11 0 0 1 12,1 H{W-12} A11,11 0 0 1 {W-1},12 V{BAR_H} H1 Z" fill="{BAR}"/>')
for i,c in enumerate(["#ff5f57","#febc2e","#28c840"]):
    o.append(f'<circle cx="{22+i*20}" cy="{BAR_H/2+1}" r="6" fill="{c}"/>')
o.append(f'<text x="{W/2:.0f}" y="{BAR_H/2+5:.0f}" fill="{TITLEDIM}" text-anchor="middle" font-size="13">andrew@park — -zsh</text>')

for i,l in enumerate(art):
    if l.strip(): o.append(run(PAD,art_y0+(i+1)*LH,l,PORTRAIT))
for i,r in enumerate(rows):
    if r[0]=="blank": continue
    o+=emit_row(sx,stat_y0+(i+1)*LH,segments(r))
py=top+max(art_h,stat_h)+LH*0.55
o+=emit_row(sx,py,[sg("andrew@park",GREEN,True),sg(" "),sg("~",BLUE),sg(" "),sg("%"),sg("  "),sg("█",TITLEDIM)])
o.append("</svg>")
open(S+"profile.svg","w").write("\n".join(o))
print(f"wrote profile.svg {W}x{H}px | art {len(art)}x{ART_W} | TW={TW}")
