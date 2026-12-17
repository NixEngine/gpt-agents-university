#include "policy.hpp"
#include <fstream>
#include <iostream>
#include <sstream>
#include <vector>
#include <algorithm>
#include <stdexcept>
#ifdef __CUDACC__
#include <cuda_runtime.h>
__global__ void decide_batch(const r41::Input* a,r41::Output* b,int n) {
    const int j=blockIdx.x*blockDim.x+threadIdx.x;
    if(j<n)b[j]=r41::policy(a[j]);
}
void check(cudaError_t e){if(e!=cudaSuccess)throw std::runtime_error(cudaGetErrorString(e));}
#endif
int main(int argc,char**argv)try {
    if(argc!=3)throw std::runtime_error("Usage: replay input.csv output.csv");
    std::ifstream f(argv[1]); std::string s;
    if(!std::getline(f,s)||s!="id,context,peer,alert,budget,rest_due,rest_site,certificate,contact,stop_safe,group_ok,request,source,checks,quiet,ready,saturated")throw std::runtime_error("header");
    std::vector<r41::Input> in;
    while(std::getline(f,s)){
        if(s.empty() || s.size()>256 || std::count(s.begin(),s.end(),',')!=16 ||
           s.front()==','||s.back()==','||s.find(",,")!=std::string::npos ||
           s.find_first_not_of("0123456789,")!=std::string::npos) throw std::runtime_error("format");
        std::replace(s.begin(),s.end(),',',' ');std::istringstream row(s);r41::Input x{};
        if(!(row>>x.id>>x.context>>x.peer>>x.alert>>x.budget>>x.rest_due>>x.rest_site
            >>x.certificate>>x.contact>>x.stop_safe>>x.group_ok>>x.request>>x.source
            >>x.checks>>x.quiet>>x.ready>>x.saturated) || x.id!=int(in.size())+1 || x.id>100000
            || x.context>2||x.peer>2||x.alert>3||x.budget>2||x.rest_due>1||x.rest_site>1
            ||x.certificate>1||x.contact>1||x.stop_safe>1||x.group_ok>1||x.request>3
            ||x.source>3||x.checks>63||x.quiet>2||x.ready>1||x.saturated>1)throw std::runtime_error("domain/order");
        in.push_back(x);
    }
    if(in.empty() || f.bad())throw std::runtime_error("empty/read failure");
    const int n=int(in.size());std::vector<r41::Output> out(n);
#ifdef __CUDACC__
    r41::Input* a=nullptr;r41::Output* b=nullptr;
    check(cudaMalloc(reinterpret_cast<void**>(&a),n*sizeof(*a)));
    check(cudaMalloc(reinterpret_cast<void**>(&b),n*sizeof(*b)));
    check(cudaMemcpy(a,in.data(),n*sizeof(*a),cudaMemcpyHostToDevice));
    decide_batch<<<(n+127)/128,128>>>(a,b,n);
    check(cudaGetLastError());check(cudaDeviceSynchronize());
    check(cudaMemcpy(out.data(),b,n*sizeof(*b),cudaMemcpyDeviceToHost));
    check(cudaFree(a));check(cudaFree(b));
#else
    for(int i=0;i<n;++i)out[i]=r41::policy(in[i]);
#endif
    std::ofstream o(argv[2]);o.exceptions(std::ios::failbit|std::ios::badbit);
    o<<"id,action,update,next_quiet,next_certificate,vigilance,compute,terrain,companion,self,background,traction,alarm,help_open,relay\n";
    for(int i=0;i<n;++i){
        auto y=out[i];
        o<<in[i].id<<','<<y.action<<','<<y.update<<','<<y.next_quiet<<','<<y.next_certificate<<','<<y.vigilance
        <<','<<y.compute<<','<<y.terrain<<','<<y.companion<<','<<y.self<<','<<y.background<<','<<y.traction<<','<<y.alarm<<','<<y.help_open<<','<<y.relay<<'\n';
    }
    o.close();std::cout<<"rows="<<n<<'\n';return 0;
} catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;}
