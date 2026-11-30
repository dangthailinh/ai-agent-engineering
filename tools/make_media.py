"""Rebuild the original course illustration and silent, captioned demonstration."""
import math
import os
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "assets"
MEDIA = ROOT / "docs" / "media"
INK = "#292923"
RUST = "#a84d33"
PAPER = "#eee5d7"


def print_art():
    # Three axonometric sheets. Each carries one part of the example trace.
    im = Image.new("RGB", (1040, 640), PAPER)
    d = ImageDraw.Draw(im)
    for y in range(15, 640, 24):
        for x in range(15, 1040, 24):
            d.ellipse((x, y, x + 1, y + 1), fill="#cec4b6")
    def sheet(origin, base, edge, motif):
        def point(x, y):
            return (origin[0] + 4.25*x - 2.45*y, origin[1] + 1.05*x + 2.05*y)
        def stroke(points, color=INK, width=3):
            d.line([point(x,y) for x,y in points], fill=color, width=width, joint="curve")
        outline = [point(0,0),point(100,0),point(100,86),point(0,86)]
        lower = [(x,y+10) for x,y in outline]
        d.polygon(lower, fill=edge, outline=INK, width=3)
        for a,b in [(3,2),(2,1)]:
            d.polygon([outline[a],outline[b],lower[b],lower[a]], fill=edge, outline=INK,width=3)
        d.polygon(outline, fill=base, outline=INK, width=4)
        stroke([(5,5),(95,5),(95,81),(5,81),(5,5)],width=2)
        if motif == "wave":
            for i in range(23):
                pts=[]
                for k in range(81):
                    x=12+k*.95
                    y=24+i*1.55 + 9*math.sin((x-10)/12+i*.092)*math.sin(math.pi*k/80)
                    pts.append((x,y))
                stroke(pts,width=2)
        elif motif == "grid":
            for j in range(12,95,6):
                stroke([(j,12),(j,73)],width=1)
            for j in range(12,79,6):
                stroke([(10,j),(90,j)],width=1)
        else:
            for i,w in enumerate([53,34,63,47,30]):
                stroke([(14,17+i*9),(14+w,17+i*9)],width=3)
    sheet((466,282), "#b9beb0", "#858c79","text")
    sheet((473,181), "#ede7db", "#b1ab9e","grid")
    sheet((483,75), "#d68968", "#b76749","wave")
    for x,y,ey in [(258,385,448),(900,205,301),(697,390,473)]:
        for k in range(y,ey-4,12):
            d.line((x,k,x,k+5),fill=INK,width=2)
    # Registration marks of the original print.
    for x,y in [(38,38),(1002,38),(38,602),(1002,602)]:
        d.line((x-8,y,x+8,y), fill="#867e70", width=2)
        d.line((x,y-8,x,y+8), fill="#867e70", width=2)
    im.save(ASSETS/"sheets.webp",quality=90,method=6)


def font(size, serif=False):
    candidates = [os.environ.get("COURSE_SERIF" if serif else "COURSE_SANS"),
                  "C:/Windows/Fonts/"+("times.ttf" if serif else "arial.ttf"),
                  "/usr/share/fonts/truetype/dejavu/DejaVu"+("Serif" if serif else "Sans")+".ttf"]
    return ImageFont.truetype(next(p for p in candidates if p and Path(p).exists()),size)


SCENES = [
    ("Nhận yêu cầu", "“Đơn DH-102 đang ở đâu?”", "Người dùng cung cấp mã đơn. Agent cần dữ liệu mới để trả lời."),
    ("Chọn công cụ", "tra_don_hang(DH-102)", "Mô hình đề xuất gọi hàm tra cứu với mã đơn đã nhận."),
    ("Đọc kết quả", "DH-102  →  đang giao", "Ứng dụng chạy hàm và gửi kết quả về cho mô hình."),
    ("Trả lời và dừng", "“Đơn DH-102 đang được giao.”", "Đã đủ thông tin để trả lời. Vòng lặp kết thúc."),
]


def make_video(name="vong-lap-agent", lesson="Bài 01", scenes=SCENES, labels=("Yêu cầu","Gọi công cụ","Kết quả","Trả lời")):
    w,h,fps,seconds=1024,576,20,6
    small, medium, large, serif = font(19), font(26), font(36), font(54,True)
    prefix = MEDIA/name
    base_frames=[]
    for idx,(title,value,caption) in enumerate(scenes):
        img = Image.new("RGB",(w,h),"#f7f4ed")
        d=ImageDraw.Draw(img)
        d.text((50,34),"Agent Notes    /    "+lesson,font=small,fill=INK)
        d.text((970,34),f"{idx+1} / 4",font=small,fill=INK,anchor="rt")
        d.line((50,76,974,76),fill="#bcb6a9",width=1)
        d.text((50,100),title,font=serif,fill=INK)
        d.rounded_rectangle((50,189,974,337),radius=12,fill=["#edddc9","#e5e9dc","#dfe5e8","#edddc9"][idx])
        d.text((512,262),value,font=large,anchor="mm",fill=INK)
        d.text((50,367),caption,font=medium,fill=INK)
        for j,label in enumerate(labels):
            x=89+j*277
            if j<3: d.line((x,465,x+277,465),fill="#bab6a9",width=3)
            d.ellipse((x-9,456,x+9,474),fill=RUST if j<=idx else "#c3c0b6")
            d.text((x,496),label,font=small,anchor="mm",fill=INK)
        base_frames.append(img)
    base_frames[0].save(prefix.with_suffix(".webp"),quality=88)
    command=[imageio_ffmpeg.get_ffmpeg_exe(),"-hide_banner","-loglevel","error","-y",
             "-f","rawvideo","-pixel_format","rgb24","-video_size",f"{w}x{h}","-framerate",str(fps),
             "-i","pipe:0","-an","-c:v","libx264","-preset","fast","-crf","24",
             "-pix_fmt","yuv420p","-movflags","+faststart",str(prefix.with_suffix(".mp4"))]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as proc:
        for i,base in enumerate(base_frames):
            for step in range(seconds*fps):
                img=base.copy()
                d=ImageDraw.Draw(img)
                d.line((50,545,974,545), fill="#d5d0c5",width=3)
                d.line((50,545,50+924*(i+step/(seconds*fps))/4,545),fill=RUST,width=4)
                if i<3:
                    x=89+277*i+277*max(0,min(1,(step/fps-3)/2.5))
                    d.ellipse((x-6,459,x+6,471),fill=RUST)
                proc.stdin.write(img.tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError("Video encoding failed")
    cues=["WEBVTT",""]
    for i,(title,_,caption) in enumerate(scenes):
        cues.extend([f"00:00:{i*seconds:02}.000 --> 00:00:{(i+1)*seconds:02}.000",title+". "+caption,""])
    prefix.with_suffix(".vtt").write_text("\n".join(cues),encoding="utf-8")


def make_harness_video():
    make_video("harness-tra-don", "Bài 11", [
        ("Một đề xuất", "tra_don(DH-102)", "Lab giữ nguyên yêu cầu để quan sát cách harness xử lý."),
        ("Kiểm tra phạm vi", "DH-102 thuộc phạm vi được đọc", "Nếu chỉ được xem DH-103, harness dừng trước khi đọc kho."),
        ("Quan sát công cụ", "Lần 1: timeout   →   Lần 2: timeout", "Kho chưa trả trạng thái. Mỗi lần thử đều tiêu một lượt."),
        ("Dừng có lý do", "chua_xac_minh", "Đã hết hai lượt. Trợ lý chỉ có thể báo chưa tra được đơn."),
    ], ("Đề xuất", "Quyền", "Kết quả", "Dừng"))


if __name__=="__main__":
    ASSETS.mkdir(parents=True,exist_ok=True)
    MEDIA.mkdir(parents=True,exist_ok=True)
    print_art()
    make_video()
    make_harness_video()
