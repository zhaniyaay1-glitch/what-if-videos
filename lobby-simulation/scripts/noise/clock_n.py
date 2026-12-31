import random,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import glob
# clock face 21:30
s=1024; im=Image.new('RGB',(s,s),(244,241,234)); d=ImageDraw.Draw(im); c=s/2
for i in range(60):
    a=math.radians(i*6); r0=.44*s if i%5 else .39*s; d.line([(c+math.sin(a)*r0,c-math.cos(a)*r0),(c+math.sin(a)*.47*s,c-math.cos(a)*.47*s)],fill=(30,30,34),width=6 if i%5 else 16)
def hand(deg,l,w): a=math.radians(deg); d.line([(c-math.sin(a)*60,c+math.cos(a)*60),(c+math.sin(a)*l,c-math.cos(a)*l)],fill=(24,24,28),width=w)
hand(15,.25*s,26); hand(180,.37*s,16); d.ellipse([c-26,c-26,c+26,c+26],fill=(24,24,28)); im.save('clock_n.png')
