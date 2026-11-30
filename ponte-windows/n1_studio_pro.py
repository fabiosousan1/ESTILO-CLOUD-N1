"""N1 Studio Pro: single local pipeline; no paid API."""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
BASE=Path(__file__).resolve().parent
HF=Path.home()/"Downloads"/"N1_HYPERFRAMES"
DATA=Path.home()/"Downloads"/"N1_STUDIO_LOCAL"
def pixels(p):
 return subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(p),"-t","3","-vf","fps=1,scale=54:96:force_original_aspect_ratio=decrease,pad=54:96:(ow-iw)/2:(oh-ih)/2","-an","-f","rawvideo","-pix_fmt","rgb24","pipe:1"])
def alpha_ok(p):
 try:
  info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(p)],text=True))
  codec=next(s["codec_name"] for s in info["streams"] if s["codec_type"]=="video")
  cmd=["ffmpeg","-nostdin","-v","error"]
  if codec in ("vp8","vp9"):cmd+=["-c:v",{"vp8":"libvpx","vp9":"libvpx-vp9"}[codec]]
  raw=subprocess.check_output(cmd+["-i",str(p),"-vf","format=rgba,alphaextract,scale=135:240","-frames:v","30","-f","rawvideo","-pix_fmt","gray","pipe:1"])
  return bool(raw) and min(raw)<245 and max(raw)>10
 except Exception:return False
def main():
 p=argparse.ArgumentParser();p.add_argument("video",type=Path);p.add_argument("reference",type=Path);p.add_argument("--transcript",type=Path);p.add_argument("--no-depth",action="store_true");a=p.parse_args()
 src,ref=a.video.resolve(),a.reference.resolve()
 if not src.is_file() or not ref.is_file() or src==ref:raise ValueError("Selecione dois videos diferentes")
 if shutil.disk_usage(DATA).free<3*1024**3:raise ValueError("Libere pelo menos 3 GB")
 cli=HF/"node_modules"/".bin"/"hyperframes.cmd"
 if not cli.is_file():raise ValueError("HyperFrames ausente")
 folder=DATA/"Transcricoes";folder.mkdir(parents=True,exist_ok=True)
 tr=a.transcript.resolve() if a.transcript else None
 if tr is None:
  print("1/4 Transcricao local",flush=True)
  subprocess.run([sys.executable,"-u",str(BASE/"transcrever_central_n1.py"),str(src),str(DATA)],check=True)
  tr=max((x for x in folder.glob("*.json") if x.name.startswith(src.stem+"_")),key=lambda x:x.stat().st_mtime)
 else:print("1/4 Transcricao confirmada pelo usuario",flush=True)
 print("2/4 Preparacao das camadas",flush=True)
 subject=None
 if not a.no_depth:
  x=pixels(src)
  for f in sorted((HF/"N1_V8_PREVIEWS").glob("*/subject.webm"),key=lambda p:p.stat().st_mtime,reverse=True):
   try:
    y=pixels(f.parent/"source.mp4")
    if x and len(x)==len(y) and sum(abs(i-j) for i,j in zip(x,y))/len(x)<=9 and alpha_ok(f):subject=f;break
   except Exception:continue
  if subject is None:
   try:
    d=HF/"N1_V8_PREVIEWS"/str(time.time_ns());d.mkdir(parents=True)
    sample=d/"source.mp4";candidate=d/"subject.webm"
    subprocess.run(["ffmpeg","-nostdin","-n","-i",str(src),"-t","4","-vf","scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2,setsar=1","-an","-c:v","libx264","-threads","2","-preset","fast",str(sample)],check=True)
    subprocess.run([str(cli),"remove-background",str(sample),"-o",str(candidate)],cwd=d,check=True,env={**os.environ,"HYPERFRAMES_NO_TELEMETRY":"1","DO_NOT_TRACK":"1"})
    if alpha_ok(candidate):subject=candidate
   except Exception as e:print("Camadas indisponiveis; continuando sem recorte:",e,flush=True)
 print("Camadas:",str(subject) if subject else "sem recorte",flush=True)
 print("3/4 Direcao por referencia e renderizacao",flush=True)
 args=[sys.executable,"-u",str(BASE/"hyperframes_pro_n1.py"),str(src),str(tr)]
 if subject:args.append(str(subject))
 args+=["--reference",str(ref)]
 subprocess.run(args,check=True)
 print("4/4 Validacao tecnica concluida pelo motor",flush=True)
if __name__=="__main__":main()
