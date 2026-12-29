STEAM DARK - ACCOUNT CHECKER

REQUISITOS
- Windows 10/11
- Python 3.10 ou superior para executar o código ou gerar o EXE
- Conexão com a internet
- Steam Web API Key

COMO GERAR O EXECUTÁVEL
1. Instale Python 3.10+ em https://www.python.org/downloads/windows/
2. Marque a opção para adicionar Python ao PATH durante a instalação.
3. Dê dois cliques em BUILD_EXE.bat.
4. O executável será criado em dist\SteamDarkChecker.exe.

COMO USAR
1. Abra SteamDarkChecker.exe.
2. Informe sua Steam Web API Key (https://steamcommunity.com/dev/apikey).
3. Cole um SteamID64 ou URL de perfil por linha.
4. Clique em INICIAR VERIFICAÇÃO.
5. Exporte os resultados para CSV quando terminar.

LIMITAÇÃO IMPORTANTE
A API GetPlayerSummaries pode retornar o campo lastlogoff para perfis que exponham esses dados. Esse campo representa o último encerramento de sessão informado pela Steam, não um histórico completo nem prova da data exata do último login. Perfil privado, dados omitidos ou perfis não resolvidos ficam como Não verificável. A classificação acima de 365 dias é apenas indicativa e usa UTC.

PRIVACIDADE E SEGURANÇA
- O programa consulta apenas dados retornados pela Steam Web API.
- Não solicita senha Steam, cookie, Steam Guard ou acesso à conta.
- A chave API é mantida apenas em memória durante a execução e não é gravada em arquivo pelo programa.
- Use somente para consultas legítimas de perfis fornecidos por você.
