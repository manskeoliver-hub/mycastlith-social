import sys
sys.path.insert(0,'.')
from brand import *
import reel5
from reel5 import phone
from PIL import Image, ImageDraw
W,H=1080,1350
img=velvet(W,H,seed=21,dark=0.4,spot=True).convert('RGB')
frame(img,inset=40)
spaced(img,"JETZT IM APP STORE",sans(30,700),110,color=GOLD,tracking=9)
text_block(img,"Endlich auch fürs iPhone.",serif(66,800),top=160,maxw=980,gold=True)
ph=phone('./shots/profil.jpg')
sc=0.62; ph=ph.resize((int(ph.size[0]*sc),int(ph.size[1]*sc)))
paste_shadowed(img,ph,((W-ph.size[0])//2,275))
text_block(img,"Über 2.200 Theaterabende – schon eingetragen von unseren Fans.",serif_i(40,500),top=275+ph.size[1]+40,maxw=860,color=CREAM)
pill(img,"APP STORE  ·  GOOGLE PLAY",1250,f=sans(36,800))
img.save('MyCastLith_Post_Launch_iPhone.jpg',quality=93)
print(ph.size)
