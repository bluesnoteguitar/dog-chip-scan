// source-filter voice: LF-style glottal pulses w/ jitter, shimmer, period doubling, logistic chaos + gated turbulence -> time-varying cascade
#include <math.h>
#include <stdint.h>
static uint64_t s;
static double U(){s^=s<<13;s^=s>>7;s^=s<<17;return (s>>11)*(1.0/9007199254740992.0);}
static double G(){return U()+U()+U()+U()-2.0;} // sd~.577
#define CT 32
void voice(int n,double sr,const double*f0,const double*amp,const double*oq,const double*ta,const double*jit,const double*shim,
 const double*sub,const double*chaos,const double*asp,int nf,const double*F,const double*B,uint64_t seed,double*out){
 s=seed*2654435761ULL+88172645463325252ULL; for(int i=0;i<20;i++)U();
 double ph=1,x=0.37+0.2*U(),pm=1,am=1,drift=0; int alt=0;
 double a1[24]={0},b1[24]={0},a0[24],b0[24],c0[24]; 
 double Te=.6,Tp=.45,Ta=.02,al=3,norm=1; double nl=0,gn=0,sm=0;
 for(int i=0;i<n;i++){
  if(ph>=1){ph-=1;if(ph>=1||ph<0)ph=0;alt^=1;x=3.93*x*(1-x);if(x<1e-4||x>.9999)x=.41;
   drift=.92*drift+.08*G();
   pm=1+jit[i]*(G()*1.2+drift*3)+sub[i]*(alt?.10:-.10)+chaos[i]*(x-.55)*.85; if(pm<.35)pm=.35;
   am=1+shim[i]*G()*1.5+sub[i]*(alt?.40:-.40)+chaos[i]*(U()-.6)*.9; if(am<.05)am=.05;
   Te=oq[i]*(1+.08*G()*(jit[i]*10+chaos[i])); if(Te>.92)Te=.92;if(Te<.2)Te=.2; Tp=Te*.76;Ta=ta[i];al=2.6;
   norm=exp(al)*fabs(sin(M_PI*Te/Tp));}
  double e,g;
  if(ph<Te){e=exp(al*ph/Te)*sin(M_PI*ph/Tp)/norm;g=sin(M_PI*ph/Te);}
  else{double q=ph-Te,T=1-Te;e=-(exp(-q/Ta)-exp(-T/Ta))/(1-exp(-T/Ta));g=0;}
  ph+=f0[i]/pm/sr;
  double w=G(); nl+=.25*(w-nl);           // slightly shaped turbulence
  gn+=.05*((.35+.65*g)-gn);
  double A=amp[i]; 
  double v=A*(am*e+asp[i]*(w*.55+nl*.6)*gn);
  if(i%CT==0){int k=i/CT;for(int j=0;j<nf;j++){double f=F[k*nf+j],b=B[k*nf+j];if(f>sr*.47)f=sr*.47;
    double r=exp(-M_PI*b/sr);c0[j]=-r*r;b0[j]=2*r*cos(2*M_PI*f/sr);a0[j]=1-b0[j]-c0[j];}}
  // formant ripple from open glottis (F1 damping): mix
  for(int j=0;j<nf;j++){double y=a0[j]*v+b0[j]*a1[j]+c0[j]*b1[j];b1[j]=a1[j];a1[j]=y;v=y;}
  out[i]=v;}
}
