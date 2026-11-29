import sys,json
from pathlib import Path
from faster_whisper import WhisperModel
src=Path(sys.argv[1])
out=Path(sys.argv[2])/"Transcricoes"
out.mkdir(parents=True,exist_ok=True)
print("Carregando Whisper base CPU int8...",flush=True)
m=WhisperModel("base",device="cpu",compute_type="int8",cpu_threads=2)
print("Transcrevendo...",flush=True)
segments,info=m.transcribe(str(src),language="pt",beam_size=1,word_timestamps=True)
data=[]
for s in segments:
 print(f"{s.start:.2f} - {s.end:.2f}: {s.text}",flush=True)
 data.append({"inicio":s.start,"fim":s.end,"texto":s.text,"palavras":[{"inicio":w.start,"fim":w.end,"texto":w.word} for w in (s.words or [])]})
import time
p=out/(src.stem+"_"+str(time.time_ns())+".json")
p.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
print("CONCLUIDO:",p,flush=True)
