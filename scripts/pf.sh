# keep a port-forward alive: pf.sh <namespace> <svc> <local:remote>
while true; do kubectl port-forward -n "$1" "svc/$2" "$3" >/dev/null 2>&1; sleep 2; done
