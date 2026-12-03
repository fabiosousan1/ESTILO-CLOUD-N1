import React from 'react';
import {AbsoluteFill,Composition,OffthreadVideo,registerRoot,staticFile,useCurrentFrame,useVideoConfig,interpolate} from 'remotion';
function Video({words=[],duration=1,source='input.mp4'}){
 const frame=useCurrentFrame(),{fps}=useVideoConfig(),t=frame/fps;
 const active=words.findIndex(w=>t>=w.start&&t<w.end);
 const group=active<0?[]:words.slice(Math.floor(active/3)*3,Math.floor(active/3)*3+3);
 const phase=t%6,zoom=1+0.045*interpolate(phase,[0,0.4,5.6,6],[0,1,1,0]);
 return <AbsoluteFill style={{backgroundColor:'#101010',overflow:'hidden'}}>
 <OffthreadVideo src={staticFile(source)} style={{width:'100%',height:'100%',objectFit:'cover',transform:'scale('+zoom+')'}}/>
 {group.length>0&&<div style={{position:'absolute',left:72,right:72,bottom:400,textAlign:'center',fontFamily:'Arial, sans-serif',fontWeight:900,fontSize:group.map(w=>w.text).join(' ').length>28?60:78,lineHeight:1.12,color:'white',textShadow:'0 3px 8px black, 0 0 4px black',overflowWrap:'anywhere'}}>
 {group.map((w,i)=><span key={i} style={{display:'inline-block',margin:'0 8px',color:t>=w.start&&t<w.end?'#d9fa72':'white',transform:'scale('+(t>=w.start&&t<w.end?interpolate(t-w.start,[0,0.1],[0.9,1.06],{extrapolateRight:'clamp'}):1)+')'}}>{w.text.toUpperCase()}</span>)}
 </div>}
 </AbsoluteFill>;
}
function Root(){return <Composition id="RemakeVision" component={Video} width={1080} height={1920} fps={30} durationInFrames={30} defaultProps={{words:[],duration:1,source:'input.mp4'}} calculateMetadata={({props})=>({durationInFrames:Math.max(1,Math.ceil(props.duration*30))})}/>;}
registerRoot(Root);
