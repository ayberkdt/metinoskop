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
  string d=argv[1]; const int ME=4, MT=5, NA=13;
  unordered_set<string> dur; { ifstream f(d+"/durak_en.txt"); string w; while(f>>w) dur.insert(w); }
  auto harf=[&](const string&w){ return w.size()>1 && isalpha((unsigned char)w[0]); };
  unordered_map<uint64_t,uint32_t> SEC; vector<string> satir; unordered_set<uint64_t> EN;
  { ifstream f(d+"/sec.tsv"); string l; while(getline(f,l)){ size_t p=l.find('\t'); string e=l.substr(0,p), t=l.substr(p+1); uint64_t he=H(e); SEC.emplace(he*1000003ULL ^ H(t),(uint32_t)satir.size()); EN.insert(he); satir.push_back(l);} }
  vector<int> al; { ifstream f(d+"/alan_no.txt"); int x; while(f>>x) al.push_back(x); }
  vector<uint32_t> S(satir.size()*NA,0);
  ifstream f(d+"/girdi.txt"), a(d+"/hiza.txt"), t(d+"/etiket.txt"); string l,als,tl; uint32_t sat=0;
  while(getline(f,l)&&getline(a,als)&&getline(t,tl)){
    int alan=sat<al.size()?al[sat]:-1; sat++; if(alan<0) continue;
    size_t p=l.find(" ||| "); auto e=bol(l.substr(0,p)); auto T=bol(tl); int m=e.size(), n=T.size();
    vector<string> ic(n),son(n); vector<int> iz(n); bool bozuk=false;
    for(int j=0;j<n;j++){ size_t x=T[j].find('\x01'), y=T[j].find('\x01',x+1); if(x==string::npos||y==string::npos){bozuk=true;break;} ic[j]=T[j].substr(0,x); son[j]=T[j].substr(x+1,y-x-1); iz[j]=atoi(T[j].c_str()+y+1); }
    if(bozuk) continue;
    vector<vector<int>> E(m); vector<vector<int>> R(n); { const char*c=als.c_str(); while(*c){ int i=strtol(c,(char**)&c,10); if(*c!='-')break; c++; int j=strtol(c,(char**)&c,10); if(i<m&&j<n){E[i].push_back(j);R[j].push_back(i);} while(*c==' ')c++; } }
    vector<uint64_t> gor;
    for(int i=0;i<m;i++){ if(!harf(e[i])||dur.count(e[i])) continue; string k; int lo=1000,hi=-1;
      for(int j=i;j<m&&j<i+ME;j++){ if(!harf(e[j])) break; k+=(j>i?" ":"")+e[j]; for(int q:E[j]){lo=min(lo,q);hi=max(hi,q);} if(dur.count(e[j])||hi<0) continue; uint64_t he=H(k); if(!EN.count(he)) continue; if(hi-lo+1>MT) continue;
        bool ok=true; for(int q=lo;q<=hi&&ok;q++) for(int r:R[q]) if(r<i||r>j){ok=false;break;} if(!ok) continue;
        for(int x=lo;x>=0&&hi-x+1<=MT;x--){ if(x<lo&&!R[x].empty()) break; if(!(iz[x]&1)) { if(x<lo&&!(iz[x]&4)) break; continue; }
          for(int y=hi;y<n&&y-x+1<=MT;y++){ if(y>hi&&!R[y].empty()) break; if(y>hi&&!(iz[y]&4)&&!(iz[y]&2)) break; if(!(iz[y]&2)) continue; bool g=true; for(int q=x+1;q<y;q++) if(!(iz[q]&4)){g=false;break;} if(!g) continue;
            string s; for(int q=x;q<y;q++) s+=ic[q]+" "; string z=son[y]; bool iye=!z.empty()&&z.back()=='+'; if(iye&&(y==x||!(iz[y-1]&8))) z.pop_back(); s+=z; uint64_t h=he*1000003ULL ^ H(s);
            if(find(gor.begin(),gor.end(),h)!=gor.end()) continue; gor.push_back(h); auto it=SEC.find(h); if(it!=SEC.end()) S[it->second*NA+alan]++; } }
      } } }
  ofstream o(d+"/alan_say.tsv"); for(size_t i=0;i<satir.size();i++){ o<<satir[i]; for(int k=0;k<NA;k++) o<<'\t'<<S[i*NA+k]; o<<'\n'; }
  return 0; }
