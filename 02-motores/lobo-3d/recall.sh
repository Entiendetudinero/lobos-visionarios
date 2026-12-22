cd /tmp/lobo3d
export NODE_PATH=$(npm root -g)
node rec.js 0 195 > r1.log 2>&1 &
node rec.js 195 390 > r2.log 2>&1 &
node rec.js 390 585 > r3.log 2>&1 &
wait
ffmpeg -y -v error -framerate 30 -i fr/%05d.jpg -i /tmp/vz/lobo.wav -filter_complex "[1:a]aresample=48000,apad=pad_dur=1[a]" -map 0:v -map "[a]" -c:v libx264 -pix_fmt yuv420p -crf 19 -c:a aac -b:a 192k -shortest -movflags +faststart lobo3d-voz.mp4
echo HECHO
