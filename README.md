# Chrome Multi Profiles

[Portugues (BR)](#pt-br) | [English (US)](#en-us)

---

## pt-BR

### Sobre

**Chrome Multi Profiles** e uma aplicacao desktop para Windows que permite criar e gerenciar multiplos perfis independentes do Google Chrome. Cada perfil possui sua propria sessao, diretorio de dados e porta de depuracao remota — ideal para quem precisa manter varias contas do WhatsApp Web (ou qualquer outro servico) abertas simultaneamente.

### Funcionalidades

- Criar perfis com nomes personalizados
- Proteger perfis com senha (hash PBKDF2-SHA256 com salt)
- Abrir cada perfil em uma instancia isolada do Chrome
- Renomear e apagar perfis
- Permissao de notificacoes do WhatsApp Web concedida automaticamente
- Indicador visual de perfis ativos
- Interface moderna em modo escuro (CustomTkinter)

### Requisitos

- Windows 10/11
- Python 3.10+
- Google Chrome instalado

### Instalacao

```bash
# Clonar o repositorio
git clone <url-do-repositorio>
cd <pasta-do-projeto>

# Instalar dependencias
pip install -r requirements.txt
```

### Uso

```bash
python app.py
```

1. Digite um nome para o perfil e (opcionalmente) uma senha
2. Clique em **Criar**
3. Selecione o perfil na lista e clique em **Abrir Selecionado**
4. O Chrome abrira com o WhatsApp Web em uma sessao isolada

### Build (executavel)

Para gerar um `.exe` standalone:

```bash
pip install pyinstaller
python build.py
```

O executavel sera gerado em `dist/ChromeMultiProfiles/ChromeMultiProfiles.exe`.

### Estrutura do Projeto

```
app.py              # Interface grafica principal (CustomTkinter)
profile_manager.py  # CRUD de perfis, senhas e metadados
browser.py          # Deteccao e lancamento do Chrome
build.py            # Script de build com PyInstaller
requirements.txt    # Dependencias Python
```

### Armazenamento de Dados

Os perfis sao armazenados em `%LOCALAPPDATA%\cmp\data\`. Cada perfil recebe um diretorio proprio com um ID aleatorio e uma porta de depuracao remota unica (a partir de 9200).

---

## en-US

### About

**Chrome Multi Profiles** is a Windows desktop application for creating and managing multiple independent Google Chrome profiles. Each profile has its own session, data directory, and remote debugging port — perfect for running multiple WhatsApp Web accounts (or any other service) simultaneously.

### Features

- Create profiles with custom names
- Password-protect profiles (PBKDF2-SHA256 hash with salt)
- Open each profile in an isolated Chrome instance
- Rename and delete profiles
- WhatsApp Web notification permission granted automatically
- Visual indicator for active profiles
- Modern dark-mode UI (CustomTkinter)

### Requirements

- Windows 10/11
- Python 3.10+
- Google Chrome installed

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd <project-folder>

# Install dependencies
pip install -r requirements.txt
```

### Usage

```bash
python app.py
```

1. Enter a profile name and (optionally) a password
2. Click **Criar** (Create)
3. Select the profile from the list and click **Abrir Selecionado** (Open Selected)
4. Chrome will open with WhatsApp Web in an isolated session

### Build (executable)

To generate a standalone `.exe`:

```bash
pip install pyinstaller
python build.py
```

The executable will be generated at `dist/ChromeMultiProfiles/ChromeMultiProfiles.exe`.

### Project Structure

```
app.py              # Main GUI application (CustomTkinter)
profile_manager.py  # Profile CRUD, passwords, and metadata
browser.py          # Chrome detection and launch
build.py            # PyInstaller build script
requirements.txt    # Python dependencies
```

### Data Storage

Profiles are stored at `%LOCALAPPDATA%\cmp\data\`. Each profile gets its own directory with a random ID and a unique remote debugging port (starting from 9200).

---

## License

MIT
