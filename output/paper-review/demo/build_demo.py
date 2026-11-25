"""Render a silent 36 s comparison from the three held-out views preselected in each scene."""
import csv
import json
import shutil
import subprocess
import tempfile
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DATA = ROOT / "results" / "part3_geoquery_all_20261114"
FONT = Path("C:/Windows/Fonts")
SCENES = [
    # Contact-sheet regions use left, row-top, width, height; source images are unchanged.
    ("Re10k-1", "Dining room", (27,[38,354,671],298,297), (114,[38,282,526],220,220),
     "The last camera view retains broad blur at the window and wall."),
    ("Waymo-405841", "Street", (6,[48,374,701],339,225),(126,[52,305,558],218,145),
     "Long streaks obscure the road at the final camera view."),
    ("Dl3dv-2", "Planters", (27,[38,354,671],298,297),(179,[39,285,530],211,210),
     "The large planters remain recognizable; fine vegetation differs from the photograph."),
    ("TnT-truck", "Truck", (6,[65,392,719],339,190),(126,[63,317,570],218,122),
     "The middle camera view shows a large foreground artifact across all three models."),
]
NAVY="#173145"; GRAY="#435c6a"; TEAL="#02796e"
def font(px, bold=False):
    return ImageFont.truetype(str(FONT/("arialbd.ttf" if bold else "arial.ttf")),px)

def crop(montage, spec, row, advance=0):
    x, tops, w, h=spec; y=tops[row]; x+=advance
    return montage.crop((x,y,x+w,y+h))

def make_frames(folder):
    with (DATA/"heldout_per_view.csv").open() as f: metrics=list(csv.DictReader(f))
    frames=[]
    for scene_i,(scene,desc,main_spec,base_spec,observation) in enumerate(SCENES):
        with Image.open(DATA/f"{scene}_main_comparison.jpg") as main, Image.open(DATA/f"{scene}_heldout.jpg") as raw:
            names=[r["name"] for r in metrics if (r["scene"],r["stage"])==(scene,"base")]
            indices=[0,len(names)//2,len(names)-1]
            for j,index in enumerate(indices):
                name=names[index]
                panels=[crop(main,main_spec,j),crop(raw,base_spec,j),
                        crop(main,main_spec,j,358),crop(main,main_spec,j,1074)]
                im=Image.new("RGB",(1920,1080),"white");d=ImageDraw.Draw(im)
                d.rectangle([0,0,1920,12],fill=TEAL)
                d.text((56,55), f"{desc}   /   {scene}", font=font(62,True), fill=NAVY)
                d.text((57,143), f"Same camera for all four panels   ·   {name}   ·   Selected view {j+1} of 3",font=font(34),fill=GRAY)
                d.text((56,225),"Sparse-view reconstruction",font=font(32,True),fill=TEAL)
                d.line((56,283,1864,283),fill="#bad1d3",width=2)
                for c,(tile,title,sub,stage) in enumerate(zip(panels,
                    ("Real photograph","Sparse baseline","Real only","Weighted GeoQuery"),
                    ("Held-out image","2,000 updates","Round 2  ·  3,000 updates","Round 2  ·  3,000 updates"),
                    ("","base","control2","weighted2"))):
                    x=56+456*c
                    d.text((x,306),title,font=font(33,True),fill=NAVY)
                    d.text((x,360),sub,font=font(24),fill=GRAY)
                    scale=min(434/tile.width,424/tile.height)
                    tile=tile.resize((round(tile.width*scale),round(tile.height*scale)), Image.Resampling.LANCZOS)
                    im.paste(tile,(x+(434-tile.width)//2,410+(424-tile.height)//2))
                    if stage:
                        val=next(r for r in metrics if (r["scene"],r["stage"],r["name"])==(scene,stage,name))
                        d.text((x,856),f"LPIPS  {float(val['lpips_vgg']):.3f}",font=font(30,True),fill=NAVY)
                        d.text((x,897),"Lower is better",font=font(22),fill=GRAY)
                d.line((56,945,1864,945),fill="#bad1d3",width=2)
                d.text((56,971),observation,font=font(29),fill=NAVY)
                d.text((56,1024),f"Discrete viewpoints   ·   First, middle and last in the fixed test list   ·   Scene {scene_i+1}/4",
                       font=font(23),fill=GRAY)
                im.save(folder/f"{len(frames):02d}.png")
                frames.append({"scene":scene,"name":name,"view_index_0based":index,"heldout_views":len(names)})
    return frames

def main():
    with tempfile.TemporaryDirectory() as temp:
        folder=Path(temp);frames=make_frames(folder)
        output=HERE/"novel-views-selected.mp4"
        subprocess.run(["ffmpeg","-hide_banner","-loglevel","error","-y","-framerate","1/3","-i",
                        str(folder/"%02d.png"),"-vf","fps=24","-c:v","libx264","-crf","17","-pix_fmt","yuv420p",
                        "-movflags","+faststart",str(output)],check=True)
        shutil.copyfile(folder/"05.png",HERE/"demo-preview.png")
    probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries",
                    "stream=codec_name,width,height,nb_frames,duration,avg_frame_rate","-of","json",str(output)]))
    v=probe["streams"][0]
    assert (v["width"],v["height"],v["codec_name"],int(v["nb_frames"]),float(v["duration"]))==(1920,1080,"h264",864,36.0)
    subprocess.run(["ffmpeg","-loglevel","error","-xerror","-i",str(output),"-f","null","-"],check=True)
    (HERE/"selected-verification.json").write_text(json.dumps({"streams":probe["streams"],"frames":frames,
            "view_policy":"Three discrete positions per scene; first, middle and last. No frames synthesized.",
            "sources":"Original project4 heldout montage column base, main comparison montage columns reference/control2/weighted2; unmodified model output scaled for display.",
            "full_video_decode_verified":True},indent=2))
if __name__=="__main__":main()

