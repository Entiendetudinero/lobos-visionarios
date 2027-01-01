set -e
P=/tmp/hf/vende; mkdir -p $P/assets/fonts; cd "${1:-/tmp/w/vt}"; C=clips; A=$P/assets
X="-r 30 -g 15 -pix_fmt yuv420p -crf 17 -preset veryfast -an"
FRIO="eq=saturation=0.6:brightness=-0.03:contrast=1.08,colorbalance=rs=-.10:bs=.14:rm=-.07:bm=.09"
CAL="eq=saturation=1.08,colorbalance=rm=.06:bm=-.07:rh=.03:bh=-.05"
# c nombre salida inicio dur x(0-1) filtro
c(){ ffmpeg -nostdin -y -v error -ss $3 -t $4 -i $C/$1.mp4 -vf "fps=30,scale=-2:1920:flags=lanczos,crop=1080:1920:(iw-1080)*$5:0,$6,unsharp=5:5:.4" $X $A/$2.mp4; }
# mitad de arriba (sobre la libreta): 1080x900
m(){ ffmpeg -nostdin -y -v error -ss $3 -t $4 -i $C/$1.mp4 -vf "fps=30,scale=-2:900:flags=lanczos,crop=1080:900:(iw-1080)*$5:0,$6,unsharp=5:5:.4" $X $A/$2.mp4; }
ffmpeg -nostdin -y -v error -ss 1 -t 2.7 -i $C/vitrinaa-1.mp4 -vf "fps=30,scale=-2:2240:flags=lanczos,crop=1080:1920:(iw-1080)*.31:0,eq=saturation=.9:contrast=1.05,unsharp=5:5:.4" $X $A/p1.mp4 &
c vaciob-f1 p2 0 2.7 .45 "$FRIO" &
c tartad-f2 p3 0 1.9 .42 "$FRIO" &
c precio-f1 p4 0 1.9 .135 "$FRIO" &
wait
c cansadab-f2 p5 0 3.3 .08 "$FRIO" &
m tartaa-6 p6 2 2.0 .5 "$FRIO" &
m entrega-f1 p7 0 2.2 .5 "colorbalance=rs=-.05:bs=.08" &
m horno-1 p8 1 7.6 .5 "$FRIO" &
wait
c cliente-f1 p9 0 3.9 .62 "$CAL" &
c tartaa-6 p10 10 5.4 .5 "$CAL,gblur=9,eq=brightness=-.16" &
c precio-f1 p11 0 2.8 .135 "colorbalance=rm=.10:bm=-.06:rh=.06:bh=-.08,eq=brightness=.05:gamma=1.2" &
c felizb-f1 p12 0 2.9 .68 "$CAL" &
c vitrinaa-1 p13 5 4.0 .30 "$CAL,gblur=3,eq=brightness=-.14" &
wait
R=/home/user/lobos-visionarios/02-motores
cp mezcla.wav $R/reels-pro/lobo-real.png $R/reels-pro/lobo3d-frente.png /tmp/hf/cli/node_modules/gsap/dist/gsap.min.js $A/
cp $R/reels-pro/Montserrat.woff2 Caveat.woff2 $A/fonts/
cp $R/hyperframes/ejemplo-12s/hyperframes.json $P/
