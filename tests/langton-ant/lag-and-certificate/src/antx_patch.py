import sys

src = '/downloads/antv2/v2/src/ant.c'
dst = '/downloads/antwork/antx.c'
s = open(src).read()

# 1. new options
a = '  double dens=0.5; long seed=1; long sx0=0,sy0=0; long cap=20000000; int wantcert=0,wantlist=0; long extra=200*P;'
b = a + '\n  long MARGIN=4096, certat=-1;'
assert a in s
s = s.replace(a, b)

a = '    else if(!strcmp(argv[i],"--cert")) wantcert=1;'
b = a + '\n    else if(!strcmp(argv[i],"--margin")) MARGIN=atol(argv[++i]);\n    else if(!strcmp(argv[i],"--certat")){ certat=atol(argv[++i]); wantcert=1; }'
assert a in s
s = s.replace(a, b)

a = '  long bx0=0,bx1=0,by0=0,by1=0,margin=4096;'
b = '  long bx0=0,bx1=0,by0=0,by1=0,margin=MARGIN;'
assert a in s
s = s.replace(a, b)

# 2. forced mode stops at certat and never runs the detector
a = '  long onset=-1,first_exit=-1,oob=0,t,tdet=-1,tstop=cap,xon=0,yon=0; int maxinc=0;'
b = a + '\n  int forced=(certat>0); if(forced){ tstop=certat; }'
assert a in s
s = s.replace(a, b)

a = '    if(onset<0 && t%P==P-1 && t>=7L*P-1){'
b = '    if(!forced && onset<0 && t%P==P-1 && t>=7L*P-1){'
assert a in s
s = s.replace(a, b)

# 3. certificate block, allowed to run without detection
a = '''  int cert=-1,certpat=-1,certdrift=-1;
  if(onset>=0&&wantcert&&tdet>0&&t>tdet){'''
b = '''  int cert=-1,certpat=-1,certdrift=-1;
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
  } else if(onset>=0&&wantcert&&tdet>0&&t>tdet){'''
assert a in s
s = s.replace(a, b)

# 4. report the forced marker
a = '"\\"cert\\":%d,\\"certpat\\":%d,\\"certdrift\\":%d,\\"xon\\":%ld,\\"yon\\":%ld",'
b = '"\\"cert\\":%d,\\"certpat\\":%d,\\"certdrift\\":%d,\\"xon\\":%ld,\\"yon\\":%ld,\\"forced\\":%d,\\"certat\\":%ld,\\"steps\\":%ld",'
assert a in s
s = s.replace(a, b)

a = '         cert,certpat,certdrift,xon,yon);'
b = '         cert,certpat,certdrift,xon,yon,(forced?1:0),certat,(forced?t:(onset>=0?onset:t)));'
assert a in s
s = s.replace(a, b)

open(dst, 'w').write(s)
print('patched ok')
