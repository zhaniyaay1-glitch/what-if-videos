# every picture for walking, one room after the other
cd /home/user/work; P=venv-bpy/bin/python
$P lobby/lobby4.py walkdepth > walk/depth.log 2>&1
$P lobby/lobby4.py walk 20 .04 > walk/e.log 2>&1
MORNING=1 ENVIMG=schadowplatz_1k.exr ENV=1.15 ENVROT=150 SAZ=-103 SEL=23 SUN=9 $P lobby/lobby4.py walk 20 .04 > walk/m.log 2>&1
NIGHT=1 ENV=.24 ALAB=.95 MOON=60 AREA=.15 $P lobby/lobby4.py walk 28 .035 > walk/n.log 2>&1
