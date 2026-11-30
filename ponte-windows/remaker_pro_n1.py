"""REMAKER N1 beta: reference-guided local FFmpeg composition."""
import argparse, json, math, subprocess, tempfile, os, re, shutil
from pathlib import Path
import cv2
import numpy as np

def probe(p):
 r=subprocess.run(["ffprobe","-v","error","-show_format","-show_streams","-of","json",str(p)],capture_output=True,text=True,check=True)
 return json.loads(r.stdout)

def reference_style(p):
 cap=cv2.VideoCapture(str(p))
 fps=cap.get(cv2.CAP_PROP_FPS)
 count=cap.get(cv2.CAP_PROP_FRAME_COUNT)
 if fps<=0 or count<=0: raise ValueError("Referencia ilegivel")
 duration=count/fps
 colors=[]; changes=[]; prev=None
 for t in np.arange(0,duration,max(.5,duration/240)):
  cap.set(cv2.CAP_PROP_POS_MSEC,float(t)*1000)
  ok,frame=cap.read()
  if not ok: continue
  a=cv2.resize(frame,(80,80))
  colors.append(a[:24].reshape(-1,3))
  if prev is not None and np.mean(cv2.absdiff(a,prev))>36: changes.append(float(t))
  prev=a
 cap.release()
 if not colors: raise ValueError("Referencia sem quadros")
 pixels=np.concatenate(colors)
 dark=pixels[np.mean(pixels,axis=1)<95]
 bgr=np.median(dark if len(dark)>100 else pixels,axis=0)
 rgb=tuple(int(v) for v in bgr[::-1])
 bg=tuple(min(48,max(12,x)) for x in rgb)
 gaps=np.diff(changes)
 rhythm=float(np.clip(np.median(gaps) if len(gaps) else 4.5,3.5,6))
 return {"fundo":"%02X%02X%02X"%bg,"ritmo":rhythm,"mudancas_candidatas":len(changes),"duracao":duration}

def stamp(t):
 n=max(0,round(t*100)); h,n=divmod(n,360000); m,n=divmod(n,6000); s,c=divmod(n,100)
 return f"{h}:{m:02}:{s:02}.{c:02}"

def safe(s): return str(s).replace("\\"," ").replace("{","(").replace("}",")").replace("\n"," ")

def ass_color(rgb): return rgb[4:6]+rgb[2:4]+rgb[:2]

def event(layer,start,end,text):
 return f"Dialogue: {layer},{stamp(start)},{stamp(end)},Default,,0,0,0,,{text}"

def rectangle(x,y,w,h,color):
 return r"{\an7\pos("+str(x)+","+str(y)+r")\bord0\shad0\c&H"+color+r"&\p1}m 0 0 l "+str(w)+" 0 "+str(w)+" "+str(h)+" 0 "+str(h)

def main():
 p=argparse.ArgumentParser();p.add_argument("video",type=Path);p.add_argument("reference",type=Path);p.add_argument("transcript",type=Path);p.add_argument("output",type=Path);a=p.parse_args()
 src,ref,tr,out=[v.resolve() for v in (a.video,a.reference,a.transcript,a.output)]
 if out.exists() or src==out or ref==out: raise ValueError("Saida ja existe")
 d=probe(src); duration=float(d["format"]["duration"])
 if not any(s["codec_type"]=="audio" for s in d["streams"]): raise ValueError("Video sem audio")
 print("Analisando referencia...",flush=True)
 style=reference_style(ref); print(json.dumps(style),flush=True)
 segments=json.loads(tr.read_text(encoding="utf-8-sig"))
 words=[w for s in segments for w in s.get("palavras",[]) if w.get("inicio") is not None and w.get("fim") is not None and str(w.get("texto","")).strip()]
 if not words: raise ValueError("Transcricao sem palavras sincronizadas")
 # Segment-based panels; source audio is not cut or rewritten.
 panels=[]
 step=style["ritmo"]
 t=step
 while t<duration-6:
  end=min(t+step,duration-5)
  if end-t>1.5: panels.append((t,end))
  t+=2*step
 enable="+".join(f"between(t,{s:.3f},{e:.3f})" for s,e in panels) or "0"
 bg=style["fundo"]
 events=[]
 for s,e in panels:
  matching=[w["texto"].strip() for w in words if s<=float(w["inicio"])<e]
  phrase=" ".join(matching[:9]).strip()
  if not phrase: continue
  lines=[]; line=""
  for word in phrase.split():
   if len(line+" "+word)>24 and line: lines.append(line);line=word
   else: line=(line+" "+word).strip()
  if line: lines.append(line)
  events.append(event(0,s,e,rectangle(0,0,1080,615,ass_color(bg))))
  events.append(event(1,s,e,rectangle(70,105,940,405,"FFFFFF")))
  events.append(event(2,s,e,r"{\an7\pos(105,150)\fs36\bord0\shad0\c&H333333&}PONTO-CHAVE"))
  events.append(event(2,s,e,r"{\an7\pos(105,220)\fs57\bord0\shad0\c&H171717&\fad(140,120)}"+r"\N".join(safe(x) for x in lines[:3])))
  events.append(event(2,s,e,rectangle(105,450,210,12,"35D9FF")))
 for i in range(0,len(words),3):
  g=words[i:i+3];s=max(0,float(g[0]["inicio"]));e=min(duration,float(g[-1]["fim"]))
  if e<=s: continue
  text=" ".join(safe(w["texto"]).strip() for w in g)
  size=min(90,max(44,int(1500/max(1,len(text)))))
  events.append(event(3,s,e,r"{\an2\pos(540,1660)\fs"+str(size)+r"\fscx95\fscy95\t(0,110,\fscx100\fscy100)}"+text))
 header="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,70,&H00FFFFFF,&H00FFFFFF,&H00171717,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,75,75,120,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
 out.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp:
  Path(tmp,"n1.ass").write_text(header+"\n".join(events),encoding="utf-8")
  # Fit the complete original frame; no automatic face crop.
  graph=f"[0:v]fps=30,split=2[a][b];[a]scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x{bg},setsar=1[full];[b]scale=1080:1304:force_original_aspect_ratio=decrease,pad=1080:1304:(ow-iw)/2:(oh-ih)/2:color=0x{bg},setsar=1[small];[full][small]overlay=0:616:enable='{enable}'[v];[v]ass=n1.ass[vout]"
  target=out.with_name(out.stem+".partial.mp4")
  if target.exists(): raise ValueError("Saida parcial anterior existe")
  print("Renderizando composicao local...",flush=True)
  subprocess.run(["ffmpeg","-nostdin","-n","-hide_banner","-stats_period","3","-i",str(src),"-filter_complex_threads","2","-filter_complex",graph,"-map","[vout]","-map","0:a:0","-c:v","libx264","-threads","2","-preset","fast","-crf","21","-c:a","aac","-b:a","160k","-movflags","+faststart",str(target)],cwd=tmp,check=True)
  v=probe(target); actual=float(v["format"]["duration"])
  stream=next(s for s in v["streams"] if s["codec_type"]=="video")
  if abs(actual-duration)>.5 or (stream["width"],stream["height"])!=(1080,1920): raise ValueError("Validacao de duracao/resolucao falhou")
  subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(target),"-f","null","-"],check=True)
  os.replace(target,out)
 report={"referencia":style,"paineis":panels,"duracao":actual,"motor":"FFmpeg + ASS","limitacoes":["sem 3D real","sem B-roll","analise visual heuristica","sem revisao facial automatica"]}
 out.with_suffix(".json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
 print("CONCLUIDO:",out,flush=True)
if __name__=="__main__": main()
