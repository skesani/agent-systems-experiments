from pathlib import Path
from html import escape
def draw(r):
    for name,data in r.items():
        if name=='carbon':
            series=data['curve']
            title='Modeled latency (ms/token) vs emissions (micrograms CO2/token)'
        else:
            title={'memory':'Tasks with both facts current (%)','lora':'Cold loads across 19,366 arrivals','graph':'Stored edge registers by node count','checkpoint':'Median restore time (microseconds)'}[name]
            series=[(str(k),v[2 if name=='graph' else 0]) for k,v in data.items()]
        svg=['<svg xmlns="http://www.w3.org/2000/svg" width="900" height="270" viewBox="0 0 900 270"><rect width="900" height="270" fill="#eff5fa"/>']
        def txt(x,y,t,size=20):
            svg.append(f'<text x="{x}" y="{y}" font-size="{size}" font-family="Helvetica" fill="#122d48">{escape(str(t))}</text>')
        txt(24,34,title,23)
        if name=='carbon':
            for x,y in series:
                svg.append(f'<circle cx="{95+(x-4)*118}" cy="{213-(y-150)*4.7}" r="4" fill="#067e79"/>')
            for x in range(4,11):txt(90+118*(x-4),252,x)
            for y in (150,160,170,180):txt(20,220-(y-150)*4.7,y)
        else:
            for i,(label,v) in enumerate(series):
                y=65+i*200/len(series)
                txt(24,y+11,label)
                w=v/max(n for _,n in series)*530
                color='#3464aa' if i%2==0 else '#007f76'
                svg.append(f'<rect x="220" y="{y-5}" width="{w}" height="19" rx="3" fill="{color}"/>')
                txt(232+w,y+11,v)
        Path('results',name+'.svg').write_text(''.join(svg)+'</svg>')
