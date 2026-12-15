#!/usr/bin/env python3
"""Gera o site e os embeds permanentes a partir de events-data.json."""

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

EVENTS_CSS = """
*{box-sizing:border-box}html,body{margin:0;background:transparent;color:#16334f;font-family:Montserrat,Arial,sans-serif}.events-root{width:100%;padding:8px}.event-list{display:flex;flex-wrap:wrap;justify-content:center;gap:12px}.event-button{display:inline-flex;align-items:center;justify-content:center;min-height:48px;text-align:center;text-decoration:none;font-weight:700;line-height:1.35;transition:background-color .2s ease,border-color .2s ease,color .2s ease,transform .2s ease,box-shadow .2s ease}.event-button:hover{transform:translateY(-1px)}.month-section{padding:10px}.month-section h2{margin:0 0 18px;color:#123553;font-size:18px;text-align:center}.empty-state{padding:32px;color:#667b8c;text-align:center}@media(max-width:600px){.event-list{display:grid;grid-template-columns:1fr}.event-button{width:100%}}
""".strip()

GENERATOR_CSS = """
:root{--navy:#123553;--pink-dark:#af3e76;--soft:#f3f7fb;--line:#dce4eb;--text:#16334f;--muted:#667b8c;--white:#fff}*{box-sizing:border-box}body{margin:0;background:var(--soft);color:var(--text);font-family:Montserrat,Arial,sans-serif;line-height:1.6}button,input,select,textarea{font:inherit}.shell{width:min(calc(100% - 28px),1180px);margin:auto;padding:24px 0}.panel{margin:18px 0;padding:24px;border:1px solid var(--line);border-radius:12px;background:var(--white);box-shadow:0 14px 36px rgba(18,53,83,.08)}.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:15px}.field{display:grid;gap:6px}.field label{font-size:.86rem;font-weight:700}.field input,.field select{width:100%;padding:10px;border:1px solid #ccd6e0;border-radius:7px;background:#fff;color:var(--text)}.preview iframe{display:block;width:100%;min-height:200px;border:0;overflow:hidden}.code{width:100%;min-height:140px;padding:12px;border:1px solid #ccd6e0;border-radius:7px;font:13px/1.45 ui-monospace,Consolas,monospace}.actions{display:flex;flex-wrap:wrap;gap:10px;margin-top:12px}.action{padding:11px 22px;border:0;border-radius:7px;background:var(--navy);color:#fff;font-weight:700;cursor:pointer}.action:hover{background:var(--pink-dark)}.hint{color:var(--muted);font-size:.9rem}@media(max-width:700px){.grid{grid-template-columns:1fr}.panel{padding:18px}}
""".strip()


def load_data() -> dict[str, Any]:
    if not DATA_FILE.exists():
        raise FileNotFoundError("events-data.json não encontrado. Execute sympla_processor.py primeiro.")
    with DATA_FILE.open(encoding="utf-8") as file:
        data = json.load(file)
    if not isinstance(data, dict):
        raise ValueError("events-data.json inválido.")
    return data


def write_file(name: str, content: str) -> None:
    Path(name).write_text(content, encoding="utf-8")


def get_fragments(data: dict[str, Any]) -> dict[str, str]:
    empty = '<div class="empty-state">Nenhum evento disponível no momento.</div>'
    return {
        category: data.get(f"html_{category}", empty)
        if isinstance(data.get(f"html_{category}", empty), str)
        else empty
        for category in CATEGORIES
    }


def build_embed_html(fragments: dict[str, str]) -> str:
    template = r'''<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Eventos Sympla</title>
  <style>__EVENTS_CSS__</style>
</head>
<body>
  <main id="events-root" class="events-root" aria-live="polite"></main>
  <script>
    const fragments = __FRAGMENTS_JSON__;
    const query = new URLSearchParams(location.search);
    const requestedType = query.get("type");
    const type = Object.prototype.hasOwnProperty.call(fragments, requestedType)
      ? requestedType : "penha";

    const presets = {
      novo: {background:"#e6a0c1",color:"#0d2b45",hover:"#efb3cf",radius:7,border:"1px solid transparent",shadow:"none",padding:"11px 22px"},
      antigo: {background:"#ffffff",color:"#003448",hover:"#f2f2f2",radius:5,border:"0",shadow:"0 1px 4px #0009",padding:"12px 20px"},
      classico: {background:"#ffffff",color:"#003448",hover:"#a2d2ff",radius:25,border:"0",shadow:"0 4px 8px rgba(0,0,0,.15)",padding:"12px 20px"},
      solido: {background:"#123553",color:"#ffffff",hover:"#af3e76",radius:7,border:"0",shadow:"none",padding:"11px 22px"},
      contorno: {background:"transparent",color:"#123553",hover:"#f3f7fb",radius:7,border:"1px solid #123553",shadow:"none",padding:"11px 22px"}
    };

    const preset = presets[query.get("model")] || presets.novo;
    const safeColor = (name, fallback) => /^#[0-9a-f]{6}$/i.test(query.get(name) || "") ? query.get(name) : fallback;
    const safeNumber = (name, fallback, min, max) => {
      const value = Number(query.get(name));
      return Number.isFinite(value) ? Math.min(max, Math.max(min, value)) : fallback;
    };

    const background = safeColor("bg", preset.background);
    const color = safeColor("color", preset.color);
    const hover = safeColor("hover", preset.hover);
    const radius = safeNumber("radius", preset.radius, 0, 50);
    const font = safeNumber("font", 14, 11, 24);
    const width = query.get("width") === "full" ? "100%" : "auto";

    const style = document.createElement("style");
    style.textContent = `.event-button{background:${background};color:${color};border:${preset.border};border-radius:${radius}px;box-shadow:${preset.shadow};padding:${preset.padding};font-size:${font}px;width:${width}}.event-button:hover{background:${hover}}`;
    document.head.appendChild(style);
    document.getElementById("events-root").innerHTML = fragments[type];

    (() => {
      const MESSAGE_TYPE = "sympla-embed-height";
      let pendingFrame = null;
      let lastHeight = 0;

      function calculateHeight() {
        const body = document.body;
        const html = document.documentElement;
        if (!body || !html) return 0;
        return Math.ceil(Math.max(
          body.scrollHeight,
          body.offsetHeight,
          body.getBoundingClientRect().height,
          html.scrollHeight,
          html.offsetHeight,
          html.clientHeight,
          html.getBoundingClientRect().height
        ));
      }

      function sendHeight() {
        if (pendingFrame !== null) cancelAnimationFrame(pendingFrame);
        pendingFrame = requestAnimationFrame(() => {
          pendingFrame = null;
          const height = calculateHeight();
          if (!Number.isFinite(height) || height <= 0 || height === lastHeight) return;
          lastHeight = height;
          window.parent.postMessage({
            type: MESSAGE_TYPE,
            height,
            width: window.innerWidth,
            layout: window.matchMedia("(max-width: 600px)").matches ? "mobile" : "desktop"
          }, "*");
        });
      }

      window.addEventListener("load", sendHeight);
      window.addEventListener("resize", sendHeight);
      window.addEventListener("orientationchange", sendHeight);

      if ("ResizeObserver" in window) {
        const observer = new ResizeObserver(sendHeight);
        observer.observe(document.documentElement);
        if (document.body) observer.observe(document.body);
      }

      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(sendHeight);
      }

      sendHeight();
      setTimeout(sendHeight, 100);
      setTimeout(sendHeight, 500);
    })();
  </script>
</body>
</html>'''
    return template.replace("__EVENTS_CSS__", EVENTS_CSS).replace(
        "__FRAGMENTS_JSON__", json.dumps(fragments, ensure_ascii=False)
    )


def build_index_html() -> str:
    options = "".join(
        f'<option value="{key}">{label}</option>' for key, label in CATEGORIES.items()
    )
    template = r'''<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>Gerador de eventos Sympla</title>
  <style>__GENERATOR_CSS__</style>
</head>
<body>
  <main class="shell">
    <section class="panel">
      <h1>Gerador de eventos Sympla</h1>
      <p>O iframe é permanente, atualiza os eventos automaticamente e ajusta sua altura em celular e computador.</p>
    </section>
    <section class="panel grid">
      <div class="field"><label for="event-type">Tipo</label><select id="event-type">__OPTIONS__</select></div>
      <div class="field"><label for="model">Modelo</label><select id="model"><option value="novo">Novo Site</option><option value="antigo">Site Antigo</option><option value="classico">Clássico atual</option><option value="solido">Sólido moderno</option><option value="contorno">Contorno</option></select></div>
      <div class="field"><label for="bg">Cor do botão</label><input id="bg" type="color" value="#e6a0c1"></div>
      <div class="field"><label for="color">Cor do texto</label><input id="color" type="color" value="#0d2b45"></div>
      <div class="field"><label for="hover">Cor no hover</label><input id="hover" type="color" value="#efb3cf"></div>
      <div class="field"><label for="radius">Arredondamento</label><input id="radius" type="range" min="0" max="50" value="7"></div>
      <div class="field"><label for="font">Fonte</label><input id="font" type="range" min="11" max="24" value="14"></div>
      <div class="field"><label for="width">Largura</label><select id="width"><option value="auto">Automática</option><option value="full">100%</option></select></div>
    </section>
    <section class="panel"><h2>Prévia</h2><div class="preview"><iframe id="preview" title="Prévia dos eventos" scrolling="no"></iframe></div></section>
    <section class="panel"><h2>Código permanente</h2><textarea id="code" class="code" readonly></textarea><div class="actions"><button id="copy" class="action" type="button">Copiar código</button><button id="reset" class="action" type="button">Restaurar</button></div><p class="hint">O código inclui o listener que recebe a altura enviada pelo embed.</p></section>
  </main>
  <script>
    const elements = {
      type: document.getElementById("event-type"), model: document.getElementById("model"),
      bg: document.getElementById("bg"), color: document.getElementById("color"),
      hover: document.getElementById("hover"), radius: document.getElementById("radius"),
      font: document.getElementById("font"), width: document.getElementById("width"),
      preview: document.getElementById("preview"), code: document.getElementById("code")
    };
    const defaults = {
      novo:["#e6a0c1","#0d2b45","#efb3cf","7"], antigo:["#ffffff","#003448","#f2f2f2","5"],
      classico:["#ffffff","#003448","#a2d2ff","25"], solido:["#123553","#ffffff","#af3e76","7"],
      contorno:["#ffffff","#123553","#f3f7fb","7"]
    };

    function buildUrl() {
      const url = new URL("embed.html", location.href);
      ["type","model","bg","color","hover","radius","font","width"].forEach(key => url.searchParams.set(key, elements[key].value));
      return url;
    }

    function receiverScript(iframeId, origin) {
      return `<script>(function(){const iframe=document.getElementById("${iframeId}");if(!iframe)return;window.addEventListener("message",function(event){if(event.origin!=="${origin}"||event.source!==iframe.contentWindow||!event.data||event.data.type!=="sympla-embed-height")return;const height=Number(event.data.height);if(Number.isFinite(height)&&height>0)iframe.style.height=Math.ceil(height)+"px";});})();<\/script>`;
    }

    function render() {
      const url = buildUrl();
      elements.preview.src = url.href;
      const iframeId = "sympla-eventos";
      const iframe = `<iframe id="${iframeId}" src="${url.href}" width="100%" height="200" scrolling="no" style="display:block;width:100%;border:0;overflow:hidden" loading="lazy" title="Eventos Sympla"></iframe>`;
      elements.code.value = iframe + "\n" + receiverScript(iframeId, url.origin);
    }

    function applyPreset() {
      const value = defaults[elements.model.value];
      elements.bg.value=value[0]; elements.color.value=value[1];
      elements.hover.value=value[2]; elements.radius.value=value[3];
      render();
    }

    ["type","bg","color","hover","radius","font","width"].forEach(key => elements[key].addEventListener("input", render));
    elements.model.addEventListener("change", applyPreset);
    document.getElementById("reset").addEventListener("click", applyPreset);
    document.getElementById("copy").addEventListener("click", async event => {
      try { await navigator.clipboard.writeText(elements.code.value); event.currentTarget.textContent="Copiado!"; setTimeout(()=>event.currentTarget.textContent="Copiar código",1200); }
      catch { elements.code.focus(); elements.code.select(); }
    });

    window.addEventListener("message", event => {
      if (event.source !== elements.preview.contentWindow || !event.data || event.data.type !== "sympla-embed-height") return;
      const height = Number(event.data.height);
      if (Number.isFinite(height) && height > 0) elements.preview.style.height = Math.ceil(height) + "px";
    });

    render();
  </script>
</body>
</html>'''
    return template.replace("__GENERATOR_CSS__", GENERATOR_CSS).replace("__OPTIONS__", options)


def build_legacy_page(fragment: str, title: str) -> str:
    return f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><style>{EVENTS_CSS}.event-button{{background:#fff;color:#003448;border:0;border-radius:25px;box-shadow:0 4px 8px rgba(0,0,0,.15);padding:12px 20px;font-size:14px}}.event-button:hover{{background:#a2d2ff}}</style></head><body><main class="events-root">{fragment}</main></body></html>'''


def main() -> int:
    try:
        data = load_data()
        fragments = get_fragments(data)
        write_file("index.html", build_index_html())
        write_file("embed.html", build_embed_html(fragments))
        for category, title in CATEGORIES.items():
            write_file(f"{category}.html", build_legacy_page(fragments[category], title))
        public_data = {key: value for key, value in data.items() if not key.endswith("_events")}
        write_file("events.json", json.dumps(public_data, ensure_ascii=False, indent=2))
        print("Site e embeds gerados com sucesso.")
        return 0
    except Exception as error:
        print(f"Erro ao gerar o site: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
