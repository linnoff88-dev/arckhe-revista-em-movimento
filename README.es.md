# Revista em Movimento

![Revista em Movimento](guia/assets/banner.jpg)

[Português](README.md) · [English](README.en.md) · [Español](README.es.md) · [Guía y cortos](guia/es/index.html) · [Manual práctico](PLAYBOOK.es.md)

## Qué es

Revista em Movimento es un kit gratuito de INEMA para convertir una historia en un corto vertical narrado con estética de cómic. Tú aportas las ilustraciones y las grabaciones de voz, y el programa anima el encuadre, genera los subtítulos y exporta el vídeo. Los dos episodios terminados muestran cómo el mismo programa sirve para contar historias distintas.

- [El pistolero más lento del Oeste](guia/assets/eddie-devagar-v2.mp4) — Eddie Devagar se enfrenta a un duelo al mediodía.
- [El último tren de Santa Poeira](guia/assets/ultimo-trem-v2.mp4) — Rosa tiene que llamar la atención del maquinista antes de que el tren pase de largo.

GPT‑6.2 Astra escribió el motor de montaje en Codex. Los ejemplos usan ilustraciones de Codex ImageGen y narración generada localmente con inemavox. Puedes renderizarlos con los archivos incluidos en el kit.

## El proceso de principio a fin

1. 🧠 Divide la historia en viñetas. Elige una acción o revelación por viñeta. Pide ayuda a Astra con el modelo de solicitud del [manual práctico](PLAYBOOK.es.md).
2. 🧠 Prepara un JPEG por escena. Graba un archivo de voz por escena y coloca ambos archivos junto al manifiesto, el archivo JSON que describe el episodio.
3. ⚙️ Valida los archivos y genera una hoja de muestras. Comprueba cómo la cámara recorta la ilustración y dónde queda cada bocadillo.
4. ⚙️ Renderiza el corto y comprueba la narración y los márgenes en el móvil.

## Instalación

Probado en Linux con Python 3.12, Pillow 10.2 y FFmpeg 6.1. Usa Python 3.10 o posterior y asegúrate de que FFmpeg con libx264 esté disponible desde la terminal.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
ffmpeg -version
```

Ejecuta los siguientes comandos desde la raíz del repositorio.

```bash
python motor.py episodios/eddie-devagar-v2/episodio.json --check
python motor.py episodios/eddie-devagar-v2/episodio.json --size 540 --sheet saida/eddie-folha.jpg
python motor.py episodios/eddie-devagar-v2/episodio.json --out saida/eddie-devagar.mp4
python motor.py episodios/ultimo-trem-v2/episodio.json --out saida/ultimo-trem.mp4
```

La configuración predeterminada es de 1080 × 1920 a 24 fotogramas por segundo. Usa `--size 540` para obtener una vista previa de menor resolución. El motor alarga la escena si la grabación de voz supera la duración indicada. La hoja de muestras muestra el primer y el último fotograma de cada escena.

## Adaptar un episodio

Copia una carpeta de `episodios/`. Sustituye las imágenes y las grabaciones de voz y edita `episodio.json`. `segundos` indica la duración mínima. El campo opcional `camera` recibe coordenadas `[x,y]` de 0 a 1, medidas desde la esquina superior izquierda. `balao` es opcional y puedes ajustar su posición con `balao_lado` y `balao_y`. Omite `voz` para crear una escena silenciosa.

Las ediciones revisadas incluyen la narración completa en el archivo `narracao.txt` de cada episodio. Usa `balao_em` para fijar cuándo aparece un bocadillo, en segundos desde el comienzo de la escena. El menú CC de la guía ofrece subtítulos completos en portugués.
