import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
import json,math
from pathlib import Path
m=json.loads(Path('results/metrics.json').read_text())
plt.rcParams.update({'font.size':8,'font.family':'DejaVu Sans','pdf.fonttype':42,'axes.spines.right':False,'axes.spines.top':False,'axes.linewidth':.6})
blue,red,green,gold,ink='#245998','#ba422e','#087761','#9a570a','#17334e'
def start():
    global f,ax
    f,ax=plt.subplots(figsize=(5.1,3.1));f.subplots_adjust(0,0,1,1)
    ax.axis('off');ax.set(xlim=(0,100),ylim=(0,60))
def box(x,y,w,h,s,c=blue,fill='white',size=10):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.2,rounding_size=1',facecolor=fill,edgecolor=c,lw=1))
    ax.text(x+w/2,y+h/2,s,va='center',ha='center',fontsize=size,color=c,weight='medium')
def group(x,y,w,h,s,c):
    ax.add_patch(Rectangle((x,y),w,h,facecolor=c+'0c',edgecolor=c,linestyle='--',lw=.9))
    ax.text(x+1.7,y+h-3.6,s,color=c,fontsize=9,weight='bold')
def arr(x,y,a,b,c=ink,r=0):
    ax.annotate('',(a,b),(x,y),arrowprops=dict(arrowstyle='-|>',color=c,lw=1.1,connectionstyle=f'arc3,rad={r}'))
def save(k,p='system'):
    for ext in ['pdf','svg']:f.savefig(f'results/{k}-{p}.{ext}',bbox_inches='tight',pad_inches=.035)
    plt.close(f)
start()
group(1,31,98,28,'Source observations',blue)
box(4,35,22,14,'Version log\n500 ticks');box(36,35,25,14,'Changes per\nfact class');box(71,35,25,14,'Estimated\nsurvival',green)
arr(26,42,36,42);arr(61,42,71,42);arr(84,35,84,22,green)
group(1,1,98,27,'Planner',green)
box(4,4,20,14,'Retrieve\nfact',ink);box(32,4,25,14,'Age since\nverification',gold);box(68,4,28,18,'Below 0.85?\nRefresh source',green)
arr(24,11,32,11);arr(57,11,68,11);arr(73,22,53,18,red,.25)
ax.text(30,24,'Reset on verification only',color=red,fontsize=8.5)
save('memory')
start()
box(1,39,23,18,'Trace times\n+ synthetic\nadapter IDs')
box(34,39,27,18,'Router\nEarliest finish',green)
box(72,39,27,18,'Directory\nCopy counts',gold)
arr(24,48,34,48);arr(61,51,72,51);arr(72,45,61,45,gold)
for j in range(4):
    x=2+25*j
    group(x,1,21,22,'Worker '+str(j+1),blue)
    for i,key in enumerate(['ABC','BDE','CEF','AFG'][j]):box(x+1.5+i*6,5,5.2,9,key,red if key in 'DG' else green)
    arr(47,39,x+10,23)
ax.text(70,30,'Red = last copy',color=red,fontsize=9)
save('lora')
start()
group(1,34,98,25,'Offline schedule',gold)
box(4,37,24,13,'Grid trace\n48 intervals',gold);box(37,37,26,13,'Sort intervals\nby intensity',gold);box(72,37,24,13,'Allocate n\nfast slots',gold)
arr(28,44,37,44);arr(63,44,72,44)
group(1,1,98,29,'Greedy decoding',blue)
box(4,5,21,13,'Context');box(35,5,28,13,'Draft 0 or 2\ncharacters',green);box(73,5,23,13,'Target\nverification')
arr(25,11,35,11);arr(63,11,73,11);arr(82,37,49,18,gold)
arr(76,18,21,18,blue,-.19);ax.text(30,25,'Verified prefix',color=blue,fontsize=8)
save('carbon')
start()
for x,desc in [(1,'Replicated assertions'),(53,'Planning view')]:
    group(x,1,46,58,desc,blue if x==1 else green)
    for xx,yy,t in [(18,39,'A'),(5,8,'B'),(31,8,'C')]:box(x+xx,yy,9,9,t)
    arr(x+20,39,x+10,17);arr(x+14,12,x+31,12)
    if x==1:arr(x+36,17,x+26,39,red)
    else:ax.plot([x+36,x+26],[17,39],ls=':',c=red)
    for xx,yy,t in [(10,29,'4'),(21,14,'3'),(32,28,'1')]:ax.text(x+xx,yy,t,color=ink)
    ax.text(x+4,3,'C → A retained' if x==1 else 'C → A suppressed',fontsize=9,color=red)
arr(44,31,56,31,green)
save('graph')
start()
group(1,1,98,58,'Single rollback target   /   128 pages of 64 KiB',blue)
for i,text in enumerate(['Before','After step 7','Restored']):
    y=44-i*17
    ax.text(4,y,text,va='center',color=ink,fontsize=9)
    for j in range(12):
        hot=j in (1,3,4)
        ax.add_patch(Rectangle((26+4*j,y-3),3.6,6,fc='#f5ad74' if hot and i==1 else '#c0e4de' if hot else '#e3ecf8',ec=ink,lw=.6))
box(79,22,17,13,'Saved\npages',green)
arr(74,44,87,35,green);arr(87,22,74,10,green)
arr(44,41,44,30);arr(44,24,44,13)
ax.text(48,35,'Guest writes',fontsize=8,color=red);ax.text(48,18,'Restore',fontsize=8,color=green)
save('checkpoint')
for k,d in m.items():
    f,ax=plt.subplots(figsize=(3.55,1.78),layout='constrained')
    ax.grid(axis='y',alpha=.25);ax.set_axisbelow(True)
    if k=='memory':
        for (name,(a,b,c)),col in zip(list(d.items())[:4],[blue,red,green,gold]):
            ax.scatter(c,a,c=col);ax.annotate(name,(c,a),xytext=(4 if c<6000 else -7,6 if c<6000 else -13),ha='left' if c<6000 else 'right',textcoords='offset points',color=col)
        ax.set(xlabel='Source checks per 10,000 tasks',ylabel='Correct tasks (%)',ylim=(-5,105),xlim=(-400,13000))
    if k=='carbon':
        x,y=zip(*d['curve']);ax.plot(x,y,'.-',color=green,ms=3);ax.scatter(x[24],y[24],color=red);ax.set(xlabel='Modeled ms per output character',ylabel='µg CO₂ / character')
    if k=='graph':
        for j,label,col in [(2,'Stored',blue),(3,'Retracted',red),(4,'Visible',green)]:
            ax.plot([8,16,32],[z[j] for z in d.values()],'o-',ms=4,label=label,color=col)
        ax.set(xticks=[8,16,32],xlabel='Vertices',ylabel='Edge count');ax.legend(frameon=False,fontsize=7)
    if k=='lora':
        bars=ax.bar(['Round robin','Directory','Home','Delayed'],[x[0] for x in d.values()],color=[blue,green,gold,red]);ax.bar_label(bars,fontsize=8);ax.set(ylabel='Cold loads',ylim=(0,9200));ax.tick_params(axis='x',labelsize=7)
    if k=='checkpoint':
        for i,(mode,col) in enumerate([('All pages',blue),('First write',red)]):
            vals=[d[mode+str(j)] for j in (1,4,12)]
            ax.errorbar([7,28,84],[v[0] for v in vals],yerr=[[0]*3,[v[1]-v[0] for v in vals]],color=col,label=mode,marker='o',ms=4,capsize=3)
        ax.set(xticks=[7,28,84],xlabel='Pages touched',ylabel='Restore time (µs)',ylim=(0,250));ax.legend(frameon=False,fontsize=7)
    save(k,'chart')
