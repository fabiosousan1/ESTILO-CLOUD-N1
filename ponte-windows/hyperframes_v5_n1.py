"""N1 V5: local animated preview, 12 seconds, 1080x1920."""
import argparse, html, json, subprocess, time
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument("video",type=Path);p.add_argument("transcript",type=Path);a=p.parse_args()
 home=Path.home()/"Downloads"/"N1_HYPERFRAMES"
 cli=home/"node_modules"/".bin"/"hyperframes.cmd"
 if not cli.is_file(): raise SystemExit("HyperFrames local ausente")
 project=home/"N1_V5_PREVIEWS"/str(time.time_ns());project.mkdir(parents=True)
 source=project/"source.mp4"
 duration=min(12,float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(a.video.resolve())],text=True)))
 subprocess.run(["ffmpeg","-nostdin","-n","-i",str(a.video.resolve()),"-t",str(duration),"-vf","scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1","-c:v","libx264","-threads","2","-preset","fast","-c:a","aac",str(source)],check=True)
 segments=json.loads(a.transcript.read_text(encoding="utf-8-sig"))
 words=[w for s in segments for w in s.get("palavras",[]) if w.get("inicio") is not None and w.get("fim") is not None and float(w["inicio"])<duration]
 if not words: raise ValueError("Transcricao sem palavras")
 clips=[];animations=[]
 for i in range(0,len(words),3):
  g=words[i:i+3];start=max(0,float(g[0]["inicio"]));end=min(duration,float(g[-1]["fim"]))
  if end<=start: continue
  tokens=[str(w["texto"]).strip() for w in g]
  label=" ".join(html.escape(t) if k!=len(tokens)-1 else '<em>'+html.escape(t)+'</em>' for k,t in enumerate(tokens))
  size=min(96,max(52,int(1580/max(1,len(" ".join(tokens))))))
  clips.append(f'<div id="cap{i}" class="clip caption" style="font-size:{size}px" data-start="{start:.3f}" data-duration="{end-start:.3f}" data-track-index="2"><div class="ink">{label}</div></div>')
  animations.append({"id":f"cap{i}","start":start,"duration":end-start})
 # A reusable visual cue, not a semantic inference engine.
 title=html.escape(" ".join(str(w["texto"]).strip() for w in words[:5]))
 hook_start=.25;hook_end=min(3.2,duration)
 if hook_end>hook_start:
  clips.append(f'<div id="hook" class="clip hook" data-start="{hook_start}" data-duration="{hook_end-hook_start}" data-track-index="1"><div class="panel"><small>N1 / IDEIA CENTRAL</small><strong>{title}</strong><i></i></div></div>')
  animations.append({"id":"hook","start":hook_start,"duration":hook_end-hook_start})
 doc="""<!doctype html><html><head><meta charset="utf-8"><style>
 *{box-sizing:border-box}body{margin:0;background:#171717;font-family:Arial,sans-serif}
 #main{position:relative;width:1080px;height:1920px;overflow:hidden}
 video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
 .caption{position:absolute;left:70px;right:70px;bottom:300px;text-align:center;color:#fff;font-weight:900;text-shadow:0 4px 12px #000;-webkit-text-stroke:1px #171717}
 .ink{display:inline-block;transform-origin:center bottom}em{color:#ffe15b;font-style:normal}
 .hook{position:absolute;top:90px;left:75px;right:75px;perspective:1000px}
 .panel{background:linear-gradient(120deg,#14243b,#080f20);border:2px solid #ffffff30;border-radius:28px;padding:28px 34px;color:white;box-shadow:0 18px 35px #0008;transform-origin:center}
 small{display:block;color:#ffe15b;font-size:26px;font-weight:bold;letter-spacing:3px;margin-bottom:15px}
 strong{display:block;font-size:68px;line-height:1.05}i{display:block;width:120px;height:8px;background:#ffe15b;margin-top:22px;border-radius:6px}
 </style></head><body><div id="main" data-composition-id="main" data-width="1080" data-height="1920" data-duration="DURATION">
 <video id="presenter" class="clip" data-start="0" data-duration="DURATION" data-track-index="0" src="source.mp4" playsinline></video>CLIPS</div>
 <script>
 // Seekable deterministic timeline: no external JS or CDN.
 const entries=ENTRIES;
 function apply(t){
 for(const a of entries){
 const el=document.getElementById(a.id).firstElementChild;
 const u=Math.max(0,Math.min(1,(t-a.start)/Math.min(.18,a.duration/2)));
 const ease=1-Math.pow(1-u,3);
 const exit=Math.max(0,Math.min(1,(a.start+a.duration-t)/Math.min(.09,a.duration/3)));
 el.style.opacity=String(ease*exit);
 el.style.transform=a.id==='hook'?'translateY('+((1-ease)*-35)+'px) rotateX('+((1-ease)*18)+'deg)':'translateY('+((1-ease)*24)+'px) scale('+(0.87+0.13*ease)+')';
 }}
 window.__timelines=window.__timelines||{};
 let current=0;
 const timeline={seek(t){current=Number(t)||0;apply(current);return this},time(t){if(t===undefined)return current;return this.seek(t)},totalTime(t){return this.time(t)},duration(){return DURATION},totalDuration(){return DURATION},pause(){return this},paused(){return true}};
 window.__timelines.main=timeline;
 apply(0);
 </script></body></html>"""
 doc=doc.replace("DURATION",str(duration)).replace("CLIPS","".join(clips)).replace("ENTRIES",json.dumps(animations))
 (project/"index.html").write_text(doc,encoding="utf-8")
 print("Projeto V5:",project,flush=True)
 subprocess.run([str(cli),"render","-o","N1_V5_PREVIEW.mp4"],cwd=project,check=True)
 print("PREVIA:",project/"N1_V5_PREVIEW.mp4",flush=True)
if __name__=="__main__":main()
