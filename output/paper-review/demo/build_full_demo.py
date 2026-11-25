"""Create the full four-panel comparison, preserving all test cameras in filename order."""
import csv, hashlib, json, os, shutil, subprocess, tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
from PIL import Image, ImageDraw, ImageOps
from build_demo import HERE, ROOT, DATA, SCENES, NAVY, GRAY, TEAL, font

RAW = ROOT / "tmp" / "paper-demo-full-views"
BRANCHES = [
    ("reference", "Real photograph", "Held-out image"),
    ("base", "Sparse baseline", "2,000 updates"),
    ("control2", "Real only", "Round 2  ·  3,000 updates"),
    ("weighted2", "Weighted GeoQuery", "Round 2  ·  3,000 updates"),
]

def remote_hashes(scene):
    local = json.loads((RAW/scene/'files.json').read_text())
    args=['ssh','-o','BatchMode=yes','-o','ConnectTimeout=8','hpc001-mr-codex',
          'cd xingjian/project4/runs && xargs -d "\\n" sha256sum']
    stdout=subprocess.check_output(args,input=('\n'.join(local)+'\n').encode()).decode()
    digests={line.split(maxsplit=1)[1]:line.split()[0] for line in stdout.splitlines()}
    assert {k:v['sha256'] for k,v in local.items()}==digests
    return len(local)

def create_frames(directory, metrics):
    schedule=[]; counter=0
    for si,(scene,desc,*_) in enumerate(SCENES):
        names=sorted({name for (sc,stage,name) in metrics if sc==scene and stage=='base'})
        lens=(35,25,39,32)
        assert len(names)==lens[si]
        for ix,name in enumerate(names):
            im=Image.new("RGB",(1920,1080),"white")
            d=ImageDraw.Draw(im)
            d.rectangle((0,0,1920,10),fill=TEAL)
            d.text((54,58),desc, font=font(70,True),fill=NAVY)
            d.text((58,155),f"{scene}    /    Sparse-view reconstruction",font=font(32),fill=GRAY)
            scene_tag=f"SCENE   {si+1} / 4"
            d.text((1864,75),scene_tag,font=font(26,True),fill=TEAL,anchor="ra")
            d.line((56,225,1864,225),fill="#c9d7da",width=2)
            for c,(stage,title,sub) in enumerate(BRANCHES):
                x=56+c*456
                d.text((x,262),title,font=font(34,True),fill=NAVY)
                d.text((x,318),sub,font=font(24),fill=GRAY)
                with Image.open(RAW/scene/stage/name) as source:
                    tile=ImageOps.contain(source.convert('RGB'),(434,428),method=Image.Resampling.LANCZOS)
                im.paste(tile,(x+(434-tile.width)//2,367+(428-tile.height)//2))
                if stage!='reference':
                    score=metrics[scene,stage,name]
                    d.text((x,821),f"LPIPS   {score:.3f}",font=font(29,True),fill=NAVY)
            d.line((56,897,1864,897),fill="#c9d7da",width=2)
            d.text((56,926),f"Test camera  {ix+1} / {len(names)}     ·     {name}",
                   font=font(30,True),fill=NAVY)
            d.text((1864,933),"LPIPS measures perceptual error; lower is better.",
                   font=font(24),fill=GRAY,anchor="ra")
            left,right=56,1864
            d.rectangle((left,997,right,1003), fill="#e4ecee")
            d.rectangle((left,997,left+int((right-left)*(ix+1)/len(names)),1003), fill=TEAL)
            d.text((56,1020),"Discrete held-out camera views in capture order",
                   font=font(23),fill=GRAY)
            framefile=directory/f'{counter:03d}.png';im.save(framefile,compress_level=1)
            ticks=3 if ix in (0,len(names)//2,len(names)-1) else 1
            for duplicate in range(1,ticks):
                os.link(framefile,directory/f'{counter+duplicate:03d}.png')
            schedule.append(dict(scene=scene,name=name,start_seconds=counter/2,duration_seconds=ticks/2))
            counter+=ticks
    return schedule,counter

def main():
    verified_sources=sum(remote_hashes(scene[0]) for scene in SCENES)
    assert verified_sources==524
    with (DATA/'heldout_per_view.csv').open() as h:
        metrics={(r['scene'],r['stage'],r['name']):float(r['lpips_vgg']) for r in csv.DictReader(h)}
    with tempfile.TemporaryDirectory(dir=ROOT/'tmp') as temp:
        d=Path(temp)
        schedule,ticks=create_frames(d,metrics)
        assert len(schedule)==131 and ticks==155
        output=d/'novel-views.mp4'
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-framerate','2','-i',str(d/'%03d.png'),
                        '-vf','fps=24','-c:v','libx264','-preset','fast','-crf','17','-pix_fmt','yuv420p',
                        '-movflags','+faststart',str(output)],check=True)
        stream=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json',str(output)]))['streams'][0]
        assert (int(stream['nb_frames']),stream['width'],stream['height'],stream['codec_name'],float(stream['duration']))==(1860,1920,1080,'h264',77.5)
        subprocess.run(['ffmpeg','-loglevel','error','-xerror','-i',str(output),'-f','null','-'],check=True)
        video_hash=hashlib.sha256(output.read_bytes()).hexdigest()
        zip_path=d/'videos.zip'
        with ZipFile(zip_path,'w',ZIP_STORED) as archive:archive.write(output,'novel-views.mp4')
        with ZipFile(zip_path) as archive:
            assert archive.testzip() is None and hashlib.sha256(archive.read('novel-views.mp4')).hexdigest()==video_hash
        os.replace(output,HERE/'novel-views.mp4')
        os.replace(zip_path,HERE/'videos.zip')
        shutil.copyfile(d/'069.png',HERE/'full-preview.png')
        (HERE/'verification.json').write_text(json.dumps(dict(
            decoded_frames=1860,fps=24,seconds=77.5,heldout_cameras=131,panels_per_camera=4,
            source_pngs_verified_sha256=verified_sources,video_sha256=video_hash,
            resolution=[1920,1080],codec='H.264',scheduled_views=schedule,zip_content_verified=True),indent=2))

if __name__=='__main__':main()

