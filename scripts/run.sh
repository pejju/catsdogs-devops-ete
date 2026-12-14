# helper: run a command, print "PS> cmd" + output, append to outputs/<file>
run() { local f="$1"; shift; { echo "$ $*"; eval "$@" 2>&1; echo; } | tee -a "D:/claude-new/devops-ete/outputs/$f"; }
export MSYS_NO_PATHCONV=1
