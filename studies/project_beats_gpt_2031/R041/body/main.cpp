// GPT.2031 | Sagittal balance calibration. Synthetic replay only.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <locale>
#include <stdexcept>
#include <string>
using namespace std;

namespace {
constexpr double g=9.80665, horizon=.20, rail=.145, tolerance=.020, vmax=.30;
constexpr int blocks=8, count=8, nseed=3;
constexpr array priors={.21,.26,.31};
constexpr array schedules={"fixed_adult","gradual","abrupt"};
constexpr array phases={"pre","learn","post"};
constexpr array stages={"acquire","acquire","acquire","acquire","adult","adult","swap","retain"};
constexpr double oracle_budget=1e-9;
constexpr int trials=3*3*nseed*blocks*3*count;
void check(bool b,const char* msg){ if(!b) throw runtime_error(msg); }
struct Frame {
  int step; bool moved;
  bool operator==(const Frame&) const=default;
  double scale() const{return step/4.;}
  double chassis_mass() const{return 16+24*scale();}
  double pack_mass() const{return 2+6*scale();}
  double mass() const{return chassis_mass()+pack_mass();}
  double trunk_z() const{return .47+.45*scale();}
  double pack_z() const{return moved?.97:.21+.09*scale();}
  double pack_x() const{return moved?-.21:0.;}
  double height() const{return (trunk_z()*chassis_mass()+pack_z()*pack_mass())/mass();}
  double offset() const{return pack_x()*pack_mass()/mass();}
};
Frame body(int schedule, int b){
  return {schedule==0?4:(schedule==1?min(b,4):(b<2?0:4)),b>=6};
}
struct Model { double bias, gain; int revision; };
struct Evidence {
  Frame frame{-1,false}; int revision=-1, passed=0;
  bool covers(Frame f,const Model &m)const{
    return f==frame && m.revision==revision && passed==count;
  }
};
struct Point { double x,v; };
Point advance(Point s,double u,double a){
  // Independent numerical integration of x'=v, v'=a*(x-u), without exp/cosh.
  constexpr int n=96;
  constexpr double dt=horizon/n;
  auto deriv=[&](Point p){return Point{p.v,a*(p.x-u)};};
  auto add=[](Point p,Point k,double w){return Point{p.x+w*k.x,p.v+w*k.v};};
  for(int i=0;i<n;++i){
    Point k1=deriv(s), k2=deriv(add(s,k1,.5*dt));
    Point k3=deriv(add(s,k2,.5*dt)), k4=deriv(add(s,k3,dt));
    s.x+=dt*(k1.x+2*k2.x+2*k3.x+k4.x)/6;
    s.v+=dt*(k1.v+2*k2.v+2*k3.v+k4.v)/6;
  }
  return s;
}
Point probes(int p,int k){
  // Cartesian product. Train and check velocities do not overlap.
  double q=(k%2?1.:-1.)*(p==1?.022:.020);
  double speed=p==1?(k<4?.18:.30):(k<4?.11:.285);
  return {q,k%4<2?speed:-speed};
}
double noise(uint32_t &state){
  state=state*1664525u+1013904223u;
  return .003*(2.*(state>>8)/16777215.-1.);
}
struct Stats {
  int total=0, failed=0, clipped=0, inherited=0;
  double peak=0.,sum=0.,budget=0.;
  void add(double e,bool ok,bool sat,bool carry,double energy){
    ++total; failed+=!ok; clipped+=sat; inherited+=carry;
    peak=max(peak,abs(e)); sum+=abs(e); budget+=energy;
  }
  void write(ostream& out)const{
    check(total>0,"empty cohort");
    out<<"{\"n\":"<<total<<",\"outside_envelope\":"<<failed
       <<",\"rail_clips\":"<<clipped<<",\"covered_on_entry\":"<<inherited
       <<",\"mean_abs_error_m\":"<<sum/total<<",\"peak_abs_error_m\":"<<peak
       <<",\"mean_conditional_drop_J\":"<<budget/total<<'}';
  }
};
struct Result {
  Stats all,early,adult,swap_before,swap_after,swap_retained;
  int prior_permits=0, invalidated=0, reearned=0, stable=0;
};
void run(){
  ofstream raw,summary;
  raw.exceptions(ios::badbit|ios::failbit); summary.exceptions(ios::badbit|ios::failbit);
  raw.open("raw.csv"); summary.open("summary.json");
  raw<<setprecision(17);summary<<setprecision(17);
  raw<<"trial,schedule,initial_gain_s,seed,block,stage,step,pack,frame_revision,phase,k,"
        "mass_kg,h_m,d_m,conditional_drop_J,q_m,v_m_s,rev_in,bias_in_m,gain_in_s,"
        "permit_before,command_m,applied_m,rail_clipped,xT_rk_m,vT_rk_m_s,"
        "error_m,error_rk_m,oracle_delta_m,pass,teacher_noise_m,teacher_m,"
        "rev_out,bias_out_m,gain_out_s,covered_count,permit_after\n";
  array<Result,3> results{};
  int id=0;
  double maxdiff=0.;
  for(int j=0;j<3;++j){
    auto &res=results[j];
    for(double init:priors)for(int seed=1;seed<=nseed;++seed){
      uint32_t rng=static_cast<uint32_t>(seed);
      Model model{0.,init,0}; Evidence ev;
      Frame previous{-1,false};int generation=0;
      for(int b=0;b<blocks;++b){
        Frame f=body(j,b);
        bool changed=(f!=previous);
        bool permit_old=ev.covers(previous,model);
        check(b>0 || !permit_old,"uninitialized permit");
        if(changed){++generation;ev=Evidence{};}
        if(b==6){
          check(changed && previous.step==4 && !previous.moved && f.moved,"bad battery swap");
          res.prior_permits+=permit_old;
          res.invalidated+=permit_old && !ev.covers(f,model);
        }
        if(changed)check(!ev.covers(f,model),"permit survived a frame change");
        previous=f;
        double h=f.height(),d=f.offset(),omega=sqrt(g/h);
        double energy=f.mass()*g*(h-.20);
        check(energy>0. && h>0.,"invalid geometry");
        for(int p=0;p<3;++p){
          int passes=0;
          for(int k=0;k<count;++k){
            Point trial=probes(p,k);
            double q=trial.x,v=trial.v;
            Model old=model;
            bool licensed=ev.covers(f,old);
            if(p==1) licensed=false; // learning dither is outside the validation box
            double u=q+old.bias+v*old.gain, applied=clamp(u,-rail,rail);
            bool clipped=applied!=u;
            double c=q+d+v/omega;
            double err=(c-applied)*exp(omega*horizon);
            Point actual=advance({q+d,v},applied,g/h);
            double numeric=actual.x+actual.v/omega-applied;
            double delta=abs(err-numeric);
            maxdiff=max(maxdiff,delta);
            check(isfinite(delta)&&delta<=oracle_budget,"analytic vs RK4 mismatch");
            bool ok=!clipped && abs(err)<=tolerance;
            check(ok==(!clipped&&abs(numeric)<=tolerance),"decision mismatch");
            check(!licensed || ok,"a valid permit failed its own probe");
            passes+=ok;
            double perturb=0, teacher=0;
            if(p==1){
              perturb=noise(rng);teacher=c+perturb;
              double z=v/vmax, innovation=(teacher-u)*.52/(1+z*z);
              model.bias+=innovation;
              model.gain+=innovation*z/vmax;
              ++model.revision;
              check(!ev.covers(f,model),"stale controller permit");
              ev=Evidence{};
            }else if(k==count-1)ev=Evidence{f,model.revision,passes};
            bool next=ev.covers(f,model);
            if(b==6&&p==0)check(!licensed,"swap borrowed competence");
            res.all.add(err,ok,clipped,licensed,energy);
            if(b<4)res.early.add(err,ok,clipped,licensed,energy);
            if(b==5&&p==2)res.adult.add(err,ok,clipped,licensed,energy);
            if(b==6&&p==0)res.swap_before.add(err,ok,clipped,licensed,energy);
            if(b==6&&p==2)res.swap_after.add(err,ok,clipped,licensed,energy);
            if(b==7&&p==0)res.swap_retained.add(err,ok,clipped,licensed,energy);
            raw<<++id<<','<<schedules[j]<<','<<init<<','<<seed<<','<<b<<','<<stages[b]
               <<','<<f.step<<','<<(f.moved?"pelvis":"calves")<<','<<generation<<','
               <<phases[p]<<','<<k<<','<<f.mass()<<','<<h<<','<<d<<','<<energy<<','
               <<q<<','<<v<<','<<old.revision<<','<<old.bias<<','<<old.gain<<','<<licensed
               <<','<<u<<','<<applied<<','<<clipped<<','<<actual.x<<','<<actual.v
               <<','<<err<<','<<numeric<<','<<delta<<','<<ok<<',';
            if(p==1)raw<<perturb<<','<<teacher;
            else raw<<','; // unavailable teacher, not numeric zero
            raw<<','<<model.revision<<','<<model.bias<<','<<model.gain<<',';
            if(p!=1)raw<<passes;
            raw<<','<<next<<'\n';
          }
          if(b==6&&p==2)res.reearned+=ev.covers(f,model);
          if(b==7&&p==2)res.stable+=ev.covers(f,model);
        }
      }
      check(model.revision==count*blocks,"learning budget differs");
    }
    check(res.prior_permits==res.invalidated && res.invalidated>0,"swap reset fixture");
    check(res.swap_before.failed>0 && res.swap_before.inherited==0,"undetected transfer shift");
    check(res.swap_after.failed<res.swap_before.failed && res.stable>0,"no relearning in fixture");
    check(res.swap_retained.failed==res.swap_after.failed,"frozen replay mismatch");
    check(res.swap_retained.inherited==res.reearned*count,"evidence carry mismatch");
  }
  check(id==trials,"lost attempts");
  summary<<"{\n  \"model\":\"body-v1\", \"physical_confirmation\":false, "
         <<"\"trial_count\":"<<id<<", \"max_oracle_delta_m\":"<<maxdiff
         <<", \"oracle_budget_m\":"<<oracle_budget<<", \"checks\":\"pass\",\n"
         <<"  \"schedules\":{\n";
  for(int j=0;j<3;++j){
    const auto&r=results[j];
    summary<<"    \""<<schedules[j]<<"\":{\"all\":"; r.all.write(summary);
    summary<<",\"acquire_all\":";r.early.write(summary);
    summary<<",\"adult_post\":";r.adult.write(summary);
    summary<<",\"swap_pre\":";r.swap_before.write(summary);
    summary<<",\"swap_post\":";r.swap_after.write(summary);
    summary<<",\"swap_pre_replay\":";r.swap_retained.write(summary);
    summary<<",\"paired_runs\":"<<3*nseed<<",\"permits_before_swap\":"<<r.prior_permits
           <<",\"invalidated_on_swap\":"<<r.invalidated<<",\"reearned_after_swap\":"<<r.reearned
           <<",\"after_second_calibration\":"<<r.stable<<"}"<<(j==2?"\n":",\n");
  }
  summary<<"  }\n}\n";raw.close();summary.close();
  cout<<"body-v1 PASS "<<id<<" attempts, max oracle delta "<<maxdiff<<" m\n";
}
} // namespace
int main(){
  try{locale::global(locale::classic());run();return 0;}
  catch(const exception& e){cerr<<"body-v1 FAIL "<<e.what()<<'\n';return 1;}
}
