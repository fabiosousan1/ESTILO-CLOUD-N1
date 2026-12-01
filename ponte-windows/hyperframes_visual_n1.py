"""Visual-first local renderer: dynamic illustration backgrounds and alpha presenter."""
import argparse,html,json,subprocess,time,shutil,math
from pathlib import Path
from remaker_pro_n1 import reference_style
from pixabay_n1 import asset
def run(args,**kw):return subprocess.run(args,check=True,**kw)
def duration(p):return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=nw=1:nk=1",str(p)],text=True))
def alpha_ok(p):
 info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(p)],text=True))
 codec=next(x["codec_name"] for x in info["streams"] if x["codec_type"]=="video")
 cmd=["ffmpeg","-v","error"]
 if codec in ("vp8","vp9"):cmd+=["-c:v",{"vp8":"libvpx","vp9":"libvpx-vp9"}[codec]]
 raw=subprocess.check_output(cmd+["-i",str(p),"-vf","format=rgba,alphaextract,scale=90:160","-frames:v","30","-f","rawvideo","-pix_fmt","gray","pipe:1"])
 return bool(raw) and min(raw)<245 and max(raw)>10
def art(kind):
 shapes={
 "ai":'<g stroke="#ae8bff" stroke-width="7" fill="none"><circle r="180"/><circle r="125" stroke-dasharray="15 18"/><path d="M-155 -90L155 90M-155 90L155 -90M0 -180V180"/></g><rect x="-74" y="-74" width="148" height="148" rx="30" fill="#151a39" stroke="#e4d7ff" stroke-width="5"/><g fill="#e4d7ff"><circle cx="-38" cy="-20" r="12"/><circle cx="38" cy="-20" r="12"/><path d="M-40 24Q0 60 40 24" fill="none" stroke="#e4d7ff" stroke-width="8"/></g>',
 "social":'<rect x="-115" y="-205" width="230" height="410" rx="36" fill="#101522" stroke="#aab8da" stroke-width="8"/><rect x="-94" y="-155" width="188" height="110" rx="14" fill="#8057cf"/><circle cx="-67" cy="-10" r="19" fill="#eee"/><path d="M-32 -10H68M-32 10H40" stroke="#ddd" stroke-width="8"/><rect x="-94" y="42" width="188" height="95" rx="12" fill="#253959"/><path d="M-73 165H72" stroke="#d4b8ff" stroke-width="8"/>',
 "engagement":'<g fill="#222d48" stroke="#a9b6db" stroke-width="5"><path d="M-190 -95H-10Q10 -95 10 -75V45Q10 65 -10 65H-95L-145 110V65H-190Q-210 65 -210 45V-75Q-210 -95 -190 -95Z"/><path d="M45 -35H185Q205 -35 205 -15V100Q205 120 185 120H150L110 155V120H45Q25 120 25 100V-15Q25 -35 45 -35Z"/></g><g fill="#ef799d"><circle cx="-145" cy="-15" r="10"/><circle cx="-100" cy="-15" r="10"/><circle cx="-55" cy="-15" r="10"/></g><path d="M65 40H165" stroke="#ef799d" stroke-width="10" stroke-linecap="round"/>',
 "prompt":'<rect x="-220" y="-150" width="440" height="300" rx="28" fill="#121c30" stroke="#7284a7" stroke-width="5"/><g fill="#c3a5ff"><circle cx="-180" cy="-110" r="9"/><circle cx="-150" cy="-110" r="9"/><circle cx="-120" cy="-110" r="9"/></g><rect x="-170" y="-55" width="280" height="48" rx="18" fill="#394561"/><rect x="-110" y="20" width="280" height="48" rx="18" fill="#7254a7"/><path d="M-165 105H165" stroke="#b8c8ed" stroke-width="8" stroke-linecap="round"/>',
 "search":'<circle cx="-45" cy="-45" r="115" fill="#283c57" stroke="#bcdaff" stroke-width="18"/><path d="M40 40L175 175" stroke="#bcdaff" stroke-width="40" stroke-linecap="round"/><path d="M-100 -45H10M-45 -100V10" stroke="#a6f0dc" stroke-width="12"/>',
 "growth":'<path d="M-180 150V-150M-180 150H190" stroke="#afbedc" stroke-width="7" fill="none"/><g fill="#546caa"><rect x="-130" y="65" width="65" height="85" rx="8"/><rect x="-40" y="10" width="65" height="140" rx="8"/><rect x="50" y="-50" width="65" height="200" rx="8"/></g><path d="M-145 50L-45 -10L45 -80L155 -150M95 -150H155V-90" stroke="#a5f3b5" stroke-width="14" fill="none" stroke-linecap="round"/>',
 "script":'<rect x="-135" y="-175" width="270" height="350" rx="18" fill="#e2e8f4"/><path d="M-85 -100H85M-85 -55H85M-85 -10H50M-85 35H85M-85 80H25" stroke="#43547a" stroke-width="12" stroke-linecap="round"/><path d="M40 125L170 -5" stroke="#b48bff" stroke-width="32" stroke-linecap="round"/>',
 "solution":'<circle r="150" fill="#203d47" stroke="#a5f3b5" stroke-width="10"/><path d="M-75 0L-20 55L85 -65" stroke="#a5f3b5" stroke-width="28" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
 }
 return '<svg viewBox="-260 -260 520 520" xmlns="http://www.w3.org/2000/svg">'+shapes[kind]+'</svg>'
def choose(text):
 s=text.casefold()
 for k,terms in [("engagement",("coment","compartilh","curtid","ninguém")),("prompt",("chatgpt","chat de","chat gpt","prompt","pedido")),("search",("dúvida","duvida","dificuldade","investig","público","publico")),("growth",("cresce","crescer","seguidores","resultado")),("script",("roteiro","gravar","conteúdo","conteudo")),("solution",("solução","solucao","resolver","aplicar","ajudar")),("social",("instagram","reels","post")),("ai",("inteligência","inteligencia","artificial"," ia "))]:
  if any(t in s for t in terms):return k
 return None
def main():
 p=argparse.ArgumentParser();p.add_argument("video",type=Path);p.add_argument("transcript",type=Path);p.add_argument("--reference",required=True,type=Path);p.add_argument("--no-depth",action="store_true");a=p.parse_args()
 home=Path.home()/"Downloads"/"N1_HYPERFRAMES";cli=home/"node_modules"/".bin"/"hyperframes.cmd"
 if not cli.is_file():raise SystemExit("HyperFrames local ausente")
 if not (home/"node_modules"/"gsap"/"dist"/"gsap.min.js").is_file():raise SystemExit("GSAP local ausente")
 project=home/"N1_PRO_PROJETOS"/("VISUAL_"+str(time.time_ns()));project.mkdir(parents=True)
 src=a.video.resolve();d=duration(src);style=reference_style(a.reference.resolve())
 source=project/"source.mp4"
 run(["ffmpeg","-nostdin","-n","-i",str(src),"-vf","scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1","-c:v","libx264","-threads","2","-preset","fast","-c:a","aac",str(source)])
 segments=json.loads(a.transcript.read_text(encoding="utf-8-sig"))
 scenes=[];last=0
 for s in segments:
  kind=choose(str(s.get("texto","")))
  start=max(last,0,float(s["inicio"]));end=min(d,float(s["fim"]),start+4)
  if kind and end-start>=1.2:
   scenes.append({"kind":kind,"start":start,"end":end});last=end+.15
 clips=[];entries=[]
 for n,sc in enumerate(scenes):
  st,en,kind=sc["start"],sc["end"],sc["kind"];length=en-st
  subject=None
  if not a.no_depth:
   sample=project/f"sample{n}.mp4";candidate=project/f"subject{n}.webm"
   try:
    print(f"Recortando cena {n+1}/{len(scenes)} ({length:.1f}s)",flush=True)
    run(["ffmpeg","-nostdin","-n","-ss",str(st),"-i",str(src),"-t",str(length),"-vf","fps=12,scale=360:640:force_original_aspect_ratio=decrease,pad=360:640:(ow-iw)/2:(oh-ih)/2,setsar=1","-an","-c:v","libx264","-threads","2","-preset","fast",str(sample)])
    run([str(cli),"remove-background",str(sample),"-o",str(candidate)],cwd=project)
    if alpha_ok(candidate):subject=candidate
   except Exception as ex:print("Recorte indisponivel; cena em tela cheia:",ex,flush=True)
  sc["recorte"]=bool(subject)
  ident=f"scene{n}"
  visual=art(kind)
  try:
   meta=asset(kind)
   if meta:
    photo=project/f"pixabay{n}.jpg";shutil.copy2(meta["file"],photo)
    visual=f'<img class="stock" src="{photo.name}">'
    sc["pixabay"]=meta
    print("Pixabay:",meta["query"],meta["source"],flush=True)
  except Exception as ex:print("Pixabay indisponivel; usando ilustracao local:",type(ex).__name__,flush=True)
  clips.append(f'<div id="{ident}" class="clip scene" data-start="{st:.3f}" data-duration="{length:.3f}" data-track-index="1"><div class="orb"></div><div class="art">{visual}</div></div>')
  if subject:clips.append(f'<video id="person{n}" class="clip person" data-start="{st:.3f}" data-duration="{length:.3f}" data-track-index="2" src="{subject.name}" muted playsinline></video>')
  entries.append({"id":ident,"start":st,"end":en})
 words=[w for s in segments for w in s.get("palavras",[]) if w.get("inicio") is not None and w.get("fim") is not None and str(w.get("texto","")).strip()]
 for i in range(0,len(words),3):
  g=words[i:i+3];st=max(0,float(g[0]["inicio"]));en=min(d,float(g[-1]["fim"]))
  if en<=st:continue
  text=" ".join(html.escape(str(w["texto"]).strip()) for w in g)
  clips.append(f'<div id="cap{i}" class="clip caption" data-start="{st:.3f}" data-duration="{en-st:.3f}" data-track-index="3">{text}</div>')
 doc="""<!doctype html><html><head><meta charset="utf-8"><style>*{box-sizing:border-box}body{margin:0;background:#101322;font-family:Arial,sans-serif}#main{position:relative;width:1080px;height:1920px;overflow:hidden}video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}.scene{position:absolute;inset:0;z-index:1;background:radial-gradient(ellipse at 25% 30%,#45306b,BASE 65%);overflow:hidden;perspective:1200px}.orb{position:absolute;width:900px;height:900px;left:90px;top:180px;border-radius:50%;border:3px solid #bc9cff35;box-shadow:0 0 160px #9354ff44,inset 0 0 100px #458add33}.art{position:absolute;left:100px;top:160px;width:880px;height:880px;filter:drop-shadow(0 20px 35px #0008)}.stock{width:100%;height:100%;object-fit:cover;border-radius:40px;box-shadow:0 25px 80px #0008}.person{z-index:2;transform:scale(.78);transform-origin:center bottom;filter:drop-shadow(0 0 14px #b68fff44)}.caption{z-index:5;position:absolute;left:60px;right:60px;bottom:230px;text-align:center;color:white;font-weight:900;font-size:76px;line-height:1.05;text-shadow:0 5px 12px #000;-webkit-text-stroke:1px #171717;overflow-wrap:anywhere}</style></head><body><div id="main" data-composition-id="main" data-width="1080" data-height="1920" data-duration="DURATION"><video id="presenter" class="clip" data-start="0" data-duration="DURATION" data-track-index="0" src="source.mp4" playsinline></video>CLIPS</div><script src="gsap.min.js"></script><script>const scenes=ENTRIES;const tl=gsap.timeline({paused:true});const clock={t:0};tl.to(clock,{t:DURATION,duration:DURATION,ease:"none"},0);for(const [i,s] of scenes.entries()){const e=document.getElementById(s.id),art=e.querySelector(".art"),orb=e.querySelector(".orb"),len=s.end-s.start,enter=Math.min(.42,len*.25),exit=Math.min(.23,len*.15);const side=i%2===0?1:-1;tl.fromTo(art,{x:side*115,y:45,rotationY:side*25,scale:.78,opacity:0},{x:0,y:0,rotationY:0,scale:1,opacity:1,duration:enter,ease:"power3.out",immediateRender:false},s.start);tl.to(art,{y:-25,rotationY:-side*8,scale:1.08,duration:Math.max(.01,len-enter-exit),ease:"sine.inOut"},s.start+enter);tl.to(art,{opacity:0,x:-side*50,duration:exit,ease:"power2.in"},s.end-exit);tl.fromTo(orb,{scale:.85,opacity:.45},{scale:1.16,opacity:.95,duration:len,ease:"sine.inOut",immediateRender:false},s.start);}for(const el of document.querySelectorAll(".caption")){const start=Number(el.dataset.start),len=Number(el.dataset.duration);tl.fromTo(el,{scale:.92,y:14},{scale:1,y:0,duration:Math.min(.16,len*.4),ease:"power2.out",immediateRender:false},start);}window.__timelines=window.__timelines||{};window.__timelines.main=tl;</script></body></html>"""
 doc=doc.replace("BASE","#"+style["fundo"]).replace("DURATION",str(d)).replace("CLIPS","".join(clips)).replace("ENTRIES",json.dumps(entries))
 gsap=home/"node_modules"/"gsap"/"dist"/"gsap.min.js"
 if not gsap.is_file():raise SystemExit("GSAP local ausente. Instale gsap na pasta N1_HYPERFRAMES.")
 shutil.copy2(gsap,project/"gsap.min.js")
 (project/"index.html").write_text(doc,encoding="utf-8");(project/"direcao.json").write_text(json.dumps(scenes,ensure_ascii=False,indent=2),encoding="utf-8")
 run([str(cli),"render","-o","N1_VISUAL_RENDER.mp4"],cwd=project)
 out=project/"N1_VISUAL_RENDER.mp4";info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(out)],text=True))
 v=next(s for s in info["streams"] if s["codec_type"]=="video")
 if (v["width"],v["height"])!=(1080,1920) or abs(float(info["format"]["duration"])-d)>.5 or not any(s["codec_type"]=="audio" for s in info["streams"]):raise ValueError("Validacao tecnica falhou")
 print("VIDEO VALIDADO:",out,flush=True)
if __name__=="__main__":main()
