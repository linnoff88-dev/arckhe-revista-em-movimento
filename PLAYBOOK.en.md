# Bring your comic to life

The kit uses the same engine for both episodes. To create another one, update the manifest and replace the artwork and voice files.

```text
Story → JPEG scenes + voice recordings → manifest → contact sheet → MP4
```

## Before you start

The example was put together on Linux with Python 3.12, Pillow 10.2, and FFmpeg 6.1. The local assembly process uses free software and can run offline after installation. You can create new illustrations with the tool of your choice.

## Files

| Path | Purpose |
|---|---|
| `motor.py` | Reads the scenes, animates the framing, assembles the spoken lines, and exports the video |
| `requirements.txt` | Dependency for video assembly |
| `episodios/eddie-devagar-v2/` | First episode, with its manifest, artwork, and voice recordings |
| `episodios/ultimo-trem-v2/` | Second episode, in the same format |
| `guia/` | Guide in three languages and finished shorts to watch |

## 1. Run the example

⚙️ Start in an empty folder with Git, Python, and FFmpeg installed.

```bash
git clone https://github.com/linnoff88-dev/arckhe-revista-em-movimento.git
cd revista-em-movimento
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p saida
python3 motor.py episodios/eddie-devagar-v2/episodio.json --check
```

The validation should report six scenes and display the message `entradas válidas`.

## 2. Create the sequence

🧠 Open Codex and use GPT‑6.2 Astra through your subscription. Use this prompt as a starting point.

> Read the README and the manifest for one of the episodes. Turn my idea into a story with an opening conflict, a sequence of actions, and a resolution that comes across visually. For each panel, suggest the visual composition, the narrated line, and the camera's focal point. Save speech bubbles for short dialogue. Use the images and recordings I provide. My story is [your idea].

Create `episodios/minha-historia/` and save the artwork, recordings, and `episodio.json` manifest there. A one-scene manifest looks like this.

```json
{
  "titulo": "A carta no deserto",
  "edicao": "03",
  "cor": "#B44730",
  "cenas": [
    {
      "arte": "01.jpg",
      "voz": "01.wav",
      "segundos": 4.2,
      "texto": "O vento trouxe uma carta sem remetente.",
      "camera": [0.48, 0.55]
    }
  ]
}
```

The filenames must match the names in the manifest. The camera interprets [x, y] as fractions of the image width and height, and the voice recording can extend the scene's duration.

In Codex, open the kit root folder, which contains `motor.py`. After saving all three files, validate your episode.

```bash
python3 motor.py episodios/minha-historia/episodio.json --check
```

## 3. Check the contact sheet before exporting

⚙️ Review the images at the start and end of each scene.

```bash
python3 motor.py episodios/ultimo-trem-v2/episodio.json --size 540 --sheet saida/trem-folha.jpg
```

To check your own short, replace `ultimo-trem-v2` with `minha-historia` in the manifest path.

If a speech bubble covers a face, move it in the manifest and generate a new contact sheet. If the text only fits at a small font size, cut a few words and generate the sheet again.

## 4. Export and review

⚙️ Render the video and inspect its file properties.

```bash
python3 motor.py episodios/ultimo-trem-v2/episodio.json --out saida/ultimo-trem.mp4
ffprobe -v error -show_entries stream=codec_name,width,height saida/ultimo-trem.mp4
```

To export your own short, replace `ultimo-trem-v2` with `minha-historia` in the example paths.

The file contains 1080 × 1920 H.264 video and AAC audio. Watch it on your phone and check the order of events, the speech bubbles, and the end of each spoken line.

With the new episode in the indicated folder, run these commands to check and render it.

```bash
python3 motor.py episodios/minha-historia/episodio.json --size 540 --sheet saida/minha-historia.jpg
python3 motor.py episodios/minha-historia/episodio.json --out saida/minha-historia.mp4
```

## Run it again

Rendering starts on demand. Each run prints its result in the terminal. To diagnose a failure, use `--check` and look for the scene number in the error message. If a scene is silent, check that the manifest includes `voz` and that the file contains an audio signal. If the final line is too long, measure the recording's duration before rendering.
