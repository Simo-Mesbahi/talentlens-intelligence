set -eu
python -m http.server 8796 --directory public --bind 127.0.0.1 >server.log 2>&1 &
pid=$!
trap 'kill "$pid"' EXIT
sleep .5
python smoke.py http://127.0.0.1:8796
