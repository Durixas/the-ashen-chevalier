# Claire, shot 7659-7792. Match the moving locks, braid, ponytail and scenery
# independently. The two edge bands come from exposed features of the source
# at 60 fps. The eyes, mouth and nose stay on the original live take.
import cv2 as cv
import numpy as np
from scipy.interpolate import CubicSpline

def layers(late,early):
    # All edge curves are measured on the late, unobstructed 1920x1080 take.
    # Work at video resolution and soften only the very outside of the contour.
    s=late.shape[1]/1920
    h,w=round(360*s),round(1920*s)
    body=np.zeros((360,1920),np.uint8)
    left=[(372,32),(341,37),(330,42),(318,47),(305,52),(295,57),
          (289,62),(281,67),(274,72),(267,77),(258,82),(250,87),(239,92),
          (233,97),(229,102),(222,107),(217,112),(213,117),(208,122),
          (202,127),(197,132),(193,137),(189,142),(185,147),(181,152),
          (177,157),(173,162),(169,167),(165,172),(163,177),(161,182),
          (159,187),(157,192),(155,197),(153,202),(150,207),(149,212),
          (146,217),(144,222),(141,227),(139,232),(138,237),(136,242),
          (134,247),(133,252),(131,257),(130,262),(127,267),(125,272),
          (123,277),(115,295),(100,318),(70,359)]
    top=[(473,32),(493,37),(509,42),(519,47),(528,52),(538,57),(546,62),
         (556,67),(564,72),(570,77),(575,82),(585,94),(589,84),(595,81),
         (589,81),(594,66),(616,57),(616,52),(650,53),(668,68),(673,73),
         (670,82),(687,98),(683,104),(696,104),(714,107),(730,113),
         (736,117),(743,128),(751,145),(756,157),(759,210),
         (760,240),(763,278),(775,350),(779,359)]
    cv.fillPoly(body,[np.int32(left[::-1]+top)+np.int32([680,0])],255)
    # The plate contains the recorded optical edge. Avoid blurring it twice.
    body=cv.dilate(body,cv.getStructuringElement(cv.MORPH_ELLIPSE,(7,7)))
    body=cv.GaussianBlur(body.astype('float32')/255,(13,13),1.62)
    if s!=1:body=cv.resize(body,(w,h),interpolation=cv.INTER_AREA)
    with np.load('cards/claire10.npz') as tr:
        motion=tr['offset'].astype('float32')/128
        anchors=tr['x']
    return late[:h],early[:h],body,motion,anchors



def clean_claire(im,plates,tm):
    late,early,body,motion,anchors=plates
    s=im.shape[1]/1920.
    x0,xc,x1,h=[round(i*s) for i in (703,1040,1481,294)]
    n=x1-x0
    k=int(np.clip(round((tm-139.042)*60),0,len(motion)-1))
    y,x=np.ogrid[:h,x0:x1]
    X=x.astype('float32')/s
    Y=y.astype('float32')/s
    def ease(v):
        t=np.clip(v,0.,1.).astype('float32')
        return t*t*(3-2*t)
    # Interpolate in image space rather than smoothing across output frames.
    # Repeated frames get exactly the same solution.
    interp=CubicSpline(anchors,motion[k],axis=1,bc_type='clamped')
    q=interp((X-704)[0]).astype('float32')
    ribbon=ease((X-1217)/61)*ease((1440-X)/67)
    u=ease((Y-59)/184)
    v=np.clip((Y-57)/213,-.13,1.15)
    w=u+(v-u)*ribbon
    dx=(q[0,:,0]+w*(q[1,:,0]-q[0,:,0]))*s
    dy=(q[0,:,1]+w*(q[1,:,1]-q[0,:,1]))*s
    mx=x.astype('float32')-dx
    my=y.astype('float32')-dy
    fg=cv.remap(late,mx,my,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
    # The extreme edges move separately from the brow. Meet the original
    # outline precisely where it is visible just outside the dialogue box.
    def shift(x,y,x2,y2,right=False):
        x,y,x2,y2=[round(z*s) for z in (x,y,x2,y2)]
        def edge(pic):
            m=(pic[:,:,0]>175)&(pic[:,:,1]>144)&(pic[:,:,2]>74)
            if right:m=m[:,::-1]
            return np.argmax(m,axis=1).astype('float32'),np.any(m,axis=1)
        u,ok=edge(im[y:y2,x:x2])
        v,other=edge(fg[y:y2,x-x0:x2-x0])
        d=(u-v)[ok&other]*(-1 if right else 1)
        if not len(d):return 0.
        med=np.median(d)
        return np.clip(np.mean(d[np.abs(d-med)<max(1.6,3.5*s)]),-24*s,24*s)
    dl=shift(753,225,903,255)
    dr1=shift(1386,123,1475,152,True)
    dr2=shift(1386,166,1475,218,True)

    grad=dr1+(dr2-dr1)*ease((Y-128)/67)
    mx-=dl*ease((Y-50)/150)*ease((909-X)/68)
    mx-=grad*ease((Y-49)/66)*ease((X-1380)/52)
    fg=cv.remap(late,mx,my,cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    alpha=cv.remap(body,mx,my,cv.INTER_LINEAR)[:,:,None]
    # Independent subpixel wall tracks. The camera creeps left, and the nearer
    # and farther rocks have slightly different motion. The early shot exposes
    # the wall behind the ponytail; the late shot exposes the opposite wall.
    u=tm-139
    def side(src,x,w,tx,ty):
        M=np.float32([[1,0,tx*s-x],[0,1,ty*s]])
        return cv.warpAffine(src,M,(w,h),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
    l=side(late,x0,xc-x0,46.59-1.546*u-.42552*u*u,-15.15+.6262*u+.11967*u*u)
    r=side(early,xc,x1-xc,.02-1.356*u-.52349*u*u,-.13+.32731*u+.17223*u*u)
    bg=np.concatenate([l,r],axis=1)
    # Feather only outside the original user interface.
    low=221+38*ease((X-1082)/41)*ease((1189-X)/39)+7*ease((X-1311)/23)*ease((1408-X)/20)
    right=1469.-34*ease((Y-114)/50)
    weight=ease((X-716)/48)*ease((right-X)/(9+30*ease((152-Y)/52)))*ease((low+21-Y)/21)
    live=im[:h,x0:x1]
    patch=bg+(fg.astype('float32')-bg)*alpha
    live[:]=np.rint(live+(patch-live)*weight[:,:,None]).clip(0,255).astype('uint8')
