"""Typeset five monochrome video titles. Normalized, hand-drawn display capitals.
Run from project root with Python and Inkscape for the optional SVG sources.
For the movie render, only the alpha channel of the bundled plates is needed.
"""
from pathlib import Path
import subprocess
G={
'T':"M5 0 Q17 1 50 1 T95 0 Q100 10 97 24 L94 25 Q91 12 82 12 H61 V88 Q61 96 73 97 V100 H27 V97 Q39 96 39 88 V12 H18 Q9 12 6 25 L3 24 Q0 10 5 0Z",
't':"M7 0 Q32 1.5 50 1.5 T93 0 Q100 4 99 13 L96 16 Q92 8 82 8 L61 8 V78 Q61 84 64 85 L50 100 L36 85 Q39 84 39 78 V8 H18 Q9 8 4 16 L1 13 Q0 5 7 0Z",
'R':"M0 0 H42 C65 0 80 8 80 25 Q80 43 58 52 Q78 83 89 91 Q94 96 100 97 V100 H84 Q70 100 61 88 L38 56 H32 V87 Q32 96 44 97 V100 H0 V97 Q10 96 10 87 V13 Q10 4 0 3 Z M32 8 V48 H41 Q58 48 58 27 Q58 8 40 8Z",
'A':"M0 100 V97 Q9 96 14 84 L48 0 H53 L89 87 Q93 96 100 97 V100 H57 V97 Q68 96 65 87 L58 69 H28 L21 88 Q19 96 30 97 V100Z M32 60 H55 L43 29 Z",
'I':"M1 0 H99 V3 Q75 4 75 13 V87 Q75 96 99 97 V100 H1 V97 Q25 96 25 87 V13 Q25 4 1 3Z",
'L':"M0 0 H54 V3 Q40 4 40 13 V82 Q40 91 52 91 H70 Q89 91 96 72 L100 73 L94 100 H0 V97 Q13 96 13 87 V13 Q13 5 0 3Z",
'S':"M89 6 L89 28 H84 C80 15 69 8 51 8 Q27 8 28 22 C30 38 99 47 99 70 C99 90 79 100 46 100 Q21 100 4 93 L1 67 H6 Q15 92 47 92 Q74 92 74 77 C74 61 4 54 4 27 Q4 0 52 0 Q73 0 89 6 Z",
's':"M89 5 L90 27 H85 C82 15 70 7 51 7 C27 7 24 19 33 27 C42 37 99 53 99 72 Q99 100 45 100 Q22 100 3 95 L0 70 H5 Q15 93 46 93 Q73 93 73 79 C73 61 4 51 4 25 Q4 0 52 0 Q74 0 89 5 Z",
'O':"M50 0 C81 0 100 19 100 50 C100 79 81 100 50 100 C20 100 0 80 0 50 C0 21 20 0 50 0 Z M48 8 C29 8 22 25 22 47 C22 75 34 92 53 92 C70 92 78 76 78 52 C78 25 66 8 48 8 Z",
'F':"M0 0 H98 L100 23 H96 Q92 9 73 9 H40 V44 H67 Q81 44 83 32 H87 V66 H83 Q81 53 67 53 H40 V86 Q40 96 57 97 V100 H0 V97 Q13 96 13 87 V13 Q13 4 0 3Z",
'C':"M92 6 L94 28 H90 Q84 8 58 8 C35 8 22 24 22 49 C22 75 35 92 60 92 Q84 92 96 69 H100 L95 91 Q80 100 55 100 C22 100 0 80 0 51 C0 18 24 0 58 0 Q78 0 92 6Z",
'D':"M0 0 H44 Q100 0 100 49 Q100 100 44 100 H0 V97 Q10 96 10 87 V13 Q10 5 0 3Z M32 8 V81 Q32 92 45 92 Q77 92 77 50 Q77 8 41 8Z",
'E':"M0 0 H94 L96 23 H92 Q88 9 71 9 H39 V43 H65 Q78 43 80 31 H84 V65 H80 Q77 52 65 52 H39 V80 Q39 91 53 91 H71 Q89 91 96 73 H100 L94 100 H0 V97 Q12 96 12 87 V13 Q12 5 0 3Z",
'H':"M0 0 H43 V3 Q32 4 32 13 V44 H68 V13 Q68 4 57 3 V0 H100 V3 Q89 4 89 13 V87 Q89 96 100 97 V100 H57 V97 Q68 96 68 87 V54 H32 V87 Q32 96 43 97 V100 H0 V97 Q11 96 11 87 V13 Q11 4 0 3Z",
'Z':"M6 0 H100 L33 91 H74 Q91 91 96 72 H100 L96 100 H0 L67 9 H28 Q10 9 7 27 H3Z",
'N':"M0 0 H28 L80 64 V14 Q80 4 69 3 V0 H100 V3 Q91 4 91 14 V100 H85 L20 24 V86 Q20 96 32 97 V100 H0 V97 Q9 96 9 86 V14 Q9 6 0 3Z",
'B':"M0 0 H51 Q91 0 91 23 Q91 40 67 46 Q100 50 100 71 Q100 100 53 100 H0 V97 Q12 96 12 86 V13 Q12 4 0 3 Z M37 8 V43 H48 Q67 43 67 25 Q67 8 48 8Z M37 51 V82 Q37 92 49 92 Q75 92 75 72 Q75 51 48 51 Z",
'Y':"M0 0 H44 V3 Q33 4 38 14 L55 46 L72 13 Q77 4 66 3 V0 H100 V3 Q89 4 81 18 L62 54 V87 Q62 96 73 97 V100 H28 V97 Q40 96 40 87 V56 L14 11 Q9 4 0 3Z"
}
W=dict(zip('TRAILSOFCD EBYHNZ',[86,89,91,40,75,72,98,71,90,93,44,74,83,88,102,96,84]))
def path(d):return '<path d="'+d+'"/>'
def group(body,x=0,y=0,w=100,h=100,extra=''):
 return f'<g transform="translate({x:g} {y:g}) scale({w/100:.6g} {h/100:.6g})" {extra}>{body}</g>'
def gl(c,x,y,w,h):return group(path(G[c]),x,y,w,h)
def word(text,x,y,w,h,gap=1.5):
 total=sum(W[c]for c in text)+gap*(len(text)-1)
 at=0;out=''
 for c in text:
  if c!=' ':out+=gl(c,at,0,W[c],100)
  at+=W[c]+gap
 return group(out,x,y,100*w/total,h)
def keyhole(back,front,weight):
 return f'<defs><mask id="typecut" x="-150" y="-150" width="1450" height="900" maskUnits="userSpaceOnUse"><rect x="-150" y="-150" width="1450" height="900" fill="white"/><g fill="black" stroke="black" stroke-width="{weight}" stroke-linejoin="round">{front}</g></mask></defs><g mask="url(#typecut)">{back}</g>'+front
def roman(n):
 if n==2:
  return path('M446 63 H503 V76 L491 81 V399 L474 486 L457 399 V81 L446 76Z M515 63 H572 V76 L560 81 V402 L543 518 L526 402 V81 L515 76Z')
 if n==3:
  return path('M703 24 H973 L961 39 Q940 39 940 59 L940 246 H901 V58 Q901 39 885 39 Q863 39 863 58 V246 H822 V58 Q822 39 802 39 Q782 39 782 58 V246 H741 V58 Q728 40 702 40Z')
 if n==4:
  return path('M680 89 H753 V105 Q738 105 738 124 V272 H694 V124 Q694 105 680 105 Z M764 89 H857 V104 Q832 106 841 135 L886 319 L946 136 Q952 104 928 104 V89 H1014 V104 Q986 105 980 136 L884 447 L867 522 L850 447 L788 134 Q782 107 764 105Z')
def cold(x,y,w,h):
 circle=gl('O',103,29,111,113)
 cc=gl('C',0,0,169,193)
 mask='<defs><mask id="count" maskUnits="userSpaceOnUse" x="-10" y="-10" width="240" height="220"><rect x="-10" y="-10" width="240" height="220" fill="white"/><ellipse cx="158.5" cy="85.5" rx="55" ry="56" fill="black"/><g fill="black" stroke="black" stroke-width="11">'+circle+'</g></mask></defs><g mask="url(#count)">'+cc+'</g>'
 return group(mask+circle+gl('L',221,31,83,108)+gl('D',308,31,102,108),x,y,w/4.10,h/1.93)
def steel(x,y,w,h):
 return group(gl('s',0,0,122,194)+word('TEEL',125,32,280,108,4.),x,y,w/4.05,h/1.94)
def typeset(n):
 if n==1:
  body=gl('t',0,13,176,208)+word('RAILS',117,62,394,118,5)+word('OF',528,85,140,80,2)
  body+=cold(98,199,409,196)+steel(526,199,456,197)
  body+=path('M280 362 H483 L498 369 L483 376 H271Z M685 362 H971 L986 369 L971 376 H676Z')
  return body,210,1295
 if n==2:
  body=gl('t',0,61,153,167)+word('RAILS',104,105,339,106,4)+word('OF',580,118,150,85,3)
  body+=cold(72,229,372,187)+steel(575,229,411,187)
  body+=path('M240 379 H426 L444 386 L426 393 H233Z M707 379 H971 L989 386 L971 393 H700Z')
  return keyhole(roman(n),body,16),235,1310
 if n==3:
  body=gl('t',18,45,187,212)+word('RAILS',140,96,384,116,5)+word('OF',553,119,138,82,2)
  body+=cold(116,229,423,207)+steel(574,229,420,204)
  return keyhole(roman(n),body,11),225,1300
 if n==4:
  body=gl('t',80,84,161,166)+word('RAILS',190,127,358,111,4)+word('OF',564,150,107,79,1)
  body+=cold(53,259,371,189)+steel(442,259,366,189)
  back=roman(4)+path('M-16 500 Q521 387 1036 455 Q541 426 -16 500Z')
  return keyhole(back,body,10),254,1286
 if n==5:
  letters=gl('T',180,61,102,94)+word('RAILS',249,80,257,79,4)+word('BEYOND THE',528,106,402,54,5)
  letters+=gl('H',26,117,158,224)
  for c,x,y,w,h in [('O',192,168,125,163),('R',322,168,120,151),('I',449,169,65,150),('Z',523,169,118,153),('O',650,168,130,159),('N',788,169,153,179)]:letters+=gl(c,x,y,w,h)
  body=f'<g transform="translate(52 0) skewX(-9)">{letters}</g>'
  body+=path('M-13 414 Q480 244 992 414 Q489 284 -13 414Z')
  return body,178,1390
if __name__=='__main__':
 for n,a in enumerate((2786,3083,3376,3509,3677),1):
  body,cy,span=typeset(n);sc=span/1000
  svg='<svg xmlns="http://www.w3.org/2000/svg" width="1920" height="1080" viewBox="0 0 1920 1080">'+f'<g transform="translate(960 {508 if n==2 else 540}) scale({sc}) translate(-500 {-cy})" fill="#ffffff" fill-rule="evenodd">'+body+'</g></svg>'
  svgfile=f'lettering/era{a}.svg';Path(svgfile).write_text(svg)
  subprocess.run(['inkscape',svgfile,'-w','1920','-h','1080','--export-filename=plates/era%d.png'%a],check=True)
