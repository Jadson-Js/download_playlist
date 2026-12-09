#!/usr/bin/env python3
"""
Script para baixar playlists do YouTube usando yt-dlp.

Requisitos:
    pip install yt-dlp

Antes de rodar:
    - Coloque o arquivo de cookies exportado do YouTube na raiz do projeto
      com o nome "cookies.txt" (formato Netscape). 
    - Edite o array PLAYLISTS abaixo com as suas playlists e pastas de destino.
"""

import subprocess
import sys
import os

# ---------------------------------------------------------------------------
# CONFIGURAÇÃO: array de objetos com a URL da playlist e a pasta de destino
# ---------------------------------------------------------------------------
PLAYLISTS = [
    {
        "url_playlist": "https://youtube.com/playlist?list=PLIPdWI3qrWpuTQK0o4ddRfDIhfjbQi6LO&si=-RZcQnh7pZLOgYU0",
        "folder_name": "RAP",
    },
]

# Caminho do arquivo de cookies na raiz do projeto
COOKIES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cookies.txt")

# Pasta base onde as subpastas de cada playlist serão criadas
BASE_OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "downloads")


def contar_ja_baixados(archive_file: str) -> int:
    """
    Conta quantos itens já foram registrados no arquivo de archive.
    """
    if not os.path.isfile(archive_file):
        return 0

    with open(archive_file, "r", encoding="utf-8") as f:
        linhas = [linha.strip() for linha in f if linha.strip()]

    return len(linhas)


def montar_comando(url_playlist: str, output_dir: str, archive_file: str) -> list:
    """Monta o comando do yt-dlp com as flags estáveis para extração de áudio."""

    template_saida = os.path.join(output_dir, "%(playlist_index)s - %(title)s.%(ext)s")

    ja_baixados = contar_ja_baixados(archive_file)
    playlist_start = ja_baixados + 1

    if ja_baixados > 0:
        print(f"  → {ja_baixados} áudio(s) já baixado(s) anteriormente nessa playlist.")
        print(f"  → Retomando a partir do item #{playlist_start}.")

    comando = [
        "yt-dlp",
        url_playlist,

        # --- Saída ---
        "-o", template_saida,
        "--yes-playlist",

        # --- Retomada / bloqueio de duplicados ---
        "--download-archive", archive_file,
        "--playlist-start", str(playlist_start),

        # --- Formato estável: Baixa M4A e converte para MP3 ---
        "-f", "m4a/bestaudio/best",
        "--extract-audio",
        "--audio-format", "mp3",
        "--audio-quality", "0",
        
        # --- Estratégia Anti-Bloqueio (Usa o player incorporado para burlar DRM/403) ---
        "--extractor-args", "youtube:player_client=web_embedded",

        # --- Desafios JS do YouTube (Usa o Deno instalado no seu sistema) ---
        "--remote-components", "ejs:github",

        # --- Cookies ---
        "--cookies", COOKIES_FILE,

        # --- Anti-bloqueio / rate limiting ---
        "--sleep-requests", "1",
        "--sleep-interval", "5",
        "--max-sleep-interval", "15",
        "--limit-rate", "2M",
        "--retries", "10",
        "--fragment-retries", "10",
        "--retry-sleep", "linear=5:30:5",
        "--extractor-retries", "5",

        # --- Robustez / continuidade ---
        "--continue",
        "--no-overwrites",
        "--ignore-errors",
        "--no-abort-on-error",

        # --- Metadados Puros (Sem baixar a imagem da miniatura) ---
        "--embed-metadata",
        "--add-metadata",

        # --- User-Agent normal ---
        "--user-agent",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    ]

    return comando


def baixar_playlist(item: dict):
    url = item["url_playlist"]
    folder = item["folder_name"]
    output_dir = os.path.join(BASE_OUTPUT_DIR, folder)

    os.makedirs(output_dir, exist_ok=True)

    archive_file = os.path.join(output_dir, "archive.txt")

    print(f"\n{'=' * 60}")
    print(f"Baixando Áudios: {url}")
    print(f"Pasta destino: {output_dir}")
    print(f"{'=' * 60}\n")

    comando = montar_comando(url, output_dir, archive_file)

    try:
        subprocess.run(comando, check=True)
        print(f"\n✔ Playlist concluída: {folder}")
    except subprocess.CalledProcessError as e:
        print(f"\n✘ Erro ao baixar a playlist '{folder}': {e}")
    except FileNotFoundError:
        print(
            "\n✘ yt-dlp não encontrado. Instale com: pip install yt-dlp "
            "(certifique-se de que está no PATH)."
        )
        sys.exit(1)


def main():
    if not os.path.isfile(COOKIES_FILE):
        print(
            f"⚠ Aviso: arquivo de cookies não encontrado em '{COOKIES_FILE}'.\n"
            "  O download pode falhar ou ser bloqueado pelo YouTube sem ele.\n"
        )

    for item in PLAYLISTS:
        baixar_playlist(item)

    print("\nTodas as playlists foram processadas com sucesso em MP3 (Sem miniaturas).")


if __name__ == "__main__":
    main()