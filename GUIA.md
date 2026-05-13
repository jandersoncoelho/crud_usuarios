# 📘 Guia Completo: CRUD de Usuários com CustomTkinter + SQLCipher
## Do zero ao deploy no Windows 11

---

## 📁 Estrutura do projeto

```
crud_usuarios/
├── main.py           ← Interface gráfica (CTk)
├── database.py       ← Camada de dados (SQLCipher)
├── requirements.txt  ← Dependências
├── build.ps1         ← Script de empacotamento
└── usuarios.db       ← Gerado automaticamente ao rodar o app
```

---

## 🔧 Fase 1 — Configurando o ambiente de desenvolvimento

### 1.1 · Criar e ativar o ambiente virtual

Abra o **PowerShell** dentro da pasta do projeto:

```powershell
# Criar venv
python -m venv .venv

# Ativar (PowerShell)
.\.venv\Scripts\Activate.ps1
```

> **Problema com execução de scripts?** Rode uma vez:
> ```powershell
> Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
> ```

Você verá `(.venv)` no início do prompt — o ambiente está ativo.

---

### 1.2 · Instalar as dependências

```powershell
pip install -r requirements.txt
```

O que será instalado:

| Pacote | Função |
|---|---|
| `customtkinter` | Widgets modernos baseados em Tkinter |
| `sqlcipher3-binary` | SQLite com AES-256. O `-binary` já vem compilado — sem precisar de C compiler |
| `pyinstaller` | Empacotamento em `.exe` para Windows |

---

### 1.3 · Verificar instalação

```powershell
python -c "import customtkinter; print('CTk OK:', customtkinter.__version__)"
python -c "from sqlcipher3 import dbapi2; print('SQLCipher OK')"
```

Ambos devem imprimir sem erros.

---

## 💻 Fase 2 — Rodando o projeto em desenvolvimento

### 2.1 · Executar o app

```powershell
python main.py
```

O banco `usuarios.db` será criado automaticamente na mesma pasta.

### 2.2 · Definir a senha do banco (opcional em dev, obrigatório em prod)

A senha padrão de desenvolvimento está no `database.py`. Em produção, use variável de ambiente:

```powershell
# PowerShell — define para a sessão atual
$env:DB_KEY = "senha_muito_forte_aqui"
python main.py
```

> ⚠️ **Importante:** Se você rodar o app com uma senha e depois trocar, o banco existente não abrirá mais (é assim que a encriptação funciona). Em produção, defina a senha uma vez e não mude.

### 2.3 · Verificar que o banco está encriptado

Após criar alguns usuários, tente abrir `usuarios.db` com um cliente SQLite comum (como o DB Browser for SQLite). Você verá apenas ruído binário — confirmando que a encriptação AES-256 está funcionando.

---

## 🖥️ Fase 3 — Entendendo a arquitetura

### Camadas

```
┌────────────────────────────────────────────┐
│              main.py (UI)                  │
│  App → SidebarFrame + ContentFrame         │
│  UserDialog (CTkToplevel para add/edit)    │
└─────────────────┬──────────────────────────┘
                  │ chama funções de
┌─────────────────▼──────────────────────────┐
│           database.py (Dados)              │
│  init_db · listar · criar · atualizar      │
│  deletar · contagem                        │
└─────────────────┬──────────────────────────┘
                  │ conecta via
┌─────────────────▼──────────────────────────┐
│        SQLCipher (sqlcipher3-binary)       │
│        AES-256 · PBKDF2 · OpenSSL          │
└────────────────────────────────────────────┘
```

**Princípio chave:** `database.py` não sabe nada sobre Tkinter. `main.py` não sabe nada sobre SQL. Cada arquivo tem uma única responsabilidade.

---

## 📦 Fase 4 — Empacotando para Windows 11

### 4.1 · Por que `--onedir` e não `--onefile`?

A documentação oficial do CustomTkinter é clara:

> _"You cannot use the `--onefile` option because the customtkinter library includes data files like `.json` and `.otf`. PyInstaller cannot pack them into a single `.exe`. Use `--onedir`."_

Com `--onedir`, o resultado é uma **pasta** com o `.exe` + todos os assets — sem instalação de Python na máquina do cliente.

### 4.2 · Rodar o build

```powershell
# Com o venv ativo:
.\build.ps1
```

O script automaticamente:
1. Localiza onde o `customtkinter` está instalado
2. Limpa builds anteriores
3. Chama o PyInstaller com os parâmetros corretos

### 4.3 · Resultado

```
dist/
└── GestaoUsuarios/
    ├── GestaoUsuarios.exe   ← Arquivo que o cliente executa
    ├── customtkinter/       ← Assets do CTk (themes, fonts)
    ├── _internal/           ← Dependências Python empacotadas
    └── ...
```

### 4.4 · Testar o build localmente

```powershell
.\dist\GestaoUsuarios\GestaoUsuarios.exe
```

> 💡 **Teste em uma máquina sem Python** antes de entregar ao cliente.

---

## 🚀 Fase 5 — Deploy na máquina do cliente (Windows 11)

### 5.1 · O que enviar

Compacte **toda a pasta** `dist\GestaoUsuarios\` em um `.zip`:

```powershell
Compress-Archive -Path ".\dist\GestaoUsuarios" -DestinationPath "GestaoUsuarios_v1.0.zip"
```

### 5.2 · Instruções para o cliente

1. Descompactar o `.zip` em qualquer pasta (ex.: `C:\GestaoUsuarios\`)
2. Executar `GestaoUsuarios.exe`
3. **Não mover** o `.exe` para fora da pasta — ele depende dos arquivos ao redor

> **O banco `usuarios.db` será criado automaticamente** na mesma pasta do `.exe` na primeira execução.

### 5.3 · Definir a senha do banco na máquina do cliente (produção)

Para que o banco use uma senha real (não a de desenvolvimento), crie um atalho no Windows com a variável de ambiente, ou configure via PowerShell antes de rodar:

```powershell
[System.Environment]::SetEnvironmentVariable("DB_KEY", "senha_forte_cliente", "User")
```

Ou crie um arquivo `.bat` de lançamento:

```bat
@echo off
set DB_KEY=senha_forte_cliente
start GestaoUsuarios.exe
```

---

## 🔐 Boas práticas de segurança

| ✅ Faça | ❌ Não faça |
|---|---|
| Use variável de ambiente para a senha | Hardcode a senha no código |
| Faça backup do `usuarios.db` regularmente | Depender de uma única cópia |
| Documente a senha em local seguro | Armazenar a senha em texto puro |
| Use senhas longas e aleatórias em produção | Usar a senha padrão de desenvolvimento |

---

## 🐛 Troubleshooting comum

### "file is encrypted or is not a database"
A senha em `DB_KEY` não corresponde à usada para criar o banco. Verifique a variável de ambiente.

### "No module named 'customtkinter'" ao rodar o .exe
O `--add-data` do PyInstaller não encontrou o CTk. Rode `build.ps1` novamente (ele localiza o caminho automaticamente).

### App não abre no cliente (sem Python instalado)
Certifique-se de que toda a pasta `GestaoUsuarios/` foi enviada, não só o `.exe`.

### Janela abre e fecha imediatamente
Remova `--windowed` do `build.ps1` temporariamente para ver o console com o erro:
```powershell
pyinstaller --onedir --name "GestaoUsuarios" --add-data "..." main.py
```

---

## 📚 Referências oficiais

- [CustomTkinter · Packaging](https://customtkinter.tomschimansky.com/documentation/packaging/)
- [SQLCipher API · Zetetic](https://www.zetetic.net/sqlcipher/sqlcipher-api/)
- [sqlcipher3 · PyPI](https://pypi.org/project/sqlcipher3/)
- [PyInstaller · Docs](https://pyinstaller.org/en/stable/)
