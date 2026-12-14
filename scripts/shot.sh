# shot <url> <out.png> [width] [height]
shot() { "/c/Program Files/Google/Chrome/Application/chrome.exe" --headless=new --disable-gpu --hide-scrollbars --window-size=${3:-1200},${4:-700} --screenshot="D:\\claude-new\\devops-ete\\screenshots\\$2" "$1" >/dev/null 2>&1; ls -la "D:/claude-new/devops-ete/screenshots/$2" | awk '{print $5, $9}'; }
