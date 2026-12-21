"""Verify sheet: first/middle/last frame of every footage/lib clip, labelled. usage: libsheet.py OUTPREFIX [ids...]"""
import glob, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
import numpy as np
pre = sys.argv[1]; ids = sys.argv[2:] or [c["id"] for c in json.load(open("library.json"))["clips"]]
TW, TH, PER_ROW, ROWS = 100, 178, 5, 6
def d(f): return float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f],capture_output=True,text=True).stdout)
def grab(a):
    f, t = a
    r = subprocess.run(["ffmpeg","-v","error","-ss",f"{t:.2f}","-i",f,"-frames:v","1","-vf",f"scale={TW}:{TH}","-pix_fmt","rgb24","-f","rawvideo","-"],capture_output=True).stdout
    return np.frombuffer(r,np.uint8).reshape(TH,TW,3) if len(r)==TW*TH*3 else np.zeros((TH,TW,3),np.uint8)
jobs=[]
for i in ids:
    f=f"footage/lib/{i}.mp4"; du=d(f); jobs.append((i,du,[(f,0.05),(f,du/2),(f,max(0,du-0.1))]))
with ThreadPoolExecutor(6) as ex: frames=[list(ex.map(grab,j[2])) for j in jobs]
CW=3*(TW+2)+8; CH=TH+16; per=PER_ROW*ROWS
for s in range(0,len(jobs),per):
    im=Image.new("RGB",(PER_ROW*CW,ROWS*CH),"white"); dr=ImageDraw.Draw(im)
    for n,(j,fr) in enumerate(zip(jobs[s:s+per],frames[s:s+per])):
        x,y=(n%PER_ROW)*CW,(n//PER_ROW)*CH; dr.text((x+2,y+2),f"{j[0][:26]} {j[1]:.1f}s",fill="black")
        for k,a in enumerate(fr): im.paste(Image.fromarray(a),(x+k*(TW+2),y+16))
    im.save(f"{pre}_{s//per+1}.jpg",quality=82); print(f"{pre}_{s//per+1}.jpg")
