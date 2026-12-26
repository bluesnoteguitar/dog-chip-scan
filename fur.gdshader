shader_type spatial;
render_mode cull_back, diffuse_burley, specular_schlick_ggx;
uniform float shell = 0.0;
uniform float density = 620.0;
uniform float curl = 0.4;
uniform float len_mul = 1.0;
uniform float soft = 0.0; // 網頁版降低毛髮明暗對比
varying vec3 rest; varying float flen;
float h31(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z); }
vec3 h33(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.xxy+p.yxx)*p.zyx); }
float vn(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
void vertex(){
 rest=vec3(UV.x,UV.y,UV2.x); flen=clamp(UV2.y,0.,1.)*.06*len_mul;
 vec3 c=normalize(vec3(.75,-.62,.0)); vec3 t=c-NORMAL*dot(c,NORMAL);
 float cl=vn(rest*70.)-.5; float cl2=vn(rest*70.+19.)-.5;
 VERTEX+=NORMAL*flen*shell*(.62+.25*cl)+(t*(.85)+vec3(cl2,cl,cl2)*curl)*flen*shell*shell;
}
void fragment(){
 float n1=vn(rest*70.),n2=vn(rest*210.);
 vec3 col=COLOR.rgb; if(soft>.5){ col=pow(col,vec3(.76)); col=mix(vec3(dot(col,vec3(.3,.6,.1))),col,.74); }
 if(shell>0.001){
  if(flen<.0012) discard;
  vec3 q=rest*density + (vec3(n2,n1,vn(rest*190.+7.))-.5)*shell*3.0*(curl+.35);
  vec3 c=floor(q); vec3 r=h33(c); vec3 d=fract(q)-.5-(r-.5)*.55; 
  float L=.35+.65*r.x*(.55+.6*n1);
  float rad=.62*(1.-.72*shell/L);
  if(shell>L||length(d)>rad) discard;
  col*=mix(mix(.42,.72,soft),1.18,pow(shell,.8))*(.78+.44*mix(r.y,.5,soft*.6))*(.86+.28*n1);
  col=mix(col,col*vec3(1.05,1.0,.94),r.z);
  NORMAL=normalize(NORMAL+(VIEW_MATRIX*vec4((r-.5)*.9*(1.-.75*soft),0.)).xyz);
  ROUGHNESS=.62; SPECULAR=.28; AO=mix(mix(.45,.8,soft),1.,shell); AO_LIGHT_AFFECT=.6;
 } else {
  float f=smoothstep(.0,.004,flen);
  col*=mix(.9+.2*n2,mix(.45,.7,soft),f); ROUGHNESS=mix(.34+.2*n2,.95,f); SPECULAR=mix(.5,.1,f);
  NORMAL=normalize(NORMAL+(VIEW_MATRIX*vec4((h33(floor(rest*900.))-.5)*.25*(1.-f),0.)).xyz);
 }
 ALBEDO=col;
}
