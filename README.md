\# Eventos Sympla - Igreja da Penha



Sistema estático para consultar eventos publicados no Sympla, classificá-los e disponibilizar páginas incorporáveis pelo GitHub Pages.



\## Categorias



\- `penha`: Curso de Pais e Padrinhos com “na Basílica” no título.

\- `outras`: Curso de Pais e Padrinhos com “fora da Basílica” no título.

\- `geral`: Curso de Pais e Padrinhos sem distinção de local.

\- `noivos`: Curso de Noivos.



\## Arquivos principais



\- `sympla\_processor.py`: consulta a API e cria `events-data.json`.

\- `generate\_site.py`: cria a página inicial, o editor, `embed.html`, as páginas individuais e `events.json`.

\- `.github/workflows/update-events.yml`: executa a atualização automática.



\## Modelos de botão



\### Novo Site



Baseado no novo site:



\- Fundo rosa `#e6a0c1`

\- Texto azul-escuro `#0d2b45`

\- Raio de 7 px

\- Hover rosa-claro `#efb3cf`



\### Site Antigo



Baseado no botão anterior do Wix:



\- Raio de 5 px

\- Sombra `0 1px 4px #0009`

\- Transição de fundo

\- Aparência semelhante ao botão anterior



Também estão disponíveis:



\- Clássico atual

\- Sólido moderno

\- Contorno



\## Incorporação permanente



A página inicial gera um iframe apontando para `embed.html`.



O iframe precisa ser incorporado apenas uma vez. Quando o GitHub Actions atualizar os eventos, o conteúdo exibido pelo iframe também será atualizado.



Exemplo:



```html

https://SEU-USUARIO.github.io/SEU-REPOSITORIO/embed.html?type=penha\&model=novo

</iframe>

