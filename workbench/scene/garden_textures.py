"""Make seamless paint swatches for the meadow and trail. Ships with their ready-to-use JPEGs."""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
rng=np.random.default_rng(812);size=512
def layer(grid):
    small=rng.normal(125,41,(grid,grid)).clip(0,255).astype('uint8')
    tile=Image.fromarray(np.tile(small,(3,3))).resize((3*size,3*size),Image.Resampling.BICUBIC)
    return (np.array(tile.crop((size,size,size*2,size*2))).astype(float)-125)/41
out=Path(__file__).parent
for grass in (True,False):
    n=layer(4)*4+layer(17)*3+layer(54)*3+rng.normal(0,5,(size,size))
    base=np.array([103,123,72] if grass else [168,160,138])
    tile=Image.fromarray((base+n[:,:,None]*[1,.94,.69]).clip(0,255).astype('uint8'))
    draw=ImageDraw.Draw(tile)
    for i in range(21000 if grass else 7200):
        x,y=rng.integers(0,size,2);v=rng.normal(0,15)
        col=tuple((base+v).clip(0,255).astype(int));dx=int(rng.integers(-3,4));dy=-int(rng.integers(1,6))
        if grass: draw.line((x,y,x+dx,y+dy),fill=col,width=1)
        else:draw.ellipse((x,y,x+int(rng.integers(1,4)),y+int(rng.integers(1,3))),fill=col)
    tile.save(out/('meadow.jpg' if grass else 'limestone.jpg'),quality=90)
