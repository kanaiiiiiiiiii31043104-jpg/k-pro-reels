import json,sys,subprocess,os
os.chdir(os.path.dirname(os.path.abspath(sys.argv[1]))); ep=json.load(open("ep.json"))
subprocess.run(["node","/home/claude/ngok/mont.js","ep.json"],check=True)
r=lambda *a: subprocess.run(["ffmpeg","-nostdin","-y","-loglevel","error",*a],check=True)
segs=[]
for i,s in enumerate(ep["segs"]):
    r("-ss",str(s["ss"]),"-t",str(s["dur"]),"-i",s["clip"],"-i",f"seg_{i}.png","-filter_complex",
      "[0:v]scale=1080:1920:flags=lanczos,fps=30,format=yuv420p[v];[v][1:v]overlay=0:0[o]","-map","[o]","-map","0:a",
      "-c:v","libx264","-preset","veryfast","-crf","19","-c:a","aac","-ar","44100","-ac","2","-af",f"volume={s.get('vol',1.0)}",f"s{i}.mp4")
    segs.append(f"s{i}.mp4")
cs=str(ep.get("card_sec",3.5))
r("-loop","1","-t",cs,"-i","card.png","-f","lavfi","-t",cs,"-i","anullsrc=r=44100:cl=stereo","-vf","fps=30,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","19","-c:a","aac","card.mp4")
segs.append("card.mp4")
open("list.txt","w").write("".join(f"file '{s}'\n" for s in segs))
r("-f","concat","-safe","0","-i","list.txt","-c","copy","joined.mp4")
dur=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0","joined.mp4"]))
subprocess.run(["python3","/home/claude/reel4/bgm.py","bgm.wav",str(dur),"0","88"],check=True,stdout=subprocess.DEVNULL)
r("-i","joined.mp4","-i","bgm.wav","-filter_complex","[0:a]volume=1.0[a0];[1:a]volume=0.14[a1];[a0][a1]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]",
  "-map","0:v","-map","[a]","-c:v","copy","-c:a","aac","-b:a","160k","-movflags","+faststart",ep["out"])
r("-i",ep["out"],"-vf","fps=1/1.6,scale=150:-1,tile=10x2","-frames:v","1","c.jpg")
print(ep["out"],round(dur,1))
