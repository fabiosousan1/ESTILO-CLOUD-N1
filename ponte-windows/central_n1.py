"""Central N1: painel local, sem API paga. Python 3.12 + Tk."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
import subprocess, sys, shutil, os, time, json, threading, queue
HOME=Path.home()
BASE=Path(__file__).resolve().parent
HF=HOME/"Downloads"/"N1_HYPERFRAMES"
DATA=HOME/"Downloads"/"N1_STUDIO_LOCAL"
DATA.mkdir(parents=True,exist_ok=True)
LOG=DATA/"logs"; LOG.mkdir(exist_ok=True)
OUT=DATA/"Prontos"; OUT.mkdir(exist_ok=True)
CREATE=getattr(subprocess,"CREATE_NO_WINDOW",0)
events=queue.Queue()
positions={}

jobs={}
root=tk.Tk(); root.title("N1 STUDIO | Central de producao"); root.geometry("1050x700")
root.configure(bg="#171717")
style=ttk.Style(); style.theme_use("clam")
style.configure("TButton",padding=9)
video=tk.StringVar(); reference=tk.StringVar(); status=tk.StringVar(value="Pronto para diagnostico")
def pick(var):
 f=filedialog.askopenfilename(filetypes=[("Video","*.mp4 *.mov *.mkv *.webm"),("Todos","*.*")])
 if f: var.set(f)
def open_folder(p):
 os.startfile(str(p))
def log_line(s):
 console.configure(state="normal"); console.insert("end",s+"\n"); console.see("end"); console.configure(state="disabled")
def launch(name,args,cwd=BASE,heavy=False):
 if name in jobs: return messagebox.showinfo("N1","Servico ja iniciado.")
 if heavy and any(v[2] for v in jobs.values()): return messagebox.showwarning("N1","Aguarde a tarefa pesada atual.")
 try:
  f=(LOG/(name+"-"+str(time.time_ns())+".log")).open("w",encoding="utf-8")
  p=subprocess.Popen(args,cwd=str(cwd),stdout=f,stderr=subprocess.STDOUT,stdin=subprocess.DEVNULL,creationflags=CREATE,env={**os.environ,"PYTHONUTF8":"1","PYTHONIOENCODING":"utf-8"})
  positions[name]=0
  jobs[name]=(p,f,heavy,Path(f.name)); status.set(name+" em execucao"); log_line(name+" iniciado. Log: "+f.name)
 except Exception as e: messagebox.showerror("N1",str(e))
def tick():
 for name,(p,f,heavy,path) in list(jobs.items()):
  try:
   with path.open("r",encoding="utf-8",errors="replace") as reader:
    reader.seek(positions.get(name,0))
    chunk=reader.read()
    positions[name]=reader.tell()
   if chunk: log_line(chunk.rstrip())
  except OSError: pass
  rc=p.poll()
  if rc is not None:
   f.close(); del jobs[name]; log_line(name+" terminou: codigo "+str(rc)); status.set(name+(" concluido" if rc==0 else " falhou"))
   positions.pop(name,None)
 while not events.empty(): log_line(events.get())
 active.set("Ativos: "+(", ".join(jobs) or "nenhum"))
 root.after(1000,tick)
def diagnose():
 def work():
  events.put("Espaco livre Downloads: %.1f GB"%(shutil.disk_usage(DATA).free/1024**3))
  for x in ("ffmpeg","ffprobe","node","npx","gh","codex"):
   events.put(x+": "+str(shutil.which(x) or "nao localizado"))
  for m in ("faster_whisper","cv2","fontTools"):
   import importlib.util
   events.put(m+": "+("OK" if importlib.util.find_spec(m) else "ausente"))
  for x in ("editor_n1_v14.py","autopilot_n1.py","retorno_n1.py","ponte_codex_n1.py","remaker_pro_n1.py","hyperframes_preview_n1.py"):
   events.put(x+": "+("OK" if (BASE/x).is_file() else "ausente"))
  events.put("HyperFrames: "+("pasta encontrada" if HF.is_dir() else "ausente"))
 threading.Thread(target=work,daemon=True).start()
def edit():
 src=Path(video.get())
 if not src.is_file(): return messagebox.showwarning("N1","Selecione o video bruto.")
 if reference.get(): return messagebox.showwarning("N1","Motor V14 ainda nao aplica referencia. Limpe o campo para testar a edicao basica.")
 if shutil.disk_usage(DATA).free<3*1024**3: return messagebox.showwarning("N1","Libere pelo menos 3 GB antes do teste.")
 engine=BASE/"editor_n1_v14.py"
 if not engine.is_file(): return messagebox.showerror("N1","Motor V14 ausente. Execute na pasta ponte-windows do projeto.")
 target=OUT/(src.stem+"_"+str(time.time_ns())+".mp4")
 launch("Edicao V14",[sys.executable,"-u",str(engine),str(src),str(target)],heavy=True)
def remaker():
 src=Path(video.get())
 ref=Path(reference.get())
 if not src.is_file() or not ref.is_file(): return messagebox.showwarning("N1","Selecione o video bruto e a referencia.")
 if src.resolve()==ref.resolve(): return messagebox.showwarning("N1","Escolha arquivos diferentes.")
 if shutil.disk_usage(DATA).free<3*1024**3: return messagebox.showwarning("N1","Libere pelo menos 3 GB.")
 engine=BASE/"remaker_pro_n1.py"
 if not engine.is_file(): return messagebox.showerror("N1","Motor REMAKER ausente.")
 folder=DATA/"Transcricoes"
 candidates=sorted(folder.glob("*.json"),key=lambda p:p.stat().st_mtime,reverse=True)
 candidates=[p for p in candidates if p.name.startswith(src.stem+"_")]
 if candidates and messagebox.askyesno("N1","Usar a transcricao salva deste video? Confira se corresponde ao mesmo arquivo."):
  tr=candidates[0]
 else:
  f=filedialog.askopenfilename(initialdir=str(folder if folder.exists() else DATA),title="Selecione a transcricao JSON deste video",filetypes=[("JSON","*.json")])
  if not f: return
  tr=Path(f)
 target=OUT/(src.stem+"_REMAKER_"+str(time.time_ns())+".mp4")
 launch("REMAKER beta",[sys.executable,"-u",str(engine),str(src),str(ref),str(tr),str(target)],heavy=True)
def hyperframes_preview():
 src=Path(video.get())
 if not src.is_file(): return messagebox.showwarning("N1","Selecione o video bruto.")
 if shutil.disk_usage(DATA).free<3*1024**3: return messagebox.showwarning("N1","Libere pelo menos 3 GB.")
 engine=BASE/"hyperframes_preview_n1.py"
 if not engine.is_file(): return messagebox.showerror("N1","Modulo HyperFrames ausente.")
 if not (HF/"node_modules"/".bin"/"hyperframes.cmd").is_file(): return messagebox.showerror("N1","CLI HyperFrames local ausente.")
 folder=DATA/"Transcricoes"
 candidates=sorted((p for p in folder.glob("*.json") if p.name.startswith(src.stem+"_")),key=lambda p:p.stat().st_mtime,reverse=True)
 if candidates and messagebox.askyesno("N1","Usar a transcricao salva deste mesmo video?"):
  tr=candidates[0]
 else:
  f=filedialog.askopenfilename(initialdir=str(folder if folder.exists() else DATA),title="Selecione a transcricao JSON deste video",filetypes=[("JSON","*.json")])
  if not f: return
  tr=Path(f)
 launch("HyperFrames V4",[sys.executable,"-u",str(engine),str(src),str(tr)],heavy=True)
def hyperframes_v5():
 src=Path(video.get())
 if not src.is_file(): return messagebox.showwarning("N1","Selecione o video bruto.")
 if shutil.disk_usage(DATA).free<3*1024**3: return messagebox.showwarning("N1","Libere pelo menos 3 GB.")
 engine=BASE/"hyperframes_v5_n1.py"
 if not engine.is_file(): return messagebox.showerror("N1","Modulo HyperFrames ausente.")
 if not (HF/"node_modules"/".bin"/"hyperframes.cmd").is_file(): return messagebox.showerror("N1","CLI HyperFrames local ausente.")
 folder=DATA/"Transcricoes"
 candidates=sorted((p for p in folder.glob("*.json") if p.name.startswith(src.stem+"_")),key=lambda p:p.stat().st_mtime,reverse=True)
 if candidates and messagebox.askyesno("N1","Usar a transcricao salva deste mesmo video?"):
  tr=candidates[0]
 else:
  f=filedialog.askopenfilename(initialdir=str(folder if folder.exists() else DATA),title="Selecione a transcricao JSON deste video",filetypes=[("JSON","*.json")])
  if not f: return
  tr=Path(f)
 launch("HyperFrames V5",[sys.executable,"-u",str(engine),str(src),str(tr)],heavy=True)
def hyperframes_v6():
 src=Path(video.get())
 if not src.is_file(): return messagebox.showwarning("N1","Selecione o video bruto.")
 if shutil.disk_usage(DATA).free<3*1024**3: return messagebox.showwarning("N1","Libere pelo menos 3 GB.")
 engine=BASE/"hyperframes_v6_n1.py"
 if not engine.is_file(): return messagebox.showerror("N1","Modulo HyperFrames ausente.")
 if not (HF/"node_modules"/".bin"/"hyperframes.cmd").is_file(): return messagebox.showerror("N1","CLI HyperFrames local ausente.")
 folder=DATA/"Transcricoes"
 candidates=sorted((p for p in folder.glob("*.json") if p.name.startswith(src.stem+"_")),key=lambda p:p.stat().st_mtime,reverse=True)
 if candidates and messagebox.askyesno("N1","Usar a transcricao salva deste mesmo video?"):
  tr=candidates[0]
 else:
  f=filedialog.askopenfilename(initialdir=str(folder if folder.exists() else DATA),title="Selecione a transcricao JSON deste video",filetypes=[("JSON","*.json")])
  if not f: return
  tr=Path(f)
 launch("HyperFrames V6",[sys.executable,"-u",str(engine),str(src),str(tr)],heavy=True)
def hyperframes_v7():
 src=Path(video.get())
 if not src.is_file(): return messagebox.showwarning("N1","Selecione o video bruto.")
 if shutil.disk_usage(DATA).free<3*1024**3: return messagebox.showwarning("N1","Libere pelo menos 3 GB.")
 engine=BASE/"hyperframes_v7_n1.py"
 if not engine.is_file(): return messagebox.showerror("N1","Modulo HyperFrames ausente.")
 if not (HF/"node_modules"/".bin"/"hyperframes.cmd").is_file(): return messagebox.showerror("N1","CLI HyperFrames local ausente.")
 folder=DATA/"Transcricoes"
 candidates=sorted((p for p in folder.glob("*.json") if p.name.startswith(src.stem+"_")),key=lambda p:p.stat().st_mtime,reverse=True)
 if candidates and messagebox.askyesno("N1","Usar a transcricao salva deste mesmo video?"):
  tr=candidates[0]
 else:
  f=filedialog.askopenfilename(initialdir=str(folder if folder.exists() else DATA),title="Selecione a transcricao JSON deste video",filetypes=[("JSON","*.json")])
  if not f: return
  tr=Path(f)
 launch("HyperFrames V7",[sys.executable,"-u",str(engine),str(src),str(tr)],heavy=True)
def hyperframes_v9():
 src=Path(video.get())
 if not src.is_file(): return messagebox.showwarning("N1","Selecione o video bruto.")
 if shutil.disk_usage(DATA).free<3*1024**3: return messagebox.showwarning("N1","Libere pelo menos 3 GB.")
 engine=BASE/"hyperframes_v9_n1.py"
 if not engine.is_file(): return messagebox.showerror("N1","Modulo HyperFrames ausente.")
 if not (HF/"node_modules"/".bin"/"hyperframes.cmd").is_file(): return messagebox.showerror("N1","CLI HyperFrames local ausente.")
 folder=DATA/"Transcricoes"
 candidates=sorted((p for p in folder.glob("*.json") if p.name.startswith(src.stem+"_")),key=lambda p:p.stat().st_mtime,reverse=True)
 if candidates and messagebox.askyesno("N1","Usar a transcricao salva deste mesmo video?"):
  tr=candidates[0]
 else:
  f=filedialog.askopenfilename(initialdir=str(folder if folder.exists() else DATA),title="Selecione a transcricao JSON deste video",filetypes=[("JSON","*.json")])
  if not f: return
  tr=Path(f)
 cache=HF/"N1_V8_PREVIEWS"
 candidates=sorted(cache.glob("*/subject.webm"),key=lambda p:p.stat().st_mtime,reverse=True)
 if not candidates: return messagebox.showwarning("N1","Recorte V8 ausente.")
 if not messagebox.askyesno("N1","Reutilizar o ultimo recorte V8? Use o mesmo video bruto."): return
 launch("HyperFrames V9",[sys.executable,"-u",str(engine),str(src),str(tr),str(candidates[0])],heavy=True)
def open_v9():
 folder=HF/"N1_V9_PREVIEWS"
 if folder.is_dir(): open_folder(folder)
 else: messagebox.showinfo("N1","Gere a previa V9 primeiro.")
def layers_v8():
 src=Path(video.get())
 if not src.is_file(): return messagebox.showwarning("N1","Selecione o video bruto.")
 if shutil.disk_usage(DATA).free<3*1024**3: return messagebox.showwarning("N1","Libere pelo menos 3 GB.")
 engine=BASE/"hyperframes_v8_layers_n1.py"
 if not engine.is_file(): return messagebox.showerror("N1","Modulo Smart Layers ausente.")
 if not (HF/"node_modules"/".bin"/"hyperframes.cmd").is_file(): return messagebox.showerror("N1","CLI HyperFrames local ausente.")
 if not messagebox.askyesno("N1","Testar recorte local de 4 segundos? A primeira execucao pode baixar o modelo gratuito."): return
 launch("Smart Layers V8",[sys.executable,"-u",str(engine),str(src)],heavy=True)
def open_v8():
 folder=HF/"N1_V8_PREVIEWS"
 if folder.is_dir(): open_folder(folder)
 else: messagebox.showinfo("N1","Execute Smart Layers V8 primeiro.")
def open_v7():
 folder=HF/"N1_V7_PREVIEWS"
 if folder.is_dir(): open_folder(folder)
 else: messagebox.showinfo("N1","Gere a previa V7 primeiro.")
def open_v6():
 folder=HF/"N1_V6_PREVIEWS"
 if folder.is_dir(): open_folder(folder)
 else: messagebox.showinfo("N1","Gere a previa V6 primeiro.")
def open_v5():
 folder=HF/"N1_V5_PREVIEWS"
 if folder.is_dir(): open_folder(folder)
 else: messagebox.showinfo("N1","Gere a previa V5 primeiro.")
def open_hf():
 folder=HF/"N1_V4_PREVIEW"
 if folder.is_dir(): open_folder(folder)
 else: messagebox.showinfo("N1","Gere a previa V4 primeiro.")
def transcript():
 src=Path(video.get())
 if not src.is_file(): return messagebox.showwarning("N1","Selecione um video.")
 launch("Transcricao",[sys.executable,"-u",str(BASE/"transcrever_central_n1.py"),str(src),str(DATA)],heavy=True)
def autopilot():
 launch("AUTOPILOT",[sys.executable,"-u",str(BASE/"autopilot_n1.py")],heavy=True)
def stop():
 names=list(jobs)
 if not names: return
 if not messagebox.askyesno("N1","Encerrar os processos iniciados por esta central? Edicoes em andamento podem ficar incompletas."): return
 for name in names:
  p=jobs[name][0]
  if os.name=="nt": subprocess.run(["taskkill","/PID",str(p.pid),"/T","/F"],capture_output=True,creationflags=CREATE)
  else: p.terminate()
def close():
 if jobs:
  messagebox.showwarning("N1","Encerre os servicos pela central antes de fechar.")
 else: root.destroy()
tk.Label(root,text="N1 STUDIO",font=("Segoe UI",28,"bold"),bg="#171717",fg="#B5E66B").pack(anchor="w",padx=22,pady=(18,0))
tk.Label(root,text="Central local V9 | Edicao integrada",bg="#171717",fg="#ddd").pack(anchor="w",padx=24)
panel=ttk.Frame(root,padding=15); panel.pack(fill="x",padx=20,pady=12)
for row,(label,var) in enumerate([("Video bruto",video),("Referencia (cores e ritmo)",reference)]):
 ttk.Label(panel,text=label).grid(row=row,column=0,sticky="w")
 ttk.Entry(panel,textvariable=var).grid(row=row,column=1,sticky="ew",padx=8,pady=5)
 ttk.Button(panel,text="Selecionar",command=lambda v=var:pick(v)).grid(row=row,column=2)
panel.columnconfigure(1,weight=1)
bar=ttk.Frame(root); bar.pack(fill="x",padx=20)
for text,fn in [("Diagnostico",diagnose),("Transcrever",transcript),("REMAKER PRO beta",remaker),("Autopilot",autopilot),("Prontos",lambda:open_folder(OUT)),("Logs",lambda:open_folder(LOG)),("Parar",stop)]:
 ttk.Button(bar,text=text,command=fn).pack(side="left",padx=2)
bar2=ttk.Frame(root); bar2.pack(fill="x",padx=20,pady=5)
ttk.Button(bar2,text="HYPERFRAMES V4 (8s)",command=hyperframes_preview).pack(side="left",padx=2)
ttk.Button(bar2,text="Abrir previa V4",command=open_hf).pack(side="left",padx=2)
ttk.Button(bar2,text="HYPERFRAMES V5 (12s)",command=hyperframes_v5).pack(side="left",padx=2)
ttk.Button(bar2,text="Abrir previa V5",command=open_v5).pack(side="left",padx=2)
bar3=ttk.Frame(root); bar3.pack(fill="x",padx=20,pady=5)
ttk.Button(bar3,text="HYPERFRAMES V6 (42s)",command=hyperframes_v6).pack(side="left",padx=2)
ttk.Button(bar3,text="Abrir previa V6",command=open_v6).pack(side="left",padx=2)
ttk.Button(bar3,text="HYPERFRAMES V7 (70s)",command=hyperframes_v7).pack(side="left",padx=2)
ttk.Button(bar3,text="Abrir previa V7",command=open_v7).pack(side="left",padx=2)
bar4=ttk.Frame(root); bar4.pack(fill="x",padx=20,pady=5)
ttk.Button(bar4,text="SMART LAYERS V8 (4s)",command=layers_v8).pack(side="left",padx=2)
ttk.Button(bar4,text="Abrir previa V8",command=open_v8).pack(side="left",padx=2)
ttk.Button(bar4,text="HYPERFRAMES V9",command=hyperframes_v9).pack(side="left",padx=2)
ttk.Button(bar4,text="Abrir previa V9",command=open_v9).pack(side="left",padx=2)
active=tk.StringVar(value="Ativos: nenhum")
tk.Label(root,textvariable=active,bg="#171717",fg="#B5E66B").pack(anchor="w",padx=22,pady=8)
tk.Label(root,textvariable=status,bg="#171717",fg="white").pack(anchor="w",padx=22)
console=tk.Text(root,bg="#222",fg="#eee",font=("Consolas",10),state="disabled",wrap="word")
console.pack(fill="both",expand=True,padx=20,pady=12)
root.protocol("WM_DELETE_WINDOW",close)
root.after(1000,tick)
root.mainloop()
