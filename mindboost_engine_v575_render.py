import argparse, json, shutil, subprocess, textwrap, os
from pathlib import Path

def run(cmd, limit=300):
    subprocess.run(cmd, check=True, timeout=limit)

def probe(path):
    return json.loads(subprocess.check_output(
        ['ffprobe','-v','error','-show_streams',
         '-show_format','-of','json',str(path)],timeout=20))

def stamp(ms):
    return '%02d:%02d:%02d,%03d' % (
        ms//3600000,ms//60000%60,ms//1000%60,ms%1000)

def wrap(s):
    return textwrap.wrap(s,25,break_long_words=False,
                         break_on_hyphens=False)

def subtitles(words,end):
    from mindboost_smart_subtitles_v2 import subtitles as smart
    return smart(words,end)


def main():
    p=argparse.ArgumentParser()
    p.add_argument('video',type=Path)
    p.add_argument('dossier',type=Path)
    p.add_argument('--words',type=Path)
    args=p.parse_args()
    video=args.video.resolve()
    out=args.dossier.resolve()
    src=probe(video)
    duration=float(src['format']['duration'])
    v=next(s for s in src['streams'] if s['codec_type']=='video')
    a=next(s for s in src['streams'] if s['codec_type']=='audio')
    audio_duration=float(a.get('duration',duration))
    if (not 0<duration<=90
        or (v['width'],v['height'])!=(1080,1920)
        or abs(audio_duration-duration)>0.25):
        raise ValueError('Video source hors format ou duree')
    if shutil.disk_usage(out.parent).free<512*1024**2:
        raise OSError('Disque insuffisant')
    out.mkdir()
    if args.words:
        words=json.loads(args.words.read_text(encoding='utf-8'))
    else:
        from faster_whisper import WhisperModel
        model=WhisperModel(
            'base',device='cpu',compute_type='int8',
            cpu_threads=1,local_files_only=True,
            download_root='/workspaces/.mindboost-whisper/models')
        seg,_=model.transcribe(
            str(video),beam_size=1,word_timestamps=True)
        words=[dict(start=w.start,end=w.end,word=w.word)
               for s in seg for w in (s.words or [])]
    (out/'words.json').write_text(
        json.dumps(words,ensure_ascii=False),encoding='utf-8')
    (out/'subtitles.srt').write_text(
        subtitles(words,round(audio_duration*1000)),encoding='utf-8')
    style=('FontName=DejaVu Sans,Alignment=2,MarginV=70,'
           'MarginL=35,MarginR=50,FontSize=16,Outline=2,Shadow=0')
    os.chdir(out)
    from mindboost_smart_subtitles_v3 import convert_srt
    srt = Path("subtitles.srt").read_text(encoding="utf-8")
    ass = convert_srt(srt)
    with Path("subtitles.ass").open("x", encoding="utf-8") as f:
        f.write(ass)
    print("SMART_V3_INTEGRE_OK", flush=True)
    run(['ffmpeg','-nostdin','-v','error','-n','-i',str(video),
         '-map','0:v:0','-map','0:a:0','-t',str(duration),
         '-filter_threads','1','-vf',
         "ass=subtitles.ass,fps=60",
         '-r','60','-c:v','libx264','-threads','2',
         '-preset','veryfast','-crf','23','-maxrate','8M',
         '-bufsize','16M','-pix_fmt','yuv420p',
         '-c:a','aac','-b:a','192k','-fs','150M',
         '-movflags','+faststart','video.mp4'])
    q=probe('video.mp4')
    d=float(q['format']['duration'])
    v=next(s for s in q['streams'] if s['codec_type']=='video')
    a=next(s for s in q['streams'] if s['codec_type']=='audio')
    if (abs(d-duration)>0.25
        or abs(float(a.get('duration',d))-audio_duration)>0.25
        or (v['width'],v['height'],v['codec_name'],
            v['r_frame_rate'],a['codec_name'])
        !=(1080,1920,'h264','60/1','aac')):
        raise ValueError('Controle technique echoue')
    run(['ffmpeg','-nostdin','-v','error','-xerror',
         '-threads','2','-i','video.mp4',
         '-map','0:v:0','-map','0:a:0','-f','null','-'],120)
    print('ENGINE_OK',str(out/'video.mp4'),flush=True)
    if not 65<=d<=70:
        print('DUREE_HORS_CIBLE',round(d,2))

if __name__=='__main__':
    main()
