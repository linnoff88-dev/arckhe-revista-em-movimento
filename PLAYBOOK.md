# Faça sua revista se mover

O kit usa o mesmo motor para os dois episódios. Para criar outro, você muda o manifesto e os arquivos de arte e voz.

```text
História → cenas JPEG + voz → manifesto → folha de amostras → MP4
```

## Antes de começar

O exemplo foi montado em Linux com Python 3.12, Pillow 10.2 e FFmpeg 6.1. A montagem local usa software gratuito e pode rodar sem internet depois da instalação. A criação de novas ilustrações depende da ferramenta que você escolher.

## Arquivos

| Caminho | Uso |
|---|---|
| `motor.py` | Lê as cenas, anima o enquadramento, compõe as falas e exporta o vídeo |
| `requirements.txt` | Dependência de composição |
| `episodios/eddie-devagar-v2/` | Primeiro episódio, com manifesto, arte e voz |
| `episodios/ultimo-trem-v2/` | Segundo episódio, com o mesmo formato |
| `guia/` | Guia em três idiomas e os curtas prontos para assistir |

## 1. Faça o exemplo rodar

⚙️ Comece numa pasta vazia com Git, Python e FFmpeg instalados.

```bash
git clone https://github.com/linnoff88-dev/arckhe-revista-em-movimento.git
cd revista-em-movimento
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
mkdir -p saida
python3 motor.py episodios/eddie-devagar-v2/episodio.json --check
```

A validação deve mostrar seis cenas e a mensagem `entradas válidas`.

## 2. Crie a sequência

🧠 Abra o Codex com o GPT‑6.2 Astra pela assinatura. Use este pedido como ponto de partida.

> Leia o README e o manifesto de um dos episódios. Transforme minha ideia em uma abertura com conflito, uma sequência de ações e uma resolução que apareça na imagem. Para cada quadro, sugira a composição visual, a frase narrada e o ponto de foco da câmera. Reserve o balão para diálogos curtos. Use as imagens e gravações que eu fornecer. Minha história é [sua ideia].

Crie `episodios/minha-historia/` e salve a arte, as gravações e o manifesto `episodio.json` nessa pasta. Um manifesto de uma cena fica assim.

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

O motor só encontra arquivos cujos nomes batem com o manifesto. A câmera lê [x, y] em proporções da imagem e a voz pode estender a duração da cena.

No Codex, abra a raiz do kit, onde está o arquivo `motor.py`. Depois de salvar os três arquivos, valide seu episódio.

```bash
python3 motor.py episodios/minha-historia/episodio.json --check
```

## 3. Confira a página antes de exportar

⚙️ Veja as imagens no começo e no fim de cada cena.

```bash
python3 motor.py episodios/ultimo-trem-v2/episodio.json --size 540 --sheet saida/trem-folha.jpg
```

Para conferir seu próprio curta, troque `ultimo-trem-v2` por `minha-historia` no caminho do manifesto.

Se o balão cobrir um rosto, mude a posição no manifesto e gere outra folha. Se o texto couber só com letra pequena, corte palavras e gere novamente.

## 4. Exporte e confira

⚙️ Renderize e leia os dados do vídeo.

```bash
python3 motor.py episodios/ultimo-trem-v2/episodio.json --out saida/ultimo-trem.mp4
ffprobe -v error -show_entries stream=codec_name,width,height saida/ultimo-trem.mp4
```

Para exportar seu curta, troque `ultimo-trem-v2` por `minha-historia` nos caminhos do exemplo.

O arquivo tem vídeo H.264 de 1080 × 1920 e áudio AAC. Assista no celular e confira a ordem das ações, os balões e o fim de cada fala.

Com o episódio novo na pasta indicada, use estes comandos para conferir e fazer a montagem.

```bash
python3 motor.py episodios/minha-historia/episodio.json --size 540 --sheet saida/minha-historia.jpg
python3 motor.py episodios/minha-historia/episodio.json --out saida/minha-historia.mp4
```

## Rodar novamente

O render começa sob demanda. Cada execução imprime o resultado no terminal. Para diagnosticar uma falha, use `--check` e leia o número da cena no erro. Se a cena estiver silenciosa, confirme se tem `voz` no manifesto e se o arquivo tem sinal. Se a fala final for longa demais, meça o áudio antes de renderizar.
