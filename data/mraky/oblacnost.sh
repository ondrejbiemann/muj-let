#!/bin/bash
# aktualni druzicova oblacnost a srazky -> <cil>/oblacnost.webp, dest.webp (Evropa), oblacnost-svet.webp, dest-svet.webp, oblacnost.json
set -e; T=$(mktemp -d); O=${1:-app}; U=https://github.com/adejong5/cloudy-marble/releases/download/latest
curl -fsSL -m 180 -o $T/c.jpg $U/8192x4096-clouds.jpg; curl -fsSL -m 60 -o $T/l.json $U/layers.json; curl -fsSL -m 90 -o $T/r.png $U/4096x2048-rain-alpha.png
python3 - $T "$O" <<'P'
import cv2,json,sys
t,o=sys.argv[1:];W=lambda n,i,q:cv2.imwrite(o+'/'+n,i,[cv2.IMWRITE_WEBP_QUALITY,q]);i=cv2.imread(t+'/c.jpg',0);assert i.shape==(4096,8192);k=8192/360
c=i[round(23*k):round(66*k),round(154*k):round(226*k)];c=cv2.resize(c,(1638,978),interpolation=cv2.INTER_AREA);W('oblacnost.webp',cv2.GaussianBlur(c,(0,0),.8),82)
W('oblacnost-svet.webp',cv2.GaussianBlur(cv2.resize(i,(4096,2048),interpolation=cv2.INTER_AREA),(0,0),.6),72)
r=cv2.imread(t+'/r.png',-1)[...,3];k=4096/360;W('dest.webp',r[round(23*k):round(66*k),round(154*k):round(226*k)],101);W('dest-svet.webp',cv2.resize(r,(2048,1024),interpolation=cv2.INTER_AREA),101)
l=json.load(open(t+'/l.json'));z=[x for x in l['layers'] if x['id']=='clouds'][0]
json.dump({'cas':z['time'],'zdroj':z['source'],'projekt':'https://github.com/adejong5/cloudy-marble'},open(o+'/oblacnost.json','w'));print(z['time'])
P
