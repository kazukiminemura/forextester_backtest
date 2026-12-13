"use strict";

window.MarketChart = class MarketChart {
    constructor(canvas, onTrade, onHover) {
        this.canvas=canvas;
        this.ctx=canvas.getContext("2d");
        this.onTrade=onTrade;
        this.onHover=onHover;
        this.observer=new ResizeObserver(()=>this.draw());
        this.observer.observe(canvas);
        canvas.onwheel=e=>{
            if(!this.bars) return;
            e.preventDefault();
            this.zoom(e.deltaY<0?0.8:1.25, e.offsetX/this.width);
        };
        canvas.onpointerdown=e=>{
            canvas.setPointerCapture(e.pointerId);
            this.drag={x:e.offsetX,left:this.left};
        };
        canvas.onpointermove=e=>{
            if(!this.bars) return;
            this.cursor={x:e.offsetX,y:e.offsetY};
            if(this.drag){
                this.left=this.drag.left+(this.drag.x-e.offsetX)*this.span/this.width;
                this.bound();
            }
            this.schedule();
        };
        canvas.onpointerup=e=>{
            if(this.drag && Math.abs(e.offsetX-this.drag.x)<5){
                const hit=this.hit(e.offsetX,e.offsetY);
                if(hit) this.onTrade(hit.i);
            }
            this.drag=null;
        };
        canvas.onpointercancel=()=>{this.drag=null;};
        canvas.onpointerleave=()=>{this.cursor=null;this.schedule();};
        canvas.ondblclick=()=>this.focus(this.selected);
    }
    schedule(){
        if(!this.frame) this.frame=requestAnimationFrame(()=>{this.frame=0;this.draw();});
    }
    hit(x,y){
        return this.targets?.findLast(m=>Math.abs(m.x-x)<9 && Math.abs(m.y-y)<10);
    }
    setData(data, config){
        this.bars=data.candles;
        this.digits=data.decimals;
        const index=new Map(this.bars.map(([time],i)=>[time,i]));
        // Only extend a level once the source pattern or profile was confirmed.
        // A confirmation during a closure starts at the next available candle.
        const firstBar=time=>{
            let low=0,high=this.bars.length;
            while(low<high){
                const mid=(low+high)>>>1;
                if(this.bars[mid][0]<time.slice(0,16)) low=mid+1;
                else high=mid;
            }
            return low;
        };
        const analysis=t=>{
            const primary="#af5908",secondary="#416688";
            const level=(name,value,time,color)=>({name,value,start:firstBar(time),color});
            if(t.retest_price!=null) return [
                level("H1 転換線",t.retest_price,t.retest_confirmed,primary),
                level(t.direction==="long"?"H1 安値":"H1 高値",t.h1_extreme,t.turn_confirmed,secondary)
            ];
            if(t.vp_price!=null) return [
                level("週足 "+t.vp_level,t.vp_price,t.vp_confirmed,primary),
                level("H4 上限",t.h4_upper,t.h4_confirmed,secondary),
                level("H4 下限",t.h4_lower,t.h4_confirmed,secondary)
            ];
            return [];
        };
        this.trades=data.trades.map((t,i)=>({
            i, long:t.direction==="long", entry:t.entry_bar??index.get(t.entry_time.slice(0,16)),
            exit:t.exit_bar??index.get(t.exit_time.slice(0,16)), a:t.entry_price,b:t.exit_price,
            stop:t.initial_stop,target:t.first_target,levels:analysis(t)
        }));
        this.averages=config.strategy==="sma"?[+config.fast,+config.slow].map(period=>{
            let sum=0;
            return this.bars.map((bar,i)=>{
                sum+=bar[4];
                if(i>=period) sum-=this.bars[i-period][4];
                return i+1>=period?sum/period:null;
            });
        }):[];
    }
    bound(){
        const total=this.bars.length;
        this.span=Math.min(total,Math.max(10,this.span));
        const pad=Math.min(this.span*0.18,16);
        this.left=Math.max(-pad,Math.min(total-this.span+pad,this.left));
    }
    focus(i){
        this.selected=i;
        const t=this.trades[i];
        this.cursor=null;
        if(!t) return this.all();
        const base=Math.max(36,Math.floor(this.canvas.clientWidth/(t.stop==null?8:16)));
        this.span=Math.max(base,(t.exit-t.entry+1)*1.45);
        this.left=(t.entry+t.exit-this.span)/2;
        this.bound();
        if(this.span===this.bars.length) this.left=-0.5;
        this.draw();
    }
    all(){
        this.span=this.bars.length;
        this.left=-0.5;
        this.draw();
    }
    zoom(scale, fraction=0.5){
        const old=this.span;
        this.span=Math.min(this.bars.length,Math.max(10,old*scale));
        this.left+=(old-this.span)*Math.min(1,Math.max(0,fraction));
        this.bound();
        this.draw();
    }
    draw(){
        const canvas=this.canvas, c=this.ctx, bars=this.bars;
        if(!bars || !canvas.clientWidth || !this.span) return;
        const w=this.width=canvas.clientWidth-71,h=canvas.clientHeight-29;
        const ratio=window.devicePixelRatio||1;
        if(canvas.width!==Math.round(canvas.clientWidth*ratio) || canvas.height!==Math.round(canvas.clientHeight*ratio)){
            canvas.width=Math.round(canvas.clientWidth*ratio);
            canvas.height=Math.round(canvas.clientHeight*ratio);
        }
        c.setTransform(ratio,0,0,ratio,0,0);
        c.clearRect(0,0,w+71,h+29);
        c.font="12px Segoe UI, sans-serif";
        c.textBaseline="middle";
        const step=w/this.span, x=i=>Math.round((i-this.left)*step)+0.5;
        const from=Math.max(0,Math.floor(this.left)),to=Math.min(bars.length-1,Math.ceil(this.left+this.span));
        const visible=this.trades.filter(t=>t.exit>=from && t.entry<=to);
        const current=this.trades[this.selected];
        const levels=this.showAnalysis && current && current.exit>=from?
            current.levels.filter(l=>l.start<=to || current.entry<=to):[];
        let lo=Infinity,hi=-Infinity;
        for(let i=from;i<=to;i++){
            lo=Math.min(lo,bars[i][3]);
            hi=Math.max(hi,bars[i][2]);
        }
        for(const t of visible){
            if(t.entry>=from){lo=Math.min(lo,t.a);hi=Math.max(hi,t.a);}
            if(t.exit<=to){lo=Math.min(lo,t.b);hi=Math.max(hi,t.b);}
            if(t===current && t.stop!=null){
                lo=Math.min(lo,t.stop,t.target);
                hi=Math.max(hi,t.stop,t.target);
            }
        }
        for(const level of levels){
            lo=Math.min(lo,level.value);
            hi=Math.max(hi,level.value);
        }
        const range=Math.max(hi-lo,10**-this.digits);
        const margin=Math.min(h*0.24,65);
        const y=v=>Math.round(margin+(hi-v)*(h-margin*2)/range)+0.5;
        function line(x1,y1,x2,y2,color,width=1,dash=[]){
            c.strokeStyle=color;c.lineWidth=width;c.setLineDash(dash);
            c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke();
            c.setLineDash([]);
        }
        function text(value,px,py,color="#55637a",align="left"){
            c.textAlign=align;c.fillStyle=color;c.fillText(value,px,py);
        }
        const labels=[];
        function badge(value,px,py,color,max=w,anchor=null){
            const size=c.measureText(value).width+14;
            let left=Math.max(0,Math.min(px-size/2,max-size));
            if(anchor){
                const free=(l,v)=>labels.every(b=>l+size+4<b.left || l>b.right+4 || Math.abs(v-b.y)>25);
                const candidates=[left,...labels.flatMap(b=>[b.left-size-6,b.right+6])];
                candidates.sort((a,b)=>Math.abs(a-left)-Math.abs(b-left));
                const next=candidates.find(l=>l>=0 && l+size<=max && free(l,py));
                if(next!=null) left=next;
                else for(const delta of [28,-28,56,-56,84,-84]){
                    if(py+delta>12 && py+delta<h-12 && free(left,py+delta)){py+=delta;break;}
                }
                labels.push({left,right:left+size,y:py});
                line(anchor.x,anchor.y,Math.min(left+size-6,Math.max(left+6,px)),py,color,1,[2,2]);
            }
            c.fillStyle=color;c.beginPath();c.roundRect(left,py-11,size,22,4);c.fill();
            text(value,left+7,py,"white");
        }
        const grid="#e9edf3";
        const rough=range/Math.max(2,(h-2*margin)/55);
        const power=10**Math.floor(Math.log10(rough));
        const unit=Math.max(10**-this.digits,[1,2,2.5,5,10].find(n=>n*power>=rough)*power);
        for(let v=Math.floor(lo/unit)-3;v<=Math.ceil(hi/unit)+3;v++){
            const py=y(v*unit);
            if(py<9 || py>h-9) continue;
            line(0,py,w,py,grid);
            text((v*unit).toFixed(this.digits),w+8,py);
        }
        const interval=Math.ceil(100/step);
        for(let i=Math.ceil(from/interval)*interval;i<=to;i+=interval){
            const px=x(i);
            if(px<35 || px>w-30) continue;
            line(px,0,px,h,grid);
            text(bars[i][0].slice(5,this.span>400?10:16),px,h+14,"#55637a","center");
        }
        line(w+0.5,0,w+0.5,h,"#dce1ea");
        line(0,h+0.5,w,h+0.5,"#dce1ea");
        c.save();c.beginPath();c.rect(0,0,w,h);c.clip();
        for(const {start,value,color} of levels){
            const px=x(Math.min(start,current.entry)),py=y(value);
            line(px,py,w,py,color,1.35);
            c.fillStyle=color;c.beginPath();c.arc(px,py,3,0,2*Math.PI);c.fill();
        }
        if(current && this.span<800){
            c.fillStyle="#2962ff0c";
            c.fillRect(x(current.entry),0,Math.max(1,x(current.exit)-x(current.entry)),h);
        }
        const body=Math.max(1,Math.floor(step*0.72));
        for(let i=from;i<=to;i++){
            const [,open,high,low,close]=bars[i],px=x(i);
            const color=close>=open?"#089981":"#f23645";
            line(px,y(high),px,y(low),color);
            c.fillStyle=color;c.fillRect(Math.round(px-body/2),Math.min(y(open),y(close)),body,Math.max(1,Math.abs(y(open)-y(close))));
        }
        this.averages.forEach((values,n)=>{
            c.beginPath();c.lineWidth=1.45;c.strokeStyle=n?"#ec9421":"#2962ff";
            for(let i=from;i<=to;i++) if(values[i]!==null) c.lineTo(x(i),y(values[i]));
            c.stroke();
        });
        this.targets=[];
        if(current?.stop!=null && visible.includes(current)){
            const left=Math.max(0,x(current.entry)),right=Math.min(w,x(current.exit));
            const labelX=left>165?left-119:Math.min(w-48,right+119);
            for(const [key,value,color] of [["TP",current.target,"#00836e"],["SL",current.stop,"#c23148"]]){
                const py=y(value);
                line(Math.min(left,labelX),py,Math.max(right,labelX),py,color,1.5,[6,4]);
                badge(key+" "+value.toFixed(this.digits),labelX,py,color,w,{x:left,y:py});
            }
        }
        const mark=t=>{
            const active=t===current,entryColor=t.long?"#2359e8":"#ce2746",exitColor="#7541c6";
            const ax=x(t.entry),ay=y(t.a),bx=x(t.exit),by=y(t.b);
            const dir=t.long?1:-1;
            line(ax,ay,bx,by,active?"#203652":"#8591a6",active?2:1,[5,4]);
            const r=active?5:3.5;
            c.fillStyle=exitColor;c.strokeStyle="white";c.lineWidth=1;
            c.beginPath();c.moveTo(bx,by-r-1);c.lineTo(bx+r+1,by);c.lineTo(bx,by+r+1);c.lineTo(bx-r-1,by);c.closePath();c.fill();c.stroke();
            this.targets.push({x:bx,y:by,i:t.i});
            const arrow=ay+dir*15;
            c.fillStyle=entryColor;
            c.beginPath();c.moveTo(ax,ay);c.lineTo(ax-7,ay+dir*10);c.lineTo(ax-3,ay+dir*10);
            c.lineTo(ax-3,arrow+dir*5);c.lineTo(ax+3,arrow+dir*5);c.lineTo(ax+3,ay+dir*10);
            c.lineTo(ax+7,ay+dir*10);c.closePath();c.fill();c.stroke();
            this.targets.push({x:ax,y:arrow,i:t.i});
            if(!active) return;
            c.beginPath();c.arc(ax,ay,4,0,2*Math.PI);c.fill();c.stroke();
            const label=(px,py,offset,value,color)=>{
                if(px<0 || px>w) return;
                const sign=Math.sign(offset);
                let level=py+offset;
                for(let i=from;i<=to;i++){
                    if(Math.abs(x(i)-px)>65) continue;
                    level=sign>0?Math.max(level,y(bars[i][3])+22):Math.min(level,y(bars[i][2])-22);
                }
                badge(value,px,level,color,w,{x:px,y:py+sign*6});
            };
            label(ax,ay,dir*39,(t.long?"買い":"売り")+" Entry  "+t.a.toFixed(this.digits),entryColor);
            label(bx,by,-dir*38,"決済 Exit  "+t.b.toFixed(this.digits),exitColor);
        };
        for(const t of visible){
            if(t===current) continue;
            if(this.span<=800) mark(t);
            else{
                c.fillStyle=t.long?"#2359e8":"#ce2746";
                c.fillRect(x(t.entry)-1,y(t.a)-2,3,4);
                c.fillStyle="#7541c6";c.fillRect(x(t.exit)-1,y(t.b)-2,3,4);
                this.targets.push({x:x(t.entry),y:y(t.a),i:t.i},{x:x(t.exit),y:y(t.b),i:t.i});
            }
        }
        if(current && visible.includes(current)) mark(current);
        for(const {name,value,color} of levels){
            const py=y(value);
            badge(name+" "+value.toFixed(this.digits),w-61,py,color,w,{x:w,y:py});
        }
        c.restore();
        const cursor=this.cursor;
        let index=Math.min(to,Math.floor(this.left+this.span));
        if(cursor && cursor.x<w && cursor.y<h){
            index=Math.min(bars.length-1,Math.max(0,Math.round(this.left+cursor.x/step)));
            const px=x(index),py=cursor.y;
            line(px,0,px,h,"#65748a",1,[4,4]);line(0,py,w,py,"#65748a",1,[4,4]);
            badge(bars[index][0],px,h+14,"#24334a");
            badge((hi-(py-margin)*range/(h-margin*2)).toFixed(this.digits),w+35,Math.max(11,Math.min(h-11,py)),"#24334a",w+71);
            canvas.style.cursor=this.hit(cursor.x,cursor.y)?"pointer":"crosshair";
        }
        this.onHover(bars[index]);
    }
};
