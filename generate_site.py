#!/usr/bin/env python3
"""
Gera os arquivos públicos do GitHub Pages a partir de events-data.json.

Arquivos gerados:
- index.html
- embed.html
- penha.html
- outras.html
- geral.html
- noivos.html
- events.json

Este arquivo não consulta a API do Sympla e não utiliza SYMPLA_API_KEY.
"""

import json
import sys
from pathlib import Path
from typing import Any


DATA_FILE = Path("events-data.json")

CATEGORIES = {
    "penha": "Igreja da Penha",
    "outras": "Fora da Basílica",
    "geral": "Pais e Padrinhos - Geral",
    "noivos": "Curso de Noivos",
}


GENERATOR_CSS = """
:root {
    --navy: #123553;
    --navy-dark: #0d2b45;
    --pink: #e6a0c1;
    --pink-dark: #af3e76;
    --soft: #f3f7fb;
    --line: #dce4eb;
    --text: #16334f;
    --muted: #667b8c;
    --white: #ffffff;
}

* {
    box-sizing: border-box;
}

html {
    color-scheme: light;
}

body {
    margin: 0;
    background: var(--soft);
    color: var(--text);
    font-family: "Montserrat", Arial, sans-serif;
    line-height: 1.6;
}

button,
input,
select,
textarea {
    font: inherit;
}

.shell {
    width: min(calc(100% - 28px), 1180px);
    margin: auto;
    padding: 24px 0;
}

.panel {
    margin: 18px 0;
    padding: 24px;
    border: 1px solid var(--line);
    border-radius: 12px;
    background: var(--white);
    box-shadow: 0 14px 36px rgba(18, 53, 83, 0.08);
}

.panel h1,
.panel h2,
.panel p {
    margin-top: 0;
}

.grid {
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 15px;
}

.field {
    display: grid;
    gap: 6px;
}

.field label {
    font-size: 0.86rem;
    font-weight: 700;
}

.field input,
.field select {
    width: 100%;
    padding: 10px;
    border: 1px solid #ccd6e0;
    border-radius: 7px;
    background: #ffffff;
    color: var(--text);
}

.range-value {
    color: var(--pink-dark);
    font-weight: 700;
}

.preview {
    min-height: 360px;
    padding: 8px;
    overflow: hidden;
    border-radius: 10px;
    background: #f8fafc;
}

.preview iframe {
    display: block;
    width: 100%;
    min-height: 360px;
    border: 0;
}

.code {
    width: 100%;
    min-height: 140px;
    padding: 12px;
    border: 1px solid #ccd6e0;
    border-radius: 7px;
    font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
    font-size: 13px;
    line-height: 1.45;
    resize: vertical;
}

.actions {
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
    margin-top: 12px;
}

.action {
    padding: 11px 22px;
    border: 1px solid transparent;
    border-radius: 7px;
    background: var(--navy);
    color: var(--white);
    font-weight: 700;
    cursor: pointer;
}

.action:hover {
    background: var(--pink-dark);
}

.action-secondary {
    border-color: var(--navy);
    background: var(--white);
    color: var(--navy);
}

.action-secondary:hover {
    background: var(--soft);
    color: var(--navy);
}

.hint {
    margin-top: 18px;
    color: var(--muted);
    font-size: 0.9rem;
}

.legacy-links {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
}

.legacy-links a {
    padding: 8px 14px;
    border: 1px solid var(--line);
    border-radius: 7px;
    color: var(--navy);
    font-size: 0.9rem;
    font-weight: 700;
    text-decoration: none;
}

.legacy-links a:hover {
    border-color: var(--pink-dark);
    color: var(--pink-dark);
}

@media (max-width: 700px) {
    .grid {
        grid-template-columns: 1fr;
    }

    .shell {
        width: min(calc(100% - 20px), 1180px);
        padding: 10px 0;
    }

    .panel {
        padding: 18px;
    }
}
""".strip()


EVENTS_CSS = """
* {
    box-sizing: border-box;
}

html,
body {
    margin: 0;
    background: transparent;
    color: #16334f;
    font-family: "Montserrat", Arial, sans-serif;
}

.events-root {
    width: 100%;
    padding: 8px;
}

.event-list {
    display: flex;
    flex-wrap: wrap;
    justify-content: center;
    gap: 12px;
}

.event-button {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 48px;
    text-align: center;
    text-decoration: none;
    font-weight: 700;
    line-height: 1.35;
    transition:
        background-color 0.2s ease,
        border-color 0.2s ease,
        color 0.2s ease,
        transform 0.2s ease,
        box-shadow 0.2s ease;
}

.event-button:hover {
    transform: translateY(-1px);
}

.month-section {
    padding: 10px;
}

.month-section h2 {
    margin: 0 0 18px;
    color: #123553;
    font-size: 18px;
    text-align: center;
}

.empty-state {
    padding: 32px;
    color: #667b8c;
    text-align: center;
}

@media (max-width: 600px) {
    .event-list {
        display: grid;
        grid-template-columns: 1fr;
    }

    .event-button {
        width: 100%;
    }
}
""".strip()


def load_data() -> dict[str, Any]:
    """Carrega o resultado gerado por sympla_processor.py."""

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            "events-data.json não foi encontrado. "
            "Execute sympla_processor.py antes de generate_site.py."
        )

    with DATA_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict):
        raise ValueError("events-data.json não contém um objeto JSON válido.")

    return data


def write_file(filename: str, content: str) -> None:
    """Grava um arquivo UTF-8 na raiz do repositório."""

    Path(filename).write_text(content, encoding="utf-8")


def get_fragments(data: dict[str, Any]) -> dict[str, str]:
    """Seleciona os fragmentos HTML das quatro categorias."""

    empty_message = (
        '<div class="empty-state">'
        "Nenhum evento disponível no momento."
        "</div>"
    )

    fragments: dict[str, str] = {}

    for category in CATEGORIES:
        value = data.get(f"html_{category}", empty_message)

        if not isinstance(value, str) or not value.strip():
            value = empty_message

        fragments[category] = value

    return fragments


def build_embed_html(fragments: dict[str, str]) -> str:
    """
    Cria o endpoint permanente de incorporação.

    O conteúdo dos eventos é atualizado pelo GitHub Actions,
    mas a URL do iframe permanece igual.
    """

    fragments_json = json.dumps(
        fragments,
        ensure_ascii=False,
    )

    template = """<!doctype html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1"
    >

    <title>Eventos Sympla</title>

    <style>
__EVENTS_CSS__
    </style>
</head>

<body>
    <main
        id="events-root"
        class="events-root"
        aria-live="polite"
    ></main>

    <script>
        const fragments = __FRAGMENTS_JSON__;

        const query = new URLSearchParams(
            window.location.search
        );

        const requestedType = query.get("type");

        const type = Object.prototype.hasOwnProperty.call(
            fragments,
            requestedType
        )
            ? requestedType
            : "penha";

        const presets = {
            novo: {
                background: "#e6a0c1",
                color: "#0d2b45",
                hover: "#efb3cf",
                radius: 7,
                border: "1px solid transparent",
                shadow: "none",
                padding: "11px 22px"
            },

            antigo: {
                background: "#ffffff",
                color: "#003448",
                hover: "#f2f2f2",
                radius: 5,
                border: "0 solid transparent",
                shadow: "0 1px 4px #0009",
                padding: "12px 20px"
            },

            classico: {
                background: "#ffffff",
                color: "#003448",
                hover: "#a2d2ff",
                radius: 25,
                border: "0",
                shadow: "0 4px 8px rgba(0, 0, 0, 0.15)",
                padding: "12px 20px"
            },

            solido: {
                background: "#123553",
                color: "#ffffff",
                hover: "#af3e76",
                radius: 7,
                border: "0",
                shadow: "none",
                padding: "11px 22px"
            },

            contorno: {
                background: "transparent",
                color: "#123553",
                hover: "#f3f7fb",
                radius: 7,
                border: "1px solid #123553",
                shadow: "none",
                padding: "11px 22px"
            }
        };

        const requestedModel = query.get("model");
        const preset = presets[requestedModel] || presets.novo;

        function safeColor(name, fallback) {
            const value = query.get(name) || "";

            return /^#[0-9a-f]{6}$/i.test(value)
                ? value
                : fallback;
        }

        function safeNumber(
            name,
            fallback,
            minimum,
            maximum
        ) {
            const value = Number(query.get(name));

            if (!Number.isFinite(value)) {
                return fallback;
            }

            return Math.min(
                maximum,
                Math.max(minimum, value)
            );
        }

        const background = safeColor(
            "bg",
            preset.background
        );

        const textColor = safeColor(
            "color",
            preset.color
        );

        const hoverColor = safeColor(
            "hover",
            preset.hover
        );

        const radius = safeNumber(
            "radius",
            preset.radius,
            0,
            50
        );

        const fontSize = safeNumber(
            "font",
            14,
            11,
            24
        );

        const width = query.get("width") === "full"
            ? "100%"
            : "auto";

        const customStyle = document.createElement(
            "style"
        );

        customStyle.textContent = `
            .event-button {
                background: ${background};
                color: ${textColor};
                border: ${preset.border};
                border-radius: ${radius}px;
                box-shadow: ${preset.shadow};
                padding: ${preset.padding};
                font-size: ${fontSize}px;
                width: ${width};
            }

            .event-button:hover {
                background: ${hoverColor};
            }
        `;

        document.head.appendChild(customStyle);

        document.getElementById(
            "events-root"
        ).innerHTML = fragments[type];
    </script>
</body>
</html>
"""

    return (
        template
        .replace("__EVENTS_CSS__", EVENTS_CSS)
        .replace("__FRAGMENTS_JSON__", fragments_json)
    )


def build_index_html() -> str:
    """Cria a interface do gerador e editor de botões."""

    category_options = "".join(
        (
            f'<option value="{category}">'
            f"{label}"
            "</option>"
        )
        for category, label in CATEGORIES.items()
    )

    template = """<!doctype html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1"
    >

    <title>Gerador de eventos Sympla</title>

    <style>
__GENERATOR_CSS__
    </style>
</head>

<body>
    <main class="shell">
        <section class="panel">
            <h1>Gerador de eventos Sympla</h1>

            <p>
                Escolha a categoria e o modelo do botão.
                O código gerado usa um endereço permanente,
                portanto a incorporação precisa ser feita
                apenas uma vez.
            </p>
        </section>

        <section class="panel grid">
            <div class="field">
                <label for="event-type">
                    Tipo de evento
                </label>

                <select id="event-type">
__CATEGORY_OPTIONS__
                </select>
            </div>

            <div class="field">
                <label for="button-model">
                    Modelo
                </label>

                <select id="button-model">
                    <option value="novo">
                        Novo Site
                    </option>

                    <option value="antigo">
                        Site Antigo
                    </option>

                    <option value="classico">
                        Clássico atual
                    </option>

                    <option value="solido">
                        Sólido moderno
                    </option>

                    <option value="contorno">
                        Contorno
                    </option>
                </select>
            </div>

            <div class="field">
                <label for="background">
                    Cor do botão
                </label>

                <input
                    id="background"
                    type="color"
                    value="#e6a0c1"
                >
            </div>

            <div class="field">
                <label for="text-color">
                    Cor do texto
                </label>

                <input
                    id="text-color"
                    type="color"
                    value="#0d2b45"
                >
            </div>

            <div class="field">
                <label for="hover-color">
                    Cor ao passar o mouse
                </label>

                <input
                    id="hover-color"
                    type="color"
                    value="#efb3cf"
                >
            </div>

            <div class="field">
                <label for="radius">
                    Arredondamento:
                    <span
                        id="radius-value"
                        class="range-value"
                    >
                        7 px
                    </span>
                </label>

                <input
                    id="radius"
                    type="range"
                    min="0"
                    max="50"
                    value="7"
                >
            </div>

            <div class="field">
                <label for="font-size">
                    Tamanho da fonte:
                    <span
                        id="font-value"
                        class="range-value"
                    >
                        14 px
                    </span>
                </label>

                <input
                    id="font-size"
                    type="range"
                    min="11"
                    max="24"
                    value="14"
                >
            </div>

            <div class="field">
                <label for="button-width">
                    Largura
                </label>

                <select id="button-width">
                    <option value="auto">
                        Automática
                    </option>

                    <option value="full">
                        100%
                    </option>
                </select>
            </div>
        </section>

        <section class="panel">
            <h2>Prévia</h2>

            <div class="preview">
                <iframe
                    id="preview-frame"
                    title="Prévia dos eventos"
                ></iframe>
            </div>
        </section>

        <section class="panel">
            <h2>Código permanente para incorporar</h2>

            <textarea
                id="embed-code"
                class="code"
                readonly
            ></textarea>

            <div class="actions">
                <button
                    id="copy-button"
                    class="action"
                    type="button"
                >
                    Copiar código
                </button>

                <button
                    id="reset-button"
                    class="action action-secondary"
                    type="button"
                >
                    Restaurar modelo
                </button>
            </div>

            <p class="hint">
                O código usa embed.html, que é recriado
                pelo GitHub Actions. Quando os eventos
                mudarem, o iframe será atualizado sem
                precisar ser incorporado novamente.
            </p>
        </section>

        <section class="panel">
            <h2>Páginas individuais</h2>

            <div class="legacy-links">
                <a href="penha.html">
                    Igreja da Penha
                </a>

                <a href="outras.html">
                    Fora da Basílica
                </a>

                <a href="geral.html">
                    Pais e Padrinhos - Geral
                </a>

                <a href="noivos.html">
                    Curso de Noivos
                </a>
            </div>
        </section>
    </main>

    <script>
        const elements = {
            eventType: document.getElementById(
                "event-type"
            ),

            buttonModel: document.getElementById(
                "button-model"
            ),

            background: document.getElementById(
                "background"
            ),

            textColor: document.getElementById(
                "text-color"
            ),

            hoverColor: document.getElementById(
                "hover-color"
            ),

            radius: document.getElementById(
                "radius"
            ),

            fontSize: document.getElementById(
                "font-size"
            ),

            width: document.getElementById(
                "button-width"
            ),

            radiusValue: document.getElementById(
                "radius-value"
            ),

            fontValue: document.getElementById(
                "font-value"
            ),

            preview: document.getElementById(
                "preview-frame"
            ),

            code: document.getElementById(
                "embed-code"
            ),

            copyButton: document.getElementById(
                "copy-button"
            ),

            resetButton: document.getElementById(
                "reset-button"
            )
        };

        const modelDefaults = {
            novo: {
                background: "#e6a0c1",
                color: "#0d2b45",
                hover: "#efb3cf",
                radius: "7"
            },

            antigo: {
                background: "#ffffff",
                color: "#003448",
                hover: "#f2f2f2",
                radius: "5"
            },

            classico: {
                background: "#ffffff",
                color: "#003448",
                hover: "#a2d2ff",
                radius: "25"
            },

            solido: {
                background: "#123553",
                color: "#ffffff",
                hover: "#af3e76",
                radius: "7"
            },

            contorno: {
                background: "#ffffff",
                color: "#123553",
                hover: "#f3f7fb",
                radius: "7"
            }
        };

        function buildEmbedUrl() {
            const url = new URL(
                "embed.html",
                window.location.href
            );

            url.searchParams.set(
                "type",
                elements.eventType.value
            );

            url.searchParams.set(
                "model",
                elements.buttonModel.value
            );

            url.searchParams.set(
                "bg",
                elements.background.value
            );

            url.searchParams.set(
                "color",
                elements.textColor.value
            );

            url.searchParams.set(
                "hover",
                elements.hoverColor.value
            );

            url.searchParams.set(
                "radius",
                elements.radius.value
            );

            url.searchParams.set(
                "font",
                elements.fontSize.value
            );

            url.searchParams.set(
                "width",
                elements.width.value
            );

            return url;
        }

        function updateRangeLabels() {
            elements.radiusValue.textContent =
                `${elements.radius.value} px`;

            elements.fontValue.textContent =
                `${elements.fontSize.value} px`;
        }

        function render() {
            updateRangeLabels();

            const url = buildEmbedUrl();

            elements.preview.src = url.href;

            elements.code.value =
                '<iframe src="' +
                url.href +
                '" width="100%" height="500" ' +
                'style="border:0" loading="lazy" ' +
                'title="Eventos Sympla"></iframe>';
        }

        function applyPreset() {
            const preset = modelDefaults[
                elements.buttonModel.value
            ];

            elements.background.value =
                preset.background;

            elements.textColor.value =
                preset.color;

            elements.hoverColor.value =
                preset.hover;

            elements.radius.value =
                preset.radius;

            render();
        }

        const configurableElements = [
            elements.eventType,
            elements.background,
            elements.textColor,
            elements.hoverColor,
            elements.radius,
            elements.fontSize,
            elements.width
        ];

        configurableElements.forEach(
            element => {
                element.addEventListener(
                    "input",
                    render
                );

                element.addEventListener(
                    "change",
                    render
                );
            }
        );

        elements.buttonModel.addEventListener(
            "change",
            applyPreset
        );

        elements.resetButton.addEventListener(
            "click",
            applyPreset
        );

        elements.copyButton.addEventListener(
            "click",
            async () => {
                try {
                    await navigator.clipboard.writeText(
                        elements.code.value
                    );

                    elements.copyButton.textContent =
                        "Copiado!";

                    window.setTimeout(
                        () => {
                            elements.copyButton.textContent =
                                "Copiar código";
                        },
                        1200
                    );
                } catch (error) {
                    elements.code.focus();
                    elements.code.select();

                    elements.copyButton.textContent =
                        "Selecione e copie o código";
                }
            }
        );

        render();
    </script>
</body>
</html>
"""

    return (
        template
        .replace("__GENERATOR_CSS__", GENERATOR_CSS)
        .replace("__CATEGORY_OPTIONS__", category_options)
    )


def build_legacy_page(
    fragment: str,
    title: str,
) -> str:
    """Mantém as páginas antigas com o modelo clássico."""

    template = """<!doctype html>
<html lang="pt-BR">
<head>
    <meta charset="utf-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1"
    >

    <title>__PAGE_TITLE__</title>

    <style>
__EVENTS_CSS__

        .event-button {
            background: #ffffff;
            color: #003448;
            border: 0;
            border-radius: 25px;
            box-shadow:
                0 4px 8px rgba(0, 0, 0, 0.15);
            padding: 12px 20px;
            font-size: 14px;
        }

        .event-button:hover {
            background: #a2d2ff;
        }
    </style>
</head>

<body>
    <main class="events-root">
__EVENT_FRAGMENT__
    </main>
</body>
</html>
"""

    return (
        template
        .replace("__PAGE_TITLE__", title)
        .replace("__EVENTS_CSS__", EVENTS_CSS)
        .replace("__EVENT_FRAGMENT__", fragment)
    )


def build_public_json(
    data: dict[str, Any],
) -> dict[str, Any]:
    """
    Remove as listas completas dos eventos do JSON público,
    preservando contagens, HTMLs e datas de atualização.
    """

    return {
        key: value
        for key, value in data.items()
        if not key.endswith("_events")
    }


def main() -> int:
    try:
        data = load_data()
        fragments = get_fragments(data)

        write_file(
            "index.html",
            build_index_html(),
        )

        write_file(
            "embed.html",
            build_embed_html(fragments),
        )

        for category, title in CATEGORIES.items():
            write_file(
                f"{category}.html",
                build_legacy_page(
                    fragments[category],
                    title,
                ),
            )

        public_data = build_public_json(data)

        write_file(
            "events.json",
            json.dumps(
                public_data,
                ensure_ascii=False,
                indent=2,
            ),
        )

        print("Arquivos gerados com sucesso:")
        print("- index.html")
        print("- embed.html")
        print("- penha.html")
        print("- outras.html")
        print("- geral.html")
        print("- noivos.html")
        print("- events.json")

        return 0

    except Exception as error:
        print(
            f"Erro ao gerar o site: {error}",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())