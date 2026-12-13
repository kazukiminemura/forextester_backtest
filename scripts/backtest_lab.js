/* global Plotly */
"use strict";
const el = id => document.getElementById(id);
const form = el("settings"), f = form.elements;
const up = "#00947c", down = "#df5468", blue = "#386bce";
const fmt = (x, digits=2) => x.toLocaleString("ja-JP", {minimumFractionDigits:digits, maximumFractionDigits:digits});
const signed = x => (x>0?"+":"")+fmt(x);
const side = t => t.direction==="long"?"買い":"売り";
const tone = x => x===0?"":x>0?"pos":"neg";
let catalog, data, config, selected, indices;
const price = value => value.toFixed(data.decimals);

function instrument(reset=false) {
    const item = catalog.find(a=>a.symbol===f.symbol.value);
    for(const input of [f.start,f.end]) {
        input.min=item.start;
        input.max=item.end;
    }
    if(reset || !f.start.value || f.start.value<item.start || f.end.value>item.end) {
        const year = Number(item.end.slice(0,4))-1;
        if(item.start<=year+"-01-01"){
            f.start.value=year+"-01-01";
            f.end.value=year+"-12-31";
        } else {
            f.start.value=item.start;
            f.end.value=item.end;
        }
    }
    if(el("unit").textContent!==item.currency) f.capital.value=item.currency==="JPY"?1000000:10000;
    el("unit").textContent=item.currency;
    el("range").textContent=`履歴  ${item.start} 〜 ${item.end}`;
    el("cost").textContent=`固定スプレッド ${item.spread.toFixed(item.decimals)} ｜ 手数料 ${item.commission} ${item.currency} / lot（片道）`;
}
function rules(){
    const sma=f.strategy.value==="sma";
    el("fast").textContent=sma?"短期":"決済期間";
    el("slow").textContent=sma?"長期":"新規期間";
    el("rule").textContent=(sma?"短期SMAが長期を上回ると買い、下回ると売り。":"終値が過去の高安を抜けると仕掛け、短期の逆側を抜けると決済。")+" 固定TP・SLなし。";
}
function chart(id,traces,options={}){
    const axis={gridcolor:"#edf1f6",zerolinecolor:"#b9c5d5",fixedrange:id!=="price",nticks:5};
    return Plotly.react(id,traces,{
        margin:{t:12,r:14,b:32,l:10},showlegend:false,
        font:{family:"Segoe UI, sans-serif",size:11,color:"#61728a"},
        hovermode:"closest",hoverlabel:{font:{size:13}},
        xaxis:{...axis,showgrid:false,automargin:true,...options.x},
        yaxis:{...axis,automargin:true,side:"right",...options.y},
        annotations:options.labels||[]
    },{responsive:true,displayModeBar:false,displaylogo:false});
}
function performance(){
    const months={}, x=[data.start], y=[0];
    for(const bar of data.candles) months[bar[0].slice(0,7)]=0;
    for(const t of data.trades){
        x.push(t.exit_time);
        y.push(y.at(-1)+t.net_pnl);
        months[t.exit_time.slice(0,7)]+=t.net_pnl;
    }
    x.push(data.end);
    y.push(y.at(-1));
    const values=Object.values(months);
    return Promise.all([
        chart("curve",[{x,y,type:"scatter",mode:"lines",line:{color:blue,width:2.3,shape:"hv"},
            fill:"tozeroy",fillcolor:"rgba(56,107,206,.09)",hovertemplate:"%{x|%Y-%m-%d %H:%M}<br>%{y:,.2f}<extra></extra>"}],
            {x:{type:"date",tickformat:"%m/%d"},y:{rangemode:"tozero"}}),
        chart("months",[{x:Object.keys(months),y:values,type:"bar",marker:{color:values.map(v=>v>=0?up:down)},
            hovertemplate:"%{x}<br>%{y:,.2f}<extra></extra>"}],{x:{type:"category",dtick:Math.ceil(values.length/6)}})
    ]);
}
function drawPrice(all){
    const t=data.trades[selected], bars=data.candles;
    const index=time=>indices.get(time.slice(0,16));
    const start=all?0:Math.max(0,index(t.entry_time)-35);
    const end=all?bars.length:Math.min(bars.length,index(t.exit_time)+36);
    const view=bars.slice(start,end), times=view.map(b=>b[0]);
    const traces=[],labels=[];
    const step=Math.max(1,Math.ceil(view.length/6));
    const ticks=times.map((_,i)=>i).filter(i=>i%step===0);
    if(view.length<=600){
        const color=c=>({line:{color:c,width:1},fillcolor:c});
        traces.push({type:"candlestick",x:times.map((_,i)=>i),open:view.map(b=>b[1]),high:view.map(b=>b[2]),
            low:view.map(b=>b[3]),close:view.map(b=>b[4]),text:times,name:"Bid",increasing:color(up),decreasing:color(down)});
    }else{
        traces.push({type:"scatter",mode:"lines",y:view.map(b=>b[4]),text:times,line:{width:1.3,color:blue},
            hovertemplate:"%{text}<br>終値 %{y}<extra></extra>"});
    }
    const trades=all?data.trades:[t];
    for(const key of ["entry","exit"]){
        const entry=key==="entry";
        const label=a=>entry?side(a):"決済";
        const color=a=>entry?(a.direction==="long"?up:down):"#263852";
        const xs=trades.map(a=>index(a[key+"_time"])-start);
        const ys=trades.map(a=>a[key+"_price"]);
        traces.push({type:"scatter",mode:"markers",x:xs,y:ys,text:trades.map(a=>label(a)+" "+a[key+"_time"]),
            marker:{size:all?7:13,color:trades.map(color),line:{width:1,color:"white"},
                symbol:trades.map(a=>entry?(a.direction==="long"?"triangle-up":"triangle-down"):"diamond")},
            hovertemplate:"%{text}<br>%{y}<extra></extra>"});
        if(!all) labels.push({x:xs[0],y:ys[0],text:label(t)+" "+price(ys[0]),bgcolor:color(t),borderpad:4,
            font:{color:"white",size:12},arrowcolor:color(t),ax:entry?-26:26,ay:entry?34:-34});
    }
    el("focus").classList.toggle("active",!all);
    el("all").classList.toggle("active",all);
    el("focus").disabled=!t;
    el("prev").disabled=selected<=0;
    el("next").disabled=selected>=data.trade_count-1;
    el("detail").textContent=(all?`全期間 ・ ${fmt(data.bars,0)}本 ・ ${data.trade_count}件`:
        `#${selected+1}　${side(t)} ${price(t.entry_price)} → 決済 ${price(t.exit_price)}　損益 ${signed(t.net_pnl)} ${data.pnl_currency}`)
        +(view.length>600?"　終値ライン（600本超）":"　ローソク足");
    return chart("price",traces,{labels,x:{rangeslider:{visible:false},tickvals:ticks,
        ticktext:ticks.map(i=>times[i].slice(5,end-start>600?10:16).replace(" ","<br>"))},
        y:{tickformat:"."+data.decimals+"f"}});
}
function selectTrade(i){
    selected=i;
    const body=el("rows");
    body.querySelector(".selected")?.classList.remove("selected");
    const row=body.rows[data.trade_count-i-1];
    if(row){
        row.classList.add("selected");
        const pane=el("records");
        pane.scrollTop=row.getBoundingClientRect().top-pane.getBoundingClientRect().top+pane.scrollTop-42;
    }
    el("focus").textContent=row?`取引 #${i+1}`:"取引なし";
    return drawPrice(!row);
}
function render(){
    const d=data;
    el("results").hidden=false;
    el("title").textContent=`${d.symbol}　${config.frame}　${config.label} (${config.fast}, ${config.slow})`;
    el("subtitle").textContent=`${d.start.slice(0,16)} 〜 ${d.end.slice(0,16)}　｜　${fmt(d.bars,0)} 本　｜　${config.lots} lot　｜　初期資金 ${fmt(d.initial_capital)} ${d.pnl_currency}`;
    document.querySelectorAll(".currency").forEach(e=>e.textContent="決済ベース · "+d.pnl_currency);
    const metrics=[
        ["純損益 · "+d.pnl_currency,signed(d.net_profit),signed(d.return_pct)+"%",tone(d.net_profit)],
        ["勝率",d.trade_count?fmt(d.win_rate_pct,1)+"%":"—",`${d.winning_trades}勝 ${d.losing_trades}敗`],
        ["PF",d.profit_factor===null?"—":fmt(d.profit_factor),"総利益 / 総損失"],
        ["最大DD",fmt(d.max_drawdown_pct)+"%","含み損益込み","neg"],
        ["取引数",fmt(d.trade_count,0),"決済済み"]
    ];
    el("metrics").innerHTML=metrics.map(([k,v,n,c])=>`<div><small>${k}</small><b class="${c||""}">${v}</b><small>${n}</small></div>`).join("");
    indices=new Map(d.candles.map((b,i)=>[b[0],i]));
    el("rows").innerHTML=d.trades.map((t,i)=>`<tr data-index="${i}"><td>${i+1}</td><td class="${t.direction==="long"?"pos":"neg"}">${side(t)}</td>
        <td>${t.entry_time.slice(0,16)}</td><td>${price(t.entry_price)}</td><td>${t.exit_time.slice(0,16)}</td><td>${price(t.exit_price)}</td>
        <td>${fmt(t.commission)}</td><td class="${tone(t.net_pnl)}">${signed(t.net_pnl)}</td></tr>`).reverse().join("");
    el("csv").disabled=!d.trade_count;
    return Promise.all([performance(),selectTrade(d.trade_count-1)]);
}
function download(){
    const keys=Object.keys(data.trades[0]);
    const csv=[["symbol","currency","timeframe","strategy","fast","slow",...keys],...data.trades.map(t=>
        [data.symbol,data.pnl_currency,config.timeframe,config.strategy,config.fast,config.slow,...keys.map(k=>t[k])])];
    const a=document.createElement("a");
    a.href=URL.createObjectURL(new Blob(["\uFEFF"+csv.map(r=>r.join(",")).join("\r\n")],{type:"text/csv;charset=utf-8"}));
    a.download=`${data.symbol}_${config.strategy}_${config.start}_${config.end}.csv`;
    a.click();
    setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}
function fail(err){
    el("error").textContent=err.message;
    el("status").textContent="実行できませんでした";
}
async function execute(event){
    event?.preventDefault();
    const params=Object.fromEntries(new FormData(form));
    el("error").textContent="";
    el("status").textContent="履歴を読み込み、計算中…";
    for(const input of form.elements) input.disabled=true;
    try{
        const response=await fetch("/run",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(params)});
        const result=await response.json();
        if(!response.ok) throw new Error(result.error);
        data=result;
        config={...params,label:f.strategy.selectedOptions[0].text,frame:f.timeframe.selectedOptions[0].text};
        await render();
        el("notice").hidden=true;
        el("status").textContent=`●　ローカル履歴　${catalog.length} 通貨ペア`;
    }catch(e){fail(e);}
    finally{for(const input of form.elements) input.disabled=false;}
}
form.onsubmit=execute;
form.oninput=()=>{el("notice").hidden=!data;};
f.symbol.onchange=()=>instrument();
f.strategy.onchange=rules;
el("csv").onclick=download;
el("prev").onclick=()=>selectTrade(selected-1);
el("next").onclick=()=>selectTrade(selected+1);
el("all").onclick=()=>drawPrice(true);
el("focus").onclick=()=>drawPrice(false);
el("rows").onclick=e=>{
    const row=e.target.closest("tr");
    if(row) selectTrade(Number(row.dataset.index));
};
async function init(){
    catalog=await (await fetch("/catalog")).json();
    for(const a of catalog) f.symbol.add(new Option(a.symbol,a.symbol));
    if(catalog.some(a=>a.symbol==="EURUSD")) f.symbol.value="EURUSD";
    instrument(true);
    rules();
    await execute();
}
init().catch(fail);
