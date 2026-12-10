#!/usr/bin/env python3
"""Revista em Movimento · motor editorial local. Autoria: GPT-6.2 Astra.

camera é o foco normalizado (x, y) da arte; balao_y é a posição vertical
relativa no painel. Para rostos fora do foco, ajuste o balão pela folha.
"""
import argparse
from dataclasses import dataclass
from functools import lru_cache
import json
import math
import os
from pathlib import Path, PureWindowsPath
import random
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageOps

FPS = 24
RATE = 48000
INK = "#29251f"
PAPER = "#f3ecd9"


def fields(obj, required, optional=()):
    if not isinstance(obj, dict):
        raise ValueError("esperado um objeto JSON")
    missing = set(required) - obj.keys()
    extra = obj.keys() - set(required) - set(optional)
    if missing or extra:
        raise ValueError(f"campos ausentes {sorted(missing)}, desconhecidos {sorted(extra)}")


def string(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} exige texto não vazio")
    return value.strip()


def number(value, name, low, high):
    if type(value) not in (int, float) or not low <= value <= high or not math.isfinite(value):
        raise ValueError(f"{name} exige número finito entre {low} e {high}")
    return value


def asset(root, value, name):
    path = string(value, name)
    if PureWindowsPath(path).anchor or Path(path).is_absolute():
        raise ValueError(f"{name} exige caminho relativo ao manifesto")
    resolved = (root / path).resolve()
    if not resolved.is_file():
        raise ValueError(f"{name}: arquivo ausente: {resolved}")
    return resolved


def ffmpeg(*args, **kwargs):
    cmd = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-xerror",
           "-filter_threads", "1", "-threads", "2", *map(str, args)]
    return subprocess.Popen(cmd, **kwargs)


@dataclass
class Scene:
    art: Path
    frames: int
    text: str
    bubble: str
    bubble_start: int
    side: str
    y: float
    focus: tuple
    voice: Path | None


def read_scene(data, root):
    fields(data, ("arte", "segundos", "texto"),
           ("voz", "balao", "balao_em", "balao_y", "balao_lado", "camera"))
    art = asset(root, data["arte"], "arte")
    with Image.open(art) as im:
        if im.format != "JPEG":
            raise ValueError(f"arte deve ser JPEG: {art}")
        im.load()
    seconds = number(data["segundos"], "segundos", 0, 86_400)
    if seconds == 0:
        raise ValueError("segundos deve ser positivo")
    focus = data.get("camera", [0.5, 0.5])
    if not isinstance(focus, list) or len(focus) != 2:
        raise ValueError("camera exige [x, y]")
    focus = tuple(number(v, "camera", 0, 1) for v in focus)
    side = data.get("balao_lado", "esquerda" if focus[0] >= .5 else "direita")
    if side not in ("esquerda", "direita"):
        raise ValueError("balao_lado exige esquerda ou direita")
    bubble_start = number(data.get("balao_em", 0), "balao_em", 0, seconds)
    return Scene(art, math.ceil(seconds * FPS), string(data["texto"], "texto"),
                 string(data["balao"], "balao") if "balao" in data else "",
                 math.ceil(bubble_start * FPS),
                 side, number(data.get("balao_y", .09), "balao_y", 0, 1), focus,
                 asset(root, data["voz"], "voz") if "voz" in data else None)


def audio(scene, stream):
    """Conta amostras realmente decodificadas e alinha cada corte ao vídeo."""
    start = stream.tell()
    if scene.voice:
        with ffmpeg("-protocol_whitelist", "file,pipe", "-format_whitelist",
                    "wav,mp3,flac,ogg,aac,mov", "-i", scene.voice, "-map", "0:a:0",
                    "-ac", "1", "-ar", RATE, "-c:a", "pcm_s16le", "-f", "s16le",
                    "pipe:1", stdout=stream, stderr=subprocess.PIPE) as proc:
            _, err = proc.communicate()
            if proc.returncode or stream.tell() == start:
                raise ValueError(f"voz {scene.voice}: {err.decode(errors='replace').strip() or 'sem amostras'}")
    bytes_per_frame = 2 * RATE // FPS
    used = stream.tell() - start
    scene.frames = max(scene.frames, (used + bytes_per_frame - 1) // bytes_per_frame)
    end = start + scene.frames * bytes_per_frame
    stream.truncate(end)
    stream.seek(end)


@lru_cache(maxsize=128)
def font(size, bold):
    names = (("NimbusSansNarrow-Bold.otf", "DejaVuSansCondensed-Bold.ttf", "DejaVuSans-Bold.ttf")
             if bold else ("NimbusSansNarrow-Regular.otf", "DejaVuSansCondensed.ttf", "DejaVuSans.ttf"))
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def lettering(value, width, height, maximum, minimum, bold, name):
    """Mede glifos antes de compor; jamais corta uma palavra na margem."""
    for size in range(maximum, minimum - 1, -1):
        face = font(size, bold)
        lines = []
        for paragraph in value.splitlines():
            line = ""
            for word in paragraph.split():
                candidate = f"{line} {word}".strip()
                if line and face.getlength(candidate) > width:
                    lines.append(line)
                    line = word
                else:
                    line = candidate
            lines.append(line)
        step = math.ceil(size * 1.18)
        if len(lines) * step <= height and all(face.getlength(s) <= width for s in lines):
            return face, lines, step
    raise ValueError(f"{name} excede o espaço legível; encurte o texto")


@lru_cache(maxsize=3)
def paper(size):
    rng = random.Random(843)
    tile = Image.frombytes("L", (192, 192), bytes(rng.randrange(235, 256) for _ in range(192**2)))
    tile = ImageOps.colorize(tile, "#c6ad88", PAPER)
    page = Image.new("RGB", size)
    for y in range(0, size[1], tile.height):
        for x in range(0, size[0], tile.width):
            page.paste(tile, (x, y))
    return page


class Page:
    def __init__(self, w, episode, scene, index):
        self.scene = scene
        self.index = index
        h = w * 16 // 9
        self.base = paper((w, h)).copy()
        draw = ImageDraw.Draw(self.base)
        def px(n):
            return max(1, round(n * w / 1080))
        self.x, self.y = px(42), px(184)
        pw = w - 2 * self.x
        ph = round(pw / .81)
        self.panel = (pw, ph)
        accent = episode.get("cor", "#ac442e")
        def block(value, x, y, width, height, large, small, bold, name):
            face, lines, step = lettering(value, width, height, px(large), px(small), bold, name)
            for i, line in enumerate(lines):
                draw.text((x, y + i * step), line, font=face, fill=INK, anchor="lt")
        draw.rectangle((self.x, px(48), px(125), px(57)), fill=accent)
        block("REVISTA EM MOVIMENTO", px(145), px(39), px(430), px(45), 30, 28, True, "cabeçalho")
        folio = f"ED. {episode['edicao']}   /   {index+1:02}"
        face, lines, _ = lettering(folio, px(385), px(45), px(30), px(25), True, "edicao")
        if len(lines) != 1:
            raise ValueError("encurte edicao")
        draw.text((w-self.x, px(39)), lines[0], font=face, fill=INK, anchor="rt")
        block(episode["titulo"], self.x, px(88), pw, px(86), 70, 40, True, "titulo")
        bottom = self.y + ph
        draw.rectangle((self.x-px(4), self.y-px(4), w-self.x+px(5), bottom+px(7)), fill=INK)
        top = bottom + px(35)
        draw.rectangle((self.x, top, w-self.x, px(1700)), fill="#faf5e8", outline=INK, width=px(3))
        draw.rectangle((self.x, top, self.x+px(12), px(1700)), fill=accent)
        block(scene.text, px(83), top+px(25), px(876), px(193), 56, 42, False, "texto")
        draw.line((self.x, px(1740), w-self.x, px(1740)), fill=INK, width=px(2))
        n = len(episode["cenas"])
        draw.rectangle((self.x, px(1737), self.x+round(pw*(index+1)/n), px(1744)), fill=accent)
        self.patch = None
        if scene.bubble:
            face, lines, step = lettering(scene.bubble, px(360), px(150), px(43), px(36), True, "balao")
            bw = math.ceil(max(face.getlength(s) for s in lines)) + px(48)
            bh = len(lines)*step + px(32)
            left = scene.side == "esquerda"
            bx = self.x + px(22) if left else w-self.x-px(22)-bw
            by = self.y + px(18) + round(scene.y * (ph-bh-px(66)))
            patch = Image.new("RGBA", (bw+1, bh+px(30)+1))
            pen = ImageDraw.Draw(patch)
            tip = bw*2//3 if left else bw//3
            tail = [(tip-px(19), bh-px(8)), (tip+px(19), bh-px(8)),
                    (tip+(px(29) if left else -px(29)), bh+px(26))]
            pen.polygon(tail, fill=INK)
            pen.rounded_rectangle((0, 0, bw, bh), px(23), fill="#fffaf0", outline=INK, width=px(4))
            for i, line in enumerate(lines):
                pen.text((px(24), px(16)+i*step), line, font=face, anchor="lt", fill=INK)
            self.patch = patch, (bx, by)
        self.art = None

    def frame(self, i):
        pw, ph = self.panel
        if self.art is None:
            with Image.open(self.scene.art) as src:
                self.art = ImageOps.fit(ImageOps.exif_transpose(src).convert("RGB"),
                                        (round(pw*1.2), round(ph*1.2)),
                                        Image.Resampling.LANCZOS, centering=self.scene.focus)
        t = i / max(1, self.scene.frames-1)
        eased = t*t*(3-2*t)
        if self.index % 3 == 2:
            eased = 1-eased
        zoom = 1 + (.18 if self.index % 2 == 0 else .14)*eased
        aw, ah = self.art.size
        cw, ch = aw/zoom, ah/zoom
        x, y = (aw-cw)*self.scene.focus[0], (ah-ch)*self.scene.focus[1]
        panel = self.art.resize((pw, ph), Image.Resampling.BILINEAR, box=(x, y, x+cw, y+ch))
        page = self.base.copy()
        page.paste(panel, (self.x, self.y))
        if self.patch and i >= self.scene.bubble_start:
            patch, pos = self.patch
            page.paste(patch, pos, patch)
        return page


def compose(page, i, previous):
    frame = page.frame(i)
    # A cada dupla de quadros, a borda da página anterior atravessa a lombada.
    span = min(7, page.scene.frames // 3)
    if previous is not None and page.index % 2 == 0 and i < span:
        w, h = frame.size
        edge = round(w*(1-(i+1)/span)**2)
        if edge:
            frame.paste(previous.crop((w-edge, 0, w, h)), (0, 0))
            ImageDraw.Draw(frame).line((edge, 0, edge, h), fill=INK, width=max(2,w//180))
    return frame


def produce(episode, scenes, width, tmp, target, sheet):
    height = width*16//9
    count = len(scenes)
    cols = min(3, math.ceil(math.sqrt(count)))
    if sheet:
        # Uma dupla por cena: início e fim, percorridos na ordem de leitura.
        proof = Image.new("RGB", (cols*328, math.ceil(count/cols)*292), INK)
    else:
        proc = ffmpeg("-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}",
                      "-r", FPS, "-i", "pipe:0", "-f", "s16le", "-ar", RATE, "-ac", 1,
                      "-i", tmp/"audio.pcm", "-c:v", "libx264", "-preset", "veryfast",
                      "-crf", 18, "-threads:v", 2, "-pix_fmt", "yuv420p", "-c:a", "aac",
                      "-threads:a", 1, "-b:a", "128k", "-movflags", "+faststart",
                      target, stdin=subprocess.PIPE)
    previous = None
    try:
        for idx, scene in enumerate(scenes):
            page = Page(width, episode, scene, idx)
            indices = (0, scene.frames-1) if sheet else range(scene.frames)
            for k, i in enumerate(indices):
                frame = compose(page, i, previous)
                if sheet:
                    pos = ((idx % cols)*328 + k*164+2, (idx//cols)*292+2)
                    proof.paste(frame.resize((162,288), Image.Resampling.LANCZOS), pos)
                else:
                    proc.stdin.write(frame.tobytes())
            previous = frame
        if sheet:
            proof.save(target, "JPEG", quality=92)
        else:
            proc.stdin.close()
            if proc.wait():
                raise ValueError("FFmpeg falhou ao codificar a saída")
    finally:
        if not sheet and proc.poll() is None:
            proc.kill()
            proc.wait()


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"campo duplicado: {key}")
        result[key] = value
    return result


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("manifesto", type=Path)
    cli.add_argument("--out", type=Path)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--sheet", type=Path)
    cli.add_argument("--size", type=int, default=1080, help="largura em pixels (540 ou 1080)")
    args = cli.parse_args()
    if args.size not in (540, 1080):
        cli.error("--size aceita 540 ou 1080")
    target = args.sheet or args.out
    if not args.check and not target:
        cli.error("indique --out, --sheet ou --check")
    path = args.manifesto.resolve()
    ep = json.loads(path.read_text(encoding="utf-8-sig"), object_pairs_hook=unique)
    fields(ep, ("titulo", "edicao", "cenas"), ("cor",))
    for key in ("titulo", "edicao"):
        ep[key] = string(ep[key], key)
    ep["cor"] = string(ep.get("cor", "#ac442e"), "cor")
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", ep["cor"]):
        raise ValueError("cor deve usar #RRGGBB")
    if not isinstance(ep["cenas"], list) or not ep["cenas"]:
        raise ValueError("cenas exige uma lista não vazia")
    if target and not args.check:
        suffixes = (".jpg", ".jpeg") if args.sheet else (".mp4",)
        if target.suffix.lower() not in suffixes:
            raise ValueError(f"extensão da saída deve ser {suffixes[0]}")
        target.parent.mkdir(parents=True, exist_ok=True)
    workdir = path.parent if args.check else target.parent
    with tempfile.TemporaryDirectory(prefix=".revista-", dir=workdir) as folder:
        tmp = Path(folder)
        scenes = []
        with (tmp/"audio.pcm").open("wb", buffering=0) as pcm:
            for idx, data in enumerate(ep["cenas"]):
                try:
                    scene = read_scene(data, path.parent)
                    Page(args.size, ep, scene, idx)
                    audio(scene, pcm)
                except (OSError, ValueError, Image.DecompressionBombError) as exc:
                    raise ValueError(f"cena {idx+1}: {exc}") from exc
                scenes.append(scene)
        if not args.check:
            inputs = {path} | {s.art for s in scenes} | {s.voice for s in scenes}
            if target.resolve() in inputs:
                raise ValueError("saída coincide com um arquivo de entrada")
            staged = tmp / ("folha.jpg" if args.sheet else "filme.mp4")
            produce(ep, scenes, args.size, tmp, staged, args.sheet)
            os.replace(staged, target)
    print(f"{len(scenes)} cenas · {sum(s.frames for s in scenes)/FPS:.3f} s · "
          f"{args.size}×{args.size*16//9} · {('entradas válidas' if args.check else target)}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, Image.DecompressionBombError) as error:
        sys.exit(f"Erro: {error}")
