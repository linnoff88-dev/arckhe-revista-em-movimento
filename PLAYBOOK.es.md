# Dale movimiento a tu cómic

El kit usa el mismo motor para los dos episodios. Para crear otro, modifica el manifiesto y sustituye los archivos de ilustración y de voz.

```text
Historia → escenas en JPEG + grabaciones de voz → manifiesto → hoja de muestras → MP4
```

## Antes de empezar

El ejemplo se montó en Linux con Python 3.12, Pillow 10.2 y FFmpeg 6.1. El montaje local usa software gratuito y puede funcionar sin internet después de la instalación. Puedes crear nuevas ilustraciones con la herramienta que elijas.

## Archivos

| Ruta | Uso |
|---|---|
| `motor.py` | Lee las escenas, anima el encuadre, monta las intervenciones de voz y exporta el vídeo |
| `requirements.txt` | Dependencia para el montaje |
| `episodios/eddie-devagar-v2/` | Primer episodio, con su manifiesto, ilustraciones y grabaciones de voz |
| `episodios/ultimo-trem-v2/` | Segundo episodio, con el mismo formato |
| `guia/` | Guía en tres idiomas y cortos listos para ver |

## 1. Ejecuta el ejemplo

⚙️ Empieza en una carpeta vacía con Git, Python y FFmpeg instalados.

```bash
git clone https://github.com/linnoff88-dev/arckhe-revista-em-movimento.git
cd revista-em-movimento
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p saida
python3 motor.py episodios/eddie-devagar-v2/episodio.json --check
```

La validación debe indicar que hay seis escenas y mostrar el mensaje `entradas válidas`.

## 2. Crea la secuencia

🧠 Abre Codex y usa GPT‑6.2 Astra con tu suscripción. Usa esta solicitud como punto de partida.

> Lee el README y el manifiesto de uno de los episodios. Convierte mi idea en una historia con un conflicto inicial, una secuencia de acciones y una resolución que se entienda al ver la imagen. Para cada viñeta, sugiere la composición visual, la frase narrada y el punto de enfoque de la cámara. Reserva los bocadillos para diálogos breves. Usa las imágenes y grabaciones que te proporcione. Mi historia es [tu idea].

Crea `episodios/minha-historia/` y guarda allí las ilustraciones, las grabaciones y el manifiesto `episodio.json`. Un manifiesto de una sola escena tiene este aspecto.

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

Los nombres de los archivos deben coincidir con los del manifiesto. La cámara interpreta [x, y] como proporciones del ancho y el alto de la imagen, y la grabación de voz puede alargar la escena.

En Codex, abre la carpeta raíz del kit, donde está `motor.py`. Después de guardar los tres archivos, valida tu episodio.

```bash
python3 motor.py episodios/minha-historia/episodio.json --check
```

## 3. Revisa la hoja de muestras antes de exportar

⚙️ Revisa las imágenes del principio y del final de cada escena.

```bash
python3 motor.py episodios/ultimo-trem-v2/episodio.json --size 540 --sheet saida/trem-folha.jpg
```

Para revisar tu propio corto, sustituye `ultimo-trem-v2` por `minha-historia` en la ruta del manifiesto.

Si un bocadillo tapa una cara, cambia su posición en el manifiesto y genera otra hoja. Si el texto solo cabe con letra pequeña, recorta algunas palabras y vuelve a generar la hoja.

## 4. Exporta y comprueba el vídeo

⚙️ Renderiza el vídeo y consulta los datos del archivo.

```bash
python3 motor.py episodios/ultimo-trem-v2/episodio.json --out saida/ultimo-trem.mp4
ffprobe -v error -show_entries stream=codec_name,width,height saida/ultimo-trem.mp4
```

Para exportar tu corto, sustituye `ultimo-trem-v2` por `minha-historia` en las rutas del ejemplo.

El archivo contiene vídeo H.264 de 1080 × 1920 y audio AAC. Velo en el móvil y comprueba el orden de las acciones, los bocadillos y el final de cada intervención.

Con el episodio nuevo en la carpeta indicada, usa estos comandos para revisarlo y montarlo.

```bash
python3 motor.py episodios/minha-historia/episodio.json --size 540 --sheet saida/minha-historia.jpg
python3 motor.py episodios/minha-historia/episodio.json --out saida/minha-historia.mp4
```

## Volver a ejecutar el renderizado

El renderizado comienza cuando lo solicitas. Cada ejecución muestra el resultado en la terminal. Para diagnosticar un fallo, usa `--check` y busca el número de escena en el mensaje de error. Si una escena está en silencio, comprueba que el manifiesto incluya `voz` y que el archivo tenga señal de audio. Si la última intervención es demasiado larga, mide la duración de la grabación antes de renderizar.
