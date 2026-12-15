/* ant.c -- Langton's ant simulator for the 2026-12-13 extra test battery.
 * C99, gcc -O2. Bit grid. Unbounded in the sense of a large allocated plane.
 *
 * Detector: the programme's own. Period 104, the last 728 positions, constant nonzero
 * drift over six consecutive period pairs, onset reported at t-6*104+1.
 * Certificate: after detection the run continues for EXTRA steps (default 200 periods);
 * then the last 21 periods are checked for (a) exact repetition of the read pattern
 * (colour read + heading at every step) period on period, and (b) exact drift m*v over
 * m periods. cert = the number of consecutive periods both conditions hold for.
 *
 * build: gcc -O2 -o ant ant.c -lm
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

#define P 104
#define NB 22          /* ring buffer holds 22 periods of history */
#define MAXREC 400000

static uint64_t sm_state;
static inline uint64_t sm_next(void){uint64_t z=(sm_state+=0x9E3779B97F4A7C15ULL);
  z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return z^(z>>31);}
static inline double rnd01(void){return (double)(sm_next()>>11)*(1.0/9007199254740992.0);}

static uint64_t *G; static long WX,WY,OX,OY,STRIDE;
static inline void setp(long x,long y){long ix=x+OX,iy=y+OY;G[iy*STRIDE+(ix>>6)]|=1ULL<<(ix&63);}
static inline int  getp(long x,long y){long ix=x+OX,iy=y+OY;return (int)((G[iy*STRIDE+(ix>>6)]>>(ix&63))&1ULL);}
static inline void flipp(long x,long y){long ix=x+OX,iy=y+OY;G[iy*STRIDE+(ix>>6)]^=1ULL<<(ix&63);}
static inline int  inbox(long x,long y){return x+OX>=0&&x+OX<WX&&y+OY>=0&&y+OY<WY;}

static int hx[NB*P], hy[NB*P], hc[NB*P], hh[NB*P];  /* pos after step, colour read, heading */
static int *rx=NULL,*rt=NULL; static long nrec=0;
static int *mx=NULL,*my=NULL; static long nmx=0;
static const int dxs[4]={0,1,0,-1}, dys[4]={1,0,-1,0};
static char rule[32]="RL"; static int rulelen=2, phase=0;

static inline int turn(int c,int d){
  char t;
  if(rulelen>2){ t=rule[phase%rulelen]; phase++; } else t = c? rule[1]:rule[0];
  if(t=='R') return (d+1)&3;
  if(t=='L') return (d+3)&3;
  return (d+2)&3;
}

int main(int argc,char**argv){
  const char*shape="cloud"; long K=32,L2=0,R=0,T=0,GAP=0,W=0,YS=0,XS=0,TOR=0;
  double dens=0.5; long seed=1; long sx0=0,sy0=0; long cap=20000000; int wantcert=0,wantlist=0; long extra=200*P;
  long MARGIN=4096, certat=-1;
  for(int i=1;i<argc;i++){
    if(!strcmp(argv[i],"--shape")) shape=argv[++i];
    else if(!strcmp(argv[i],"--k")) K=atol(argv[++i]);
    else if(!strcmp(argv[i],"--dens")) dens=atof(argv[++i]);
    else if(!strcmp(argv[i],"--seed")) seed=atol(argv[++i]);
    else if(!strcmp(argv[i],"--cap")) cap=atol(argv[++i]);
    else if(!strcmp(argv[i],"--sx")) sx0=atol(argv[++i]);
    else if(!strcmp(argv[i],"--sy")) sy0=atol(argv[++i]);
    else if(!strcmp(argv[i],"--r")) R=atol(argv[++i]);
    else if(!strcmp(argv[i],"--t")) T=atol(argv[++i]);
    else if(!strcmp(argv[i],"--gap")) GAP=atol(argv[++i]);
    else if(!strcmp(argv[i],"--l")) L2=atol(argv[++i]);
    else if(!strcmp(argv[i],"--w")) W=atol(argv[++i]);
    else if(!strcmp(argv[i],"--ys")) YS=atol(argv[++i]);
    else if(!strcmp(argv[i],"--xs")) XS=atol(argv[++i]);
    else if(!strcmp(argv[i],"--torus")) TOR=atol(argv[++i]);
    else if(!strcmp(argv[i],"--extra")) extra=atol(argv[++i]);
    else if(!strcmp(argv[i],"--rule")){ strncpy(rule,argv[++i],31); rulelen=(int)strlen(rule); }
    else if(!strcmp(argv[i],"--cert")) wantcert=1;
    else if(!strcmp(argv[i],"--margin")) MARGIN=atol(argv[++i]);
    else if(!strcmp(argv[i],"--certat")){ certat=atol(argv[++i]); wantcert=1; }
    else if(!strcmp(argv[i],"--list")) wantlist=1;
    else { fprintf(stderr,"unknown arg %s\n",argv[i]); return 2; }
  }
  sm_state=(uint64_t)(seed*1000003ULL)^((uint64_t)K<<32)^((uint64_t)R<<17)^((uint64_t)cap);

  long bx0=0,bx1=0,by0=0,by1=0,margin=MARGIN;
  if(!strcmp(shape,"cloud")||!strcmp(shape,"graded")){ bx0=-K;bx1=K;by0=-K;by1=K; }
  else if(!strcmp(shape,"solid")){ bx0=0;bx1=L2-1;by0=0;by1=L2-1; }
  else if(!strcmp(shape,"disc")||!strcmp(shape,"ring")||!strcmp(shape,"twoblob")){ bx0=-R-GAP/2-1;bx1=R+GAP/2+1;by0=-R-1;by1=R+1; }
  else if(!strcmp(shape,"triangle")){ bx0=0;bx1=L2;by0=0;by1=L2; }
  else if(!strcmp(shape,"stripe")){ bx0=-W;bx1=W;by0=-YS;by1=YS; }
  else if(!strcmp(shape,"halfplane")){ bx0=0;bx1=XS;by0=-YS;by1=YS; }
  else if(!strcmp(shape,"blank")){ bx0=0;bx1=-1;by0=0;by1=-1; }
  else if(!strcmp(shape,"torus")){ bx0=-TOR/2;bx1=TOR/2;by0=-TOR/2;by1=TOR/2; }
  else if(!strcmp(shape,"toruscloud")){ bx0=-K;bx1=K;by0=-K;by1=K; }
  else { fprintf(stderr,"bad shape\n"); return 2; }

  OX=-(bx0-margin); OY=-(by0-margin);
  WX=(bx1-bx0+1)+2*margin; WY=(by1-by0+1)+2*margin;
  if(WX<64)WX=64;
  if(WY<64)WY=64;
  STRIDE=(WX+63)/64;
  double bytes=(double)STRIDE*(double)WY*8.0;
  if(bytes>3.0e9){ fprintf(stderr,"grid too big %.2f GB\n",bytes/1e9); return 3; }
  G=(uint64_t*)calloc((size_t)STRIDE*(size_t)WY,8);
  if(!G){ fprintf(stderr,"alloc fail\n"); return 3; }

  long capcells=(bx1-bx0+1)*(by1-by0+1);
  if(wantlist&&capcells>0&&capcells<60000000){ mx=(int*)malloc(sizeof(int)*capcells); my=(int*)malloc(sizeof(int)*capcells); }
  #define ADD(x,y) do{ setp((x),(y)); if(mx){mx[nmx]=(int)(x);my[nmx]=(int)(y);nmx++;} }while(0)
  long startx=sx0,starty=sy0;
  if(!strcmp(shape,"cloud")||!strcmp(shape,"graded")){
    for(long y=-K;y<=K;y++)for(long x=-K;x<=K;x++){
      double p=dens;
      if(!strcmp(shape,"graded")){ double rr=(double)(labs(x)>labs(y)?labs(x):labs(y))/(double)(K?K:1); p=dens*(1.0-0.8*rr); }
      if(rnd01()<p) ADD(x,y);
    }
  } else if(!strcmp(shape,"solid")){
    for(long y=0;y<L2;y++)for(long x=0;x<L2;x++) ADD(x,y);
    startx=L2/2; starty=L2/2;
  } else if(!strcmp(shape,"disc")||!strcmp(shape,"ring")){
    for(long y=-R-1;y<=R+1;y++)for(long x=-R-1;x<=R+1;x++){
      double d2=(double)x*x+(double)y*y;
      if(!strcmp(shape,"disc")){ if(d2<=(double)R*R&&rnd01()<dens) ADD(x,y); }
      else if(d2<=(double)R*R&&d2>=(double)(R-T)*(R-T)&&rnd01()<dens) ADD(x,y);
    }
  } else if(!strcmp(shape,"twoblob")){
    long c=GAP/2+R;
    for(long y=-R-1;y<=R+1;y++)for(long x=-R-1;x<=R+1;x++)
      if((double)x*x+(double)y*y<=(double)R*R&&rnd01()<dens){ ADD(x-c,y); ADD(x+c,y); }
  } else if(!strcmp(shape,"triangle")){
    for(long y=0;y<=L2;y++)for(long x=y;x<=L2;x++) if(rnd01()<dens) ADD(x,y);
    startx=L2/2; starty=L2/4;
  } else if(!strcmp(shape,"stripe")){
    for(long y=-YS;y<=YS;y++)for(long x=-W;x<=W;x++) if(rnd01()<dens) ADD(x,y);
  } else if(!strcmp(shape,"halfplane")){
    for(long y=-YS;y<=YS;y++)for(long x=0;x<=XS;x++) if(rnd01()<dens) ADD(x,y);
  } else if(!strcmp(shape,"torus")){
    for(long y=-(TOR/2);y<TOR/2;y++)for(long x=-(TOR/2);x<TOR/2;x++) if(rnd01()<dens) ADD(x,y);
  } else if(!strcmp(shape,"toruscloud")){
    for(long y=-K;y<=K;y++)for(long x=-K;x<=K;x++) if(rnd01()<dens) ADD(x,y);
  }

  rx=(int*)malloc(sizeof(int)*MAXREC); rt=(int*)malloc(sizeof(int)*MAXREC);
  if(!rx||!rt){ fprintf(stderr,"alloc rec fail\n"); return 3; }

  long x=startx,y=starty; int d=0,rmax=-1; nrec=0;
  long spiral_left=0,spiral_len=1; int spiral_dir=0;
  long onset=-1,first_exit=-1,oob=0,t,tdet=-1,tstop=cap,xon=0,yon=0; int maxinc=0;
  int forced=(certat>0); if(forced){ tstop=certat; }
  int N=NB*P; long head=0; int drx=0,dry=0;
  for(t=0;t<tstop;t++){
    int c;
    if(TOR>0){ x=((x%TOR)+TOR+TOR/2)%TOR-TOR/2; y=((y%TOR)+TOR+TOR/2)%TOR-TOR/2; }
    if(!inbox(x,y)){ oob=1; break; }
    if(!strcmp(rule,"rand")){ c=0; d=(int)(sm_next()&3); x+=dxs[d]; y+=dys[d]; }
    else if(!strcmp(rule,"spiral")){
      c=0;
      if(spiral_left==0){ spiral_left=spiral_len; spiral_dir=(spiral_dir+1)&3; if(spiral_dir==0||spiral_dir==2) spiral_len++; }
      d=spiral_dir; spiral_left--; x+=dxs[d]; y+=dys[d];
    } else {
      c=getp(x,y); d=turn(c,d); flipp(x,y); x+=dxs[d]; y+=dys[d];
    }
    if(x<bx0||x>bx1||y<by0||y>by1){ if(first_exit<0) first_exit=t+1; }
    if(onset<0){
      long ax=labs(x-startx), ay=labs(y-starty); long r=ax>ay?ax:ay;
      if(r>rmax){ int inc=(int)(r-rmax); if(rmax>=0&&inc>maxinc)maxinc=inc; rmax=r;
        if(nrec<MAXREC){ rx[nrec]=(int)r; rt[nrec]=(int)t; nrec++; } }
    }
    hx[head]=(int)x; hy[head]=(int)y; hc[head]=c; hh[head]=d; head=(head+1)%N;
    if(!forced && onset<0 && t%P==P-1 && t>=7L*P-1){
      long s0=head;
      #define POS(j) ((s0 + (N-7L*P+(j))) % N)
      int dx= hx[POS(P)]-hx[POS(0)], dy= hy[POS(P)]-hy[POS(0)];
      int ok=(dx||dy);
      if(ok) for(int b=0;b<6&&ok;b++) for(int j=0;j<P;j++){
        long a=POS(b*P+j), bb=POS((b+1)*P+j);
        if(hx[a]+dx!=hx[bb]||hy[a]+dy!=hy[bb]){ ok=0; break; }
      }
      if(ok){ onset=t-6L*P+1; drx=dx; dry=dy; tdet=t; xon=x-6L*dx; yon=y-6L*dy; tstop=t+extra; if(tstop>cap)tstop=cap; }
    }
  }
  long steps=(onset>=0)?onset:t;
  long radius_onset=(onset>=0)?rmax:-1;
  int cert=-1,certpat=-1,certdrift=-1;
  if(forced){
    if(t==certat && t>=22L*P){
      long s0=head;
      static int col2[21*P],hea2[21*P],pxh2[21*P],pyh2[21*P];
      for(long j=0;j<21L*P;j++){ long idx=((s0-21L*P+j)%N+N)%N;
        col2[j]=hc[idx]; hea2[j]=hh[idx]; pxh2[j]=hx[idx]; pyh2[j]=hy[idx]; }
      int fx=(int)(pxh2[20L*P]-pxh2[19L*P]), fy=(int)(pyh2[20L*P]-pyh2[19L*P]);
      if(fx||fy){
        int pat=0,drf=0;
        for(int m=1;m<=20;m++){ int good=1;
          for(int k=0;k<P;k++){ long aa=(20L-m)*P+k,bb=20L*P+k;
            if(col2[aa]!=col2[bb]||hea2[aa]!=hea2[bb]){ good=0; break; } }
          if(!good) break; pat=m; }
        for(int m=1;m<=20;m++){ long aa=(20L-m)*P,bb=20L*P;
          if(pxh2[bb]-pxh2[aa]!=(long)m*fx||pyh2[bb]-pyh2[aa]!=(long)m*fy) break; drf=m; }
        certpat=pat; certdrift=drf; cert=(pat<drf?pat:drf);
      } else { certpat=0; certdrift=0; cert=0; }
    }
  } else if(onset>=0&&wantcert&&tdet>0&&t>tdet){
    long s0=head; static int col[21*P],hea[21*P],pxh[21*P],pyh[21*P];
    for(long j=0;j<21L*P;j++){
      long idx=((s0-21L*P+j)%N+N)%N;
      col[j]=hc[idx]; hea[j]=hh[idx]; pxh[j]=hx[idx]; pyh[j]=hy[idx];
    }
    int pat=0,drf=0;
    for(int m=1;m<=20;m++){
      int good=1;
      for(int k=0;k<P;k++){
        long a=(20L-m)*P+k,b=20L*P+k;
        if(col[a]!=col[b]||hea[a]!=hea[b]){ good=0; break; }
      }
      if(!good) break; pat=m;
    }
    for(int m=1;m<=20;m++){
      long a=(20L-m)*P,b=20L*P;
      if(pxh[b]-pxh[a]!=(long)m*drx||pyh[b]-pyh[a]!=(long)m*dry) break;
      drf=m;
    }
    certpat=pat; certdrift=drf; cert=(pat<drf?pat:drf);
  }
  long dist_box=-1,dist_near=-1;
  if(onset>=0&&TOR==0&&bx1>=bx0){
    long dxo=0,dyo=0;
    if(xon<bx0) dxo=bx0-xon; else if(xon>bx1) dxo=xon-bx1;
    if(yon<by0) dyo=by0-yon; else if(yon>by1) dyo=yon-by1;
    dist_box=dxo>dyo?dxo:dyo;
  }
  if(onset>=0&&mx&&nmx>0){
    long best=1000000000;
    for(long i=0;i<nmx;i++){
      long dxx=labs(xon-mx[i]), dyy=labs(yon-my[i]); long dd=dxx>dyy?dxx:dyy;
      if(dd<best) best=dd;
    }
    dist_near=best;
  }
  printf("{\"shape\":\"%s\",\"k\":%ld,\"R\":%ld,\"L\":%ld,\"W\":%ld,\"torus\":%ld,\"dens\":%.4f,\"seed\":%ld,"
         "\"onset\":%ld,\"first_exit\":%ld,\"radius_onset\":%ld,\"dist_box\":%ld,\"dist_near\":%ld,"
         "\"nrec\":%ld,\"maxinc\":%d,\"oob\":%d,\"nmaterial\":%ld,\"rule\":\"%s\","
         "\"cert\":%d,\"certpat\":%d,\"certdrift\":%d,\"xon\":%ld,\"yon\":%ld,\"forced\":%d,\"certat\":%ld,\"steps\":%ld",
         shape,K,R,L2,W,TOR,dens,seed,
         onset,first_exit,radius_onset,dist_box,dist_near,
         nrec,(int)maxinc,(int)oob,nmx,rule,
         cert,certpat,certdrift,xon,yon,(forced?1:0),certat,(forced?t:(onset>=0?onset:t)));
  if(nrec>0&&nrec<MAXREC){
    printf(",\"rec\":[");
    for(long i=0;i<nrec;i++) printf("%s[%d,%d]",i?",":"",rx[i],rt[i]);
    printf("]");
  }
  printf("}\n");
  return 0;
}
