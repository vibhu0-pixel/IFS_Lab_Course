# CHP labs

Hands-on Python labs with data from the Wang Chhu basin above the Chukha dam in Bhutan.

- To read the labs on the web: <https://vibhu0-pixel.github.io/IFS_Lab_Course/>
- The labs on GitHub: <https://github.com/vibhu0-pixel/IFS_Lab_Course>

| Notebook | What you do |
| :-- | :-- |
| `bonus_python_basic.ipynb` | Bonus: load one day of ERA5 weather over Bhutan from Google Cloud (Zarr, no account), map it, crop it to the catchment with the map file, save it as CSV and Excel; then Python from nothing: lists, loops, functions; read and plot a CSV (pandas, matplotlib), a map file (geopandas) and a NetCDF file (xarray) |
| `Bonus_2.ipynb` | Bonus 2: observed and ERA5 daily rain at Chhukha from one Excel file; find the missing days, one factor per month (observed ÷ ERA5), corrected ERA5, fill the gaps, save all four series |
| `01_Station_data.ipynb` | Read and plot the rain and river loggers; fix their clocks; rain per day and per hour; is the data good?; save the readings in a database |
| `02_Weather_forecast_GFS.ipynb` | Read and plot a weather forecast (GFS); hits, misses and false alarms against the rain gauges; save it in the database |
| `03_Maps_of_the_basin.ipynb` | The forecast's grid over the basin; colour each sub-basin by its forecast rain |
| `HEC-HMS_demo/` | Run the river model (HEC-HMS) by code, on the forecast that is ready inside it; read the peaks; save the river flow in the database. Own PC with HEC-HMS 4.13 only |
| `04_How_good_was_the_forecast.ipynb` | Score the rain and river forecast (NSE, KGE, PBIAS and more) from the database |
| `05_An_API_on_the_database.ipynb` | Answer questions from the database, and make them a small web API (FastAPI) |
| `06_Dashboard/` | Run a small web dashboard (map, river flow, rain) on that API. Own PC only |

- Labs 01 and 02 write a small database, `hydro_lab.db`, in this folder. Labs 04 and 05 read it.
- Did not run 01 or 02 (or a fresh Colab)? Labs 04 and 05 fill the database from `data/database/` by themselves.

There are two ways to run the labs. **Way 1, Google Colab, is the easiest.**

---

## Way 1 (recommended): Google Colab

You install nothing. You need a Google account (Gmail works) and a web browser.

1. Open <https://colab.research.google.com> and sign in.
2. Click the **Open in Colab** button at the top of a lab, or **File, Open notebook, GitHub** and paste `https://github.com/vibhu0-pixel/IFS_Lab_Course`, then pick a notebook.
3. Click **Runtime, Run all**. The first cell fetches the data.
4. To keep your work, click **File, Save a copy in Drive**.

- Colab forgets everything when you close it. Next time, just run all the cells again.
- Never type a password into a notebook that you share.

---

## Way 2: your own Windows computer

Do the steps in order. You do them once. It takes about 45 minutes.

### Step 1. Install Python

1. Download the installer: <https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe>
2. Run it. On the first screen:
   - **Tick "Add python.exe to PATH"** at the bottom.
   - Leave **"Use admin privileges when installing py.exe"** unticked.
   - Click **Install Now**. Change nothing else.
   - At **Setup was successful**, click **Close**.
3. Close every PowerShell window. Open a new one (Start menu, type `PowerShell`).

**Check it.** Type each line in PowerShell:

| Type this | You should see |
| :-- | :-- |
| `python --version` | `Python 3.12.10` |
| `py -0` | every Python on the computer, for example `-V:3.12 *  Python 3.12 (64-bit)` |
| `py -3.12 --version` | `Python 3.12.10` |
| `where.exe python` | the first line ends with `\Python312\python.exe` |
| `python -m pip --version` | a line that ends with `(python 3.12)` |

- Type `python`, not `python3`. On Windows, `python3` opens the Microsoft Store.
- On Windows there is no `python3.12` command. Use `py -3.12`.
- Type `where.exe`, not `where`. In PowerShell, `where` prints nothing.
- In Git Bash, use `which python`.

**If a check fails:**

- **`python` is not found, or the Microsoft Store opens:** you missed the tick. Run the installer again, click **Modify**, then **Next**, tick **Add Python to environment variables**, and click **Install**. Then open a new PowerShell.
- **`python --version` shows another version:** you have a second Python. Keep it. In step 6, use `py -3.12 -m venv .venv`.
- **`py -3.12 --version` fails:** Python 3.12 is not installed. Run the installer again.
- **It asks for an administrator password you do not have:** make sure "Use admin privileges when installing py.exe" is unticked. If it still asks, ask your IT team, or use Colab.

### Step 2. Install Git

1. Open <https://git-scm.com/download/win> and download **64-bit Git for Windows Setup**.
2. Run it. Click **Next** on every screen.
3. Check it, in a new PowerShell: `git --version` shows `git version 2.55.0.windows.1` (any number is fine).

### Step 3. Install VS Code and its extensions

1. Download it from <https://code.visualstudio.com/download> and install it. The default choices are fine.
2. Open VS Code, click the **Extensions** icon on the left (or press `Ctrl + Shift + X`), and install:

- [ ] **Python** by Microsoft (needed; it also brings Pylance and Python Debugger)
- [ ] **Jupyter** by Microsoft (needed)
- [ ] **Rainbow CSV** (optional: colours the columns of the data files)
- [ ] **Data Wrangler** by Microsoft (optional: shows tables in a clear view)
- [ ] **Markdown Preview Enhanced** (optional: shows `.md` pages like this one as a formatted page)
- [ ] **Office Viewer** (optional: opens Excel, Word, PowerPoint and PDF files inside VS Code)

Or install them all from PowerShell:

```
code --install-extension ms-python.python
code --install-extension ms-toolsai.jupyter
code --install-extension mechatroner.rainbow-csv
code --install-extension ms-toolsai.datawrangler
code --install-extension shd101wyy.markdown-preview-enhanced
code --install-extension cweijan.vscode-office
```

- Without any extension, `Ctrl + Shift + V` shows a `.md` page formatted.

### Step 4. Get the labs

**With Git:**

```
cd C:\
git clone https://github.com/vibhu0-pixel/IFS_Lab_Course.git chp-labs
cd chp-labs
```

**Or with a ZIP:** open <https://github.com/vibhu0-pixel/IFS_Lab_Course>, click the green **Code** button, then **Download ZIP**. Right-click the zip, choose **Extract All**, rename the folder to `chp-labs`, and put it in `C:\`. The `data` folder must be at `C:\chp-labs\data`.

- Do not use a OneDrive folder.

### Step 5. Get the latest version

The labs change now and then. Do this step if you got the labs before today, or when the trainer asks.

1. Close the notebooks in VS Code.
2. In PowerShell, inside `C:\chp-labs`, type:

```
git pull
```

| You see | It means |
| :-- | :-- |
| `Already up to date.` | You have the latest version. Done. |
| a list of files, for example `12 files changed` | You have the latest version. Done. |
| `error: Your local changes ... would be overwritten` | You changed or ran a notebook. Do the steps below. |
| any other red error | Do the steps below. |

**After a red error:**

1. Want to keep your own work? Open the notebook in VS Code, click **File**, **Save As...**, and give it a new name, for example `01_Station_data_mine.ipynb`. Git never changes a file with your own name.
2. Type these two lines. They undo your changes to the course files and take the latest version:

```
git fetch
git reset --hard origin/main
```

3. Check: `git status` says `Your branch is up to date with 'origin/main'`. Your own files may show under "Untracked files": that is fine.

- Your `.venv` and `hydro_lab.db` stay. Git does not touch them.
- Type the commands. Do not use the buttons in VS Code's Source Control panel.
- **Got the labs as a ZIP?** Download the ZIP again, extract it, and copy its files over `C:\chp-labs`. Choose **Replace the files in the destination**.

### Step 6. Make the virtual environment (in the same folder)

The virtual environment (`.venv`) is a private set of libraries for this folder only. In PowerShell, inside `C:\chp-labs`:

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

- After the second line, the prompt starts with `(.venv)`.
- **Red error "running scripts is disabled on this system":** type `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`, then the second line again.
- **Check it:** `where.exe python` should now show `C:\chp-labs\.venv\Scripts\python.exe` on the first line.

### Step 7. Open a notebook

1. In PowerShell, inside `C:\chp-labs`, type `code .` If VS Code asks whether you trust the authors, click **Yes**.
2. Click `bonus_python_basic.ipynb` (new to Python) or `01_Station_data.ipynb`.
3. At the top right, click **Select Kernel**, then **Python Environments**, then **.venv**.
4. Click the first code cell and press `Shift + Enter`.

**Next time:** open VS Code, click **File, Open Recent, chp-labs**, check that the kernel at the top right says `.venv`, and run the cells from the top.

### Step 8. Install Node.js (only for Lab 06, the dashboard)

Node.js runs and builds the small web dashboard of Lab 06. Skip this step if you will not run Lab 06.

**Check first.** You may have Node.js already. In a new PowerShell, type each line:

| Type this | You should see |
| :-- | :-- |
| `node --version` | `v20` or higher, for example `v24.11.1` |
| `npm --version` | `10` or higher, for example `11.6.2` |

- **You see both numbers:** Node.js is installed. You are done with this step.
- **You see `v18` or lower, or a red error that `node` is not recognized:** install it, as below.

**Install it.**

1. Open <https://nodejs.org> and click the green **LTS** button. It downloads a `.msi` file.
2. Run it. Click **Next** on every screen. Leave **"Automatically install the necessary tools"** unticked.
3. At the end, click **Finish**.
4. Close every PowerShell window and close VS Code. Open them again, so that they see Node.js.

- Node.js brings **npm**: the tool that downloads the dashboard's libraries and builds it.

**Check it.** Type each line in a new PowerShell:

| Type this | You should see |
| :-- | :-- |
| `node --version` | `v20` or higher, for example `v24.11.1` |
| `npm --version` | `10` or higher, for example `11.6.2` |
| `where.exe node` | `C:\Program Files\nodejs\node.exe` |

**If a check fails:**

- **`node` or `npm` is "not recognized":** close every PowerShell window and VS Code, and open them again. Still not? Run the Node.js installer again.
- **Red error "running scripts is disabled on this system" when you type `npm`:** type `npm.cmd` instead of `npm`, or type `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` first.
- **The installer asks for an administrator password you do not have:** ask your IT team to install Node.js LTS, or skip Lab 06.

### Step 9. Install HEC-HMS 4.13 (only for the HEC-HMS demo)

HEC-HMS is the river model. The notebook in `HEC-HMS_demo/` runs it. Skip this step if you will not run the demo. It does not work on Colab.

**Install it.**

1. Open <https://www.hec.usace.army.mil/software/hec-hms/downloads.aspx> and download **HEC-HMS 4.13** for Windows. Take 4.13, not a newer version: the model was made with it.
2. Run it. Keep the folder it offers: `C:\Program Files\HEC\HEC-HMS\4.13`. Click **Next** on every screen, then **Finish**.

**Check it.** In PowerShell, type:

| Type this | You should see |
| :-- | :-- |
| `Test-Path "C:\Program Files\HEC\HEC-HMS\4.13\HEC-HMS.cmd"` | `True` |

**If a check fails:**

- **You see `False`:** HEC-HMS is in another folder, or not installed. Installed somewhere else? In the notebook, give the path: `hms_run.find_hms(r"D:\...\HEC-HMS.cmd")`.
- **The installer asks for an administrator password you do not have:** ask your IT team to install HEC-HMS 4.13, or skip the demo.

---

## When something goes wrong

| You see | Do this |
| :-- | :-- |
| `.venv` is not in the kernel list | Press `Ctrl + Shift + P`, type **Python: Select Interpreter**, choose **Enter interpreter path**, and give `C:\chp-labs\.venv\Scripts\python.exe` |
| `ModuleNotFoundError` | The kernel is not `.venv`. Pick it, click **Restart**, and run from the top. |
| "I cannot find the 'data' folder" | VS Code is open in the wrong folder. Click **File, Open Folder** and choose `C:\chp-labs`. |
| pip says "SSL" or "proxy" | Your network is blocking it. Ask your IT team, or use Colab. |
