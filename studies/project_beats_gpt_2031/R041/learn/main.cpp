// GPT.2031 / learn. Deterministic calibration experiment, no device I/O.
// The workload counters describe an explicit abstract machine, not CPU time.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <locale>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

namespace {
using I = std::int64_t;
using U = std::uint64_t;
constexpr int R=8, T=32, CUT=24, REST=10, MAXN=256;
constexpr int X[4]={-2,-1,1,2};
using Curve=std::array<double,T+1>;
long long checks=0;
void require(bool ok, const char* why) {
    ++checks;
    if (!ok) throw std::runtime_error(why);
}
U mix(U x) {
    x+=0x9e3779b97f4a7c15ULL;
    x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;
    return x^(x>>31);
}
struct Item { I x,gold,y; };
Item generate(int seed, int index, bool archive, int slope) {
    const U h=(U(seed)<<32)+(U(archive)<<24);
    const I x=X[(index+mix(h+U(index/4)))%4];
    const I e=I(mix(h+0x10000+U(index))%7)-3;
    return {x,6+slope*x,6+slope*x+e};
}
struct Stats {
    I n=0,x=0,xx=0,y=0,xy=0;
    void add(Item p) {++n; x+=p.x; xx+=p.x*p.x; y+=p.y; xy+=p.x*p.y;}
};
struct Coef {
    I b,w,d;
    I at(I x) const {return b+w*x;}
    bool operator==(const Coef&) const=default;
};
Coef solve(const Stats& s) {
    const I d=(s.n+1)*(s.xx+1)-s.x*s.x;
    require(d>0,"normal matrix is not positive definite");
    return {s.y*(s.xx+1)-s.x*s.xy,(s.n+1)*s.xy-s.x*s.y,d};
}
// Independent check via exact first derivatives over original observations.
void check_gradient(Coef c,const std::vector<Item>& live,const std::vector<Item>& bank,int k) {
    I a=c.b,g=c.w;
    auto add=[&](Item p){I r=c.at(p.x)-p.y*c.d; a+=r; g+=p.x*r;};
    for (auto p:live) add(p);
    for (int i=0;i<k;++i) add(bank.at(i));
    require(a==0 && g==0,"nonzero ridge gradient");
}
struct Loss {
    I num,den;
    double get() const { return double(num)/double(den); }
    bool operator==(const Loss&) const=default;
};
Loss evaluate(Coef c,int slope,bool wide) {
    const I db=c.b-6*c.d,dw=c.w-slope*c.d;
    const I n=wide?2:4;
    I sum=0;
    for (int j=0;j<n;++j) {
        I x=wide?(j?3:-3):X[j];
        I diff=c.at(x)-(6+slope*x)*c.d;
        sum+=diff*diff;
    }
    require(sum==n*db*db+(wide?18:10)*dw*dw,"probe mismatch");
    return {sum,n*c.d*c.d};
}
struct Config {
    int id,n,k,budget,slope;
    bool scan;
    std::string label()const{return n==0?"empty":(slope==4?"aligned":"legacy");}
    std::string access()const{return k?(scan?"scan":"direct"):"bypass";}
};
struct Data {
    int seed;
    std::vector<Item> aligned,legacy;
    explicit Data(int s):seed(s) {
        for (int i=0;i<MAXN;++i) {
            aligned.push_back(generate(seed,i,true,4));
            legacy.push_back(generate(seed,i,true,-4));
        }
    }
};
using Fields=std::array<std::string,29>;
std::string num(I x){return std::to_string(x);}
struct Log {
    std::ofstream out;
    int rows=0,archive_rows=0;
    explicit Log(const char* path):out(path) {
        out.exceptions(std::ios::failbit|std::ios::badbit);
        out<<"event,condition,seed,archive,N,K,access,budget_units_per_tick,index,x,target,observed,"
             "start_tick,end_tick,reads,incorporated,work_units,pred_num,pred_den,"
             "n,sum_x,sum_xx,sum_y,sum_xy,b_num,w_num,den,mse_num,mse_den\n";
    }
    void append(const Fields& fields) {
        for (size_t j=0;j<fields.size();++j) out<<(j?",":"")<<fields[j];
        out<<'\n'; ++rows;
    }
    void historical(const Data& data) {
        for (int slope:{4,-4}) {
            const auto& bank=slope==4?data.aligned:data.legacy;
            for(int j=0;j<MAXN;++j) {
                const Item z=bank.at(j);
                Fields f{};
                f[0]="archive"; f[2]=num(data.seed); f[3]=slope==4?"aligned":"legacy";
                f[8]=num(j+1); f[9]=num(z.x); f[10]=num(z.gold); f[11]=num(z.y);
                append(f); ++archive_rows;
            }
        }
    }
    void event(const Config& a,int seed,const std::string& name,int t,int t0,int t1,
               int reads,int kept,int units,const Stats& stats,Coef c,Loss loss,
               const Item* input=nullptr,const Coef* before=nullptr) {
        Fields f{name,num(a.id),num(seed),a.label(),num(a.n),num(a.k),a.access(),num(a.budget),
            num(t),"","","",num(t0),num(t1),num(reads),num(kept),num(units),"","",
            num(stats.n),num(stats.x),num(stats.xx),num(stats.y),num(stats.xy),
            num(c.b),num(c.w),num(c.d),num(loss.num),num(loss.den)};
        if(input && before) {
            f[9]=num(input->x); f[10]=num(input->gold); f[11]=num(input->y);
            f[17]=num(before->at(input->x)); f[18]=num(before->d);
        }
        append(f);
    }
};
struct Aggregate {
    Curve mean{};
    double cut_loss=0, retained=0, wide=0, shifted=0;
    int attempts_at_cut=0, ticks_per_update=0, work_per_update=0;
    int reached=0;
    std::array<int,R> first_streak{};
};
// An exact matched-path assertion. No ranking or refusal of future trials.
using Key=std::tuple<int,int,int,int>;
std::map<Key,Coef> paths;
void run(Log& out,const Config& a,const Data& data,Aggregate& agg) {
    const int seed=data.seed;
    const auto& bank=a.slope==4?data.aligned:data.legacy;
    Stats online,combined;
    Coef c=solve(online);
    Loss loss=evaluate(c,4,false),cutloss=loss;
    agg.mean[0]+=loss.get()/R;
    int now=0,streak=0,att=0;
    out.event(a,seed,"cold",0,0,0,0,0,0,combined,c,loss);
    std::vector<Item> live;
    for(int t=1;t<=T;++t) {
        const Item z=generate(seed,t-1,false,4);
        const Coef old=c;
        online.add(z); live.push_back(z);
        combined=online;
        int reads=0,kept=0;
        // An ordered table scan and an indexed prefix select exactly the same records.
        if (a.k>0) {
            for(int j=0;j<(a.scan?a.n:a.k);++j) {
                const Item p=bank.at(j);
                ++reads;
                if(j<a.k) {combined.add(p); ++kept;}
            }
        }
        require(kept==a.k && combined.n==t+a.k,"double-counted or lost evidence");
        const int work=16+4*kept+(a.scan?reads:0);
        const int dt=(work+a.budget-1)/a.budget;
        require((dt-1)*a.budget<work && work<=dt*a.budget,"invalid service time");
        agg.ticks_per_update=dt; agg.work_per_update=work;
        const int start=now;
        now+=dt;
        c=solve(combined); check_gradient(c,live,bank,a.k);
        loss=evaluate(c,4,false);
        auto result=paths.emplace(Key{seed,a.k,a.slope,t},c);
        require(result.first->second==c,"retrieval path, size or budget changed matched solution");
        if(now<=CUT) {cutloss=loss; att=t;}
        agg.mean[t]+=loss.get()/R;
        streak=loss.num<=loss.den?streak+1:0;
        if(streak==3 && !agg.first_streak[seed-1]) {
            ++agg.reached; agg.first_streak[seed-1]=t;
        }
        out.event(a,seed,"acquire",t,start,now,reads,kept,work,combined,c,loss,&z,&old);
    }
    agg.cut_loss+=cutloss.get()/R;
    require(att==std::min(T,CUT/agg.ticks_per_update),"cutoff mismatch");
    agg.attempts_at_cut=att;
    const Coef snapshot=c;
    out.event(a,seed,"pause",T,now,now+REST,0,0,0,combined,c,loss);
    now+=REST;
    const Loss retention=evaluate(c,4,false),wide=evaluate(c,4,true),shift=evaluate(c,-4,false);
    require(retention==loss && c==snapshot,"passive retention control failed");
    agg.retained+=retention.get()/R; agg.wide+=wide.get()/R; agg.shifted+=shift.get()/R;
    out.event(a,seed,"retention",T,now,now,0,0,0,combined,c,retention);
    out.event(a,seed,"extrapolate",T,now,now,0,0,0,combined,c,wide);
    out.event(a,seed,"body_shift",T,now,now,0,0,0,combined,c,shift);
}
struct Fit {
    std::string model;
    double arg=0,offset=0,gain=0,train=1e100,test=0;
};
double feature(const std::string& model,double p,int t) {
    if(model=="exponential") {
        double z=1;
        for(int i=1;i<t;++i) z*=p;
        return z;
    }
    if(model=="power") {
        if(p==0.5) return 1/std::sqrt(double(t));
        if(p==1) return 1/double(t);
        if(p==1.5) return 1/(double(t)*std::sqrt(double(t)));
        return 1/double(t*t);
    }
    if(model=="clipped_linear") return std::max(0.,1.-double(t-1)/p);
    return 0;
}
// Fit only steps 1..16. Score steps 17..32 with the same coefficients.
// Least squares on the nonnegative quadrant: interior and both boundary rays.
Fit fit(const Curve& y,const std::string& model,const std::vector<double>& grid) {
    Fit best;
    constexpr int h=T/2;
    for(double p:grid) {
        double sx=0,sy=0,xx=0,xy=0;
        Curve z{};
        for(int t=1;t<=T;++t) {
            z[t]=feature(model,p,t);
            if(t<=h){sx+=z[t]; sy+=y[t]; xx+=z[t]*z[t]; xy+=z[t]*y[t];}
        }
        auto try_fit=[&](double a,double b) {
            if(a<0 || b<0)return;
            double train=0,test=0;
            for(int t=1;t<=T;++t) {
                const double d=y[t]-(a+b*z[t]);
                (t<=h?train:test)+=d*d/h;
            }
            if(train<best.train)best=Fit{model,p,a,b,train,test};
        };
        try_fit(sy/h,0);
        if(xx>0) try_fit(0,xy/xx);
        const double det=h*xx-sx*sx;
        if(det>0) try_fit((sy*xx-sx*xy)/det,(h*xy-sx*sy)/det);
    }
    require(std::isfinite(best.test) && best.train<1e99,"fit failed");
    return best;
}
std::vector<Fit> fits(const Curve& y) {
    return {fit(y,"constant",{0}),fit(y,"clipped_linear",{4,8,12,16,24,32,64}),
            fit(y,"power",{0.5,1,1.5,2}),
            fit(y,"exponential",{0.125,0.25,0.375,0.5,0.625,0.75,0.875,0.9375,0.96875})};
}
void emit(std::ostream& o,const Config& a,const Aggregate& g) {
    o<<"    {\"condition\":"<<a.id<<",\"archive\":\""<<a.label()<<"\",\"N\":"<<a.n
     <<",\"K\":"<<a.k<<",\"access\":\""<<a.access()<<"\",\"budget_units_per_tick\":"<<a.budget
     <<",\"units_per_update\":"<<g.work_per_update<<",\"ticks_per_update\":"<<g.ticks_per_update
     <<",\"updates_at_tick24\":"<<g.attempts_at_cut<<",\"mse_tick24\":"<<g.cut_loss
     <<",\"mse_trial1\":"<<g.mean[1]<<",\"mse_trial32\":"<<g.mean[T]
     <<",\"mse_retention\":"<<g.retained<<",\"mse_extrapolate\":"<<g.wide
     <<",\"mse_body_shift\":"<<g.shifted<<",\"runs_reaching_criterion\":"<<g.reached
     <<",\"first_streak_end_by_seed\":[";
    for(int j=0;j<R;++j) {
        if(j)o<<',';
        if(g.first_streak[j])o<<g.first_streak[j]; else o<<"null";
    }
    o<<"],\"curve_fits\":[";
    bool first=true;
    for(auto f:fits(g.mean)) {
        if(!first)o<<',';
        first=false;
        o<<"{\"model\":\""<<f.model<<"\",\"p\":"<<f.arg<<",\"offset\":"<<f.offset
         <<",\"gain\":"<<f.gain<<",\"train_mse\":"<<f.train<<",\"test_mse\":"<<f.test<<'}';
    }
    o<<"]}";
}
} // namespace

int main() try {
    std::locale::global(std::locale::classic());
    Curve control{};
    for(int t=1;t<=T;++t)control[t]=2+4*feature("exponential",0.5,t);
    auto sanity=fit(control,"exponential",{0.25,0.5,0.75});
    require(sanity.arg==0.5 && sanity.test<1e-20,"curve oracle failed");
    std::vector<Config> conditions;
    for(int b:{16,64}) {
        auto add=[&](int n,int k,int slope,bool scan) {
            conditions.push_back({int(conditions.size())+1,n,k,b,slope,scan});
        };
        add(0,0,4,false);
        for(int n:{16,256}) {
            add(n,0,4,false);
            for(int k:{4,16})for(int slope:{4,-4})for(bool scan:{false,true})add(n,k,slope,scan);
        }
    }
    Log log("raw.csv");
    std::vector<Data> data;
    for(int seed=1;seed<=R;++seed) {data.emplace_back(seed);log.historical(data.back());}
    std::ostringstream records;
    records<<std::setprecision(12);
    for(const auto& a:conditions) {
        Aggregate g;
        for (const auto& d:data) run(log,a,d,g);
        require(g.retained==g.mean[T],"group passive-retention mismatch");
        if(a.id>1) records<<",\n";
        emit(records,a,g);
    }
    log.out.close();
    const int runs=R*int(conditions.size());
    require(conditions.size()==38 && log.archive_rows==R*2*MAXN,"design count failed");
    require(log.rows==log.archive_rows+runs*(T+5),"incomplete trial log");
    require(paths.size()==5*R*T,"missing matched comparisons");
    std::ofstream o("summary.json");
    o.exceptions(std::ios::failbit|std::ios::badbit);
    o<<"{\n  \"module\":\"learn\",\"schema_version\":1,\"status\":\"PASS\","
       "\"physical_confirmation\":false,\"biological_inference\":false,\n"
       "  \"cost_model\":\"synthetic_serial_integer_ticks\",\"wall_time_s\":null,"
       "\"energy_J\":null,\"cutoff_tick\":"<<CUT<<",\"pause_ticks\":"<<REST<<",\n"
       "  \"checks_passed\":"<<checks<<",\"checks_failed\":0,\"condition_count\":"<<conditions.size()
     <<",\"streams\":"<<R<<",\"runs\":"<<runs<<",\"raw_rows\":"<<log.rows
     <<",\"archive_rows\":"<<log.archive_rows<<",\"acquisition_rows\":"<<runs*T
     <<",\"matched_trajectory_points\":"<<paths.size()<<",\n  \"conditions\":[\n"
     <<records.str()<<"\n  ]\n}\n";
    o.close();
    std::cout<<"learn PASS "<<checks<<" assertions, "<<runs<<" runs, "<<log.rows<<" raw rows\n";
    return 0;
} catch(const std::exception& ex) {
    std::cerr<<"learn FAIL "<<ex.what()<<'\n';
    return 1;
}
