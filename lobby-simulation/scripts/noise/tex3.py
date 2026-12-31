# tga -> smaller png/jpg for the characters
import glob,os
from PIL import Image
R='/home/user/microsoft/microsoft-rocketbox/Assets/Avatars/'
O='/home/user/work/rend/chars/'
for c in ['Male_Adult_09','Business_Male_06','Male_Adult_20']:
    d=glob.glob(R+'*/'+c)[0]; os.makedirs(O+c,exist_ok=True)
    os.system(f'cp {d}/Export/{c}_facial.fbx {O}{c}/m.fbx')
    for t in glob.glob(d+'/Textures/*.tga'):
        im=Image.open(t); b=os.path.basename(t)[:-4]; part='_'.join(b.split('_')[1:])
        im.save(O+c+'/'+part+'.png'); print(c,part,im.size,im.mode)
