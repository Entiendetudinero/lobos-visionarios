set -e
P=/tmp/hf/todavia; mkdir -p $P/assets/fonts; cd "${1:-/tmp/w/td}"; C=clips; A=$P/assets
X="-r 30 -g 15 -pix_fmt yuv420p -crf 17 -preset veryfast -an"
FRIO="eq=saturation=0.6:brightness=-0.03:contrast=1.08,colorbalance=rs=-.10:bs=.14:rm=-.07:bm=.09"
CAL="eq=saturation=1.08,colorbalance=rm=.06:bm=-.07:rh=.03:bh=-.05"
# c nombre salida inicio dur x(0-1) filtro
c(){ ffmpeg -y -v error -ss $3 -t $4 -i $C/$1.mp4 -vf "fps=30,scale=-2:1920:flags=lanczos,crop=1080:1920:(iw-1080)*$5:0,$6,unsharp=5:5:.4" $X $A/$2.mp4; }
# puerta con lo que hay detras: fondo, escala, desplazamiento, filtro
puerta(){ ffmpeg -y -v error -ss $8 -t $6 -i $C/abre_puertaa-2.mp4 -ss 1 -t $6 -i $C/$1.mp4 -filter_complex "[0:v]fps=30,scale=-2:2090:flags=lanczos,crop=1080:1920:1320:0,format=rgba,colorkey=0x45CDAF:0.12:0.07,despill=green[d];[1:v]fps=30,$2,crop=1080:1920:$3:0,$5[b];[d]$4[e];[b][e]overlay=shortest=1,format=yuv420p" $X $A/$7.mp4; }
puerta nino_duermeb-f1 "scale=-2:1920" 850 "eq=saturation=.45:brightness=-.10,colorbalance=rs=-.12:bs=.16:rm=-.1:bm=.12" "eq=saturation=.8:brightness=.06:gamma=1.75,colorbalance=rm=-.08:bm=.10" 4.6 s1 1.3 &
puerta finalf-f1 "scale=-2:1920" 1330 "eq=saturation=.9:brightness=-.10,colorbalance=rm=.10:bm=-.12" "$CAL,eq=gamma=1.3" 2.7 s8a 1.0 &
wait
c nino_duermeb-f1 s2a 0 4.6 .52 "$FRIO" &
c abrazod-f2 s2b 0 3.6 .80 "$CAL" &
c besob-2 s3 0.3 5.2 .37 "$FRIO,eq=gamma=1.75:contrast=1.05" &
c entrab-6 s4a 1.6 1.9 .95 "eq=gamma=1.7:saturation=1.1" &
wait
c facturasc-f2 s4b 0 4.6 .45 "$FRIO" &
c movil_nocheb-2 s5a 4 2.7 .75 "$FRIO" &
c cocinab-1 s5b 1.35 1.1 .55 "eq=saturation=.85" &
c repartob-f2 s5c 2 1.0 .18 "eq=saturation=.9" &
wait
c obraa-3 s5d 2 1.3 .35 "$FRIO" &
c entrac-2 s5e 2.5 2.4 .78 "eq=brightness=.02" &
c repartob-5 s6 0 8 .6 "$FRIO,gblur=6,eq=brightness=-.12" &
c movil_nochea-2 s7a 0 4.7 .35 "eq=brightness=-.12:saturation=.9,colorbalance=rm=.03" &
wait
c movil_nochea-3 s7b 0.5 3.8 .60 "eq=brightness=-.10,$CAL" &
c finalf-f1 s8b 1 1.5 .42 "$CAL" &
c finale-f1 s8c 1 1.6 .52 "$CAL" &
ffmpeg -y -v error -t 7.3 -i $C/finald-f1.mp4 -vf "fps=30,scale=-2:1240:flags=lanczos,crop=1080:1240:120:0,$CAL,unsharp=5:5:.4" $X $A/s9.mp4 &
wait
cp panel.png mezcla.wav /home/user/lobos-visionarios/01-marca/lobo-real/lobo-real.png /tmp/hf/cli/node_modules/gsap/dist/gsap.min.js $A/
cp /home/user/lobos-visionarios/02-motores/reels-pro/Montserrat.woff2 $A/fonts/
cp /home/user/lobos-visionarios/02-motores/hyperframes/ejemplo-12s/hyperframes.json $P/
