<div align="center">

# 🎙️ Instagram Inspector (CLI & Servidor MCP)

**Extrator local gratuito e offline para legendas, metadados e transcrição de áudio de mídias públicas — feito para agentes de IA.**

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![MCP Server](https://img.shields.io/badge/MCP-FastMCP-0091FF?style=for-the-badge)](https://modelcontextprotocol.io/)
[![Whisper Offline](https://img.shields.io/badge/Transcri%C3%A7%C3%A3o-faster--whisper-10B981?style=for-the-badge)](https://github.com/SYSTRAN/faster-whisper)
[![License: MIT](https://img.shields.io/badge/Licen%C3%A7a-MIT-F59E0B?style=for-the-badge)](LICENSE)

</div>

---

## 💡 Por que este projeto existe?

Quando agentes de IA analisam vídeos usando automação de navegador, eles costumam tirar dezenas de *screenshots* em sequência apenas para ler legendas na tela — o que consome **muitos tokens**, leva vários minutos e gera custo desnecessário.

O **Instagram Inspector** resolve isso entregando **texto puro e estruturado** diretamente no terminal ou via **Model Context Protocol (MCP)**, com **custo R$ 0,00 de API**.

| Abordagem | Consumo de Tokens | Custo de Transcrição | Velocidade | Saída para IA |
| :--- | :---: | :---: | :---: | :--- |
| **Navegador + Múltiplos Prints** | 🔴 Muito alto (imagens) | Depende do modelo de visão | Lenta | Imagens PNG |
| **Instagram Inspector (Local)** | 🟢 Mínimo (texto puro) | **R$ 0,00 (offline CPU)** | **Segundos** | JSON estruturado + timestamps |

---

## 🧱 Arquitetura

```mermaid
flowchart LR
    A["🔗 Link Público"] --> B["yt-dlp<br/>(Metadados + Áudio)"]
    B -->|Vídeo / Reel| C["ffmpeg<br/>(WAV 16 kHz mono)"]
    C --> D["faster-whisper<br/>(Transcrição local CPU)"]
    B -->|Carrossel só de imagem| E["Fallback OpenGraph<br/>(Autor + Legenda)"]
    D --> F["📄 JSON Estruturado<br/>(CLI ou Servidor MCP)"]
    E --> F
```

---

## ✨ Recursos Principais

- **💸 Custo zero de transcrição:** utiliza `faster-whisper` (`int8` em CPU) rodando 100% na sua máquina.
- **🔌 Pronto para Agentes de IA (`FastMCP`):** conecta-se facilmente ao Antigravity, Claude Desktop, Cursor ou qualquer cliente compatível com MCP.
- **🖼️ Suporte a carrosséis estáticos:** quando um post contém apenas imagens, aciona automaticamente um *fallback* leve via meta tags OpenGraph.
- **⏱️ Transcrição com timestamps:** retorna o texto completo (`transcript`), idioma detectado e segmentos com tempo exato (`start` / `end`).
- **🔐 Cookies opcionais:** aceita `--cookies-from-browser` ou `IG_COOKIES_FILE` quando você precisar acessar conteúdo com sessão própria autorizada.

---

## ⚙️ Pré-requisitos

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** (gerenciador de pacotes e ambientes)
- **ffmpeg** disponível no `PATH`

## 🚀 Instalação

```bash
git clone https://github.com/WandMei/instagram-inspector-mcp.git
cd instagram-inspector-mcp
uv sync
```

---

## 🛠️ Como Usar

### 1. Via Linha de Comando (CLI)

**Inspecionar um vídeo/Reel (extrai legenda + transcreve áudio localmente):**
```bash
uv run ig-inspect "https://www.instagram.com/reel/EXEMPLO/" --model small
```

**Extrair apenas legenda e metadados (sem baixar áudio):**
```bash
uv run ig-inspect "https://www.instagram.com/p/EXEMPLO/" --no-transcribe
```

**Usar cookies do navegador (opcional, para acesso pessoal autenticado):**
```bash
uv run ig-inspect "https://www.instagram.com/p/EXEMPLO/" --cookies-from-browser chrome
```

### 2. Como Servidor MCP (`FastMCP`)

Adicione a configuração abaixo no seu cliente MCP (Antigravity, Claude Desktop, Cursor, etc.):

```json
{
  "mcpServers": {
    "instagram-inspector": {
      "command": "uv",
      "args": [
        "--directory",
        "/caminho/para/instagram-inspector-mcp",
        "run",
        "ig-mcp"
      ]
    }
  }
}
```

**Ferramenta exposta ao agente:**
- `inspect_instagram(url, transcribe=True, model_size="small", cookies_from_browser=None)`

---

## 📦 Exemplo de Retorno (JSON)

```json
{
  "url": "https://www.instagram.com/reel/EXEMPLO/",
  "id": "EXEMPLO",
  "author": "Criador Exemplo",
  "is_video": true,
  "caption": "5 efeitos visuais que elevam a percepção de valor de um site...",
  "language": "pt",
  "transcript": "Cinco efeitos que deixam seu site com cara de caro...",
  "segments": [
    {
      "start": 0.0,
      "end": 3.56,
      "text": "Cinco efeitos que deixam seu site com cara de caro."
    }
  ]
}
```

---

## 🧪 Desenvolvimento e Testes

```bash
uv sync --extra dev
uv run pytest -v
```

---

## ⚠️ Aviso de Uso

Esta ferramenta foi desenvolvida para **produtividade pessoal, acessibilidade e fluxos educacionais** em conteúdos públicos. Respeite sempre os Termos de Uso da plataforma e a legislação aplicável de direitos autorais e privacidade; evite coletas automatizadas em alta frequência.

---

<div align="center">
  Desenvolvido por <strong>Alcateia Tecnologia</strong> • Licença <a href="LICENSE">MIT</a>
</div>
