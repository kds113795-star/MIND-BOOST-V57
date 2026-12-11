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
    cues=[]
    pending=[]
    for i,w in enumerate(words):
        t=w['word'].strip()
        if not t: continue
        pending.append(t)
        a=max(0,round(w['start']*1000))
        b=min(end,round(w['end']*1000))
        if i+1<len(words):
            b=min(b,round(words[i+1]['start']*1000))
        if b>a:
            cues.append([a,b,' '.join(pending)])
            pending=[]
    if not cues:
        raise ValueError('Transcription vide')
    if pending:
        cues[-1][2]+=' '+' '.join(pending)
    groups=[]
    for a,b,t in cues:
        if groups:
            g=groups[-1]
            s=g[2]+' '+t
            if (len(s.split())<=5 and len(wrap(s))<=2
                and b-g[0]<=2000 and 0<=a-g[1]<=350
                and not g[2].endswith(('.', '!', '?'))):
                g[1:]=[b,s]
                continue
        groups.append([a,b,t])
    expected=[t for w in words for t in w['word'].split()]
    actual=[t for g in groups for t in g[2].split()]
    if actual!=expected or any(
        len(wrap(g[2]))>2 or
        any(len(line)>25 for line in wrap(g[2]))
        for g in groups):
        raise ValueError('Sous-titres a corriger')
    print('MOTS_CONSERVES',len(actual),'GROUPES',len(groups),
          flush=True)
    return '\n\n'.join(
        f'{i}\n{stamp(a)} --> {stamp(b)}\n'+'\n'.join(wrap(t))
        for i,(a,b,t) in enumerate(groups,1))+'\n\n'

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
    run(['ffmpeg','-nostdin','-v','error','-n','-i',str(video),
         '-map','0:v:0','-map','0:a:0','-t',str(duration),
         '-filter_threads','1','-vf',
         f"subtitles=subtitles.srt:force_style='{style}'",
         '-r','30','-c:v','libx264','-threads','2',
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
        !=(1080,1920,'h264','30/1','aac')):
        raise ValueError('Controle technique echoue')
    run(['ffmpeg','-nostdin','-v','error','-xerror',
         '-threads','2','-i','video.mp4',
         '-map','0:v:0','-map','0:a:0','-f','null','-'],120)
    print('ENGINE_OK',str(out/'video.mp4'),flush=True)
    if not 65<=d<=70:
        print('DUREE_HORS_CIBLE',round(d,2))

if __name__=='__main__':
    main()
