/* global Plotly, MarketChart */
"use strict";
const el = id => document.getElementById(id);
const form = el("settings"), f = form.elements;
const up = "#00947c", down = "#df5468", blue = "#386bce";
const fmt = (x, digits=2) => x.toLocaleString("ja-JP", {minimumFractionDigits:digits, maximumFractionDigits:digits});
const signed = x => (x>0?"+":"")+fmt(x);
const side = t => t.direction==="long"?"買い":"売り";
const tone = x => x===0?"":x>0?"pos":"neg";
let catalog, data, config, selected;
const price = value => value.toFixed(data.decimals);

function instrument(reset=false) {
    const item = catalog.find(a=>a.symbol===f.symbol.value);
    for(const input of [f.start,f.end]) {
        input.min=item.start;
        input.max=item.end;
    }
    if(reset || !f.start.value) {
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
const replays={
    patrick_quality:["通常版と同じTP・SL。JST 08:00〜08:15に順行し、利確幅が損切り幅の0.5〜1倍、想定費用が損切り幅の10%以下でエントリー。2009-10-01以降。","スプレッド1 pip、片道滑り0.1 pip、保有1日0.2 pip。"],
    yosuga:["H4順行・H1ダウ転換後の戻りで仕掛け、RR 1:1で全決済。","保存スプレッドを損益から1回控除。"],
    patrick:["直近7日間のH4形と週次VP。保存時刻をUTCと仮定し、JST 08:00判定、08:15約定。2009-10-01以降。","スプレッド1 pip、片道滑り0.1 pip、保有1日0.2 pip。"]
};
function rules(){
    const replay=replays[f.strategy.value];
    el("periods").hidden=!!replay;
    el("standardNote").hidden=!!replay;
    el("replayNote").hidden=!replay;
    instrument();
    for(const input of [f.fast,f.slow]){
        input.type=replay?"hidden":"number";
    }
    if(replay){
        el("rule").textContent=replay[0]+" 時間足は表示専用。期間内に決済した取引のみ。";
        el("cost").textContent=replay[1]+" 固定ロット・決済ベースのDD。";
        return;
    }
    const sma=f.strategy.value==="sma";
    el("fast").textContent=sma?"短期":"決済期間";
    el("slow").textContent=sma?"長期":"新規期間";
    el("rule").textContent=(sma?"短期SMAが長期を上回ると買い、下回ると売り。":"終値が過去の高安を抜けると仕掛け、短期の逆側を抜けると決済。")+" 固定TP・SLなし。";
}
function chart(id,traces,options={}){
    const axis={gridcolor:"#edf1f6",zerolinecolor:"#b9c5d5",fixedrange:true,nticks:5};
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
    x.push(data.end>x.at(-1)?data.end:x.at(-1));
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
const market=new MarketChart(el("price"),selectTrade,([time,o,h,l,c])=>{
    el("ohlc").innerHTML=`${time}　<span class="${tone(c-o)}">始 ${price(o)}　高 ${price(h)}　安 ${price(l)}　終 ${price(c)}</span>`;
});
function selectTrade(i){
    selected=i;
    const t=data.trades[i];
    el("rows").querySelector(".selected")?.classList.remove("selected");
    const row=el("rows").children[data.trade_count-i-1];
    if(row){
        row.classList.add("selected");
        const pane=el("records");
        pane.scrollTop+=row.getBoundingClientRect().top-pane.getBoundingClientRect().top-(pane.clientHeight-row.clientHeight)/2;
    }
    el("focus").textContent=t?`取引 #${i+1}`:"取引なし";
    el("focus").disabled=!t;
    el("prev").disabled=i<=0;
    el("next").disabled=i>=data.trade_count-1;
    el("detail").innerHTML=t?`<b>#${i+1}　${side(t)}</b><span>Entry　${t.entry_time.slice(0,16)}　<b>${price(t.entry_price)}</b></span>
        <span>Exit　${t.exit_time.slice(0,16)}　<b>${price(t.exit_price)}</b></span>
        <b class="${tone(t.net_pnl)}">${signed(t.net_pnl)} ${data.pnl_currency}</b>`:"この期間の取引はありません";
    if(t && t.initial_stop!=null){
        const levels=document.createElement("span");
        levels.id="levels";
        levels.textContent=`TP ${price(t.first_target)}　SL ${price(t.initial_stop)}　｜　${t.reason}　${signed(t.net_pips)} pips`;
        el("detail").append(levels);
        if(t.reward_risk!=null){
            const check=document.createElement("span");
            check.textContent=`直前15分 ${signed(t.bid_change_pips)} pips　利確幅 / 損切り幅 ${fmt(t.reward_risk)}　想定費用 / 損切り幅 ${fmt(t.estimated_cost_pct,1)}%`;
            el("detail").append(check);
        }
    }
    el("analysisToggle").hidden=!market.trades[i]?.levels.length;
    updateAnalysis();
    market.focus(i);
}
function updateAnalysis(){
    const trade=data.trades[selected];
    market.showAnalysis=el("showAnalysis").checked;
    el("basis").textContent=!market.showAnalysis || !trade?"":trade.vp_week?
        `VP対象週 ${trade.vp_week.slice(0,10)}〜　H4確定 ${trade.h4_confirmed.slice(5,16)}`:
        trade.turn_confirmed?`H1転換確定 ${trade.turn_confirmed.slice(5,16)}　直近12本の${trade.direction==="long"?"安値":"高値"}がSLの基準`:"";
}
el("showAnalysis").onchange=()=>{
    updateAnalysis();
    market.draw();
};
function render(){
    const d=data;
    el("results").hidden=false;
    el("quick").value=config.strategy;
    el("comparison").hidden=!d.original;
    if(d.original){
        const stats=(n,rate,pf)=>`${n}件　勝率 ${n?fmt(rate,1)+"%":"—"}　PF ${pf==null?"—":fmt(pf,3)}`;
        el("comparison").innerHTML=`<span>通常版　${stats(d.original.count,d.original.rate,d.original.pf)}</span>
            <span><b>15分確認　${stats(d.trade_count,d.win_rate_pct,d.profit_factor)}</b></span>
            <small>研究用 · 2017〜25年の15ペア通算PFは0.970</small>`;
    }
    el("title").textContent=`${d.symbol}　${config.frame}　${config.label}`+(d.realized_only?"":` (${config.fast}, ${config.slow})`);
    el("subtitle").textContent=`${d.start.slice(0,16)} 〜 ${d.end.slice(0,16)}　｜　${fmt(d.bars,0)} 本　｜　${config.lots} lot　｜　初期資金 ${fmt(d.initial_capital)} ${d.pnl_currency}`;
    document.querySelectorAll(".currency").forEach(e=>e.textContent="決済ベース · "+d.pnl_currency);
    const metrics=[
        ["純損益 · "+d.pnl_currency,signed(d.net_profit),signed(d.return_pct)+"%",tone(d.net_profit)],
        ["勝率",d.trade_count?fmt(d.win_rate_pct,1)+"%":"—",`${d.winning_trades}勝 ${d.losing_trades}敗`],
        ["PF",d.profit_factor===null?"—":fmt(d.profit_factor),"総利益 / 総損失"],
        ["最大DD",fmt(d.max_drawdown_pct)+"%",d.realized_only?"決済ベース":"含み損益込み","neg"],
        ["取引数",fmt(d.trade_count,0),"決済済み"]
    ];
    el("metrics").innerHTML=metrics.map(([k,v,n,c])=>`<div><small>${k}</small><b class="${c||""}">${v}</b><small>${n}</small></div>`).join("");
    el("count").textContent=d.trade_count+"件 · "+d.pnl_currency;
    el("averages").innerHTML=config.strategy==="sma"?
        `<span style="color:#2962ff">━ SMA ${config.fast}</span>　<span style="color:#c77700">━ SMA ${config.slow}</span>`:"";
    el("rows").innerHTML=d.trades.map((t,i)=>`<button data-index="${i}">
        <span class="row"><strong>#${i+1}　${side(t)}</strong><b class="${tone(t.net_pnl)}">${signed(t.net_pnl)}</b></span>
        <small>${t.entry_time.slice(5,16)} → ${t.exit_time.slice(5,16)}</small>
        <small>${price(t.entry_price)} → ${price(t.exit_price)}　${d.realized_only?signed(t.net_pips)+" pips":"手数料 "+fmt(t.commission)}</small></button>`).reverse().join("");
    el("csv").disabled=!d.trade_count;
    market.setData(d,config);
    selectTrade(d.trade_count-1);
    return performance();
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
    if(!el("options").open) el("options").showModal();
    el("error").textContent=err.message;
    el("status").textContent="実行できませんでした";
}
async function execute(event){
    event?.preventDefault();
    const params=Object.fromEntries(new FormData(form));
    if(replays[params.strategy]) params.fast=params.slow="";
    el("quick").disabled=true;
    el("go").textContent="計算中…";
    el("error").textContent="";
    el("status").textContent="履歴を読み込み、計算中…";
    for(const input of form.elements) input.disabled=true;
    try{
        const response=await fetch("/run",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(params)});
        const result=await response.json();
        if(!response.ok) throw new Error(result.error);
        data=result;
        config={...params,label:f.strategy.selectedOptions[0].text,frame:f.timeframe.selectedOptions[0].text};
        el("options").close();
        await render();
        el("notice").hidden=true;
        el("status").textContent=`●　ローカル履歴　${catalog.length} 通貨ペア`;
    }catch(e){fail(e);}
    finally{
        for(const input of form.elements) input.disabled=false;
        el("quick").disabled=false;
        el("go").textContent="▶　バックテスト実行";
        if(config) el("quick").value=config.strategy;
    }
}
form.onsubmit=execute;
form.oninput=()=>{el("notice").hidden=!data;};
f.symbol.onchange=rules;
f.strategy.onchange=rules;
el("csv").onclick=download;
el("prev").onclick=()=>selectTrade(selected-1);
el("next").onclick=()=>selectTrade(selected+1);
el("settingsButton").onclick=()=>el("options").showModal();
el("close").onclick=()=>el("options").close();
el("all").onclick=()=>market.all();
el("plus").onclick=()=>market.zoom(0.7);
el("minus").onclick=()=>market.zoom(1.4);
el("expand").onclick=()=>{
    if(document.fullscreenElement) document.exitFullscreen();
    else el("results").requestFullscreen();
};
document.onfullscreenchange=()=>{el("expand").textContent=document.fullscreenElement?"全画面を終了":"全画面";};
document.onkeydown=e=>{
    if(!data || el("options").open) return;
    if(e.key==="ArrowLeft" && selected>0) selectTrade(selected-1);
    if(e.key==="ArrowRight" && selected<data.trade_count-1) selectTrade(selected+1);
};
el("focus").onclick=()=>market.focus(selected);
el("rows").onclick=e=>{
    const row=e.target.closest("button");
    if(row){
        selectTrade(Number(row.dataset.index));
        el("toolbar").scrollIntoView({block:"nearest"});
    }
};
async function init(){
    catalog=await (await fetch("/catalog")).json();
    for(const a of catalog) f.symbol.add(new Option(a.symbol,a.symbol));
    if(catalog.some(a=>a.symbol==="EURUSD")) f.symbol.value="EURUSD";
    el("quick").innerHTML=f.strategy.innerHTML;
    const requested=new URLSearchParams(window.location.search).get("strategy");
    if(Object.hasOwn(replays,requested)) f.strategy.value=requested;
    el("quick").onchange=()=>{
        f.strategy.value=el("quick").value;
        rules();
        el("notice").hidden=false;
        if(form.checkValidity()) execute();
        else el("options").showModal();
    };
    instrument(true);
    rules();
    await execute();
}
init().catch(fail);
