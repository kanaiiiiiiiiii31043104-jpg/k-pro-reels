import cv2,numpy as np
B=cv2.imread('base.png')
x0,y0,x1,y1=296,788,446,930
box=B[y0:y1,x0:x1].copy()
hsv=cv2.cvtColor(box,cv2.COLOR_BGR2HSV)
b,g,r=[box[...,i].astype(int) for i in range(3)]
white=(hsv[...,2]>205)&(hsv[...,1]<45)
red=(r>140)&(r-g>45)
dark=hsv[...,2]<120
mm=(red|dark)&~white
mm=mm.astype(np.uint8)*255
# keep the largest component (mouth)
n,lab,st,_=cv2.connectedComponentsWithStats(mm)
k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); mm=((lab==k)*255).astype(np.uint8)
mm=cv2.morphologyEx(mm,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
cnts,_=cv2.findContours(mm,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE); fill=np.zeros_like(mm); cv2.drawContours(fill,cnts,-1,255,-1)
mm=cv2.dilate(fill,np.ones((13,13),np.uint8))
must=cv2.dilate(white.astype(np.uint8)*255,np.ones((7,7),np.uint8))
skin=B[948,370].astype(np.float32)
closed=box.copy().astype(np.float32)
m=(cv2.GaussianBlur(mm,(7,7),0)/255.0)[...,None]
closed=closed*(1-m)+skin*m
# small closed-mouth line
ys,xs=np.nonzero(fill); cx=int(xs.mean()); top=int(ys.min())
cl=closed.astype(np.uint8)
cv2.ellipse(cl,(cx,top+22),(26,7),0,10,170,(40,40,70),3,cv2.LINE_AA)
closed=cl.astype(np.float32)
mustm=(cv2.GaussianBlur(must,(3,3),0)/255.0)[...,None]
np.savez('mouth.npz',box=box,mm=mm,mustm=mustm,closed=closed,top=top)
def state(o):
    out=closed.copy()
    h=box.shape[0]; hh=max(1,int(round((h-top)*o)))
    if o>0.05:
        seg=box[top:].astype(np.float32); sm=(cv2.GaussianBlur(mm,(5,5),0)[top:]/255.0)
        seg=cv2.resize(seg,(seg.shape[1],hh)); sm=cv2.resize(sm,(sm.shape[1],hh))[...,None]
        out[top:top+hh]=out[top:top+hh]*(1-sm)+seg*sm
    out=out*(1-mustm)+box.astype(np.float32)*mustm
    return out.astype(np.uint8)
if __name__=='__main__':
    row=np.hstack([cv2.resize(state(o),None,fx=2,fy=2) for o in (0,0.5,1)])
    cv2.imwrite('states.png',row)
