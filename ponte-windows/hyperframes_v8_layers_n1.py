"""N1 V8: short local human segmentation test; original preserved."""
import argparse,json,subprocess,time,os
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument("video",type=Path);a=p.parse_args()
 home=Path.home()/"Downloads"/"N1_HYPERFRAMES"
 cli=home/"node_modules"/".bin"/"hyperframes.cmd"
 if not cli.is_file():raise SystemExit("HyperFrames local ausente")
 folder=home/"N1_V8_PREVIEWS"
 candidates=sorted(folder.glob("*/subject.webm"),key=lambda p:p.stat().st_mtime,reverse=True)
 if not candidates:raise SystemExit("Nenhum recorte anterior encontrado")
 subject=candidates[0];project=subject.parent
 print("Reutilizando recorte:",subject,flush=True)
 info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(subject)],text=True))
 stream=next(s for s in info["streams"] if s["codec_type"]=="video")
 codec=stream.get("codec_name")
 decoder={"vp9":"libvpx-vp9","vp8":"libvpx"}.get(codec)
 args=["ffmpeg","-nostdin","-v","error"]
 if decoder:args+=["-c:v",decoder]
 args+=["-i",str(subject),"-vf","format=rgba,alphaextract,scale=135:240","-frames:v","120","-f","rawvideo","-pix_fmt","gray","pipe:1"]
 raw=subprocess.check_output(args)
 if not raw or min(raw)>=250 or max(raw)<=5:raise ValueError("Canal alpha sem transparencia util; recorte precisa revisao")
 print("Transparencia detectada:",min(raw),max(raw),flush=True)
 doc="""<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:#08101f;font-family:Arial,sans-serif}#main{position:relative;width:540px;height:960px;overflow:hidden;background:radial-gradient(circle at 50% 25%,#29446d,#08101f 65%)}.headline{position:absolute;top:210px;width:100%;text-align:center;font-size:112px;font-weight:900;color:#ffe15b;line-height:.85}.subject{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}.tag{position:absolute;bottom:95px;left:30px;color:white;font-size:25px;font-weight:bold}</style></head><body><div id="main" data-composition-id="main" data-width="540" data-height="960" data-duration="4"><div id="text" class="clip headline" data-start="0" data-duration="4" data-track-index="0">N1<br>STUDIO</div><video id="subject" class="clip subject" data-start="0" data-duration="4" data-track-index="1" src="subject.webm" muted playsinline></video><div id="tag" class="clip tag" data-start="0" data-duration="4" data-track-index="2">TESTE DE PROFUNDIDADE</div></div></body></html>"""
 (project/"index.html").write_text(doc,encoding="utf-8")
 subprocess.run([str(cli),"render","-o","N1_V8_LAYERS_FIX.mp4"],cwd=project,check=True)
 output=project/"N1_V8_LAYERS_FIX.mp4"
 subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(output),"-f","null","-"],check=True)
 print("PREVIA:",output,flush=True)
if __name__=="__main__":main()
