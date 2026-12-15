# Installing CBC Solver on Windows

## Option 1: Download Pre-built Binary (Recommended)

1. Download CBC from: https://github.com/coin-or/Cbc/releases
2. Look for the latest Windows release (e.g., `Cbc-releases.2.10.11-w64-msvc17-md.zip`)
3. Extract the ZIP file
4. Add the `bin` folder to your system PATH:
   - Right-click "This PC" → Properties → Advanced System Settings
   - Click "Environment Variables"
   - Under "System Variables", find "Path" and click "Edit"
   - Click "New" and add the path to the CBC `bin` folder (e.g., `C:\cbc\bin`)
   - Click OK on all dialogs
5. Restart your terminal
6. Test: `cbc -v`

## Option 2: Use Conda (If you have Anaconda/Miniconda)

```bash
conda install -c conda-forge coincbc
```

## Option 3: Install Chocolatey First, Then CBC

1. Install Chocolatey (run PowerShell as Administrator):
```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force; [System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072; iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
```

2. Then install CBC:
```bash
choco install coinor-cbc -y
```

## Quick Test Without Installing CBC

You can also use GLPK which might be easier to install, or just test the system without a solver first.
