VID=$1; N=$(python3 -c "import json;print(int(json.load(open('v/$VID.json'))['dur']*30))"); h=$((N/2))
rm -f ${VID}_a.mp4 ${VID}_b.mp4
python3 v/$VID.py r 0 $h ${VID}_a.mp4 & P1=$!; python3 v/$VID.py r $h $N ${VID}_b.mp4 & P2=$!; wait $P1 || exit 1; wait $P2 || exit 1
printf "file ${VID}_a.mp4\nfile ${VID}_b.mp4\n" > ${VID}_l.txt; ffmpeg -v error -y -f concat -i ${VID}_l.txt -c copy ${VID}_v.mp4; echo rendered $VID $N
