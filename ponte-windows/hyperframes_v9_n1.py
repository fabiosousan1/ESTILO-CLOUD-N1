"""N1 V9: combined local depth opening and contextual edit."""
import argparse, html, json, subprocess, time, shutil
from pathlib import Path

def main():
 p=argparse.ArgumentParser();p.add_argument("video",type=Path);p.add_argument("transcript",type=Path);p.add_argument("subject",type=Path);a=p.parse_args()
 home=Path.home()/"Downloads"/"N1_HYPERFRAMES"
 cli=home/"node_modules"/".bin"/"hyperframes.cmd"
 if not cli.is_file(): raise SystemExit("HyperFrames local ausente")
 project=home/"N1_V9_PREVIEWS"/str(time.time_ns());project.mkdir(parents=True)
 source=project/"source.mp4"
 subject=a.subject.resolve()
 sample=subject.parent/"source.mp4"
 if not subject.is_file() or not sample.is_file():raise ValueError("Recorte ou amostra original ausente")
 def sample_pixels(path):
  return subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(path),"-t","3","-vf","fps=1,scale=54:96:force_original_aspect_ratio=decrease,pad=54:96:(ow-iw)/2:(oh-ih)/2","-an","-f","rawvideo","-pix_fmt","rgb24","pipe:1"])
 x,y=sample_pixels(a.video.resolve()),sample_pixels(sample)
 if not x or len(x)!=len(y) or sum(abs(i-j) for i,j in zip(x,y))/len(x)>9:raise ValueError("Recorte nao corresponde ao inicio do video selecionado")
 shutil.copy2(subject,project/"subject.webm")
 duration=min(70,float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(a.video.resolve())],text=True)))
 subprocess.run(["ffmpeg","-nostdin","-n","-i",str(a.video.resolve()),"-t",str(duration),"-vf","scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,setsar=1","-c:v","libx264","-threads","2","-preset","fast","-c:a","aac",str(source)],check=True)
 segments=json.loads(a.transcript.read_text(encoding="utf-8-sig"))
 words=[w for s in segments for w in s.get("palavras",[]) if w.get("inicio") is not None and w.get("fim") is not None and float(w["inicio"])<duration]
 if not words: raise ValueError("Transcricao sem palavras")
 clips=[];animations=[]
 depth_end=min(4,duration)
 clips.append(f'<div id="depth_bg" class="clip depth-bg" data-start="0" data-duration="{depth_end}" data-track-index="3"><div class="depth-title">IA DO<br>JEITO ERRADO?</div></div>')
 clips.append(f'<video id="depth_subject" class="clip depth-subject" data-start="0" data-duration="{depth_end}" data-track-index="4" src="subject.webm" muted playsinline></video>')
 for i in range(0,len(words),3):
  g=words[i:i+3];start=max(0,float(g[0]["inicio"]));end=min(duration,float(g[-1]["fim"]))
  if end<=start: continue
  tokens=[str(w["texto"]).strip() for w in g]
  label=" ".join(html.escape(t) if k!=len(tokens)-1 else '<em>'+html.escape(t)+'</em>' for k,t in enumerate(tokens))
  size=min(96,max(52,int(1580/max(1,len(" ".join(tokens))))))
  clips.append(f'<div id="cap{i}" class="clip caption" style="font-size:{size}px" data-start="{start:.3f}" data-duration="{end-start:.3f}" data-track-index="5"><div class="ink">{label}</div></div>')
  animations.append({"id":f"cap{i}","start":start,"duration":end-start})
 # Contextual graphics: explicit keyword matching, not an AI semantic model.
 rules=[
 ("phone",("instagram",),'<div class="phone"><div class="notch"></div><small>INSTAGRAM</small><div class="avatar"></div><div class="feed"><b>CONTEÚDO</b><div class="bars"></div></div><div class="metrics">♡ &nbsp; 0 &nbsp; ◇ &nbsp; 0</div></div>'),
 ("prompt",("chatgpt","chat de pt","chat gpt","chat de gpt","chat de"),'<div class="chat"><small>EXEMPLO DE PROMPT</small><b>Crie conteúdo para meu Instagram.</b><span>Sem público definido.<br>Sem objetivo específico.</span></div>'),
 ("strategy",("dificuldades","dúvida","duvida"),'<div class="chat good"><small>PROMPT COM ESTRATÉGIA</small><b>Qual problema meu público precisa resolver?</b><span>Público → dúvida → solução → roteiro</span></div>'),
 ("solution",("resolver um problema","aplicar hoje"),'<div class="chat good"><small>CONTEÚDO ÚTIL</small><b>Uma dúvida real. Uma solução prática.</b><span>Exemplo → aplicação → resultado</span></div>')
 ]
 used=[];last=-10
 for name,keys,markup in rules:
  hit=next((float(s["inicio"]) for s in segments if any(k in str(s.get("texto","")).casefold() for k in keys)),None)
  if hit is None: continue
  start=max(depth_end+.3,hit,last+.4);end=min(duration,start+4.5)
  if end-start<.8:continue
  ident="visual_"+name
  clips.append(f'<div id="{ident}" class="clip visual" data-start="{start:.3f}" data-duration="{end-start:.3f}" data-track-index="1">{markup}</div>')
  animations.append({"id":ident,"start":start,"duration":end-start})
  used.append({"tipo":name,"inicio":start,"fim":end});last=end
 (project/"direcao.json").write_text(json.dumps(used,ensure_ascii=False,indent=2),encoding="utf-8")
 doc="""<!doctype html><html><head><meta charset="utf-8"><style>
 *{box-sizing:border-box}body{margin:0;background:#171717;font-family:Arial,sans-serif}
 #main{position:relative;width:1080px;height:1920px;overflow:hidden}
 video{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}
 .caption{z-index:10;position:absolute;left:70px;right:70px;bottom:230px;text-align:center;color:#fff;font-weight:900;text-shadow:0 4px 12px #000;-webkit-text-stroke:1px #171717}
 .ink{display:inline-block;transform-origin:center bottom}em{color:#ffe15b;font-style:normal}
 .hook{position:absolute;top:90px;left:75px;right:75px;perspective:1000px}
 .panel{background:linear-gradient(120deg,#14243b,#080f20);border:2px solid #ffffff30;border-radius:28px;padding:28px 34px;color:white;box-shadow:0 18px 35px #0008;transform-origin:center}
 small{display:block;color:#ffe15b;font-size:26px;font-weight:bold;letter-spacing:3px;margin-bottom:15px}
 strong{display:block;font-size:68px;line-height:1.05}i{display:block;width:120px;height:8px;background:#ffe15b;margin-top:22px;border-radius:6px}

 .depth-bg{position:absolute;inset:0;z-index:3;background:radial-gradient(circle at 50% 25%,#29446d,#08101f 65%)}
 .depth-title{position:absolute;top:330px;width:100%;text-align:center;color:#ffe15b;font-size:160px;font-weight:900;line-height:.9;letter-spacing:-6px}
 .depth-subject{z-index:4;object-fit:contain}
 .visual{position:absolute;top:0;left:0;width:1080px;height:650px;pointer-events:none;perspective:1400px;display:flex;align-items:center;justify-content:center;background:radial-gradient(ellipse at top,#253b60,#08101f 80%);overflow:hidden}
 .phone{width:460px;height:575px;background:#111a2a;border:12px solid #606d82;border-radius:54px;box-shadow:22px 30px 60px #0009;color:white;padding:25px;transform-style:preserve-3d}
 .notch{width:100px;height:16px;background:black;border-radius:20px;margin:0 auto 22px}
 .avatar{width:55px;height:55px;background:#ffe15b;border-radius:50%;margin:20px 0}
 .feed{height:240px;background:linear-gradient(140deg,#304c7f,#161f37);border-radius:18px;display:grid;place-content:center;font-size:28px}
 .bars{height:65px;background:repeating-linear-gradient(90deg,#ffe15b 0 18px,transparent 18px 30px);margin:18px}
 .metrics{font-size:30px;margin-top:25px;text-align:center}
 .chat{width:940px;background:#0c172b;color:white;border:2px solid #64748b;border-radius:28px;padding:35px;box-shadow:0 25px 65px #0009}
 .chat b{display:block;font-size:57px;line-height:1.1}.chat span{display:block;color:#ffdf60;font-size:34px;margin-top:25px;line-height:1.3}
 .good{border-color:#b5e66b}.good small{color:#b5e66b}
 </style></head><body><div id="main" data-composition-id="main" data-width="1080" data-height="1920" data-duration="DURATION">
 <video id="presenter" class="clip" data-start="0" data-duration="DURATION" data-track-index="0" src="source.mp4" playsinline></video>CLIPS</div>
 <script>
 // Seekable deterministic timeline: no external JS or CDN.
 const entries=ENTRIES;
 function apply(t){
 const v=document.getElementById("presenter");
 const scene=entries.find(a=>a.id.startsWith("visual_")&&t>=a.start&&t<a.start+a.duration);
 const k=scene?Math.max(0,Math.min(1,(t-scene.start)/.22,(scene.start+scene.duration-t)/.22)):0;
 v.style.transformOrigin="center bottom";v.style.transform="scale("+(1-.34*k)+")";
 v.style.background="#08101f";
 for(const a of entries){
 const el=document.getElementById(a.id).firstElementChild;
 const u=Math.max(0,Math.min(1,(t-a.start)/Math.min(.18,a.duration/2)));
 const ease=1-Math.pow(1-u,3);
 const exit=Math.max(0,Math.min(1,(a.start+a.duration-t)/Math.min(.09,a.duration/3)));
 el.style.opacity=String(a.id.startsWith("visual_")?ease*exit:1);
 el.style.transform=a.id.startsWith('visual_')?'translateY('+((1-ease)*-35)+'px) rotateX('+((1-ease)*18)+'deg)':'translateY('+((1-ease)*24)+'px) scale('+(0.87+0.13*ease)+')';
 }}
 window.__timelines=window.__timelines||{};
 let current=0;
 const timeline={seek(t){current=Number(t)||0;apply(current);return this},time(t){if(t===undefined)return current;return this.seek(t)},totalTime(t){return this.time(t)},duration(){return DURATION},totalDuration(){return DURATION},pause(){return this},paused(){return true}};
 window.__timelines.main=timeline;
 apply(0);
 </script></body></html>"""
 doc=doc.replace("DURATION",str(duration)).replace("CLIPS","".join(clips)).replace("ENTRIES",json.dumps(animations))
 (project/"index.html").write_text(doc,encoding="utf-8")
 print("Projeto V9:",project,flush=True)
 print("Abertura em camadas: recorte V8 reutilizado, audio original mantido na faixa principal.",flush=True)
 subprocess.run([str(cli),"render","-o","N1_V9_PREVIEW.mp4"],cwd=project,check=True)
 output=project/"N1_V9_PREVIEW.mp4"
 check=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-show_format","-of","json",str(output)],text=True))
 v=next(s for s in check["streams"] if s["codec_type"]=="video")
 if (v["width"],v["height"])!=(1080,1920) or abs(float(check["format"]["duration"])-duration)>.5 or not any(s["codec_type"]=="audio" for s in check["streams"]):raise ValueError("Validacao tecnica falhou")
 print("PREVIA VALIDADA:",output,flush=True)
if __name__=="__main__":main()
