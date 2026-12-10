# Revista em Movimento

![Revista em Movimento](guia/assets/banner.jpg)

[Português](README.md) · [English](README.en.md) · [Español](README.es.md) · [Guide and short films](guia/en/index.html) · [Playbook](PLAYBOOK.en.md)

## What it is

Revista em Movimento is a free INEMA kit for turning a story into a narrated vertical short with a comic-book look. You provide the illustrations and voice recordings, and the program animates the framing, creates the captions, and exports the video. The two finished episodes show how the same program can handle different stories.

- [The Slowest Gunslinger in the West](guia/assets/eddie-devagar-v2.mp4) — Eddie Devagar faces a showdown at noon.
- [The Last Train from Santa Poeira](guia/assets/ultimo-trem-v2.mp4) — Rosa needs to get the engineer's attention before the train goes by without stopping.

GPT‑6.2 Astra in Codex wrote the video assembly engine. The examples use illustrations from Codex ImageGen and locally generated narration from inemavox. You can render them with the files included in the kit.

## The process from start to finish

1. 🧠 Break your story into panels. Choose one action or reveal per panel. Ask Astra for help using the prompt template in the [Playbook](PLAYBOOK.en.md).
2. 🧠 Prepare one JPEG per scene. Record one voice file per scene and put both files alongside the manifest, the JSON file that describes the episode.
3. ⚙️ Validate the inputs and generate a contact sheet. Check how the camera crops the artwork and where each speech bubble lands.
4. ⚙️ Render the short and check the narration and margins on your phone.

## Installation

Tested on Linux with Python 3.12, Pillow 10.2, and FFmpeg 6.1. Use Python 3.10 or later and make sure FFmpeg with libx264 is available from the terminal.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
ffmpeg -version
```

Run the following commands from the repository root.

```bash
python motor.py episodios/eddie-devagar-v2/episodio.json --check
python motor.py episodios/eddie-devagar-v2/episodio.json --size 540 --sheet saida/eddie-folha.jpg
python motor.py episodios/eddie-devagar-v2/episodio.json --out saida/eddie-devagar.mp4
python motor.py episodios/ultimo-trem-v2/episodio.json --out saida/ultimo-trem.mp4
```

The default is 1080 × 1920 at 24 frames per second. Use `--size 540` for a lower-resolution preview. The engine extends a scene when a voice recording runs longer than the requested duration. The contact sheet shows the first and last frame of each scene.

## Adapt an episode

Copy a folder from `episodios/`. Replace the images and voice recordings, then edit `episodio.json`. `segundos` sets the minimum duration. The optional `camera` field takes `[x,y]` coordinates from 0 to 1, measured from the top-left corner. `balao` is optional, and you can set its position with `balao_lado` and `balao_y`. Omit `voz` to make the scene silent.

The revised editions include the full narration in each episode's `narracao.txt`. Use `balao_em` to set when a speech bubble appears, in seconds from the start of the scene. The guide's CC menu offers full captions in Portuguese.
