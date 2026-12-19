"""Compile a UTF-8 shot list into subtitles and an optional review cut. Python 3.9+."""
from pathlib import Path
import argparse, csv, math, shutil, subprocess, sys, wave, tempfile

FPS = 30
FIELDS = "start,end,caption,shot,asset,source".split(",")

def read_shots(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rows = csv.DictReader(f)
        if rows.fieldnames != FIELDS:
            raise ValueError("表头须为 " + ",".join(FIELDS))
        data = list(rows)
    if not data:
        raise ValueError("分镜表为空")
    for i, r in enumerate(data, 1):
        if None in r or any(x is None for x in r.values()):
            raise ValueError(f"分镜 {i} 列数错误")
        for key in FIELDS:
            r[key] = r[key].strip()
        for key in ("start", "end"):
            t = float(r[key])
            if not math.isfinite(t) or t < 0:
                raise ValueError(f"分镜 {i} 时间无效")
            r[key] = round(t * FPS)
        if r["end"] <= r["start"] or r["start"] != (data[i-2]["end"] if i > 1 else 0):
            raise ValueError(f"分镜 {i} 必须从上一镜末帧接起，首镜从 0 秒起，时长至少一帧")
        if not r["source"] or not r["shot"]:
            raise ValueError(f"分镜 {i} 缺少素材来源或动作描述")
        if any(c in r["caption"] for c in "\r\n<>") or "-->" in r["caption"]:
            raise ValueError(f"分镜 {i} 字幕须为单行纯文本")
        if len(r["caption"]) > 22 or len(r["caption"])*FPS > (r["end"]-r["start"])*7:
            print(f"复核分镜 {i} 的字幕长度与阅读速度",file=sys.stderr)
    return data

def stamp(frame):
    s,ms = divmod(round(frame*1000/FPS),1000)
    h,s = divmod(s,3600)
    m,s = divmod(s,60)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"

def subtitles(shots):
    lines=[]
    for r in shots:
        if r["caption"]:
            lines.append(f"{len(lines)+1}\n{stamp(r['start'])} --> {stamp(r['end'])}\n{r['caption']}\n\n")
    return "".join(lines)

def asset(root, name):
    p = (root / name).resolve()
    if not p.is_relative_to(root.resolve()) or not p.is_file() or p.suffix.lower() not in (".jpeg",".jpg",".png",".webp",".mp4",".mov",".m4v",".webm"):
        raise ValueError(f"素材缺失、格式不支持或路径越界 {name}")
    return p

def render(a,shots,out):
    ff=shutil.which("ffmpeg")
    if not ff:
        try:
            import imageio_ffmpeg
            ff=imageio_ffmpeg.get_ffmpeg_exe()
        except ImportError:
            raise ValueError("请安装 FFmpeg 或 imageio-ffmpeg") from None
    def run(*args):
        subprocess.run([ff,"-hide_banner","-loglevel","error","-nostdin","-n",*map(str,args)],cwd=out,check=True)
    w,h = (1080,1920) if a.vertical else (1920,1080)
    filters = (f"scale={w}:{h}:force_original_aspect_ratio=decrease:force_divisible_by=2,"
               f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:black,setsar=1,fps={FPS},format=yuv420p")
    paths=[asset(a.csv.parent,r["asset"]) for r in shots]
    total = shots[-1]["end"]/FPS
    if a.mix:
        with wave.open(str(a.mix),"rb") as f:
            if abs(f.getnframes()/f.getframerate()-total)>1/FPS:
                raise ValueError("混音 WAV 与分镜总时长相差超过一帧")
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        tmp=Path(tmp).resolve()
        index=[]
        for i,(r,p) in enumerate(zip(shots,paths)):
            n=r["end"]-r["start"]
            still=p.suffix.lower() in (".jpg",".jpeg",".png",".webp")
            args=["-loop","1","-framerate",FPS] if still else []
            target=tmp/f"s{i:04}.mp4"
            # For short video inputs, freeze the final frame up to the requested duration.
            vf=filters if still else filters+f",tpad=stop_mode=clone:stop={n}"
            run(*args,"-protocol_whitelist","file","-i",p,"-an","-vf",vf,"-frames:v",n,
                "-c:v","libx264","-threads","4","-preset","veryfast","-crf","15",target)
            index.append("file "+target.name+"\n")
        (tmp/"join.txt").write_text("".join(index),encoding="ascii")
        args=["-f","concat","-safe","1","-i",tmp/"join.txt"]
        if a.mix: args+=["-i",a.mix.resolve(),"-map","0:v:0","-map","1:a:0","-c:a","aac","-b:a","192k"]
        if a.burn and subtitles(shots):
            args+=["-vf","subtitles=film.srt:force_style='FontName="+
                ("Microsoft YaHei" if sys.platform=="win32" else "Noto Sans CJK SC")+
                (",FontSize=9,MarginV=38" if a.vertical else ",FontSize=15,MarginV=22")+
                ",Outline=1,Shadow=0'","-c:v","libx264","-threads","4","-crf","17","-preset","veryfast"]
        else: args+=["-c:v","copy"]
        run(*args,"-t",total,"-movflags","+faststart","film.mp4")
        cols=min(5, len(shots))
        if len(shots)>80: cols=8
        for i,r in enumerate(shots):
            run("-ss",(r["start"]+r["end"]-1)/(2*FPS),"-i","film.mp4","-frames:v",1,
                "-vf","scale=216:384" if a.vertical else "scale=384:216",tmp/f"f{i:04}.jpg")
            if not (tmp/f"f{i:04}.jpg").exists():raise ValueError(f"分镜 {i+1} 没有抽到帧")
        for j in range(0,len(shots),80):
            count=min(80,len(shots)-j)
            run("-start_number",j,"-i",tmp/"f%04d.jpg","-frames:v",1,
                "-vf",f"tile={cols}x{math.ceil(count/cols)}:nb_frames={count}:padding=3",
                "-q:v",2,f"review-{1+j//80:02}.jpg")

def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("csv",type=Path)
    cli.add_argument("out",type=Path,help="新建的输出目录")
    cli.add_argument("--render",action="store_true")
    cli.add_argument("--burn",action="store_true",help="将字幕嵌入画面，需要 libass 和中文字体")
    cli.add_argument("--mix",type=Path,help="与时间轴等长的 PCM WAV")
    cli.add_argument("--vertical",action="store_true")
    a=cli.parse_args()
    if (a.burn or a.mix or a.vertical) and not a.render:cli.error("渲染参数需要 --render")
    shots=read_shots(a.csv)
    out=a.out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    (out/"film.srt").write_text(subtitles(shots),encoding="utf-8")
    print(f"{len(shots)} 镜，{shots[-1]['end']/FPS:.3f} 秒，{out}")
    if a.render:render(a,shots,out)

if __name__=="__main__":
    try: main()
    except (ValueError, OSError, wave.Error, csv.Error, subprocess.CalledProcessError, EOFError) as e:
        sys.exit(f"未完成，请检查输入和输出目录。{e}")
