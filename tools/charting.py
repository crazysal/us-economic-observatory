"""Shared standalone SVG primitives for new chapters. Frozen legacy charts keep their own code."""
from html import escape
from math import floor, ceil, log10

COLORS=("#137C80","#364A91","#C26727","#99648A","#607284","#2D875C")
NAVY="#172b3a"; GRID="#dce4e8"

def date_label(p,freq):
    if freq=="annual": return p[:4]
    if freq=="quarterly": return f"{p[:4]} Q{(int(p[5:7])-1)//3+1}"
    return p[:7]

def tx(x,y,s,size=13,weight="normal",anchor="start",color=NAVY):
    return f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'

def ln(x1,y1,x2,y2,c=GRID,w=1):
    return f'<line x1="{x1:.1f}" x2="{x2:.1f}" y1="{y1:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"/>'

class Figure:
    def __init__(self,title,subtitle,foot,panels=2):
        self.h=130+panels*290+len(foot)*19
        self.s=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{self.h}" viewBox="0 0 1000 {self.h}">',
                '<rect width="100%" height="100%" fill="#fff"/>',
                '<g font-family="Arial, Helvetica, sans-serif">',tx(26,38,title,25,"bold"),tx(26,62,subtitle,15)]
        self.foot=foot;self.panels=panels
    def line(self,i,title,dates,groups,unit,zero=False,lim=None,fmt=lambda v:f"{v:.1f}",freq="monthly"):
        # groups: (label, values, color). Missing values break lines.
        top=111+i*290;bottom=top+210;x0=75;x1=700
        self.s += [tx(26,top-21,title,17,"bold"),tx(x0,top-3,unit,12)]
        if not dates or not groups or any(len(vs) != len(dates) for _,vs,_ in groups):
            raise ValueError("line panel requires dates and aligned series")
        vals=[v for _,vs,_ in groups for v in vs if v is not None]
        if not vals:
            self.s.append(tx(x0,top+35,"No observations available",13))
            return
        lo=min(vals);hi=max(vals)
        if zero:lo=min(lo,0);hi=max(hi,0)
        raw=(hi-lo)/5 or 1
        mag=10**floor(log10(raw))
        step=next((z*mag for z in (1,2,2.5,5,10) if z*mag>=raw),10*mag)
        low=floor(lo/step)*step;high=ceil(hi/step)*step
        if low == high:low-=step;high+=step
        if lim:low,high,step=lim
        if not (low < high and step > 0):raise ValueError("invalid line axis limits")
        def x(j):return x0+(x1-x0)*j/max(1,len(dates)-1)
        def y(v):return bottom-(bottom-top)*(v-low)/(high-low)
        for j in range(round((high-low)/step)+1):
            v=low+j*step;self.s += [ln(x0,y(v),x1,y(v), "#8698a3" if abs(v)<1e-9 else GRID),tx(x0-8,y(v)+4,f"{v:g}",11,anchor="end")]
        for j,p in enumerate(dates):
            if freq=="annual" or p.endswith("-01-01"):
                self.s += [ln(x(j),bottom,x(j),bottom+5),tx(x(j),bottom+19,p[:4],11,anchor="middle")]
        for n,(label,vs,c) in enumerate(groups):
            # Draw contiguous segments; no bridge across missing observations.
            seg=[]
            for j,v in enumerate([*vs,None]):
                if v is None:
                    if len(seg)>1:self.s.append(f'<polyline points="{" ".join(seg)}" stroke="{c}" stroke-width="2.2" fill="none" stroke-linejoin="round"/>')
                    elif seg:
                        cx,cy=seg[0].split(",")
                        self.s.append(f'<circle cx="{cx}" cy="{cy}" r="3.0" fill="{c}"/>')
                    seg=[]
                else:
                    seg.append(f"{x(j):.2f},{y(v):.2f}")
            j=next((j for j in range(len(vs)-1,-1,-1) if vs[j] is not None),None)
            if j is None:
                yy=top+15+n*31
                self.s += [tx(748,yy,label,13,"bold"),tx(748,yy+15,"Unavailable",12,color=c)]
                continue
            self.s.append(f'<circle cx="{x(j):.2f}" cy="{y(vs[j]):.2f}" r="3.3" fill="{c}"/>')
            yy=top+15+n*31
            self.s += [ln(721,yy-4,741,yy-4,c,3),tx(748,yy,label,13,"bold"),
                       tx(748,yy+15,f"{date_label(dates[j],freq)}: {fmt(vs[j])}",12,color=c)]
    def bar(self,i,title,rows,unit,fmt=lambda v:f"{v:+.1f}",lim=None):
        top=111+i*290;bottom=top+210;x0=304;x1=920
        self.s += [tx(26,top-21,title,17,"bold"),tx(x0,top-3,unit,12)]
        lo=min(0,min(v for _,v,_ in rows));hi=max(0,max(v for _,v,_ in rows))
        if lim:lo,hi=lim
        else:
            pad=(hi-lo)*.16 or 1;lo-=pad;hi+=pad
        def x(v):return x0+(v-lo)*(x1-x0)/(hi-lo)
        self.s.append(ln(x(0),top,x(0),bottom,"#8495a1",1.3))
        raw=(hi-lo)/5 or 1
        mag=10**floor(log10(raw))
        step=next((z*mag for z in (1,2,2.5,5,10) if z*mag>=raw),10*mag)
        for j in range(ceil(lo/step),floor(hi/step)+1):
            tick=j*step
            self.s += [ln(x(tick),bottom,x(tick),bottom+5),tx(x(tick),bottom+19,f"{tick:g}",11,anchor="middle")]
        dy=(bottom-top)/len(rows)
        for j,(label,v,c) in enumerate(rows):
            y=top+(j+.5)*dy
            self.s += [tx(26,y+4,label,13),f'<rect x="{min(x(0),x(v)):.1f}" y="{y-min(9,dy*.32):.1f}" width="{abs(x(v)-x(0)):.1f}" height="{2*min(9,dy*.32):.1f}" fill="{c}"/>',
                       tx(x(v)+(6 if v>=0 else -6),y+4,fmt(v),12,"bold","start" if v>=0 else "end",c)]
    def save(self,path):
        y=111+self.panels*290
        self.s.append(ln(26,y-18,974,y-18))
        for i,line in enumerate(self.foot):
            self.s.append(tx(26,y+i*19,line,12,color="#526674"))
        path.write_text("\n".join(self.s+["</g></svg>"])+"\n", encoding="utf-8")
