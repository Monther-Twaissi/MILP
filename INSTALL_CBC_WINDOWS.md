# Installing CBC Solver on Windows - Direct Download

CBC is not available via Chocolatey. Here's the easiest way to install it:

## Method 1: Download Pre-built Binary (Recommended)

1. **Download CBC for Windows:**
   - Go to: https://github.com/coin-or/Cbc/releases
   - Download the latest Windows build, for example:
     `Cbc-releases.2.10.11-w64-msvc17-md.zip`
   - Or direct link: https://github.com/coin-or/Cbc/releases/download/releases%2F2.10.11/Cbc-releases.2.10.11-w64-msvc17-md.zip

2. **Extract the ZIP file:**
   - Extract to a folder like `C:\cbc`
   - The `bin` folder should contain `cbc.exe`

3. **Add to System PATH:**
   - Press `Win + X` and select "System"
   - Click "Advanced system settings"
   - Click "Environment Variables"
   - Under "System variables", find "Path" and click "Edit"
   - Click "New" and add: `C:\cbc\bin` (or wherever you extracted it)
   - Click OK on all dialogs

4. **Restart your terminal** and test:
   ```powershell
   cbc -v
   ```

## Method 2: Use GLPK Instead (Alternative Solver)

GLPK is another open-source solver that's easier to install:

1. Download from: http://winglpk.sourceforge.net/
2. Extract and add to PATH similar to above
3. In the frontend, select "glpk" as the solver instead of "cbc"

## Method 3: Quick Test Without Solver

You can also test the application without installing a solver by:
1. Modifying the backend to use a mock solver for testing
2. Or just verify the Excel upload and validation works

## After Installation

Once CBC is installed and in your PATH:
1. Restart your backend server (Ctrl+C and restart)
2. Upload your Excel file
3. Run the optimization
4. It should work!
