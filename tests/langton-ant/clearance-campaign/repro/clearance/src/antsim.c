/* antsim.c -- Langton's ant, corridor and open-plane runs, with the detection streak
 * measured rather than thresholded. Written 2026-12-13 for the clearance study.
 *
 * Same rule and same detector family as the v2 paper's simulator (period 104, positions only,
 * constant nonzero drift). Difference: this one reports the LONGEST run of consecutive
 * consistent period pairs (maxstreak) instead of stopping at the first six-pair detection, so
 * one set of runs answers "did a highway form" for every detection requirement at once.
 *
 * build: gcc -O2 -o antsim antsim.c -lm
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <math.h>

#define P 104
#define NB 80            /* periods of position history kept */

static uint64_t sm_state;
static inline uint64_t sm_next(void){uint64_t z=(sm_state+=0x9E3779B97F4A7C15ULL);
  z=(z^(z>>30))*0xBF58476D1CE4E5B9ULL; z=(z^(z>>27))*0x94D049BB133111EBULL; return z^(z>>31);}
static inline double rnd01(void){return (double)(sm_next()>>11)*(1.0/9007199254740992.0);}

static uint64_t *G; static long WX,WY,OX,OY,STRIDE;
static inline void setp(long x,long y){long ix=x+OX,iy=y+OY;G[iy*STRIDE+(ix>>6)]|=1ULL<<(ix&63);}
static inline int  getp(long x,long y){long ix=x+OX,iy=y+OY;return (int)((G[iy*STRIDE+(ix>>6)]>>(ix&63))&1ULL);}
static inline void flipp(long x,long y){long ix=x+OX,iy=y+OY;G[iy*STRIDE+(ix>>6)]^=1ULL<<(ix&63);}
static inline int  inbox(long x,long y){return x+OX>=0&&x+OX<WX&&y+OY>=0&&y+OY<WY;}

static int *px,*py; static long head=0; static const long N=(long)NB*P;
static const int dxs[4]={0,1,0,-1}, dys[4]={1,0,-1,0};

int main(int argc,char**argv){
  const char*shape="toruscloud";
  long K=32,TOR=0,seed=1,cap=2000000,stopstreak=0; double dens=0.5;
  for(int i=1;i<argc;i++){
    if(!strcmp(argv[i],"--shape")) shape=argv[++i];
    else if(!strcmp(argv[i],"--k")) K=atol(argv[++i]);
    else if(!strcmp(argv[i],"--torus")) TOR=atol(argv[++i]);
    else if(!strcmp(argv[i],"--dens")) dens=atof(argv[++i]);
    else if(!strcmp(argv[i],"--seed")) seed=atol(argv[++i]);
    else if(!strcmp(argv[i],"--cap")) cap=atol(argv[++i]);
    else if(!strcmp(argv[i],"--stop-streak")) stopstreak=atol(argv[++i]);
    else { fprintf(stderr,"unknown arg %s\n",argv[i]); return 2; }
  }
  sm_state=(uint64_t)(seed*1000003ULL)^((uint64_t)K<<32)^((uint64_t)cap);
  long bx0,bx1,by0,by1,margin=4096;
  if(!strcmp(shape,"toruscloud")){ bx0=-TOR/2;bx1=TOR/2;by0=-TOR/2;by1=TOR/2; margin=8; }
  else if(!strcmp(shape,"cloud")){ bx0=-K;bx1=K;by0=-K;by1=K; }
  else if(!strcmp(shape,"blank")){ bx0=0;bx1=0;by0=0;by1=0; }
  else { fprintf(stderr,"bad shape\n"); return 2; }
  OX=-(bx0-margin); OY=-(by0-margin);
  WX=(bx1-bx0+1)+2*margin; WY=(by1-by0+1)+2*margin;
  if(WX<64)WX=64; if(WY<64)WY=64;
  STRIDE=(WX+63)/64;
  G=(uint64_t*)calloc((size_t)STRIDE*(size_t)WY,8);
  if(!G){fprintf(stderr,"alloc fail\n");return 3;}
  if(!strcmp(shape,"toruscloud")){
    for(long y=-K;y<=K;y++)for(long x=-K;x<=K;x++) if(rnd01()<dens) setp(x,y);
  } else if(!strcmp(shape,"cloud")){
    for(long y=-K;y<=K;y++)for(long x=-K;x<=K;x++) if(rnd01()<dens) setp(x,y);
  }
  px=(int*)malloc(sizeof(int)*N); py=(int*)malloc(sizeof(int)*N);
  long x=0,y=0; int d=0;
  long maxstreak=0, streak=0, sdx=0, sdy=0, mdx=0, mdy=0;
  long onset6=-1, xon6=0, yon6=0, t;
  long first_exit=-1;
  for(t=0;t<cap;t++){
    if(TOR>0){ x=((x%TOR)+TOR+TOR/2)%TOR-TOR/2; y=((y%TOR)+TOR+TOR/2)%TOR-TOR/2; }
    if(!inbox(x,y)) break;
    int c=getp(x,y);
    d = c? ((d+3)&3) : ((d+1)&3);
    flipp(x,y);
    x+=dxs[d]; y+=dys[d];
    if(!strcmp(shape,"cloud")){ if(x<-K||x>K||y<-K||y>K){ if(first_exit<0) first_exit=t+1; } }
    px[head]=x; py[head]=y; head=(head+1)%N;
    if(t%P==P-1 && t>=2L*P-1){
      long s0=head;
      #define IDX(j) ((s0 + (N - 2L*P + (j))) % N)
      /* IDX(j) = slot for the position after step t-2P+j ; IDX(2P)=position after step t */
      int dx= px[IDX(P)]-px[IDX(0)], dy= py[IDX(P)]-py[IDX(0)];
      int ok=(dx||dy);
      if(ok) for(int j=0;j<P;j++){
        long a=IDX(j), b=IDX(P+j);
        if(px[a]+dx!=px[b] || py[a]+dy!=py[b]){ ok=0; break; }
      }
      if(ok){
        if(streak>0 && dx==sdx && dy==sdy) streak++;
        else { streak=1; sdx=dx; sdy=dy; }
        if(streak>maxstreak){ maxstreak=streak; mdx=dx; mdy=dy;
          if(stopstreak>0 && streak>=stopstreak) goto done; }
        if(onset6<0 && streak>=6){ onset6=t-6L*P+1; xon6=px[IDX(2*P)]; yon6=py[IDX(2*P)]; }
      } else streak=0;
    }
  }
  done:;
  printf("{\"shape\":\"%s\",\"k\":%ld,\"torus\":%ld,\"dens\":%.4f,\"seed\":%ld,\"cap\":%ld,"
         "\"maxstreak\":%ld,\"drift\":[%ld,%ld],\"onset6\":%ld,\"xon\":%ld,\"yon\":%ld,"
         "\"first_exit\":%ld,\"steps\":%ld}\n",
         shape,K,TOR,dens,seed,cap,maxstreak,mdx,mdy,onset6,xon6,yon6,first_exit,t);
  return 0;
}
