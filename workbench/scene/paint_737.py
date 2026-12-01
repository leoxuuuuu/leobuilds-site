"""Rebuild the UV paint for the shelf miniature from Leo's supplied paint-kit reference.
Run with a normal Python installation that has Pillow and NumPy. The resulting texture ships with the scene.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

here = Path(__file__).parent
kit = Image.open(here.parent/'public/assets/livery-paint-kit.jpg').convert('RGB').resize((1200,278))
W, H = 4096, 1280
u = np.linspace(0,1,W)
angle = (np.linspace(1,0,H)[:,None]*2-.5)*np.pi
height = np.broadcast_to(np.sin(angle),(H,W))
boundary = np.interp(u,[0,.12,.3,.43,.56,.72,.78,.85,.93,1],
                      [-.18,-.3,-.58,-.33,-.24,-.68,-.61,.68,1.16,1.3])
body = np.full((H,W,3),[233,235,232],dtype='uint8')
body[height<boundary]=[34,84,65]
body[height<boundary-1.25]=[29,45,79]
body[:,u>.912]=[181,153,99]
paint = Image.fromarray(body)
front = Image.new('RGBA',(W,H))
d=ImageDraw.Draw(front)
def pt(x,t):
    return (round(x*W),round((.75-t/(2*np.pi))*H))
def region(x,t,x2,t2):
    return (*pt(x,t2),*pt(x2,t))
def font(size,italic=False):
    names=['timesbi.ttf' if italic else 'timesbd.ttf','DejaVuSerif-Bold.ttf']
    for name in names:
        try:return ImageFont.truetype(name,size)
        except OSError:pass
    return ImageFont.load_default(size=size)
def lettering(text,x,t,width,height,color,italic=False):
    f=font(110,italic);rect=f.getbbox(text)
    im=Image.new('RGBA',(rect[2]-rect[0]+6,rect[3]-rect[1]+6))
    ImageDraw.Draw(im).text((3-rect[0],3-rect[1]),text,font=f,fill=color)
    im=im.resize((round(width*W),round(height*H/(2*np.pi))),Image.Resampling.LANCZOS)
    front.alpha_composite(im,pt(x,t))
def kit_art(rect,mode,x,t,w,h):
    cut=kit.crop(rect);rgb=np.array(cut).astype(float);r,g,b=rgb.transpose(2,0,1)
    if mode=='gold':
        strength=np.clip((np.minimum(r,g)-b-16)/65,0,1)
    else:
        strength=np.maximum(np.clip((b-r-18)/52,0,1),np.clip((r-b-12)/54,0,1))
    cut.putalpha(Image.fromarray((strength*255).astype('uint8')))
    cut=cut.resize((round(w*W),round(h*H/(2*np.pi))),Image.Resampling.LANCZOS)
    front.alpha_composite(cut,pt(x,t))

d.ellipse(region(.466,.27,.71,1.44),fill='#1c2b4b')
kit_art((645,165,695,191),'gold',.54,.87,.091,.30)
kit_art((720,228,758,261),'crest',.707,-.21,.037,.36)
lettering('STRATHCONA-TWEEDSMUIR SCHOOL',.169,.57,.286,.23,'#263a37')
lettering('NIL NISI OPTIMUM',.223,-.24,.148,.15,'#202941',True)
for x in np.linspace(.152,.866,48):
    if min(abs(x-j) for j in (.155,.432,.462,.86))<.013:continue
    r=region(x,.025,x+.0074,.212)
    d.rounded_rectangle(r,6,fill='#9a9fa0',outline='#707779',width=2)
    d.rounded_rectangle((r[0]+2,r[1]+2,r[2]-2,r[3]-2),5,fill='#384851')
    d.line((r[0]+4,r[1]+5,r[2]-4,r[1]+4),fill='#95abb4',width=2)
for x,narrow in ((.135,False),(.428,True),(.455,True),(.869,False)):
    width=.014 if narrow else .020
    low=-.15 if narrow else -.47
    d.rounded_rectangle(region(x,low,x+width,.42),7,outline='#7b8380',width=2)
    d.rounded_rectangle(region(x+.004,.055,x+width-.005,.22),4,fill='#46535b')
    d.line((*pt(x+.006,-.045),*pt(x+.011,-.045)),fill='#6e7470',width=3)
d.rectangle(region(.79,-.09,.804,.025),fill='#edeae4')
for x in (.790,.801):d.rectangle(region(x,-.09,x+.003,.025),fill='#b42a32')
d.ellipse(region(.796,-.065,.799,-.01),fill='#b42a32')
# The reflected side has its own forward-facing titles, like the two sides of the kit.
paint=paint.convert('RGBA')
paint.alpha_composite(front)
other=front.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
for start,end,t1,t2 in [(.169,.455,.34,.57),(.223,.371,-.39,-.24),(.54,.631,.57,.87)]:
    a,b,c,e=region(start,t1,end,t2)
    sub=other.crop((a,H-e,c,H-b)).transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    other.paste(sub,(a,H-e))
paint.alpha_composite(other)
paint.convert('RGB').save(here/'737-fuselage.jpg',quality=96,subsampling=0)

# Recover the outline of the torch directly from Leo's simulator photograph.
from PIL import ImageFilter
flight=Image.open(here.parent/'public/assets/livery-flight.jpg').convert('RGB')
ref=flight.crop((1191,413,1270,501)).resize((276,306),Image.Resampling.BICUBIC)
lum=np.asarray(ref.convert('L')).astype(float)
local=np.asarray(ref.convert('L').filter(ImageFilter.GaussianBlur(13))).astype(float)
mask=Image.new('L',ref.size)
ImageDraw.Draw(mask).polygon([(141,97),(177,108),(201,124),(187,162),(164,192),(112,302),(96,302),(136,193),(125,168),(135,145),(134,123)],fill=255)
cut=Image.fromarray((np.clip((local-lum+3)/22,0,1)*np.asarray(mask)).astype('uint8'))
fin=Image.new('RGB',(768,768),'#b69a65')
fin.paste('#37414c',(270,122,522,624),cut.crop((90,94,205,304)).resize((252,502),Image.Resampling.LANCZOS))
fin.save(here/'737-tail.jpg',quality=95)
