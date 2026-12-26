shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform float shell = 0.0;
uniform float density = 620.0;
uniform float curl = 0.4;
uniform float len_mul = 1.0;
uniform float soft = 0.0; // 網頁版降低毛髮明暗對比
uniform sampler3D ntex : repeat_enable, filter_linear; // 預先算好的雜訊，取代每個像素即時計算
varying vec3 rest; varying float flen; varying float n1;
vec3 h33(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
void vertex(){
 rest=vec3(UV.x,UV.y,UV2.x); flen=clamp(UV2.y,0.,1.)*.06*len_mul;
 vec3 c=normalize(vec3(.75,-.62,.0)); vec3 t=c-NORMAL*dot(c,NORMAL);
 vec4 nn=textureLod(ntex,rest*70./32.,0.); n1=nn.r; float cl=nn.r-.5; float cl2=nn.g-.5;
 VERTEX+=NORMAL*flen*shell*(.62+.25*cl)+(t*(.85)+vec3(cl2,cl,cl2)*curl)*flen*shell*shell;
}
void fragment(){
 if(shell>0.001&&flen<.0012) discard;
 vec3 nz=textureLod(ntex,rest*200./32.,0.).rgb; float n2=nz.r;
 vec3 col=COLOR.rgb;
 if(shell>0.001){
  vec3 q=rest*density + (vec3(n2,n1,nz.g)-.5)*shell*3.0*(curl+.35);
  vec3 r=h33(floor(q));
  float L=.35+.65*r.x*(.55+.6*n1);
  if(shell>L) discard;
  vec3 d=fract(q)-.5-(r-.5)*.55; float rad=.62*(1.-.72*shell/L);
  if(dot(d,d)>rad*rad) discard;
  if(soft>.5){ col=pow(col,vec3(.76)); col=mix(vec3(dot(col,vec3(.3,.6,.1))),col,.74); }
  col*=mix(mix(.42,.72,soft),1.18,pow(shell,.8))*(.78+.44*mix(r.y,.5,soft*.6))*(.86+.28*n1);
  col=mix(col,col*vec3(1.05,1.0,.94),r.z);
  NORMAL=normalize(NORMAL+(VIEW_MATRIX*vec4((r-.5)*.9*(1.-.75*soft),0.)).xyz);
  ROUGHNESS=.62; SPECULAR=.28; AO=mix(mix(.45,.8,soft),1.,shell); AO_LIGHT_AFFECT=.6;
 } else {
  if(soft>.5){ col=pow(col,vec3(.76)); col=mix(vec3(dot(col,vec3(.3,.6,.1))),col,.74); }
  float f=smoothstep(.0,.004,flen);
  col*=mix(.9+.2*n2,mix(.45,.7,soft),f); ROUGHNESS=mix(.34+.2*n2,.95,f); SPECULAR=mix(.5,.1,f);
  NORMAL=normalize(NORMAL+(VIEW_MATRIX*vec4((h33(floor(rest*900.))-.5)*.25*(1.-f),0.)).xyz);
 }
 ALBEDO=col;
 //RIM
}
