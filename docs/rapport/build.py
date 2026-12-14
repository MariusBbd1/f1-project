import subprocess
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors as C
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import *
from reportlab.graphics.shapes import *
from reportlab.platypus import Image
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader, PdfWriter
import math, os, tempfile
HERE=os.path.dirname(os.path.abspath(__file__))
OUT=os.path.join(HERE,'..','F1 - Description et squelette du projet.pdf')
os.chdir(tempfile.mkdtemp())

d='/usr/share/fonts/truetype/crosextra/'
for n,f in [('Ca','Regular'),('Ca-B','Bold'),('Ca-I','Italic'),('Ca-BI','BoldItalic')]:
    pdfmetrics.registerFont(TTFont(n,d+f'Carlito-{f}.ttf'))
pdfmetrics.registerFontFamily('Ca',normal='Ca',bold='Ca-B',italic='Ca-I',boldItalic='Ca-BI')
W=612-144
H1=ParagraphStyle('h1',fontName='Ca-B',fontSize=16,leading=20,spaceAfter=6)
H2=ParagraphStyle('h2',fontName='Ca-B',fontSize=12.5,leading=16,spaceBefore=8,spaceAfter=4,keepWithNext=1)
P=ParagraphStyle('p',fontName='Ca',fontSize=10.5,leading=13.5,spaceAfter=4)
T=ParagraphStyle('t',parent=P,fontSize=9.5,leading=11.5,spaceAfter=0)
CAP=ParagraphStyle('c',parent=P,fontName='Ca-I',fontSize=9,textColor=C.HexColor('#555555'),alignment=1,spaceBefore=3)
BLUE,GREEN,ORANGE,GREY,RED,YEL='#dbe9f8','#e0f1dd','#fde9d0','#f2f2f2','#f8d7d7','#fff4c2'
H=C.HexColor
story=[]
p=lambda s,st=P:story.append(Paragraph(s,st))
def table(rows,widths):
    t=Table([[Paragraph(c,T) for c in r] for r in rows],colWidths=[W*w for w in widths],repeatRows=1)
    t.setStyle(TableStyle([('GRID',(0,0),(-1,-1),.5,C.black),('BACKGROUND',(0,0),(-1,0),H(GREY)),('VALIGN',(0,0),(-1,-1),'TOP')]))
    story.append(t)
nfig=[0]
def fig(flow,caption):
    nfig[0]+=1
    head=[story.pop()] if story and getattr(story[-1],'style',None) is H2 else []
    story.append(KeepTogether(head+[flow,Paragraph(f'Schéma {nfig[0]} – {caption}',CAP)]))
def dot(name,body,maxw=W,maxh=300):
    src='digraph G{graph[dpi=250,fontname="Carlito",fontsize=11,pad=0.05,nodesep=0.25,ranksep=0.35];node[shape=box,style="rounded,filled",fillcolor="#f2f2f2",fontname="Carlito",fontsize=11,margin="0.12,0.06"];edge[fontname="Carlito",fontsize=9.5,arrowsize=0.7];'+body+'}'
    subprocess.run(['dot','-Tpng','-o',name+'.png'],input=src.encode(),check=True)
    from PIL import Image as I
    w,h=I.open(name+'.png').size
    w,h=w*72/250,h*72/250
    k=min(1,maxw/w,maxh/h)
    return Image(name+'.png',w*k,h*k)

# ---- drawing helpers
def txt(g,x,y,s,size=9,a='middle',f='Ca',col=C.black):
    g.add(String(x,y,s,fontName=f,fontSize=size,textAnchor=a,fillColor=col))
def box(g,x,y,w,h,s,fill,size=9,f='Ca'):
    g.add(Rect(x,y,w,h,rx=3,ry=3,fillColor=H(fill),strokeColor=H('#444444'),strokeWidth=.7))
    ls=s.split('\n')
    for i,l in enumerate(ls):
        txt(g,x+w/2,y+h/2+(len(ls)-1)*size*.55-i*size*1.1-size*.33,l,size,f=f)
def arrow(g,x1,y1,x2,y2,dash=False,col='#222222'):
    l=Line(x1,y1,x2,y2,strokeColor=H(col),strokeWidth=.9)
    if dash:l.strokeDashArray=[3,2]
    g.add(l);a=math.atan2(y2-y1,x2-x1)
    g.add(Polygon([x2,y2,x2-6*math.cos(a-.4),y2-6*math.sin(a-.4),x2-6*math.cos(a+.4),y2-6*math.sin(a+.4)],fillColor=H(col),strokeColor=None))

# ============ 1 Architecture
p('Squelette du projet',H1)
p("Cette partie propose l'architecture complète du système. La <b>Raspberry Pi 4 est le maître I2C</b> : elle fixe le niveau, choisit les jeux et interroge l'Arduino. L'<b>Arduino Uno est l'esclave</b> : il exécute l'ordre reçu, chronomètre seul et tient le résultat à disposition. Les broches, formules et seuils indiqués ici sont des propositions à valider par des essais.")
p('1. Exigences retenues',H2)
table([['Type','Exigence','Cible proposée'],
['Fonctionnelle','Identifier le joueur et choisir le mode','badge RFID puis joystick'],
['Fonctionnelle','Enchaîner évaluation, jeux, score et classement','4 jeux, 3 niveaux'],
['Extra-fonctionnelle','Précision du chronomètre','1 ms ou mieux (Timer1)'],
['Extra-fonctionnelle','Décision de la Pi entre deux jeux','moins de 500 ms'],
['Extra-fonctionnelle','Fonctionnement sans Internet','partie complète en local'],
['Extra-fonctionnelle','Mémoire de l\'Arduino','2 Ko de SRAM au maximum']],[.22,.48,.30])
p('2. Architecture générale',H2)
fig(dot('arch','''rankdir=TB;ranksep=0.45;nodesep=0.5;node[fontsize=13];edge[fontsize=11];
per[label="Périphériques\\nRFID · bouton · joystick · LED\\nafficheur · buzzer"]
ard[label="Arduino Uno (esclave I2C 0x08)\\nFreeRTOS\\njeux + chronométrage",fillcolor="#dbe9f8"]
pi[label="Raspberry Pi 4 (maître I2C)\\nniveau · règles · scores\\nbase SQLite · MQTT",fillcolor="#e0f1dd"]
oled[label="Écran OLED\\n96×96",fillcolor="#e0f1dd"]
net[label="Service distant\\n(classement en ligne)",fillcolor="#fde9d0"]
{rank=same;per;ard;} {rank=same;pi;oled;}
per->ard[dir=both,label="GPIO / UART"]
ard->pi[dir=both,label=" I2C : ordres et mesures"]
pi->oled[label="I2C"]
pi->net[label=" MQTT",style=dashed]''',maxh=215),'Du capteur à la passerelle')

# ============ 2 wiring
p('3. Architecture matérielle',H2)
g=Drawing(W,300)
box(g,170,20,128,262,'',BLUE)
txt(g,234,268,'Arduino Uno',11,f='Ca-B')
L=[('Bouton de réaction','D8 (ICP1)',248),('Lecteur RFID 125 kHz','D7 (UART logiciel)',222),('Joystick X / Y','A0 / A1',196),('LED RGB chaînable','A2 / A3',170),('Buzzer','D2',144)]
R=[('Anneau 20 LED WS2813','D6',248),('Afficheur 4 chiffres','D4 / D5',222),('5 LED rouges (+ résistances)','D3, D9 à D12',196)]
for n,pin,y in L:
    box(g,0,y-9,112,20,n,GREY);g.add(Line(112,y+1,170,y+1,strokeWidth=.8));txt(g,174,y-2,pin,8.5,'start')
for n,pin,y in R:
    box(g,356,y-9,112,20,n,ORANGE);g.add(Line(298,y+1,356,y+1,strokeWidth=.8));txt(g,294,y-2,pin,8.5,'end')
txt(g,294,50,'SDA A4 · SCL A5',9,'end')
box(g,318,36,56,34,'Adaptateur\nde niveau\n5 V / 3,3 V',YEL,8)
box(g,392,30,76,46,'Raspberry Pi 4\nSDA GPIO2\nSCL GPIO3',GREEN,8.5)
for y in (59,47):
    g.add(Line(298,y,318,y));g.add(Line(374,y,392,y))
txt(g,346,24,'+ masse (GND) commune',8)
box(g,392,96,76,30,'OLED 96×96\n(bus I2C de la Pi)',GREEN,8)
arrow(g,430,76,430,96)
fig(g,'Branchements proposés')
p("<b>Deux précautions.</b> L'Arduino travaille en 5 V et la Pi en 3,3 V : il faut un adaptateur de niveau sur SDA et SCL. L'anneau peut consommer environ 1 A en blanc à pleine puissance : limiter la luminosité ou l'alimenter à part, avec la masse commune.")
p("L'écran OLED est relié à la Pi : il est lui-même un périphérique I2C, et l'Arduino, déjà esclave sur son bus, ne peut pas le piloter simplement. La Pi y affiche le niveau et le classement.")

# ============ 3 software arduino
p('4. Logiciel Arduino (FreeRTOS)',H2)
fig(dot('rtos','''rankdir=LR;
isr1[label="ISR I2C\\n(réception / demande)",shape=ellipse,fillcolor="#f8d7d7"]
isr2[label="ISR Timer1\\ncapture du bouton",shape=ellipse,fillcolor="#f8d7d7"]
q1[label="cmdQueue",shape=cds,fillcolor="#fff4c2"]
tc[label="T_Comm (priorité 3)\\ndécode, prépare les trames",fillcolor="#dbe9f8"]
tg[label="T_Jeu (priorité 2)\\njoue une manche",fillcolor="#dbe9f8"]
ti[label="T_Entrées (priorité 2)\\njoystick, RFID",fillcolor="#dbe9f8"]
td[label="T_Affichage (priorité 1)\\nafficheur, LED, buzzer",fillcolor="#dbe9f8"]
buf[label="trames prêtes\\n(section critique)",shape=note,fillcolor="#fff4c2"]
isr1->q1->tc
tc->tg[label="gameQueue"]
tc->td[label="showQueue"]
isr2->tg[label="notification"]
ti->buf[label="badge, mode"]
tg->buf[label="résultat"]
buf->isr1[label="lecture par la Pi",style=dashed,constraint=false]''',maxh=200),'Tâches, interruptions et communication')
table([['Contrainte','Choix proposé'],
['Le tick FreeRTOS sur Uno dure environ 15 ms : trop grossier pour chronométrer.','Temps mesuré par Timer1 (pas de 4 µs), avec comptage des débordements.'],
['Le pilotage de l\'anneau coupe les interruptions un court instant.','Bouton sur D8 : la capture matérielle note l\'instant même si l\'interruption attend.'],
['Le RFID en UART logiciel perturbe les interruptions.','Lecture du badge uniquement hors des jeux.'],
['2 Ko de SRAM.','Piles courtes, à vérifier avec uxTaskGetStackHighWaterMark ; aucun historique sur l\'Arduino.'],
['Rebonds du bouton.','Seul le premier front compte ; réarmement à la manche suivante.']],[.45,.55])
fig(dot('sm','''rankdir=LR;node[fillcolor="#dbe9f8"]
A[label="ATTENTE\\nBADGE"] B[label="CHOIX\\nMODE"] C[label="PRÊT"] D[label="PRÉPARATION\\nfeux un à un"] E[label="EN JEU\\nchrono lancé"] F[label="TERMINÉ\\nrésultat prêt"] X[label="FAUX DÉPART",fillcolor="#f8d7d7"]
A->B[label="badge lu"] B->C[label="joystick"] C->D[label="START_GAME"] D->E[label="extinction"] D->X[label="appui"] E->F[label="appui / fin\\ndu temps"] X->F F->C[label="résultat lu"] F->A[label="RESET",constraint=false]''',maxh=130),"Machine à états de l'Arduino")

# ============ 4 chronogram
p('5. Chronométrage d\'un départ F1',H2)
g=Drawing(W,150)
rows=[('LED 1',100,1),('LED 3',80,3),('LED 5',60,5)]
off=300
for n,y,i in rows:
    on=60+(i-1)*36
    g.add(PolyLine([50,y,on,y,on,y+13,off,y+13,off,y,W,y],strokeColor=H('#c62828'),strokeWidth=1.2));txt(g,0,y+3,n,9,'start')
g.add(PolyLine([50,30,385,30,385,43,415,43,415,30,W,30],strokeWidth=1.2));txt(g,0,33,'Bouton',9,'start')
for x in (off,385):
    g.add(Line(x,14,x,128,strokeDashArray=[2,2],strokeColor=C.grey))
arrow(g,off,18,385,18);arrow(g,385,18,off,18);txt(g,342,6,'temps de réaction',9,f='Ca-B')
arrow(g,204,128,off,128);arrow(g,off,128,204,128);txt(g,252,133,'délai aléatoire',9)
txt(g,off,142,'extinction : départ Timer1',8.5,'start')
txt(g,420,45,'capture ICP1',8.5,'start')
txt(g,96,142,'allumage un par un',8.5)
fig(g,'Chronogramme (appui avant extinction = faux départ ; moins de 100 ms = anticipation)')

# ============ 5 protocol
p('6. Protocole I2C',H2)
p("Un esclave I2C ne peut pas prendre l'initiative : la Pi interroge donc l'état de l'Arduino (toutes les 50 ms environ) jusqu'à obtenir TERMINÉ.")
table([['Code','Commande','Sens','Données'],
['0x01','RESET','Pi vers Arduino','aucune'],
['0x10','START_GAME','Pi vers Arduino','n° de séquence, jeu, niveau, délai min et max, temps limite'],
['0x20','SHOW','Pi vers Arduino','valeur à afficher, couleur, son'],
['0x40','GET_STATUS','Arduino vers Pi','état, n° de séquence'],
['0x41','GET_PLAYER','Arduino vers Pi','identifiant du badge, mode choisi'],
['0x42','GET_RESULT','Arduino vers Pi','trame de résultat ci-dessous']],[.09,.19,.19,.53])
story.append(Spacer(1,8))
g=Drawing(W,52)
x=0
for n,b,c in [('état',1,GREY),('séq.',1,GREY),('jeu',1,BLUE),('drapeaux',1,RED),('temps (ms)',2,GREEN),('délai (ms)',2,GREEN),('réussis',1,ORANGE),('erreurs',1,ORANGE),('précision',1,ORANGE),('XOR',1,YEL)]:
    w=W*b/12;box(g,x,18,w,24,n,c,8.5);txt(g,x+w/2,6,f'{b} o',8);x+=w
fig(g,'Trame de résultat : 12 octets (le tampon Wire en accepte 32)')
g=Drawing(W,322)
X={'Joueur':40,'Arduino':190,'Raspberry Pi':340,'OLED':440}
for n,x in X.items():
    box(g,x-36,298,72,20,n,{'Joueur':GREY,'Arduino':BLUE}.get(n,GREEN),9.5,'Ca-B');g.add(Line(x,298,x,5,strokeDashArray=[2,3],strokeColor=C.grey))
y=280
for a,b,s,dash in [('Joueur','Arduino','badge RFID + choix du mode',0),('Raspberry Pi','Arduino','GET_PLAYER',0),('Arduino','Raspberry Pi','identifiant, mode',1),('Raspberry Pi','Arduino','START_GAME (évaluation)',0),('Arduino','Joueur','feux, puis extinction',0),('Joueur','Arduino','appui bouton',0),('Raspberry Pi','Arduino','GET_STATUS (en boucle)',0),('Arduino','Raspberry Pi','TERMINÉ',1),('Raspberry Pi','Arduino','GET_RESULT',0),('Arduino','Raspberry Pi','temps, drapeaux',1),('Raspberry Pi','OLED','niveau estimé',0),('Raspberry Pi','Arduino','START_GAME (jeu suivant, niveau N)',0)]:
    arrow(g,X[a],y,X[b],y,dash);txt(g,(X[a]+X[b])/2,y+3,s,8.5);y-=23
fig(g,"Séquence d'une partie (les étapes d'évaluation sont répétées x fois)")

# ============ 6 games
p('7. Les quatre jeux',H2)
g=Drawing(W,150)
def ring(cx,cy,cols):
    for i in range(20):
        a=math.pi/2-2*math.pi*i/20
        g.add(Circle(cx+38*math.cos(a),cy+38*math.sin(a),5,fillColor=H(cols(i)),strokeColor=H('#777777'),strokeWidth=.5))
off_='#eeeeee'
for i in range(5):
    g.add(Circle(20+i*20,90,8,fillColor=H('#d32f2f'),strokeColor=C.black,strokeWidth=.5))
txt(g,60,66,'extinction = GO',8.5)
q=['#d32f2f','#1976d2','#388e3c','#fbc02d']
ring(178,90,lambda i:q[((i+2)%20)//5] )
txt(g,178,87,'joystick',9)
box(g,268,74,30,30,'','#388e3c');box(g,302,74,30,30,'','#fbc02d');box(g,285,40,30,30,'','#d32f2f')
txt(g,300,110,'vert = appui',8.5);txt(g,300,28,'jaune, rouge = rien',8.5)
ring(418,90,lambda i:'#1976d2' if i==3 else ('#bbd7f5' if i==2 else off_))
arrow(g,405,90,432,90);txt(g,418,78,'suivre',9)
for x,n,s in [(60,'Départ F1','5 LED rouges'),(178,'Virage','1 couleur = 1 direction'),(300,'Drapeaux','LED RGB'),(418,'Trajectoire','anneau')]:
    txt(g,x,140,n,11,f='Ca-B');txt(g,x,12,s,8.5,f='Ca-I')
fig(g,'Ce que voit le joueur')
table([['Réglage (proposition)','Niveau 1','Niveau 2','Niveau 3'],
['Départ F1 : délai aléatoire','1 à 2 s','0,8 à 3 s','0,5 à 4 s'],
['Virage : directions / temps limite','2 / 1,5 s','4 / 1,2 s','4 / 0,8 s'],
['Drapeaux : part de pièges / affichage','20 % / 1,0 s','35 % / 0,8 s','50 % / 0,5 s'],
['Trajectoire : un tour / tolérance / changements de sens','4 s / ±2 LED / 0','3 s / ±1 LED / 1','2 s / exact / 3']],[.46,.18,.18,.18])

# ============ 7 level
p('8. Calcul du niveau et adaptation',H2)
fig(dot('lvl','''rankdir=LR;
a[label="x = 5 départs",fillcolor="#dbe9f8"] f[label="écarter faux départs\\net temps < 100 ms"] s[label="moyenne, meilleur,\\nécart-type"] n[label="note sur 100",fillcolor="#e0f1dd"]
n1[label="Niveau 1\\nnote < 40",fillcolor="#fff4c2"] n2[label="Niveau 2\\n40 à 69",fillcolor="#fde9d0"] n3[label="Niveau 3\\n70 et plus",fillcolor="#f8d7d7"]
a->f->s->n n->n1 n->n2 n->n3''',maxh=130),"De la mesure au niveau")
table([['Jeu','Note sur 100 (proposition)'],
['Départ F1','100 × (500 − temps moyen en ms) / 350, bornée entre 0 et 100 ; moins 20 par faux départ'],
['Évaluation','80 % de la note de départ + 20 % de régularité (100 − écart-type en ms, minimum 0)'],
['Virage','% de bonnes directions, pondéré par la rapidité'],
['Drapeaux','% de bonnes décisions (appui sur vert, abstention sinon)'],
['Trajectoire','% du temps passé sur la cible'],
['Score final','moyenne des notes de tous les jeux joués']],[.2,.8])
story.append(Spacer(1,8))
fig(dot('game','''rankdir=TB;ranksep=0.25;
id[label="Badge + mode"] ev[label="Évaluation : x départs F1"] lv[label="La Pi estime le niveau"] m[label="Mode ?",shape=diamond,fillcolor="#fff4c2"]
tr[label="Entraînement\\njeu visant le point faible",fillcolor="#e0f1dd"] co[label="Compétition\\nmême suite de jeux par niveau",fillcolor="#fde9d0"]
ad[label="note ≥ 70 : plus dur\\nnote < 40 : plus facile",fillcolor="#e0f1dd"] pe[label="appliquer les pénalités",fillcolor="#fde9d0"]
r1[label="Bilan de progression"] r2[label="Classement"]
id->ev->lv->m m->tr m->co tr->ad->r1 co->pe->r2
ad->tr[label="jeu suivant",style=dashed] pe->co[label="jeu suivant",style=dashed]''',maxh=290),"Logique de jeu sur la Raspberry Pi")

# ============ 8 pi
p('9. Logiciel et déploiement sur la Raspberry Pi',H2)
fig(dot('dep','''rankdir=LR;
subgraph cluster_pi{label="Raspberry Pi 4 – services systemd";style=dashed;
core[label="f1-core (Python)\\nmaître I2C, règles, niveau, OLED",fillcolor="#e0f1dd"]
db[label="SQLite",shape=cylinder,fillcolor="#fff4c2"]
mq[label="mosquitto\\n(broker MQTT)",fillcolor="#dbe9f8"]
web[label="f1-web\\npage du classement",fillcolor="#dbe9f8"]
core->db core->mq[label="publie"] mq->web}
a[label="Arduino",fillcolor="#dbe9f8"] r[label="Serveur distant\\n(réel ou simulé)",fillcolor="#fde9d0"] n[label="Navigateur"]
a->core[dir=both,label="I2C 100 kHz"] mq->r[label="pont MQTT",style=dashed] web->n[label="HTTP"]''',maxh=170),'Passerelle edge')
p("Sujets MQTT proposés : <font face='Ca-B'>f1/etat</font>, <font face='Ca-B'>f1/joueur/&lt;id&gt;/resultat</font>, <font face='Ca-B'>f1/classement</font>. Sans Internet, la partie continue et le pont transmet les résultats au retour du réseau (file d'attente à activer). La somme de contrôle de chaque trame permet de relancer une lecture I2C corrompue.")
fig(dot('er','''rankdir=LR;node[shape=record,style=filled,fillcolor="#fff4c2"]
j[label="{JOUEUR|id_badge (clé)\\lpseudo\\lniveau\\l}"]
s[label="{PARTIE|id (clé)\\lid_badge\\lmode\\ldate\\lscore_final\\l}"]
m[label="{MANCHE|id (clé)\\lid_partie\\ljeu, niveau\\ltemps_ms, erreurs\\lnote\\l}"]
j->s[label="1 à N"] s->m[label="1 à N"]''',maxh=120),'Modèle de données')

# ============ 9 repo, tests, plan
p('10. Organisation du dépôt',H2)
fig(dot('tree','''rankdir=LR;nodesep=0.08;node[height=0.25,fontsize=10]
r[label="f1-project",fillcolor="#fff4c2"]
a[label="arduino/",fillcolor="#dbe9f8"] p[label="raspberry/",fillcolor="#e0f1dd"] c[label="docs/"]
a1[label="f1_slave/f1_slave.ino · tâches"] a2[label="f1_slave/src/drivers/ · bouton, LED, RFID…"] a3[label="f1_slave/src/games/ · un fichier par jeu"] a4[label="f1_slave/protocol.h · codes et trames"]
p1[label="f1_core.py · boucle de jeu"] p2[label="i2c_link.py · level.py · db.py"] p3[label="web/ · systemd/"] c1[label="README · câblage · rapport"]
r->a r->p r->c a->a1 a->a2 a->a3 a->a4 p->p1 p->p2 p->p3 c->c1''',maxh=230),'Arborescence proposée')
p('11. Plan de validation',H2)
table([['Essai','Ce qu\'on vérifie','Critère proposé'],
['Chronomètre','écart avec un oscilloscope ou un analyseur logique','1 ms au plus'],
['Liaison I2C','1 000 échanges à la suite','aucune trame fausse acceptée'],
['Réactivité de la Pi','durée entre résultat reçu et ordre suivant','moins de 500 ms'],
['Coupure d\'Internet','partie complète hors ligne','aucun résultat perdu'],
['Mémoire Arduino','marge de pile de chaque tâche','marge positive en jeu']],[.22,.53,.25])
p('12. Planning jusqu\'au rendu (17 janvier 2027, 22 h)',H2)
g=Drawing(W,150)
weeks=['14–20 déc.','21–27 déc.','28 déc.–3 janv.','4–10 janv.','11–17 janv.']
x0=150;cw=(W-x0)/5
for i,w in enumerate(weeks):
    txt(g,x0+cw*(i+.5),138,w,9,f='Ca-B');g.add(Line(x0+cw*i,4,x0+cw*i,132,strokeColor=C.lightgrey))
for k,(n,a,b,c) in enumerate([('Pilotes des périphériques',0,1.3,BLUE),('FreeRTOS et jeux',.8,2.5,BLUE),('Liaison I2C',1.5,2.7,YEL),('Passerelle : niveau, base, MQTT',2.2,3.8,GREEN),('Tests et mesures',3.2,4.4,ORANGE),('Rapport et soutenance',3,5,RED)]):
    y=113-k*21;txt(g,0,y+4,n,9.5,'start');g.add(Rect(x0+cw*a,y,cw*(b-a),13,rx=3,ry=3,fillColor=H(c),strokeColor=H('#555555'),strokeWidth=.6))
fig(g,'Planning proposé')
p('13. Points à confirmer',H2)
for s in ["Anneau : la description indique 24 LED, la liste du matériel en indique 20 (retenu ici).",
          "Nombre de départs d'évaluation x : 5 proposé.",
          "Matériel à ajouter à la liste : écran OLED, buzzer, adaptateur de niveau, résistances."]:
    p('• '+s)

def foot(c,doc):
    c.setFont('Ca',9);c.setFillColor(C.grey);c.drawRightString(612-72,36,str(doc.page+3))
SimpleDocTemplate('annexe.pdf',pagesize=letter,leftMargin=72,rightMargin=72,topMargin=60,bottomMargin=56).build(story,onFirstPage=foot,onLaterPages=foot)
w=PdfWriter()
w.append(os.path.join(HERE,'description.pdf'));w.append('annexe.pdf')
w.write(OUT)
print(len(PdfReader('annexe.pdf').pages),nfig)
