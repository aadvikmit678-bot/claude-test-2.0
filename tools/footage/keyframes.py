"""Keyframe sheets of a video without decoding every frame: cheap for 4K files. One thread, labelled 8x6 sheets.
usage: python3 -I keyframes.py VIDEO OUTPREFIX [min_gap_s]      writes OUTPREFIX_01.jpg ...; a keyframe time is exact"""
import re, subprocess, sys

import cv2
import numpy as np

v, pre = sys.argv[1], sys.argv[2]; gap = float(sys.argv[3]) if len(sys.argv) > 3 else 0; TW, TH, C, R = 256, 144, 8, 6
p=subprocess.run(['ffmpeg','-v','info','-threads','1','-skip_frame','nokey','-i',v,'-vf','scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2,showinfo'%(TW,TH,TW,TH),'-fps_mode','passthrough','-an','-pix_fmt','bgr24','-f','rawvideo','-'],capture_output=True)
T=[float(m) for m in re.findall(r'pts_time:([\d.]+)',p.stderr.decode())]; F=np.frombuffer(p.stdout,np.uint8).reshape(-1,TH,TW,3); n=min(len(T),len(F)); keep=[]
for i in range(n):
    if not keep or T[i]-T[keep[-1]]>=gap: keep.append(i)
for s in range(0,len(keep),C*R):
    tiles=[cv2.putText(cv2.copyMakeBorder(F[i].copy(),16,0,0,0,cv2.BORDER_CONSTANT,value=(255,255,255)),'%d:%04.1f'%(T[i]//60,T[i]%60),(2,12),0,.4,(0,0,0),1) for i in keep[s:s+C*R]]; tiles+=[np.full((TH+16,TW,3),255,np.uint8)]*(-len(tiles)%C)
    cv2.imwrite('%s_%02d.jpg'%(pre,s//(C*R)+1),np.vstack([np.hstack(tiles[k:k+C]) for k in range(0,len(tiles),C)]),[1,80])
print(pre,n,'keyframes,',len(keep),'shown')
