// Derlemdeki sözcük biçimlerini sayar: yuzey_say metin... > yuzey.tsv (biçim<TAB>sayı, en az üç kez geçenler)
#include <cstdio>
#include <string>
#include <unordered_map>
#include <vector>
#include <iostream>
#include <fstream>
using namespace std;
int main(int c,char**v){ unordered_map<string,int> M; M.reserve(4000000);
 for(int i=1;i<c;i++){ ifstream f(v[i],ios::binary); string l; string w;
  auto son=[&](){ if(w.size()>1&&w.size()<48) M[w]++; w.clear(); };
  while(getline(f,l)){ for(size_t k=0;k<l.size();){ unsigned char a=l[k];
    if(a<128){ if(a=='I'){w+="ı";k++;continue;} if((a>='a'&&a<='z')){w+=a;k++;continue;} if(a>='A'&&a<='Z'){w+=char(a+32);k++;continue;} son();k++;continue;}
    if((a==0xC3||a==0xC4||a==0xC5||a==0xC2)&&k+1<l.size()){ unsigned char b=l[k+1]; string p=l.substr(k,2);
      if(p=="İ"){w+="i";k+=2;continue;} if(p=="Ç"){w+="ç";k+=2;continue;} if(p=="Ğ"){w+="ğ";k+=2;continue;} if(p=="Ö"){w+="ö";k+=2;continue;} if(p=="Ş"){w+="ş";k+=2;continue;} if(p=="Ü"){w+="ü";k+=2;continue;} if(p=="Â"){w+="â";k+=2;continue;} if(p=="Î"){w+="î";k+=2;continue;} if(p=="Û"){w+="û";k+=2;continue;}
      if(a==0xC2){son();k+=2;continue;} w+=p;k+=2;continue;}
    son(); k+= a>=0xF0?4: a>=0xE0?3:2; } son(); } }
 for(auto&x:M) if(x.second>=3) printf("%s\t%d\n",x.first.c_str(),x.second); }
