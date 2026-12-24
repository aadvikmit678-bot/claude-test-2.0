"""The finished film against the very clips the board plays, block by block. Run it on every film: a comparison with the parts' own files cannot see that the wrong file was taken (up to v9 the words "Kanye West had it all" were missing that way).
usage: python3 compare.py FILM.mp4 BOARD_DIR SOUND_DIR SHEET.jpg      BOARD_DIR and SOUND_DIR as for assemble.py; SHEET is written only when something differs: film left, board right"""
import json,glob,os,subprocess,sys,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor as T
F,B,SND,OUT=sys.argv[1:5]
C={os.path.basename(f)[:-5]:json.load(open(f)) for f in glob.glob(B+'/projects/kanye-west/clips/*.json')}
STEM={'hated':'clip-hated','back-2002':'clip-back2002','pink-polo':'clip-polo','cold-open':'clip-cold','cold-montage':'clip-montage','cold-beat':'clip-beat','opening':'clip-opening','your-21s':'clip-v6','album':'clip-album','dropout':'clip-dropout','nike':'clip-nike','yeezy':'clip-yeezy','the-350s':'clip-350s','cancel':'clip-cancel','gone':'clip-gone','comeback':'clip-comeback','know':'clip-know','fan':'clip-fan'}
for k in C:
    if k not in STEM: STEM[k]=next((STEM[j] for j in C if j in STEM and C[k]['video'] in [C[j]['video']]+[v['video'] for v in C[j].get('versions',[])]),None)
    assert STEM[k] or C[k].get('off'),k+': no file known for this clip'          # a scene that was dropped stays on the board switched off, without a file here
P={k:os.path.join(SND,'%s-%s.mp4'%(STEM[k],C[k]['ver'])) for k in C if not C[k].get('off')}
def small(p,fps): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-threads','2','-i',p,'-vf','fps=%d,scale=320:180:flags=area,format=gray'%fps,'-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,180,320).astype(np.float32)
jobs={'film':(F,30)}; jobs.update({p:(p,60) for p in set(P.values())})
with T(4) as t: V=dict(zip(jobs,t.map(lambda a:small(*a),jobs.values())))
f=V['film']
def top(t): s=[(c['track'],c['at'],k) for k,c in C.items() if not c.get('off') and c['at']-1e-4<=t<c['at']+c['out']-c['in']-1e-4]; return max(s)[2] if s else None
runs=[]
for n in range(len(f)):
    k=top(n/30)
    if runs and runs[-1][2]==k: runs[-1][1]=n+1
    else: runs.append([n,n+1,k])
bl=lambda d:cv2.boxFilter(d,-1,(24,12))[6:-6,12:-12].max(); rows=[]
for a,b,k in runs:
    if not k: print('BLACK',a,b); continue
    c=C[k]; m=V[P[k]]; best=None
    for o in range(-3,4):
        i=np.clip(np.array([round((c['in']+n/30-c['at'])*60) for n in range(a,b)])+o,0,len(m)-1); d=np.abs(f[a:b]-m[i]); e=d.mean((1,2))
        if best is None or e.mean()<best[0]: best=(e.mean(),o,d,i)
    w=np.array([bl(x) for x in best[2]]); j=int(np.argmax(w)); bad=[a+n for n in range(len(w)) if w[n]>9]; print('%4d-%4d %-9s mean %.2f, worst block %.1f at frame %d; frames with a block that differs: %d %s'%(a,b,k,best[0],w[j],a+j,len(bad),('%d-%d'%(bad[0],bad[-1]) if bad else '')))
    if bad:
        for n in (bad[0],bad[len(bad)//2],bad[-1]): rows.append(np.hstack([f[n],m[best[3][n-a]]]))
if rows: cv2.imwrite(OUT,np.vstack([np.hstack(rows[i:i+3]+[rows[0]*0]*(3-len(rows[i:i+3]))) for i in range(0,len(rows),3)]).astype(np.uint8),[1,88])
