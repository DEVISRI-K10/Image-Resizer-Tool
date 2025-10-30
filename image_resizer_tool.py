import os, argparse
from PIL import Image#type:ignore

def resize(input_folder, output_folder, width=None, height=None, max_size=None, fmt="JPEG", q=95):
    input_folder = os.path.abspath(input_folder.strip('"\''))
    output_folder = os.path.abspath(output_folder.strip('"\''))
    
    if not os.path.isdir(input_folder):
        raise FileNotFoundError(f"Input folder not found: {input_folder}")
    os.makedirs(output_folder, exist_ok=True)

    ext = ('.jpg','.jpeg','.png','.bmp','.gif','.tiff','.webp')
    done = err = 0

    for f in os.listdir(input_folder):
        if f.lower().endswith(ext):
            src = os.path.join(input_folder, f)
            name = os.path.splitext(f)[0]
            out_ext = ".jpg" if fmt.upper() in ("JPEG","JPG") else f".{fmt.lower()}"
            dst = os.path.join(output_folder, name + out_ext)
            try:
                with Image.open(src) as img:
                    if fmt.upper() in ("JPEG","JPG") and img.mode in ("RGBA","LA","P"):
                        bg = Image.new("RGB", img.size, (255,255,255))
                        bg.paste(img, mask=img.split()[-1] if "A" in img.getbands() else None)
                        img = bg
                    elif img.mode != "RGB": img = img.convert("RGB")

                    if max_size: img.thumbnail((max_size, max_size), Image.LANCZOS)
                    elif width and height: img = img.resize((width, height), Image.LANCZOS)
                    elif width: img = img.resize((width, int(img.height*width/img.width)), Image.LANCZOS)
                    elif height: img = img.resize((int(img.width*height/img.height), height), Image.LANCZOS)
                    else: continue

                    save = {"quality": q, "optimize": True} if fmt.upper() in ("JPEG","JPG") else {}
                    if fmt.upper() == "WEBP": save["method"] = 6
                    img.save(dst, **save)
                    done += 1
            except Exception as e:
                print(f"Error {f}: {e}")
                err += 1
    print(f"Done: {done} processed, {err} errors")

if __name__ == "_main_":
    p = argparse.ArgumentParser()
    p.add_argument("input")
    p.add_argument("output")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--width", type=int)
    g.add_argument("--height", type=int)
    g.add_argument("--max", type=int)
    p.add_argument("--format", default="JPEG", choices=["JPEG","PNG","WEBP"])
    p.add_argument("--quality", type=int, default=95)
    a = p.parse_args()
    resize(a.input, a.output, a.width, a.height, a.max, a.format, a.quality)