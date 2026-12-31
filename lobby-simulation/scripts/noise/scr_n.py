# reception screens (Kazakh UI) + brochures
from PIL import Image,ImageDraw,ImageFont
import random
FD='/home/user/work/fonts/x_expo-google-fonts-'
def f(sz,w='400Regular'): return ImageFont.truetype(f'{FD}inter-0.4.3.tgz/package/{w}/Inter_{w}.ttf',sz)
B='600SemiBold'; M='500Medium'
def screen(name,seed,detail=False):
    r=random.Random(seed); W,H=1920,1080; im=Image.new('RGB',(W,H),(236,239,243)); d=ImageDraw.Draw(im)
    d.rectangle([0,0,W,76],fill=(31,45,61)); d.text((32,20),'Қонақ үй жүйесі',font=f(30,B),fill=(240,244,248)); d.text((W-300,22),'00:30   Ресепшн',font=f(26,M),fill=(200,210,222))
    d.rectangle([0,76,270,H],fill=(247,248,250)); d.line([(270,76),(270,H)],fill=(214,219,226),width=2)
    for i,t in enumerate(['Келушілер','Бөлмелер','Тазалау','Қонақтар','Төлемдер','Есептер']):
        y=112+i*62
        if i==(0 if detail else 1): d.rounded_rectangle([14,y-12,256,y+42],8,fill=(222,231,242))
        d.text((36,y),t,font=f(25,M),fill=(45,62,84))
    if detail:
        d.text((320,112),'Асхат Серіков',font=f(44,B),fill=(28,38,52)); d.text((320,172),'Брондау № 48412',font=f(26),fill=(100,112,128))
        for i,(a,b) in enumerate([('Бөлме түрі','Отбасылық'),('Қонақ саны','3'),('Кету уақыты','06:00'),('Төлем','Төленген'),('Бөлме','308')]):
            y=240+i*84; d.rounded_rectangle([320,y,1080,y+68],8,fill='white',outline=(220,225,232),width=2); d.text((346,y+18),a,font=f(26),fill=(110,120,134)); d.text((720,y+18),b,font=f(27,M),fill=(28,38,52))
        d.rounded_rectangle([1140,240,1860,560],12,fill=(255,246,226),outline=(233,196,120),width=2); d.text((1176,272),'Шу туралы шағым',font=f(38,B),fill=(150,92,10)); d.text((1176,340),'Бірінші рет: 23:05',font=f(28),fill=(120,84,30)); d.text((1176,386),'Екінші рет: 00:02',font=f(28),fill=(120,84,30)); d.rounded_rectangle([1176,460,1500,524],8,fill=(196,128,24)); d.text((1208,474),'Толығырақ',font=f(28,B),fill='white')
    else:
        X=[320,520,900,1120,1480]; 
        for x,t in zip(X,['Бөлме','Түрі','Түн','Қонақ','Күйі']): d.text((x,108),t,font=f(25,B),fill=(84,98,116))
        st=[('Дайын',(46,125,82),(222,242,230)),('Тазалануда',(166,104,12),(253,240,214)),('Бос емес',(92,104,120),(229,233,239))]; nm=['А. Омаров','Д. Ким','С. Ахметова','Б. Нұрлан','—','Л. Петрова','Е. Сапар']
        for i in range(14):
            y=160+i*62; d.rectangle([300,y-10,1890,y+48],fill=(255,255,255) if i%2 else (249,250,252)); s=st[2] if i in(7,8) else r.choice([st[0],st[2],st[2]])
            for x,t in zip(X,[str(301+i),r.choice(['Стандарт','Стандарт','Люкс','Екі орындық']),str(r.randint(1,5)),r.choice(nm)]): d.text((x,y),t,font=f(26),fill=(40,50,64))
            tw=d.textlength(s[0],font=f(24,M)); d.rounded_rectangle([1480,y-4,1480+tw+36,y+40],20,fill=s[2]); d.text((1498,y+3),s[0],font=f(24,M),fill=s[1])
    im.save(name)
screen('scrA_n.png',5); screen('scrB_n.png',8,True)
