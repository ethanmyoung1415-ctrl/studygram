import React from 'react';
import {AbsoluteFill, Audio, Composition, Sequence, registerRoot, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig} from 'remotion';
const colors={na:'#62eaff',k:'#ffc46b',white:'#edf5ff',muted:'#a4b6cc'};
const clamp=(x)=>Math.max(0,Math.min(1,x));
const graph=[[0,0.753],[.16,.753],[.28,.542],[.4,.145],[.52,.38],[.66,.77],[.77,.90],[.94,.753],[1,.753]];
const phases={hook:0,rest:0,threshold:.16,na:.28,k:.49,ref:.66,axon:.94,recall:1};
function Scene({s,index,total}){
const f=useCurrentFrame(),{fps}=useVideoConfig(),t=f/fps,p=clamp(f/(s.frames-1)),entry=spring({frame:f,fps,config:{damping:18}});
const kind=s.kind,ion=kind==='na'?'na':kind==='k'||kind==='ref'?'k':null;
const progress=clamp(phases[kind]+p*({hook:.1,rest:.12,threshold:.12,na:.21,k:.17,ref:.28,axon:.06,recall:0}[kind]));
const caption=s.captions.find(c=>t>=c.start&&t<c.end);
const words=(caption?.text||'').split(' '), frac=caption?clamp((t-caption.start)/(caption.end-caption.start)):0, wi=Math.min(words.length-1,Math.floor(frac*words.length)), start=Math.max(0,Math.min(Math.max(0,words.length-4),Math.floor(wi/4)*4));
return <AbsoluteFill style={{background:'radial-gradient(ellipse at 50% 45%, #153149 0%, #091422 52%, #050a13 100%)',fontFamily:'Arial, sans-serif',color:colors.white,padding:72}}>
<Audio src={staticFile(s.audio)}/>
<div style={{display:'flex',justifyContent:'space-between',fontSize:25,letterSpacing:5,color:colors.na,fontWeight:700}}>STUDYGRAM <span style={{color:colors.muted}}>BIO / 09</span></div>
<div style={{marginTop:65,fontSize:27,letterSpacing:4,color:colors.muted}}>ACTION POTENTIAL / {String(index+1).padStart(2,'0')}</div>
<div style={{fontSize:78,fontWeight:900,lineHeight:1.04,marginTop:25,transform:'translateY('+((1-entry)*40)+'px)',opacity:Math.min(1,entry)}}>{s.title}</div>
<svg width="936" height="830" viewBox="0 0 936 830" style={{marginTop:26,overflow:'visible'}}>
<defs><linearGradient id="mem" x2="0" y2="1"><stop stopColor="#244c65"/><stop offset="1" stopColor="#122538"/></linearGradient><filter id="glow"><feGaussianBlur stdDeviation="5"/></filter></defs>
{kind==='axon'? <g><path d="M40 390 Q160 210 280 390 T520 390 T760 390 L900 390" fill="none" stroke="#52768b" strokeWidth="30"/>{[80,270,460,650].map((x,i)=><rect key={i} x={x} y="330" width="145" height="120" rx="55" fill="#264c63" stroke="#a4c7d5" strokeWidth="4"/>)}{[245,435,625,815].map((x,i)=><g key={i}><circle cx={x} cy="390" r={18+12*Math.max(0,1-Math.abs(p*4-i))} fill={colors.na} opacity={.2+.8*Math.max(0,1-Math.abs(p*4-i))}/><text x={x} y="510" textAnchor="middle" fill={colors.muted} fontSize="22">NODE</text></g>)}<text x="468" y="210" textAnchor="middle" fill={colors.white} fontSize="35">Signal regenerates at each node</text></g>: <g>
<text x="25" y="100" fontSize="26" fill={colors.muted}>OUTSIDE CELL</text><text x="25" y="675" fontSize="26" fill={colors.muted}>INSIDE CELL</text>
<rect x="0" y="330" width="936" height="140" rx="25" fill="url(#mem)" stroke="#34576d"/>
{Array.from({length:17},(_,i)=><g key={i}>{[350,450].map((y,j)=><g key={j}><circle cx={28+i*55} cy={y} r="12" fill="#648aa0"/><path d={'M'+(24+i*55)+' '+(y+(j?-12:12))+' v'+(j?-35:35)+' m8 0 v'+(j?35:-35)} stroke="#648aa0" strokeWidth="4"/></g>)}</g>)}
{[270,665].map((x,i)=>{const c=i?colors.k:colors.na,open=(i===0&&['threshold','na'].includes(kind))||(i===1&&['k','ref'].includes(kind));return <g key={i}><rect x={x-66} y="295" width="132" height="210" rx="38" fill="#122334" stroke={c} strokeWidth="6"/><rect x={x-17} y="298" width="34" height="204" rx="17" fill={open?'#071019':c}/>{!open&&<path d={'M'+(x-20)+' 398 h40'} stroke="#fff" strokeWidth="10"/>}<text x={x} y="555" fontSize="31" fill={c} textAnchor="middle">{i?'K⁺':'Na⁺'} channel</text></g>})}
{Array.from({length:12},(_,i)=>{const sodium=i<6,c=sodium?colors.na:colors.k,x=(sodium?270:665)+((i%6)-2.5)*32,active=ion===(sodium?'na':'k'),q=(p*2+i*.17)%1,y=active?(sodium?150+470*q:630-480*q):(sodium?170+(i%3)*45:590+(i%3)*38);return <g key={i}><circle cx={active?(sodium?270:665)+Math.sin(i*3+q*5)*8:x} cy={y} r="26" fill={c} opacity=".15"/><circle cx={active?(sodium?270:665)+Math.sin(i*3+q*5)*8:x} cy={y} r="18" fill={c}/><text x={active?(sodium?270:665)+Math.sin(i*3+q*5)*8:x} y={y+6} textAnchor="middle" fontSize="16" fontWeight="bold" fill="#081321">{sodium?'Na⁺':'K⁺'}</text></g>})}
<text x="468" y="765" textAnchor="middle" fontSize="38" fontWeight="bold" fill={ion?colors[ion]:colors.white}>{({hook:'Electrical communication',rest:'−70 mV • resting',threshold:'Threshold reached',na:'Na⁺ moves IN',k:'K⁺ moves OUT',ref:'Brief undershoot',recall:'Na⁺ in  /  K⁺ out'})[kind]}</text></g>}
</svg>
<div style={{border:'1px solid #355166',borderRadius:26,padding:'16px 25px',marginTop:0,background:'#07111ccc'}}>
<div style={{fontSize:22,letterSpacing:3,color:colors.muted}}>MEMBRANE VOLTAGE (mV) • SCHEMATIC</div>
<svg width="880" height="190" viewBox="0 0 880 190"><defs><clipPath id="reveal"><rect width={760*progress+60} height="190"/></clipPath></defs>{[[34,'+30'],[100,'−55'],[135,'−70']].map(([y,l])=><g key={y}><text x="0" y={y+5} fill={colors.muted} fontSize="18">{l}</text><path d={'M60 '+y+' H820'} stroke="#355166" strokeDasharray="5 8"/></g>)}<polyline points={graph.map(([x,y])=>(60+x*760)+','+(10+y*166)).join(' ')} fill="none" stroke="#355166" strokeWidth="5"/><polyline clipPath="url(#reveal)" points={graph.map(([x,y])=>(60+x*760)+','+(10+y*166)).join(' ')} fill="none" stroke={colors.na} strokeWidth="7" strokeLinejoin="round"/></svg></div>
<div style={{height:168,display:'flex',alignItems:'center',justifyContent:'center',textAlign:'center',fontSize:48,lineHeight:1.15,fontWeight:800,marginTop:28}}><div style={{width:'100%',minWidth:0,whiteSpace:'normal',overflowWrap:'anywhere'}}>{words.slice(start,start+4).map((w,i)=><span key={i} style={{color:start+i===wi?colors.na:colors.white,marginRight:12,display:'inline-block',maxWidth:'100%'}}>{w}</span>)}</div></div>
<div style={{position:'absolute',bottom:100,left:72,right:72,height:7,borderRadius:6,background:'#243c50'}}><div style={{height:'100%',width:((index+p)/total*100)+'%',background:colors.na,borderRadius:6}}/></div>
</AbsoluteFill>}
function Reel({scenes}){return <AbsoluteFill>{scenes.map((s,i)=><Sequence key={i} from={s.start} durationInFrames={s.frames}><Scene s={s} index={i} total={scenes.length}/></Sequence>)}</AbsoluteFill>}
const Root=()=> <Composition id="Benchmark" component={Reel} width={1080} height={1920} fps={30} durationInFrames={30} defaultProps={{scenes:[]}} calculateMetadata={({props})=>({durationInFrames:Math.max(1,props.scenes.reduce((n,s)=>n+s.frames,0))})}/>;
registerRoot(Root);
