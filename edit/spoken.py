from cut import *
import csv,json,soundfile as sf
from pathlib import Path
q=json.load(open('wants.json'))
items=[];captions=[]
def fn(k,i=0):
 if k.startswith('@'):return k[1:]+'.wav'
 f=q[k][2][i]
 return 'voice/'+f.split('/')[1]+'_'+f.split('/')[-1]
def track(a,k,j=0,l=0,r=0,vol=.155):
 p=fn(k,j);r=r or sf.info(p).duration
 items.append((a/30-(83/60 if a>=2562 else 0),p,l,r,vol))
 return (r-l)*30
def sub(a,b,t):captions.append((a,b,t))
def dry(a,k,x,y,v=.141):return track(a,'@sound/'+k,0,x,y,v)
def line(a,key,zh,l=0,r=0,v=.150,delay=0,short=0):
 dur=track(a,'@tmp/dialog/'+key,0,l,r,v)
 if zh:sub(a+delay,a+dur-short,zh)
 return dur
track(1065,'@sound/h14_220',0,.0,20.58,.055)
sub(1116,1172,'哟，另一个我。')
sub(1187,1275,'像这样面对面说话……')
sub(1302,1335,'还是头一回吧。')
sub(1385,1423,'嗯。')
sub(1451,1507,'不过，我一直都能感觉到……')
sub(1548,1658,'在我心里的另一个我。')
dry(2167,'03_306',1.2,7.41)
sub(2174,2254,'今后，你究竟要为了什么……')
sub(2275,2354,'挥剑，动用这份力量？')
line(2996,'home','送我回托利斯塔……回到大家身边！',.20,3.95)
dry(3226,'05_169',3.39,8.51)
sub(3229,3309.5,'那么，我在此宣布……')
sub(3309.5,3376,'Ⅶ班特务科，正式成立！')
line(3802,'coinfull','能借我一枚50米拉的硬币吗？',.18,2.58)
line(3945,'repay','这个还给你。',.20,1.53)
line(4073,'coinbet','')
sub(4073,4112,'要是你赢了……')
sub(4121,4210,'50米拉的利息，我一分不少地还你。')
dry(4224,'08_533',.78,3.57)
sub(4227,4302,'你可得给我回来，克洛！')
line(4404,'crow2','')
sub(4404,4442,'我……')
sub(4486,4544,'还是停下了脚步。')
zh=['我决定抗争。','别停下脚步！','别放弃！','黎恩……','我们的克洛斯贝尔……','我等着您。','搭档啊！','找到属于你自己的剑道吧。','请全力出手。','好久不见了。','那就抗争给我看吧！']
for i,(j,n,k,idx,l,r,_) in enumerate(list(csv.reader(open('QA/dialogue-options.csv')))[1:]):
 a=live[i]+[-3,0,0,0,0,2,0,0,2.39,1,1][i]
 d=track(a,k,int(idx),float(l),float(r or 0),.151)
#voices
 sub(live[i]+(8 if i==3 else 0),freeze[i],zh[i])
line(5522,'osborne','')
sub(5522,5590,'你就以英雄的身份……')
sub(5611,5694,'暂时为我效力吧。')
line(5713.5,'juna','把那座人人都能追梦的自由之城……',2.34,6.36)
line(5838.5,'please','还给我啊！',.24,2.80)
line(5923.7,'valimar','来吧，灰之骑神……',.16,2.10)
line(5987.3,'alisa','没有那个必要！',0,1.57)
# Preserve the first word; shift only the call of Crow's name by 17 frames.
line(6209,'welcome6','欢迎回来，克洛。',.39,2.10+17/60)
line(6298,'ack','知道啦。',.225,1.40,.143)
line(6357,'interest','欠你的利息，就拿干活来抵吧！',.12,2.16)
line(6678,'master','从今往后，你可以自称「剑圣」了。',.07,3.29)
# Rean facing Yun. Keep the original breath and sync the end of the phrase with their blades.
line(7312,'beyond','',0,5.29,.155)
sub(7318,7383,'八叶的前方还有什么……')
sub(7405,7466,'我要亲眼看个究竟！')
line(7661,'claire7','',0,3.54+16/60)
sub(7661,7697,'你现在……')
sub(7722,7774,'真的幸福吗？')
track(7847,'10/d7100/49')
sub(7848,7940,'为了让珍视的人们幸福……')
sub(7975.5,8055,'我得先让自己幸福才行。')
def stamp(f,srt=False):
 m=round(((f-960)/30-(83/60 if f>=2562 else 0))*(1000 if srt else 100))
 if srt:return f'00:{m//60000:02}:{m//1000%60:02},{m%1000:03}'
 return f'0:{m//6000:02}:{m//100%60:02}.{m%100:02}'
if __name__=='__main__':
 head="""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Narr,Noto Sans CJK SC,52,&H00FAFAFA,&H000000FF,&H30101010,&H80000000,0,0,0,0,100,100,1,0,1,1.85,0.4,2,25,25,129,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
 s=''
 for i,(a,b,t) in enumerate(sorted(captions)):
  pos=r'{\an2\pos(960,1026)}' if a in (7318,7405,7661,7722) else ''
  head+=f'Dialogue: 0,{stamp(a)},'+stamp(b-.35)+f',Narr,,0,0,0,,{pos}{t}\n'
  s+=f'{i+1}\n{stamp(a,True)} --> {stamp(b,True)}\n{t}\n\n'
 Path('sub.ass').write_text(head)
 Path('Rean18.srt').write_text(s,encoding='utf-8-sig')
 for a,k,l,r,v in items:print(round(a-32,3),k,l,r)
