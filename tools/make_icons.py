name: Build EXE

on:
  push:
    branches: [main, master]
  workflow_dispatch:

jobs:
  build:
    runs-on: windows-latest
    env:
      PYTHONUTF8: "1"
    steps:
      - uses: actions/checkout@v4

      - uses: actions/setup-node@v4
        with:
          node-version: 20

      - name: Download latest data.json and assets from the live site (optional)
        shell: bash
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          SITE=$(tr -d ' \r\n' < site.txt || true)
          SITE="$SITE" python tools/fetch_assets.py

      - name: Prepare app files
        shell: bash
        run: |
          python -c "import os,json;E=('.mp3','.m4a','.aac','.ogg','.oga','.opus','.wav','.flac');print(json.dumps(sorted(os.path.relpath(os.path.join(d,f),'www/assets').replace(os.sep,'/') for d,_,fs in os.walk('www/assets') for f in fs if f.lower().endswith(E))))" > www/assets/music.json
          mkdir -p desktop/app
          cp -r www/. desktop/app/
          pip install pillow numpy scipy
          python tools/make_ico.py

      - name: Install
        working-directory: desktop
        run: npm install

      - name: Build EXE
        working-directory: desktop
        run: npx electron-builder --win --publish never

      - uses: actions/upload-artifact@v4
        with:
          name: Atar-Panel-EXE
          path: |
            desktop/dist/Atar-Panel-Portable.exe
            desktop/dist/Atar-Panel-Setup.exe
          if-no-files-found: error