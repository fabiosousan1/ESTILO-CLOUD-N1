"""N1 V8: short local human segmentation test; original preserved."""
import argparse,json,subprocess,time,os
from pathlib import Path
def main():
 p=argparse.ArgumentParser();p.add_argument("video",type=Path);a=p.parse_args()
 home=Path.home()/"Downloads"/"N1_HYPERFRAMES"
 cli=home/"node_modules"/".bin"/"hyperframes.cmd"
 if not cli.is_file():raise SystemExit("HyperFrames local ausente")
 project=home/"N1_V8_PREVIEWS"/str(time.time_ns());project.mkdir(parents=True)
 source=project/"source.mp4"; subject=project/"subject.webm"
 print("Preparando amostra de 4 segundos...",flush=True)
 subprocess.run(["ffmpeg","-nostdin","-n","-i",str(a.video.resolve()),"-t","4","-vf","scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2,setsar=1","-an","-c:v","libx264","-threads","2","-preset","fast",str(source)],check=True)
 print("Verificando recurso de recorte local...",flush=True)
 subprocess.run([str(cli),"remove-background","--help"],cwd=project,check=True)
 print("Segmentando. Primeira execucao pode baixar modelo gratuito.",flush=True)
 subprocess.run([str(cli),"remove-background",str(source),"-o",str(subject)],cwd=project,check=True,env={**os.environ,"HYPERFRAMES_NO_TELEMETRY":"1","DO_NOT_TRACK":"1"})
 info=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",str(subject)],text=True))
 stream=next(s for s in info["streams"] if s["codec_type"]=="video")
 if str(stream.get("tags",{}).get("alpha_mode","0"))!="1" and "a" not in str(stream.get("pix_fmt","")).replace("yuv",""):raise ValueError("Saida nao confirmou canal alpha")
 doc="""<!doctype html><html><head><meta charset="utf-8"><style>body{margin:0;background:#08101f;font-family:Arial,sans-serif}#main{position:relative;width:540px;height:960px;overflow:hidden;background:radial-gradient(circle at 50% 25%,#29446d,#08101f 65%)}.headline{position:absolute;top:210px;width:100%;text-align:center;font-size:112px;font-weight:900;color:#ffe15b;line-height:.85}.subject{position:absolute;inset:0;width:100%;height:100%;object-fit:contain}.tag{position:absolute;bottom:95px;left:30px;color:white;font-size:25px;font-weight:bold}</style></head><body><div id="main" data-composition-id="main" data-width="540" data-height="960" data-duration="4"><div id="text" class="clip headline" data-start="0" data-duration="4" data-track-index="0">N1<br>STUDIO</div><video id="subject" class="clip subject" data-start="0" data-duration="4" data-track-index="1" src="subject.webm" muted playsinline></video><div id="tag" class="clip tag" data-start="0" data-duration="4" data-track-index="2">TESTE DE PROFUNDIDADE</div></div></body></html>"""
 (project/"index.html").write_text(doc,encoding="utf-8")
 subprocess.run([str(cli),"render","-o","N1_V8_LAYERS.mp4"],cwd=project,check=True)
 output=project/"N1_V8_LAYERS.mp4"
 subprocess.run(["ffmpeg","-nostdin","-v","error","-xerror","-i",str(output),"-f","null","-"],check=True)
 print("PREVIA:",output,flush=True)
if __name__=="__main__":main()
