/* k5census.c -- exhaustive census of the five-colour turmite rule space.
 *
 * Rule space (the paper's 3,200,000): for each of the 5 colours a turn out of
 * {R,L,U,N} and a colour to write, so 4^5 * 5^5 = 3,200,000.
 *
 * Protocol: 3x3 board, all cells colour 0, ant at the centre heading east.
 * A rule's run ends when the state (board, position, heading) repeats; the onset
 * recorded is the number of steps before that repeat, i.e. the transient length
 * before the run enters its cycle. A cap ends the run and is recorded as censored.
 *
 * build: gcc -O3 -o k5census k5census.c
 * run:   ./k5census --start S --count N --cap C
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

static int NX=3, NY=3;
static int cap=200000;
/* turn codes: 0=R, 1=L, 2=U, 3=N */
static uint64_t *seen; static uint32_t *seenstep; static uint32_t gen=1; static size_t HASHBITS=22, HSIZE;

static inline uint64_t mix(uint64_t x){ x^=x>>33; x*=0xff51afd7ed558ccdULL; x^=x>>33; x*=0xc4ceb9fe1a85ec53ULL; x^=x>>33; return x; }

static int decode_rule(uint32_t r, int *turn, int *wr){
  /* mixed radix: 4^5 turns then 5^5 writes */
  uint32_t t = r % 1024u; uint32_t w = r / 1024u;
  for(int c=0;c<5;c++){ turn[c] = t%4; t/=4; wr[c] = w%5; w/=5; }
  return 0;
}

int main(int argc,char**argv){
  uint32_t start=0,count=3200000u; int mode=0; uint64_t rseed=12345;
  for(int i=1;i<argc;i++){
    if(!strcmp(argv[i],"--start")) start=strtoul(argv[++i],0,10);
    else if(!strcmp(argv[i],"--count")) count=strtoul(argv[++i],0,10);
    else if(!strcmp(argv[i],"--cap")) cap=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--size")) NX=NY=atoi(argv[++i]);
    else if(!strcmp(argv[i],"--stratum")) { mode=1; }
    else if(!strcmp(argv[i],"--random")) { mode=2; rseed=strtoull(argv[++i],0,10); }
    else { fprintf(stderr,"bad arg %s\n",argv[i]); return 2; }
  }
  HSIZE = (size_t)1<<HASHBITS;
  seen=calloc(HSIZE,8); seenstep=calloc(HSIZE,4);
  if(!seen||!seenstep){fprintf(stderr,"alloc\n");return 3;}
  int NC=NX*NY;
  int turn[5],wr[5];
  long long maxonset=-1; uint32_t argmax=0; long long censored=0, sumonset=0;
  long long over[6]={0,0,0,0,0,0}; static const long long thr[6]={1000,10000,50000,100000,150000,200000};
  long long top[5]={-1,-1,-1,-1,-1}; uint32_t topr[5]={0,0,0,0,0};
  long long hist[24]; memset(hist,0,sizeof hist);
  static const int dxs[4]={1,0,-1,0}, dys[4]={0,1,0,-1};
  for(uint32_t k=0; k<count; k++){
    uint32_t r;
    if(mode==1){ r = (k%32u) + 1024u*(k/32u); }
    else if(mode==2){ rseed = rseed*6364136223846793005ULL + 1442695040888963407ULL;
                      r = (uint32_t)((rseed>>33) % 3200000u); }
    else r = start + k;
    decode_rule(r,turn,wr);
    unsigned char board[64]; memset(board,0,NC);
    int x=NX/2, y=NY/2, d=0;      /* heading 0=E,1=S,2=W,3=N */
    long t=0; int cens=0;
    gen++; if(gen==0){ memset(seenstep,0,sizeof(uint32_t)*HSIZE); gen=1; }
    for(t=0;t<cap;t++){
      uint64_t key=(uint64_t)(y*NX+x) | ((uint64_t)d<<6);
      for(int i=0;i<NC;i++) key |= ((uint64_t)board[i])<<(8+3*i);
      uint64_t h=mix(key)&(HSIZE-1);
      while(seenstep[h]==gen){ if(seen[h]==key){ break; } h=(h+1)&(HSIZE-1); }
      if(seenstep[h]==gen && seen[h]==key) break;      /* state repeated: t = onset */
      seenstep[h]=gen; seen[h]=key;
      int c=board[y*NX+x];
      int tn=turn[c];
      if(tn==0) d=(d+1)&3; else if(tn==1) d=(d+3)&3; else if(tn==2) d=(d+2)&3; /* U-turn */
      board[y*NX+x]=(unsigned char)wr[c];
      x+=dxs[d]; y+=dys[d];
      if(x<0||y<0||x>=NX||y>=NY){ x=(x+NX)%NX; y=(y+NY)%NY; }  /* torus */
    }
    if(t>=cap) cens=1;
    if(cens) censored++;
    if(t>maxonset){ maxonset=t; argmax=r; }
    for(int q=0;q<5;q++) if(t>top[q]){ for(int z=4;z>q;z--){top[z]=top[z-1];topr[z]=topr[z-1];} top[q]=t; topr[q]=r; break; }
    for(int q=0;q<6;q++) if(t>=thr[q]) over[q]++;
    sumonset+=t;
    int b=0; long tt=t; while(tt>1){tt>>=1;b++;} if(b>23)b=23; hist[b]++;
  }
  printf("{\"mode\":%d,\"start\":%u,\"count\":%u,\"cap\":%d,\"size\":%d,\"max_onset\":%lld,\"argmax_rule\":%u,"
         "\"censored\":%lld,\"mean_onset\":%.1f,\"hist_log2\":[",mode,start,count,cap,NX,maxonset,argmax,censored,
         count?(double)sumonset/count:0.0);
  for(int i=0;i<24;i++) printf("%s%lld",i?",":"",hist[i]);
  printf("],\"over\":[");
  for(int q=0;q<6;q++) printf("%s%lld",q?",":"",over[q]);
  printf("],\"thr\":[1000,10000,50000,100000,150000,200000],\"top\":[");
  for(int q=0;q<5;q++) printf("%s[%lld,%u]",q?",":"",top[q],topr[q]);
  printf("]}\n");
  return 0;
}
