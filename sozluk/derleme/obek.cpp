// Hizalı koşut derlemden öbek çiftleri: İngilizce öbek (1-4 sözcük) -> Türkçe öbek (1-5 sözcük).
// Girdi: girdi.txt (en ||| tr madde), hiza.txt (i-j), etiket.txt (Türkçe simge başına anahtar parçası ve sınır izni)
// etiket.txt satırı: simge başına  <iç>\x01<son>\x01<izin>  (iç: öbek içindeki yüzey, son: öbek sonundaki maddeleşmiş biçim, izin: bit0 başta durabilir, bit1 sonda durabilir, bit2 içeride durabilir)
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cstdint>
#include <string>
#include <vector>
#include <unordered_map>
#include <unordered_set>
#include <fstream>
#include <iostream>
#include <sstream>
#include <algorithm>
using namespace std;
static inline uint64_t H(const string&s, uint64_t h=1469598103934665603ULL){ for(unsigned char c: s){h^=c; h*=1099511628211ULL;} h^=h>>29; h*=0xbf58476d1ce4e5b9ULL; h^=h>>32; return h; }
static vector<string> bol(const string&s){ vector<string> v; size_t i=0,n=s.size(); while(i<n){ while(i<n&&s[i]==' ')i++; size_t j=i; while(j<n&&s[j]!=' ')j++; if(j>i)v.emplace_back(s.substr(i,j-i)); i=j;} return v; }
struct K{uint32_t n; uint32_t sat; uint8_t e1,e2,t1,t2;};
int main(int argc,char**argv){
  string d=argv[1]; int enmin=atoi(argv[2]), cmin=atoi(argv[3]); const int ME=4, MT=5;
  unordered_set<string> dur; { ifstream f(d+"/durak_en.txt"); string w; while(f>>w) dur.insert(w); }
  auto harf=[&](const string&w){ return w.size()>1 && isalpha((unsigned char)w[0]); };
  // 1. geçiş: İngilizce öbek sıklığı
  unordered_map<uint64_t,uint32_t> C; C.reserve(1<<25);
  { ifstream f(d+"/girdi.txt"); string l; long n=0; while(getline(f,l)){ size_t p=l.find(" ||| "); auto e=bol(l.substr(0,p)); int m=e.size(); vector<char> h(m),s(m); for(int i=0;i<m;i++){h[i]=harf(e[i]); s[i]=dur.count(e[i]);}
      for(int i=0;i<m;i++){ if(!h[i]||s[i])continue; string k; for(int j=i;j<m&&j<i+ME;j++){ if(!h[j]) break; k+=(j>i?" ":"")+e[j]; if(s[j]) continue; C[H(k)]++; } } if(++n%400000==0) fprintf(stderr,"1: %ld %zu\n",n,C.size()); } }
  { size_t a=C.size(); for(auto it=C.begin();it!=C.end();) { if(it->second<(uint32_t)enmin) it=C.erase(it); else ++it; } fprintf(stderr,"İngilizce öbek %zu -> %zu\n",a,C.size()); }
  // 2. geçiş
  unordered_map<uint64_t,K> P; P.reserve(1<<25);
  unordered_map<uint64_t,uint32_t> EN; EN.reserve(1<<21); // öbeğin çıkarılabildiği cümle
  ifstream f(d+"/girdi.txt"), a(d+"/hiza.txt"), t(d+"/etiket.txt"); string l,al,tl; uint32_t sat=0;
  while(getline(f,l)&&getline(a,al)&&getline(t,tl)){
    size_t p=l.find(" ||| "); auto e=bol(l.substr(0,p)); auto T=bol(tl); int m=e.size(), n=T.size();
    vector<string> ic(n),son(n); vector<int> iz(n); bool bozuk=false;
    for(int j=0;j<n;j++){ size_t x=T[j].find('\x01'), y=T[j].find('\x01',x+1); if(x==string::npos||y==string::npos){bozuk=true;break;} ic[j]=T[j].substr(0,x); son[j]=T[j].substr(x+1,y-x-1); iz[j]=atoi(T[j].c_str()+y+1); }
    if(bozuk){sat++;continue;}
    vector<vector<int>> E(m); vector<vector<int>> R(n); { const char*c=al.c_str(); while(*c){ int i=strtol(c,(char**)&c,10); if(*c!='-')break; c++; int j=strtol(c,(char**)&c,10); if(i<m&&j<n){E[i].push_back(j);R[j].push_back(i);} while(*c==' ')c++; } }
    vector<uint64_t> gor;
    for(int i=0;i<m;i++){ if(!harf(e[i])||dur.count(e[i])) continue; string k; int lo=1000,hi=-1;
      for(int j=i;j<m&&j<i+ME;j++){ if(!harf(e[j])) break; k+=(j>i?" ":"")+e[j]; for(int q:E[j]){lo=min(lo,q);hi=max(hi,q);} if(dur.count(e[j])||hi<0) continue; uint64_t he=H(k); if(!C.count(he)) continue; if(hi-lo+1>MT) continue;
        // tutarlılık: aralıktaki her Türkçe sözcük yalnız öbeğin içine bağlanır
        bool ok=true; for(int q=lo;q<=hi&&ok;q++) for(int r:R[q]) if(r<i||r>j){ok=false;break;} if(!ok) continue;
        // uçlardaki bağsız sözcüklerle genişlet
        bool say=false;
        for(int x=lo;x>=0&&hi-x+1<=MT;x--){ if(x<lo&&!R[x].empty()) break; if(!(iz[x]&1)) { if(x<lo&&!(iz[x]&4)) break; continue; }
          for(int y=hi;y<n&&y-x+1<=MT;y++){ if(y>hi&&!R[y].empty()) break; if(y>hi&&!(iz[y]&4)&&!(iz[y]&2)) break; if(!(iz[y]&2)) continue; bool g=true; for(int q=x+1;q<y;q++) if(!(iz[q]&4)){g=false;break;} if(!g) continue;
            string s; for(int q=x;q<y;q++) s+=ic[q]+" ";
            // son simge: tamlama iyeliği yalnız önünde ad varsa kalır
            string z=son[y]; bool iye=!z.empty()&&z.back()=='+'; if(iye&&(y==x||!(iz[y-1]&8))) z.pop_back(); s+=z; uint64_t h=he*1000003ULL ^ H(s);
            if(find(gor.begin(),gor.end(),h)!=gor.end()) continue; gor.push_back(h); say=true;
            auto it=P.find(h); if(it==P.end()) P.emplace(h,K{1,sat,(uint8_t)i,(uint8_t)j,(uint8_t)x,(uint8_t)y}); else it->second.n++; } }
        if(say) EN[he]++;
      } }
    if(++sat%200000==0) fprintf(stderr,"2: %u çift %zu\n",sat,P.size());
    if(P.size()>60000000){ size_t b=P.size(); for(auto it=P.begin();it!=P.end();){ if(it->second.n==1&&it->second.sat+400000<sat) it=P.erase(it); else ++it; } fprintf(stderr,"budama %zu -> %zu\n",b,P.size()); }
  }
  // 3. geçiş: dizeleri kur
  vector<pair<uint32_t,uint64_t>> S; for(auto&x:P) if(x.second.n>=(uint32_t)cmin) S.push_back({x.second.sat,x.first}); sort(S.begin(),S.end()); fprintf(stderr,"kalan çift %zu\n",S.size());
  ifstream f2(d+"/girdi.txt"), t2(d+"/etiket.txt"); ofstream o(d+"/obek.tsv"); uint32_t s=0; size_t q=0;
  while(q<S.size()&&getline(f2,l)&&getline(t2,tl)){ if(S[q].first==s){ size_t p=l.find(" ||| "); auto e=bol(l.substr(0,p)); auto T=bol(tl);
      while(q<S.size()&&S[q].first==s){ K&k=P[S[q].second]; string en; for(int i=k.e1;i<=k.e2;i++) en+=(i>k.e1?" ":"")+e[i]; string tr; for(int y=k.t1;y<=k.t2;y++){ size_t x=T[y].find('\x01'), z=T[y].find('\x01',x+1); if(y<k.t2) tr+=T[y].substr(0,x)+" "; else { string u=T[y].substr(x+1,z-x-1); bool iye=!u.empty()&&u.back()=='+'; if(iye){ int b=y>k.t1?atoi(T[y-1].c_str()+T[y-1].find('\x01',T[y-1].find('\x01')+1)+1):0; if(y==k.t1||!(b&8)) u.pop_back(); } tr+=u; } }
        uint64_t he=H(en); o<<en<<'\t'<<tr<<'\t'<<k.n<<'\t'<<C[he]<<'\t'<<EN[he]<<'\n'; q++; } } s++; }
  return 0; }
