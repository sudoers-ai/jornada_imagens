# liga-ollama:2027.1

Ollama com os modelos de IA **ja baixados no build**, para o laboratorio nao
precisar baixar nada na primeira subida nem depender da rede.

## O que tem

- \`FROM ollama/ollama:0.5.4\` (versao fixa, a que o ds_ia_analytics usa hoje).
- Modelo de geracao \`qwen2.5:1.5b-instruct\` e de embeddings \`all-minilm\`
  (384 dimensoes), puxados no estagio de build por um servidor temporario e
  gravados em \`/root/.ollama\` dentro da imagem.

## Para quais cursos

O ds_ia_analytics (IA local) e quem usar geracao e embeddings locais. Os
digests dos modelos ficam no curso (\`liga/modelos.py\`); trocar de modelo abre
o ciclo seguinte.

## Como construir e testar

\`\`\`
make construir   # docker build -t ghcr.io/sudoers-ai/liga-ollama:2027.1 .
make testar      # prova de fumaca (servidor sobe sem rede, modelos embutidos)
make tamanho
\`\`\`
