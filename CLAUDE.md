# Para o Claude: instalar a Animação em código

A pessoa quer instalar isto e provavelmente não programa. Faça você os passos.
Não peça para ela abrir terminal nem digitar comando. Fale curto, em português.

## Instalar

1. Se a pessoa mandou o arquivo `Animacao-em-Codigo.zip`, descompacte numa pasta
   temporária e rode o instalador de dentro da pasta descompactada. Não precisa
   baixar nada do GitHub. Depois do `PRONTO`, essa pasta pode ser apagada.
   Se você só tem o link, baixe o repositório para uma pasta temporária:
   `git clone --depth 1 https://github.com/eltomachado/animacao-em-codigo`.
   Sem Git, baixe e descompacte
   `https://github.com/eltomachado/animacao-em-codigo/archive/refs/heads/main.zip`.
2. Avise em uma frase: vai baixar cerca de 300 MB, ocupar menos de 1 GB e levar
   alguns minutos. Tudo fica em `animacao-em-codigo`, na pasta de usuário dela.
3. Rode o instalador do sistema dela. Ele passa de dois minutos: use segundo
   plano ou limite de dez minutos.
   - Windows: `powershell -NoProfile -ExecutionPolicy Bypass -File instalar-windows.ps1`
     (não use o `.bat`, ele fica esperando uma tecla)
   - Mac: `bash instalar-mac.sh`
4. Deu certo quando aparece `PRONTO`. Se aparecer `PAROU`, leia o motivo,
   resolva e rode de novo. Rodar de novo não apaga as histórias dela. Não
   contorne aviso de antivírus ou de segurança: explique e deixe ela decidir.

O aviso `ELEVENLABS_API_KEY WARN` é normal. Não peça essa chave.

## Logo depois

Não precisa reiniciar. Leia `skill/SKILL.md` e continue na mesma conversa.
Diga que está pronto e pergunte só: **"Qual é a história que você quer contar?"**
Se ela já contou a história no pedido, comece por ela.
