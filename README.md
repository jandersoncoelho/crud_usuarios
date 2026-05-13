# CRUD Usuários — Arquitetura MVC

Aplicação desktop em Python usando CustomTkinter. Estrutura organizada segundo o padrão MVC:

- Model: `models/` (acesso ao banco via SQLCipher)
- Controller: `controllers/` (valida e orquestra operações)
- View: `ui/` (componentes de UI: dialogs e frames)
- Entrada: `main.py` / `app.py`

**Diagrama (Mermaid)**

```mermaid
flowchart LR
  subgraph View
    UI["ui/* (dialogs, frames)"]
  end
  subgraph Controller
    C["controllers/user_controller.py"]
  end
  subgraph Model
    M["models/* (entities, database)"]
  end
  UI --> C --> M
  main["main.py / app.py"] --> UI
```

Como desenvolver

1. Criar/ativar venv

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Rodar a app

```powershell
python main.py
```

3. Rodar testes (recomenda-se instalar `pytest`)

```powershell
python -m pytest -q
```
