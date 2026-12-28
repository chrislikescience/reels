cd /home/claude/tur
D=$(python3 -c "import json;print(json.load(open('lines.json'))['dur'])")
N=6; step=$(python3 -c "print($D/$N)")
for i in $(seq 0 $((N-1))); do a=$(python3 -c "print($i*$step)"); b=$(python3 -c "print(($i+1)*$step if $i<$N-1 else $D+0.05)"); python3 tur.py render $a $b part$i.mp4 & done; wait
for i in $(seq 0 $((N-1))); do echo "file part$i.mp4"; done > parts.txt
ffmpeg -v error -y -f concat -safe 0 -i parts.txt -c copy tur_v.mp4 && echo rendered
