# theZoo — A Live Malware Repository

[![Contributions Welcome](https://img.shields.io/badge/contributions-welcome-brightgreen.svg?style=round)](https://github.com/ytisf/theZoo/issues)
[![GitHub stars](https://img.shields.io/github/stars/ytisf/theZoo.svg?style=social&label=Star&maxAge=2592000)](https://GitHub.com/ytisf/theZoo/stargazers/)
[![made-with-python](https://img.shields.io/badge/Made%20with-Python-1f425f.svg)](https://www.python.org/)

> **386 indexed samples** · **Since 2014** · CLI, desktop and web interfaces

![theZoo web dashboard](docs/screenshots/streamlit-screenshot.png)

theZoo is a project created to make the possibility of malware analysis open and available to the public. Since we have found out that almost all versions of malware are very hard to come by in a way which will allow analysis, we have decided to gather all of them for you in an accessible and safe way.

theZoo was born by Yuval tisf Nativ and is now maintained by Shahak Shalev.

**theZoo is open and welcoming visitors!**

If you are about to interact with our community please make sure to read our [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md) prior to doing so. If you plan to contribute, first — thank you. However, do make sure to follow the standards on [CONTRIBUTING.md](CONTRIBUTING.md).

## Table of Contents

- [Disclaimer](#disclaimer)
- [Getting Started](#getting-started)
  - [Installation](#installation)
  - [Quickstart: CLI Shell](#quickstart-cli-shell)
  - [Quickstart: Tkinter GUI](#quickstart-tkinter-gui)
  - [Quickstart: Streamlit Web Dashboard](#quickstart-streamlit-web-dashboard)
- [Interfaces](#interfaces)
- [Documentation](#documentation)
  - [Directory Structure](#directory-structure)
  - [Submitting Malware](#submitting-malware)
- [Contributing & Code of Conduct](#contributing--code-of-conduct)
- [License](#license)
- [Changelog](#changelog)

## Disclaimer

theZoo's purpose is to allow the study of malware and enable people who are interested in malware analysis (or maybe even as a part of their job) to have access to live malware, analyse the ways they operate, and maybe even enable advanced and savvy people to block specific malware within their own environment.

**Please remember that these are live and dangerous malware! They come encrypted and locked for a reason! Do NOT run them unless you are absolutely sure of what you are doing! They are to be used only for educational purposes (and we mean that!) !!!**

We recommend running them in a VM which has no internet connection (or an internal virtual network if you must) and without guest additions or any equivalents. Some of them are worms and will automatically try to spread out. Running them unconstrained means that you **will infect yourself or others with vicious and dangerous malware!!!**

## Getting Started

### Installation

```bash
git clone https://www.github.com/ytisf/theZoo
cd theZoo
pip install --user -r requirements.txt
```

This installs `urllib3`, `pyzipper` and `streamlit` (only the web dashboard needs the last one). To get `theZoo` and `theZoo-gui` as commands, use an editable install, which keeps them next to the database and samples:

```bash
pip install -e ".[streamlit]"
```

---

### Quickstart: CLI Shell

The primary interface is an interactive shell:

```bash
python theZoo.py
```

Inside the shell, use commands such as:

| Command | Description |
|---------|-------------|
| `search <words>` | Search like the flags below, e.g. `search zeus botnet` |
| `use <index>`   | Select a specific malware entry |
| `info`          | Show details for the selected entry |
| `get`           | Download the selected sample's archive |
| `update-db`     | Fetch the latest database from GitHub |
| `help`          | List available shell commands |
| `exit`          | Quit the shell |

**Command-line flags** (non-interactive mode):

| Flag | Long Form    | Purpose                        |
|------|--------------|--------------------------------|
| `-s` | `--search`   | Text in name, version, author, tags or folder |
| `-t` | `--type`     | Filter by malware type         |
| `-p` | `--language` | Filter by programming language |
| `-f` | `--filter`   | Freestyle filter string        |
| `-u` | `--update`   | Update the DB from GitHub      |
| `-v` | `--version`  | Print version and exit         |
| `-w` | `--license`  | Print GPLv3 license and exit   |

Flags combine: a sample must match each kind of flag given. Repeating `-t` or `-p` widens the match, repeating `-s` narrows it.

Example: `python theZoo.py -s zeus -t botnet`

![theZoo command line](docs/screenshots/cli-screenshot.png)

---

### Quickstart: Tkinter GUI

A desktop graphical interface is also available:

```bash
python theZoo_gui.py
```

![theZoo desktop GUI](docs/screenshots/gui-screenshot.png)

---

### Quickstart: Streamlit Web Dashboard

For a browser-based experience, launch the Streamlit dashboard:

```bash
streamlit run theZoo_streamlit.py
```

---

## Interfaces

theZoo ships with three front-ends that share the same underlying SQLite database (`conf/maldb.db`):

1. **CLI Shell** (`theZoo.py`) — An interactive terminal-based shell with autocomplete, free-text search, sample inspection, and download commands.
2. **Tkinter GUI** (`theZoo_gui.py`) — A desktop graphical window for browsing samples visually.
3. **Streamlit Web App** (`theZoo_streamlit.py`) — A responsive web dashboard with filtering, pagination, and detail cards.

## Documentation

### Directory Structure

| Path | Description |
|------|-------------|
| `conf/` | SQLite database (`maldb.db`), EULA marker, and version file |
| `imports/` | Shared Python modules — globals, DB handler, search engine, CLI shell, update logic, EULA gate |
| `malware/Binaries/` | Sample families (ZIP archives, passwords, hashes) — **live malware, be careful!** |
| `malware/Source/` | Malware source code and decompiled/reconstructed variants |

Each sample directory contains:
- An encrypted ZIP archive of the malware binary
- MD5 and SHA256 hash files (older samples have SHA1 instead of SHA256)
- A `.pass` file with the archive password

### Submitting Malware

Get the file you want to submit and run `python prep_file.py file_tosubmit.exe`. It will create a directory for you. Then submit that along with changes to `conf/maldb.db` so we know which malware it is.

## Contributing & Code of Conduct

theZoo is open and welcoming visitors! If you are about to interact with our community please make sure to read our [CODE-OF-CONDUCT.md](CODE-OF-CONDUCT.md) prior to doing so. If you plan to contribute, first — thank you. However, do make sure to follow the standards on [CONTRIBUTING.md](CONTRIBUTING.md).

For suggestions or malware submissions, reach out to: **thezoo-submissions [a-t] morirt [.d0t.] com**

Thanks to @LogoiLab for the licensing change submission.

## License

theZoo — the most awesome free malware database on the air
Copyright (C) 2015-2021, Yuval Nativ, Lahad Ludar, 5fingers

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <http://www.gnu.org/licenses/>.

You can also find more information in [LICENSE.md](LICENSE.md).

**License section does not apply to any of malicious samples in theZoo's repository which includes samples and source code, reversed or otherwise.**

## Changelog

### Change Log for v0.7.1 "Moat"

**New samples**
- [x] SUOMIRAT Rust backdoor.
- [x] Sorry ransomware (NemesIIS deployment).
- [x] Lindnor backdoor and a BYOVD security-killer from the same Anubis attack.
- [x] UCX loader from the pyxcp supply-chain compromise.
- [x] FishMonger SprySOCKS Windows backdoor kit and its kernel driver loader.
- [x] HoneyMyte (Mustang Panda) CoolClient kernel rootkit and companion DLL.
- [x] Copper Dragon SparrowShell Linux backdoor.
- [x] Two Turla CerealLoader variants targeting Microsoft Exchange.
- [x] Volant Manticore macro backdoor document.

**Interfaces**
- [x] Redesigned web dashboard with filters, paging, sample details and downloads.
- [x] New `-s`, `-t` and `-p` command-line flags that can be combined.
- [x] The shell's `search` command matches the same way as the flags.

**Fixes**
- [x] Safer database updates: the current database is kept if a download fails.
- [x] Closed an SQL injection in search.
- [x] Runs from any working directory.
- [x] `get` works for older samples that only have a SHA1 file.
- [x] Repaired broken sample paths and a misspelled malware type in the database.

**Project**
- [x] New submissions from `prep_file.py` use SHA256 instead of SHA1.
- [x] Added tests and continuous integration.
- [x] Python 2 support removed.

### Change Log for v0.60
- [x] Moved DB to SQLite3.
- [x] Searching overhaul to a freestyle fashion.
- [x] Fixed "get" command.
- [x] More & more malwares.

### Change Log for v0.50
- [x] Better and easier UI.
- [x] Aligned printing of malwares.
- [x] Command line arguments are now working.
- [x] Added 10 more malwares (cool ones) to the DB.

### Change Log for v0.42
- [x] Fix EULA for proper disclaimer.
- [x] More precise searching and indexing including platform and more.
- [x] Added 10 new malwares.
- [x] Git update of platform and new malware.
- [x] Fix display of search.
- [x] Enable support for platform and architecture in indexing.
- [x] Separate between database and application.
- [x] UI improvements.

### Change Log for v0.43
- [X] Verify argv to be working properly. (fixes in v0.5)
- [X] Virus-Total upload and indexing module. - Not possible due to restrictions of VT.
- [X] Automatic reporting system for malwares which are not indexed in the framework.

### Change Log for v0.50
- [X] Malware analysis pack has been removed to reduce clone size.
- [X] More documentation has been added.
- [X] Removed debugging function which were dead in the code.

### Predicted Change Log for v1.0
- [X] Fix auto-complete for malware frameworks. (thanks to 5fingers)
- [X] Consider changing DB to XML or SQLite3. (Sheksa - done :))
- [X] Better UI features.
- [ ] Fix and make 'light' version without malwares with _MalwareFetch function.

### Hopeful
- [ ] A GUI.
- [ ] Package releases.
