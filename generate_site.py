
# Permanent iframe endpoint. Query parameter `type` selects the category and it is rebuilt on every workflow run.
embed = '''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Eventos</title><style>html,body{margin:0;background:transparent}iframe{display:block;width:100%;height:100vh;border:0}</style></head><body><iframe id="events" title="Eventos Sympla"></iframe><script>const q=new URLSearchParams(location.search);const allowed=['penha','outras','geral','noivos'];const type=allowed.includes(q.get('type'))?q.get('type'):'penha';document.getElementById('events').src=type+'.html';</script></body></html>'''
Path('embed.html').write_text(embed, encoding='utf-8')
