STEAM DARK CHECKER — GERAR O EXECUTÁVEL WINDOWS

Este projeto inclui um fluxo de compilação automática para Windows usando GitHub Actions.
O arquivo .exe não pode ser compilado neste ambiente Linux; o GitHub Actions executa a compilação em uma máquina Windows real.

PASSO A PASSO
1. Entre em https://github.com/ e crie uma conta, se ainda não tiver.
2. Crie um repositório novo. Pode ser privado. Não precisa adicionar README, .gitignore ou licença.
3. Extraia este ZIP no computador.
4. Envie todos os arquivos e pastas que estão dentro da pasta steam_dark_checker para o repositório. É importante enviar também a pasta .github/workflows e o arquivo build-windows.yml que está dentro dela.
   - Se estiver usando o site do GitHub, use Add file > Upload files. Ative a exibição de arquivos ocultos no explorador para garantir que a pasta .github seja incluída.
   - Alternativamente, use GitHub Desktop para publicar a pasta inteira.
5. Abra a aba Actions do repositório.
6. Se aparecer uma confirmação para habilitar workflows, habilite.
7. Abra “Build SteamDarkChecker for Windows” e aguarde o trabalho terminar com um visto verde.
8. Na página da execução concluída, procure Artifacts e baixe “SteamDarkChecker-Windows”.
9. Extraia o ZIP baixado. Dentro dele estará SteamDarkChecker.exe. Dê dois cliques para abrir.

COMPILAÇÃO MANUAL NO WINDOWS
Se preferir, num Windows com Python 3.10 ou superior instalado, dê dois cliques em BUILD_EXE.bat. O EXE ficará em dist\SteamDarkChecker.exe.

USO
- Obtenha uma Steam Web API Key em https://steamcommunity.com/dev/apikey.
- Abra o aplicativo e cole SteamIDs64 ou links de perfis, um por linha.
- A chave é usada durante a sessão e não é gravada pelo aplicativo.

LIMITAÇÃO DOS DADOS
A Steam Web API não oferece um histórico universal de logins. O campo lastlogoff, quando retornado, indica o último encerramento de sessão informado pela API e não comprova a data exata do último login. Perfis sem esse campo são classificados como não verificáveis. Não use o resultado como prova de abandono ou propriedade de uma conta.

SEGURANÇA
O programa consulta dados retornados pela Steam Web API. Não pede senha, cookie, Steam Guard ou acesso às contas.
