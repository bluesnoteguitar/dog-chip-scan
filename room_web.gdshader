shader_type spatial;
// 網頁版場地：不走引擎燈光，一次畫完；燈光衰減公式與 Godot 相同
render_mode unshaded, cull_back, shadows_disabled;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform sampler2D etex : source_color, filter_linear_mipmap, repeat_enable, hint_default_white;
uniform vec4 tint : source_color = vec4(1.);
uniform vec3 emit = vec3(0.);
uniform float metal = 0.; uniform float rough = .6;
uniform vec4 lp[8]; uniform vec4 lc[8]; uniform int n = 0; uniform vec3 amb = vec3(.3);
varying vec3 wp; varying vec3 wn;
void vertex(){ wp=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz; wn=normalize((MODEL_MATRIX*vec4(NORMAL,0.)).xyz); }
void fragment(){
 vec3 a=texture(tex,UV).rgb*tint.rgb; vec3 N=normalize(wn); vec3 V=normalize(CAMERA_POSITION_WORLD-wp);
 float ao=.72+.28*smoothstep(0.,.5,wp.y); // 近地面稍暗，代替環境遮蔽
 vec3 d=amb*(.80+.20*N.y)*ao, s=vec3(0.); float sh=mix(90.,6.,clamp(rough,0.,1.));
 for(int i=0;i<n;i++){
  vec3 L=lp[i].xyz-wp; float r=length(L); L/=r; float t=r/lp[i].w; t*=t; t*=t; float at=max(1.-t,0.); at*=at/max(r,.25);
  if(lc[i].w>.5) at*=sqrt(clamp((L.y-.208)/.792,0.,1.))*pow(max(r,.25),.2);
  vec3 c=lc[i].rgb*at; d+=c*max(dot(N,L),0.); s+=c*pow(max(dot(N,normalize(L+V)),0.),sh);
 }
 float f=.045+.08*(1.-rough)+.5*pow(1.-max(dot(N,V),0.),5.)*(1.-rough);
 vec3 env=amb*(1.6+.9*reflect(-V,N).y); d*=1.22;
 ALBEDO=a*d*(1.-metal*.75)+(s*(1.-rough)*.6+env)*mix(vec3(f),a*.9,metal)+emit*texture(etex,UV).rgb;
}
