// Synthetic normal compression fixture. C++20, no external dependencies.
#include <algorithm>
#include <array>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <stdexcept>
using namespace std;
namespace {
constexpr double g=9.80665;
constexpr int samples=64;
void need(bool valid){if(!valid)throw runtime_error("impact invariant failed");}
struct Frame{const char* name;double m,h;};
constexpr array<Frame,3> frames{{
  {"initial_calves",18.,(16*.47+2*.21)/18},
  {"adult_calves",48.,(40*.92+8*.30)/48},
  {"adult_pelvis",48.,(40*.92+8*.97)/48}
}};
struct V{double x,v,heat;};
struct Spring{
  double m,k,c,v0,w,a,wd;
  Spring(double mass,double stiffness,double z,double velocity)
    :m(mass),k(stiffness),c(2*z*sqrt(m*k)),v0(velocity),
     w(sqrt(k/m)),a(z*w),wd(w*sqrt(1-z*z)){}
  V exact(double t)const{
    double e=v0*exp(-a*t),s=sin(wd*t)/wd;
    return {e*s,e*(cos(wd*t)-a*s),0};
  }
  double force(V p)const{return k*p.x+c*p.v;}
  V rhs(V p)const{return {p.v,-force(p)/m,c*p.v*p.v};}
  V step(V p,double dt)const{
    auto add=[](V b,V f,double h){return V{b.x+h*f.x,b.v+h*f.v,b.heat+h*f.heat};};
    V a1=rhs(p),a2=rhs(add(p,a1,dt/2)),a3=rhs(add(p,a2,dt/2)),a4=rhs(add(p,a3,dt));
    for(V rate:{a1,a2,a2,a3,a3,a4})p=add(p,rate,dt/6);
    return p;
  }
};
template<class Pred>double crossing(double end,Pred before){
  double lo=0.,hi=end;
  for(int i=0;i<64;++i){
    double mid=(lo+hi)/2;
    if(before(mid))lo=mid;else hi=mid;
  }
  return hi;
}
void run(){
  ofstream csv,out;
  csv.exceptions(ios::badbit|ios::failbit);out.exceptions(ios::badbit|ios::failbit);
  csv.open("raw.csv");out.open("summary.json");csv<<setprecision(17);out<<setprecision(17);
  csv<<"case_id,frame,m_kg,h_m,v0_m_s,E0_J,k_N_m,zeta,c_Ns_m,stroke_m,free_peak_m,"
       "end_s,saturated,segment_peak_N,peak_s,index,t_s,x_m,v_m_s,F_N,elastic_J,"
       "kinetic_J,dissipated_J,rk_x_m,rk_v_m_s,rk_heat_J,rk_balance_delta_J,"
       "record,assessment,permit,help\n";
  int id=0,clips=0,permits=0,rows=0;
  double maxbal=0,maxx=0,maxv=0,maxd=0,maxres=0;
  array<int,3> byframe{},byz{};
  for(Frame f:frames)for(double k:{12000.,40000.,120000.})
  for(double z:{.10,.40,.65})for(double L:{.06,.13}){
    ++id;
    double E=f.m*g*(f.h-.2),v0=sqrt(2*E/f.m);
    Spring s(f.m,k,z,v0);
    double tp=acos(z)/s.wd,xp=s.exact(tp).x;
    bool hit=xp>=L;
    clips+=hit;byframe[(id-1)/18]+=hit;byz[((id-1)/2)%3]+=hit;
    double end=hit?crossing(tp,[&](double t){return s.exact(t).x<L;}):tp;
    double peak=crossing(end,[&](double t){
      V p=s.exact(t);return k*p.v-s.c*s.force(p)/f.m>0;
    });
    if(z>=.5)peak=0;
    double F=s.force(s.exact(peak));
    auto prefix=[&](){
      ++rows;
      csv<<id<<','<<f.name<<','<<f.m<<','<<f.h<<','<<v0<<','<<E<<','<<k<<','<<z<<','
         <<s.c<<','<<L<<','<<xp<<','<<end<<','<<hit<<','<<F<<','<<peak<<',';
    };
    // Counterfactual post-event reviews. Physical contact is never restarted.
    auto event=[&](const char* status,const char* assessment,bool ok,bool help){
      prefix();for(int i=0;i<12;++i)csv<<',';
      csv<<status<<','<<assessment<<','<<ok<<','<<help<<'\n';
    };
    event("loss_of_balance","revoke_previous",false,true);
    event("support_requested","await_ack",false,true);
    V r{0,v0,0}; double last=0, sampled=0;
    for(int i=0;i<=samples;++i){
      double t=end*i/samples;
      V p=s.exact(t);
      double U=k*p.x*p.x/2,K=f.m*p.v*p.v/2,D=E-U-K;
      double residual=E-(r.heat+f.m*r.v*r.v/2+k*r.x*r.x/2);
      maxx=max(maxx,abs(p.x-r.x));maxv=max(maxv,abs(p.v-r.v));
      maxbal=max(maxbal,abs(residual));maxd=max(maxd,abs(r.heat-D));
      sampled=max(sampled,s.force(p));
      need(isfinite(residual)&&D>=last-1e-9&&p.x>=0&&p.x<=L+1e-10&&p.v>=-1e-10);
      last=D;
      prefix();
      csv<<i<<','<<t<<','<<p.x<<','<<p.v<<','<<s.force(p)<<','<<U<<','<<K<<','<<D<<','
         <<r.x<<','<<r.v<<','<<r.heat<<','<<residual<<",compression,pending,0,1\n";
      if(i<samples)for(int j=0;j<8;++j)r=s.step(r,end/(8*samples));
      else{
        need(hit?abs(p.x-L)<1e-10:abs(p.v)<1e-10);
        maxres=max(maxres,K);
      }
    }
    need(F>=sampled-1e-7&&F<=sampled*1.001);
    event("compression_end",hit?"stop_model_limit":"await_inspection",false,true);
    for(int branch=0;branch<6;++branch){
      bool ack=branch!=0,inspection=branch>=2,assisted=branch>=3;
      bool current=branch>=4,retest=branch>=5;
      bool allow=ack&&!hit&&inspection&&assisted&&current&&retest;
      const char* state=!ack?"escalate_missing_ack":hit?"hold_end_stop":!inspection?"unknown_integrity":
                        !assisted?"await_assisted_recovery":!current?"stale_scope":
                        !retest?"await_revalidation":"scoped_simulation_only";
      const array names={"review_no_ack","review_unknown","review_supported","review_recovered",
                         "review_reconfigured","review_passed"};
      event(names[branch],state,allow,!allow);
      need(allow==(branch==5&&!hit));permits+=allow;
    }
  }
  need(id==54&&clips>0&&clips<54&&permits==54-clips&&rows==54*74);
  need(maxx<1e-9&&maxv<1e-8&&maxd<1e-6&&maxbal<1e-6);
  out<<"{\n  \"model\":\"impact-v1\",\"physical_confirmation\":false,\"checks\":\"pass\","
     <<"\"cases\":"<<id<<",\"rows\":"<<rows<<",\"samples_per_case\":65,"
     <<"\"saturated\":"<<clips<<",\"saturated_by_frame\":["<<byframe[0]<<','<<byframe[1]<<','<<byframe[2]
     <<"],\"saturated_by_zeta\":["<<byz[0]<<','<<byz[1]<<','<<byz[2]<<"],\n"
     <<"  \"review_branches\":"<<6*id<<",\"scoped_simulation_permits\":"<<permits
     <<",\"max_remaining_kinetic_J\":"<<maxres<<",\"max_abs_balance_error_J\":"<<maxbal
     <<",\"max_abs_rk_heat_error_J\":"<<maxd<<",\"max_abs_rk_x_error_m\":"<<maxx
     <<",\"max_abs_rk_v_error_m_s\":"<<maxv<<"\n}\n";
  csv.close();out.close();
  cout<<"impact-v1 PASS "<<id<<" cases, "<<clips<<" limited\n";
}
}
int main(){
  try{run();return 0;}
  catch(const exception& e){cerr<<e.what()<<'\n';return 1;}
}
