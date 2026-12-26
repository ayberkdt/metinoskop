// Terim tablosundaki öbeklerin son iki sözcüğünü derlemde sayar: önceki sözcük, başın geçtiği biçim, öbeğin önünde ilgi hâli var mı.
// kullanım: ikili_say ciftler.tsv metin... > sayim.tsv   (ciftler.tsv: niteleyen<TAB>baş)
#include <cstdio>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
static void sozler(const string&l, vector<string>&T){ T.clear(); string w; auto son=[&](bool kes){ if(!w.empty()) T.push_back(w); w.clear(); if(kes&&(T.empty()||T.back()!="|")) T.push_back("|"); };
 for(size_t k=0;k<l.size();){ unsigned char a=l[k];
  if(a<128){ if(a=='I'){w+="ı";k++;continue;} if((a>='a'&&a<='z')||(a>='0'&&a<='9')||a=='-'){w+=a;k++;continue;} if(a>='A'&&a<='Z'){w+=char(a+32);k++;continue;} son(a!=' '&&a!='\t'); k++; continue; }
  if(a>=0xC2&&a<=0xC5&&k+1<l.size()){ string p=l.substr(k,2); k+=2; static const unordered_map<string,string> B={{"İ","i"},{"Ç","ç"},{"Ğ","ğ"},{"Ö","ö"},{"Ş","ş"},{"Ü","ü"},{"Â","â"},{"Î","î"},{"Û","û"}}; auto it=B.find(p); if(it!=B.end()) w+=it->second; else if(a==0xC2) son(p!="\xC2\xA0"); else w+=p; continue; }
  son(true); k+= a>=0xF0?4: a>=0xE0?3:2; } son(true); }
int main(int c,char**v){ unordered_map<string,vector<pair<string,string>>> M; { ifstream f(v[1]); string l; while(getline(f,l)){ auto i=l.find('\t'); string a=l.substr(0,i),b=l.substr(i+1); string p=b; // yumuşayan son ses: önek bir harf kısa
   auto bit=[&](const char*s){ string z(s); return b.size()>=z.size()&&b.compare(b.size()-z.size(),z.size(),z)==0; }; if(bit("ç")) p=b.substr(0,b.size()-2); else if(bit("p")||bit("t")||bit("k")) p=b.substr(0,b.size()-1); M[a].push_back({b,p}); } }
 unordered_map<string,int> S; vector<string> T; string l; auto ilgi=[&](const string&w){ static const char*e[]={"ın","in","un","ün"}; if(w.size()<5) return false; for(auto z:e){ string s(z); if(w.compare(w.size()-s.size(),s.size(),s)==0) return true; } return false; };
 for(int i=2;i<c;i++){ ifstream f(v[i],ios::binary); while(getline(f,l)){ sozler(l,T); for(size_t j=0;j+1<T.size();j++){ auto it=M.find(T[j]); if(it==M.end()) continue; const string&x=T[j+1]; for(auto&q:it->second) if(x.compare(0,q.second.size(),q.second)==0&&x.size()<=q.first.size()+14){ bool g=j>0&&ilgi(T[j-1]); S[T[j]+"\t"+q.first+"\t"+x+"\t"+(g?"1":"0")]++; } } } }
 for(auto&x:S) printf("%s\t%d\n",x.first.c_str(),x.second); }
