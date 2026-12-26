shader_type spatial;
uniform vec3 skin:source_color=vec3(.78,.56,.43); uniform vec3 shirt:source_color=vec3(.2,.3,.45); uniform vec3 shirt2:source_color=vec3(.2,.3,.45); uniform vec3 hair:source_color=vec3(.03,.025,.02); uniform vec3 mask:source_color=vec3(.45,.68,.80); uniform vec3 cap:source_color=vec3(.12,.14,.18); uniform float plaid=0.;
varying vec3 rest;
float h31(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z); }
float vn(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
void vertex(){ rest=vec3(UV.x,UV.y,UV2.x); }
void fragment(){
 float s=COLOR.r,g=COLOR.g,b=COLOR.b; float iscap=min(s,b), ismask=min(g,b)*(1.-s), ish=b*(1.-s)*(1.-g), isp=g*(1.-b), iss=s*(1.-b)*(1.-g);
 float n=vn(rest*900.), m=vn(rest*45.);
 vec3 sk=skin*(.88+.16*vn(rest*30.)+.08*n); sk.r*=1.03;
 vec2 pl=vec2(rest.x+rest.z*.6,rest.y)*22.; float st=step(.5,fract(pl.x))*.5+step(.5,fract(pl.y))*.5; 
 vec3 sh=mix(shirt,shirt2,st*plaid); float weave=sin(rest.x*4200.)*sin(rest.y*4200.);
 vec3 c=sk; c=mix(c,sh*(.86+.22*n),smoothstep(.4,.6,iss)); c=mix(c,vec3(.03,.035,.05),smoothstep(.4,.6,isp)); c=mix(c,hair*(.6+1.1*vn(rest*vec3(900.,60.,900.))),smoothstep(.35,.65,ish)); c=mix(c,mask*(.94+.08*n),smoothstep(.4,.6,ismask)); c=mix(c,cap*(.85+.25*n),smoothstep(.4,.6,iscap));
 float cl=clamp(iss+isp+iscap+ismask,0.,1.);
 float nail=smoothstep(.35,.65,COLOR.a)*(1.-cl); c=mix(c,skin*vec3(1.10,1.02,1.04)+vec3(.05,.03,.035),nail);
 ALBEDO=c; ROUGHNESS=mix(mix(.52,.22,nail),.93,cl); SPECULAR=mix(.4,.15,cl); 
 SSS_STRENGTH=mix(.18,0.,cl);
 vec3 e=vec3(vn(rest*700.+3.),vn(rest*700.+9.),n)-.5; NORMAL=normalize(NORMAL+(VIEW_MATRIX*vec4(e*mix(.16,.30,cl),0.)).xyz);
}
