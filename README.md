# Revista em Movimento

![Revista em Movimento](guia/assets/banner.jpg)

[English](README.en.md) · [Español](README.es.md) · [Guia e curtas](guia/index.html) · [Playbook](PLAYBOOK.md)

## O que é

Revista em Movimento é um kit grátis do INEMA para transformar uma história em um curta vertical narrado, com aparência de revista em quadrinhos. Você fornece as ilustrações e a voz, e o programa anima o enquadramento, monta as legendas e exporta o vídeo. Os dois episódios prontos mostram como o mesmo programa serve para histórias diferentes.

- [O pistoleiro mais lento do Oeste](guia/assets/eddie-devagar-v2.mp4) — Eddie Devagar e um duelo ao meio-dia.
- [O último trem de Santa Poeira](guia/assets/ultimo-trem-v2.mp4) — Rosa precisa chamar a atenção do maquinista antes que o trem passe direto.

O GPT‑6.2 Astra, no Codex, escreveu o motor de montagem. Os exemplos usam ilustrações do Codex ImageGen e narração local do inemavox. O render funciona com os arquivos incluídos no kit.

## O processo, do início ao fim

1. 🧠 Divida a história em quadros. Escolha uma ação ou revelação por quadro. Peça a ajuda do Astra com o modelo de pedido em [PLAYBOOK.md](PLAYBOOK.md).
2. 🧠 Separe um JPEG por cena. Grave um arquivo de voz por cena e coloque os dois junto do manifesto, o arquivo JSON que descreve o episódio.
3. ⚙️ Valide e componha uma folha de amostras. Confira onde a câmera corta a arte e onde cai o balão.
4. ⚙️ Renderize o curta e confira a narração e as margens no celular.

## Instalação técnica

Testado em Linux com Python 3.12, Pillow 10.2 e FFmpeg 6.1. Use Python 3.10 ou superior e FFmpeg com libx264 acessível pelo terminal.

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
ffmpeg -version
```

Os comandos abaixo rodam a partir da raiz do repositório.

```bash
python motor.py episodios/eddie-devagar-v2/episodio.json --check
python motor.py episodios/eddie-devagar-v2/episodio.json --size 540 --sheet saida/eddie-folha.jpg
python motor.py episodios/eddie-devagar-v2/episodio.json --out saida/eddie-devagar.mp4
python motor.py episodios/ultimo-trem-v2/episodio.json --out saida/ultimo-trem.mp4
```

O padrão é 1080 × 1920, com 24 quadros por segundo. Use `--size 540` para uma prévia mais leve. O motor preserva falas que ultrapassam a duração pedida. A folha mostra o primeiro e o último quadro de cada cena.

## Adaptar um episódio

Copie uma pasta de `episodios/`. Troque as imagens e as falas e edite o `episodio.json`. `segundos` é a duração mínima. `camera` opcional recebe `[x,y]` de 0 a 1, a partir do canto superior esquerdo. `balao` é opcional e aceita `balao_lado` e `balao_y`. Omitir `voz` produz uma cena silenciosa.

Na edição revisada, a transcrição narrada está no arquivo `narracao.txt` de cada episódio. Use `balao_em` para marcar, em segundos a partir do início da cena, quando uma fala aparece no balão. O botão CC dos players abre a legenda integral.
