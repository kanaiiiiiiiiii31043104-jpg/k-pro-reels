# python3 make.py ep.json  -> builds ep["out"]
import json,sys,subprocess,os
ep=json.load(open(sys.argv[1])); D=os.path.dirname(os.path.abspath(sys.argv[1])); os.chdir(D)
subprocess.run(["node","/home/claude/ngok/render.js","ep.json"],check=True)
r=lambda *a: subprocess.run(["ffmpeg","-nostdin","-y","-loglevel","error",*a],check=True)
segs=[]
for k,ov in (("ng","ov_ng.png"),("ok","ov_ok.png")):
    s,e=ep[k+"_cut"]
    r("-ss",str(s),"-t",str(e-s),"-i",ep[k+"_clip"],"-i",ov,"-filter_complex",
      "[0:v]scale=1080:1920:flags=lanczos,fps=30,format=yuv420p[v];[v][1:v]overlay=0:0[o]",
      "-map","[o]","-map","0:a","-c:v","libx264","-preset","veryfast","-crf","19","-c:a","aac","-ar","44100","-ac","2",f"{k}.mp4")
    segs.append(f"{k}.mp4")
r("-loop","1","-t",str(ep.get("card_sec",3.2)),"-i","card.png","-f","lavfi","-t",str(ep.get("card_sec",3.2)),"-i","anullsrc=r=44100:cl=stereo",
  "-vf","fps=30,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","19","-c:a","aac","card.mp4")
segs.append("card.mp4")
open("list.txt","w").write("".join(f"file '{s}'\n" for s in segs))
r("-f","concat","-safe","0","-i","list.txt","-c","copy","joined.mp4")
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","joined.mp4"]))
subprocess.run(["python3","/home/claude/reel4/bgm.py","bgm.wav",str(dur),"0","88"],check=True,stdout=subprocess.DEVNULL)
r("-i","joined.mp4","-i","bgm.wav","-filter_complex","[0:a]volume=1.0[a0];[1:a]volume=0.12[a1];[a0][a1]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]",
  "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",ep["out"])
print(ep["out"],round(dur,1))
