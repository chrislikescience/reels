set -e; cd /home/claude/spain; rm -f ok a.mp4 b.mp4; M=$(python3 -c "import json;print(round(json.load(open('lines.json'))['dur']/2,1))")
python3 reel.py render 0 $M a.mp4 & P=$!; python3 reel.py render $M END b.mp4; wait $P
MUSIC=/mnt/user-data/uploads/e3d18f07-Cornfield_Chase___Hans_Zimmer.mp3 python3 mix.py; printf "file a.mp4\nfile b.mp4\n" > l.txt
ffmpeg -v error -y -f concat -i l.txt -i mix.wav -map 0:v -map 1:a -c:v copy -af loudnorm=I=-14:TP=-1.2:LRA=11 -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart out.mp4; touch ok
