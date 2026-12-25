#!/usr/bin/env python3
"""获取拓片原图：只下载指定的一片。

  python3 problems/oracle-bones/tools/picture.py H7008          下载整片
  python3 problems/oracle-bones/tools/picture.py H7008 7b9lf    下载整片，并裁出指定的字（需要 Pillow）

图片保存在 .cache/，不会提交到仓库。资料来源：OBIMD，CC BY 4.0。
"""
import io, json, re, sys, urllib.request, zipfile
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[3] / "tools"))
from lib import saved, tr, use

ENGLISH = """Download the image of a rubbing: only the piece requested.

  python3 problems/oracle-bones/tools/picture.py H7008          download the whole piece
  python3 problems/oracle-bones/tools/picture.py H7008 7b9lf    also crop the given character (requires Pillow)

Images are saved in .cache/ and are not submitted. Source: OBIMD, CC BY 4.0.
"""
HERE = Path(__file__).resolve().parent.parent
CACHE = HERE.parent.parent / ".cache"
URL = "https://huggingface.co/datasets/KLOBIP/OBIMD/resolve/main/rubbing.zip"


class Remote(io.RawIOBase):
    """按需读取远程压缩包的部分内容。"""

    def __init__(self, url):
        with urllib.request.urlopen(urllib.request.Request(url, headers={"Range": "bytes=0-0"}), timeout=60) as r:
            self.url, self.size, self.at = r.url, int(r.headers["Content-Range"].split("/")[1]), 0

    def seekable(self):
        return True

    def readable(self):
        return True

    def tell(self):
        return self.at

    def seek(self, n, whence=0):
        self.at = n + (0, self.at, self.size)[whence]
        return self.at

    def readinto(self, buf):
        if self.at >= self.size or not len(buf):
            return 0
        end = min(self.at + len(buf), self.size) - 1
        req = urllib.request.Request(self.url, headers={"Range": f"bytes={self.at}-{end}"})
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
        buf[: len(data)] = data
        self.at += len(data)
        return len(data)


def main():
    if len(sys.argv) < 2:
        sys.exit(tr(__doc__, ENGLISH))
    piece, sign = sys.argv[1], sys.argv[2].strip("[]") if len(sys.argv) > 2 else None
    m = re.fullmatch(r"(HD|H)(\d+)", piece)
    if not m:
        sys.exit(tr("片号格式为 H7008 或 HD198", "Piece numbers look like H7008 or HD198"))
    places = json.loads((HERE / "data" / "places.json").read_text(encoding="utf-8"))
    name, marks = places.get(piece, [None, []])
    CACHE.mkdir(exist_ok=True)
    full = CACHE / f"{piece}.jpg"
    if not full.exists():
        try:
            with zipfile.ZipFile(io.BufferedReader(Remote(URL), 1 << 20)) as z:
                want = Path(name).name if name else f"{m[1].lower()}{int(m[2]):05d}.jpg"
                inside = [n for n in z.namelist() if n.endswith("/" + want) or n == want]
                if not inside:
                    sys.exit(tr(f"资料中没有 {piece} 的图片", f"No image of {piece} in the data"))
                full.write_bytes(z.read(inside[0]))
        except OSError as e:
            sys.exit(tr(f"图片下载失败（{e}）。请在记录中注明未查看图片，不要描述字形。", f"Download failed ({e}). State in the record that the image was not viewed, and do not describe the shape of the character."))
    print(tr("整片：", "Whole piece:"), full.relative_to(Path.cwd()) if full.is_relative_to(Path.cwd()) else full)
    if sign:
        spots = [p[1:] for p in marks if p[0] == sign]
        if not spots:
            sys.exit(tr(f"{piece} 中没有标注 [{sign}]", f"[{sign}] is not marked on {piece}"))
        try:
            from PIL import Image
        except ImportError:
            sys.exit(tr(f"未安装 Pillow，无法裁图。该字在整片中的位置（左、上、宽、高）：{spots}", f"Pillow is not installed, so the image cannot be cropped. Position of the character (left, top, width, height): {spots}"))
        im = Image.open(full).convert("RGB")
        for i, (x, y, w, h) in enumerate(spots, 1):
            pad = max(w, h) // 2
            crop = im.crop((max(0, x - pad), max(0, y - pad), min(im.width, x + w + pad), min(im.height, y + h + pad)))
            out = CACHE / f"{piece}-{sign}-{i}.png"
            crop.resize((crop.width * 3, crop.height * 3)).save(out)
            print(tr("裁图：", "Cropped:"), out.relative_to(Path.cwd()) if out.is_relative_to(Path.cwd()) else out)


if __name__ == "__main__":
    # Windows 的默认编码无法输出部分汉字
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    use(saved())
    main()
