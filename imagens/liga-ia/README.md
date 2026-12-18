# liga-ia:2027.1

Ferramentas de IA sobre a \`liga-jupyter\` da familia 2027.1: embeddings locais
em CPU, para RAG e analises com texto.

## O que tem

- \`FROM ghcr.io/sudoers-ai/liga-jupyter:${FAMILIA}\`.
- \`torch==2.5.1\` em CPU (indice oficial da PyTorch, sem bibliotecas da NVIDIA).
- \`sentence-transformers==3.3.1\`, \`pypdf==5.1.0\`, \`lxml==5.3.0\`,
  \`pgvector==0.3.6\` (cliente Python).
- Modelo \`all-MiniLM-L6-v2\` (384 dimensoes) **embutido no build**, revisao fixa.
  O container roda sem buscar a rede (\`HF_HUB_OFFLINE=1\`).

## Para quais cursos

O RAG de hoje (jornada_dados_rag) e analises com embeddings. O que mudar de
biblioteca abre o ciclo seguinte.

## Como construir e testar

\`\`\`
make construir   # docker build --build-arg FAMILIA=2027.1
make testar      # prova de fumaca (torch CPU, embeddings offline 384, pip check)
make tamanho
\`\`\`
