import sys
d,cid,frames,vo,sfxv,title=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],sys.argv[5],sys.argv[6]; D="%.4f"%(int(frames/30*10000)/10000)
open(d+'/index.html','w').write('''<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #000000; }
      #root { position: relative; width: 100%%; height: 100%%; background: #000000; }
      #%(c)s { position: absolute; inset: 0; }
    </style>
  </head>
  <body>
    <!-- %(t)s. 1920x1080, 30 fps. The voice starts at %(v)s s of the full voiceover. -->
    <div id="root" data-composition-id="main" data-start="0" data-duration="%(D)s" data-width="1920" data-height="1080" data-fps="30">
      <div id="%(c)s" data-composition-id="%(c)s" data-composition-src="compositions/%(c)s.html" data-start="0" data-duration="%(D)s" data-track-index="0" data-track-kind="graphics" data-width="1920" data-height="1080"></div>
      <audio id="vo" src="assets/audio/vo.mp3" data-start="0" data-duration="%(D)s" data-media-start="%(v)s" data-track-index="1" data-volume="1"></audio>
      <audio id="sfx" src="assets/audio/sfx-%(c)s.wav" data-start="0" data-duration="%(D)s" data-track-index="2" data-volume="%(s)s"></audio>
    </div>
    <script>
      window.__timelines = window.__timelines || {};
      window.__timelines["main"] = gsap.timeline({ paused: true });
    </script>
  </body>
</html>
'''%dict(c=cid,D=D,v=vo,s=sfxv,t=title))
open(d+'/compositions/%s.html'%cid,'w').write('''<template id="%(c)s-template">
  <div id="root" data-composition-id="%(c)s" data-width="1920" data-height="1080" data-start="0" data-duration="%(D)s">
    <style>
      #root { position: relative; width: 1920px; height: 1080px; background: #000; overflow: hidden; }
      #picture { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; object-fit: cover; }
    </style>
    <!-- the whole picture, type included, baked frame by frame by scripts/build_%(c)s.py -->
    <video id="picture" class="clip" src="assets/video/%(c)s.mp4" muted playsinline data-start="0" data-duration="%(D)s" data-track-index="0"></video>
    <script>
      window.__timelines = window.__timelines || {};
      window.__timelines["%(c)s"] = gsap.timeline({ paused: true });
    </script>
  </div>
</template>
'''%dict(c=cid,D=D))
