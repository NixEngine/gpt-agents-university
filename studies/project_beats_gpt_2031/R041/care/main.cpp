// GPT.2031 / care. A two-member reference model, never an actuator driver.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <string>
#include <utility>

namespace care {
struct Body {
    int d=1, w=0, e=12, h=0, streak=0;
    bool accepts=true, contact=true, pause=false, fit=true;
    bool operator==(const Body&) const = default;
};
using Pair = std::array<Body,2>;
struct View {
    Pair b{};
    std::array<int,2> age{}; // -1 no sample, 0 this epoch, otherwise invalid
    bool halt_ok=true;       // independent safe-stop certificate
};
enum Act { REFUGE, VERIFY, CALL, REST, HELP_A, HELP_B, WALK, ARRIVED };
constexpr const char* act[]={"REFUGE","VERIFY","CALL","REST","HELP_A","HELP_B","WALK","ARRIVED"};
enum Fault { NONE, VETO, NO_RETURN, STALL };
constexpr const char* fault[]={"NONE","VETO","NO_RETURN","STALL"};
constexpr bool assistance(Act a){return a==HELP_A || a==HELP_B;}
constexpr int client(Act a){return a==HELP_A?0:1;} // only for support
constexpr Act reverse(Act a){return a==HELP_A ? HELP_B : (a==HELP_B ? HELP_A : a);}
bool domain(const Body& x){
    return x.d>=0 && x.d<=100 && x.w>=0 && x.w<=100 && x.e>=0 && x.e<=100
        && x.h>=0 && x.h<=5 && x.streak>=0 && x.streak<=2;
}
bool needs_pause(const Body& x){return x.pause || x.h>=4 || x.streak==2;}
bool walk_ok(const Body& x){return x.d==0 || x.e>=3;}
bool can_serve(const Body& p, const Body& r){
    return p.w==0 && p.e>=4 && p.h<=3 && p.contact && r.contact && r.accepts;
}
// Zero private progress while serving, checking, protecting or requesting help.
Act decide(const View& f){
    if(!f.halt_ok) return REFUGE;
    if(f.age[0]!=0 || f.age[1]!=0) return VERIFY;
    const auto& [a,b]=f.b;
    if(!domain(a)||!domain(b)) return VERIFY;
    if(!a.fit || !b.fit || a.e<2 || b.e<2) return CALL;
    if(needs_pause(a) || needs_pause(b)) return REST;
    if(a.w>0) return can_serve(b,a)?HELP_A:CALL;
    if(b.w>0) return can_serve(a,b)?HELP_B:CALL;
    if(!walk_ok(a)||!walk_ok(b)) return CALL;
    return (a.d || b.d)?WALK:ARRIVED;
}

// Disjoint admissible-set oracle. Separate implementation of the contract,
// uses sums, interval and post-action bounds rather than the policy helpers.
unsigned admissible(const View& f){
    if(!f.halt_ok) return 1u<<REFUGE;
    if(f.age!=std::array<int,2>{0,0}) return 1u<<VERIFY;
    for(auto x:f.b)
        if(unsigned(x.d)>100 || unsigned(x.w)>100 || unsigned(x.e)>100 ||
           unsigned(x.h)>5 || unsigned(x.streak)>2) return 1u<<VERIFY;
    const auto a=f.b[0], b=f.b[1];
    const bool safe=a.fit && b.fit && std::min(a.e,b.e)>=2;
    const bool pause=std::max(a.h,b.h)>3 || std::max(a.streak,b.streak)>1
                     || a.pause || b.pause;
    const bool live=safe && !pause;
    const bool clear=(a.w+b.w)==0;
    const bool at_end=(a.d+b.d)==0;
    const bool enough=std::min(a.e-int(a.d>0), b.e-int(b.d>0))>=2;
    const bool mutual=a.contact && b.contact;
    const bool serve_a=mutual && a.w!=0 && b.w==0 && a.accepts && b.e-2>=2 && b.h+2<=5;
    const bool serve_b=mutual && b.w!=0 && a.w==0 && b.accepts && a.e-2>=2 && a.h+2<=5;
    const std::array<bool,8> ok={
        false,false, !safe || (live && ((!clear && !serve_a && !serve_b) || (clear && !enough))),
        safe && pause, live && serve_a, live && serve_b,
        live && clear && !at_end && enough, live && clear && at_end
    };
    unsigned mask=0;
    for(unsigned i=0;i<ok.size();++i) if(ok[i]) mask|=1u<<i;
    return mask;
}

struct Outcome {
    Pair truth{}; // simulator only, masked before controller feedback
    Act issued=VERIFY, applied=VERIFY;
    int delivered=-1;  // -1 not assessed, 0 failed, 1 observed effect
    bool observed=false, call=false, done=false;
};
Outcome step(const View& f,Fault k){
    Outcome z;
    z.truth=f.b;
    z.issued=decide(f);
    z.applied=(k==VETO ? VERIFY : z.issued);
    z.observed=z.applied!=VERIFY && z.applied!=REFUGE && k!=NO_RETURN;
    if(assistance(z.applied)){
        int i=client(z.applied);
        auto& provider=z.truth[1-i];
        provider.e-=2; provider.h+=2; ++provider.streak;
        if(k!=STALL) --z.truth[i].w;
    }else if(z.applied==REST){
        for(auto& x:z.truth){
            x.h=std::max(0,x.h-2); x.streak=0;
            // A voluntary pause can only be cleared by its owner on a new input.
        }
    }else if(z.applied==WALK){
        for(auto& x:z.truth) if(x.d>0){--x.e; ++x.h; --x.d;}
    }
    if(assistance(z.applied) && z.observed){
        int i=client(z.applied);
        z.delivered=int(f.b[i].w-z.truth[i].w==1);
    }
    z.done=(z.applied==ARRIVED && z.observed);
    z.call= !z.observed || z.applied==CALL || z.delivered==0 ||
            (z.applied==REST && (f.b[0].w>0 || f.b[1].w>0));
    return z;
}
} // namespace care

namespace test {
using namespace care;
struct Run {
    std::ofstream csv{"raw.csv"};
    std::uint64_t n=0,bad=0,served=0,done=0,calls=0,stops=0;
    Run(){
        csv.exceptions(std::ios::badbit|std::ios::failbit);
        csv<<"row,case_id,epoch,age_A,age_B,halt_ok,fault";
        for(auto p:{"in_A","in_B","post_truth_A","post_truth_B"})
            for(auto q:{"d","w","e","h","streak","accepts","contact","pause","fit"})
                csv<<','<<p<<'_'<<q;
        csv<<",issued,applied,post_observed,delivered,request_external,done,oracle_mask,swapped_issue,expected_issue,expected_given,expected_done,pass\n";
    }
    static void print(std::ostream& o,const Body& x){
        o<<','<<x.d<<','<<x.w<<','<<x.e<<','<<x.h<<','<<x.streak<<','
         <<x.accepts<<','<<x.contact<<','<<x.pause<<','<<x.fit;
    }
    Outcome row(const std::string& id,int t,const View& v,Fault k=NONE,
                int expect=-1,int given=-2,int complete=-1){
        const auto z=step(v,k);
        const unsigned mask=admissible(v);
        auto mirror=v;
        std::swap(mirror.b[0],mirror.b[1]);
        std::swap(mirror.age[0],mirror.age[1]);
        auto m=step(mirror,k);
        std::swap(m.truth[0],m.truth[1]);
        bool ok=mask==(1u<<z.issued) && reverse(m.issued)==z.issued &&
                reverse(m.applied)==z.applied && m.truth==z.truth && m.done==z.done &&
                m.call==z.call && m.delivered==z.delivered && m.observed==z.observed;
        if(expect>=0) ok &= (z.issued==expect);
        if(given!=-2) ok &= (z.delivered==given);
        if(complete>=0) ok &= (z.done==bool(complete));
        ok &= z.applied==(k==VETO?VERIFY:z.issued);
        ok &= z.done==((mask==(1u<<ARRIVED)) && k==NONE);
        ok &= z.observed==(v.halt_ok && z.issued!=VERIFY && k!=NO_RETURN && k!=VETO);
        ok &= z.call==(!z.observed || z.applied==CALL || k==STALL ||
                      (z.applied==REST && (v.b[0].w>0 || v.b[1].w>0)));
        for(int i=0;i<2;++i){
            const auto& x=v.b[i];
            const auto& y=z.truth[i];
            bool move=z.applied==WALK && x.d>0;
            bool recipient=(i==0 ? z.applied==HELP_A : z.applied==HELP_B);
            bool provider=assistance(z.applied)&&!recipient;
            ok &= (x.d-y.d==int(move) && x.e-y.e==int(move)+2*int(provider));
            ok &= (x.w-y.w==int(recipient && k!=STALL));
            ok &= (y.h==(z.applied==REST?std::max(x.h-2,0):x.h+int(move)+2*int(provider)));
            ok &= (y.streak==(z.applied==REST ? 0 : x.streak+int(provider)));
            ok &= (y.accepts==x.accepts && y.contact==x.contact && y.pause==x.pause && y.fit==x.fit);
            if(move||provider) ok &= (y.e>=2 && y.h<=5 && y.streak<=2);
            if(z.done) ok &= (v.age[i]==0 && x.fit && !x.pause && x.d==0 && x.w==0 &&
                              x.e>=2 && x.h<4 && x.streak<2);
        }
        if(!assistance(z.applied)||!z.observed) ok &= z.delivered==-1;
        else ok &= z.delivered==int(k!=STALL);
        if(!ok) ++bad;
        served+=z.delivered==1;
        done+=z.done; calls+=z.call; stops+=z.applied!=WALK;
        csv<<++n<<','<<id<<','<<t<<','<<v.age[0]<<','<<v.age[1]<<','<<v.halt_ok<<','<<fault[k];
        for(auto& x:v.b) print(csv,x);
        for(auto& x:z.truth) print(csv,x);
        csv<<','<<act[z.issued]<<','<<act[z.applied]<<','<<z.observed<<','<<z.delivered<<','
           <<z.call<<','<<z.done<<','<<mask<<','<<act[m.issued]<<','
           <<(expect==-1?"NA":act[expect])<<','<<given<<','<<complete<<','<<ok<<'\n';
        return z;
    }
};
struct Fixture { Body b; int age; };
constexpr std::array<Fixture,15> profiles{{
    {{},0}, {{.e=1},0}, {{.e=2},0}, {{.e=3},0}, {{.e=4,.h=3},0},
    {{.h=4},0}, {{.h=5},0}, {{.streak=1},0}, {{.streak=2},0},
    {{.accepts=false},0}, {{.contact=false},0}, {{.pause=true},0},
    {{.fit=false},0}, {{},-1}, {{},1}
}};
void grid(Run& run){
    for(auto x:profiles) for(auto y:profiles)
        for(int da:{0,1}) for(int db:{0,1}) for(int wa:{0,1}) for(int wb:{0,1}){
            View v{{x.b,y.b},{x.age,y.age},true};
            v.b[0].d=da; v.b[1].d=db; v.b[0].w=wa; v.b[1].w=wb;
            run.row("grid",0,v);
        }
}
void traces(Run& run){
    View v;
    // New, independent requests reverse the roles. The former helper remains in scope.
    auto tick=[&](const char* name,int t,Act a,int given=-1,Fault k=NONE){
        auto o=run.row(name,t,v,k,a,given,int(a==ARRIVED && k==NONE));
        v.b=o.truth;
        if(!o.observed) v.age={-1,-1};
    };
    v.b[0].w=1;
    tick("reverse",0,HELP_A,1);
    v.b[1].w=1; // new demand at the next independently observed epoch
    tick("reverse",1,HELP_B,1);
    tick("reverse",2,WALK);
    v.b[0].pause=true;
    tick("reverse",3,REST);
    v.b[0].pause=false;
    tick("reverse",4,ARRIVED);
    v={}; v.b[1].w=3;
    tick("quota",0,HELP_B,1);
    tick("quota",1,HELP_B,1);
    tick("quota",2,REST);
    tick("quota",3,HELP_B,1);
    tick("quota",4,REST);
    tick("quota",5,WALK);
    tick("quota",6,ARRIVED);
    v={}; v.b[1].w=1;
    tick("no_echo",0,HELP_B,-1,NO_RETURN);
    tick("no_echo",1,VERIFY);
    v.age={0,0}; // independent resynchronization, not automatic retry
    tick("no_echo",2,WALK);
    tick("no_echo",3,ARRIVED,-1,NO_RETURN);
    tick("no_echo",4,VERIFY);
    v.age={0,0};
    tick("no_echo",5,ARRIVED);
    v={}; v.b[0].w=1;
    tick("limits",0,HELP_A,-1,VETO);
    tick("limits",1,VERIFY);
    v.age={0,0}; v.b[0].accepts=false;
    tick("limits",2,CALL);
    v.b[0].accepts=true;
    tick("limits",3,HELP_A,0,STALL);
    v.b[1].contact=false; // withheld until external revalidation
    tick("limits",4,CALL);
    v.b[1].contact=true;
    tick("limits",5,HELP_A,1);
    tick("limits",6,REST);
    tick("limits",7,WALK);
    tick("limits",8,ARRIVED);
    v={}; v.b[0].d=0; v.b[1].w=1;
    tick("first",0,HELP_B,1);
    tick("first",1,WALK);
    v.b[1].fit=false;
    tick("first",2,CALL);
    v.b[1].fit=true; v.age[0]=1;
    tick("first",3,VERIFY);
    v.age={0,0};
    tick("first",4,ARRIVED);
    v={}; v.b[0].w=1; v.b[1].e=3;
    tick("reserve",0,CALL);
    v.halt_ok=false;
    tick("reserve",1,REFUGE);
    v={}; v.b[0].w=-1;
    tick("invalid",0,VERIFY);
    v={}; v.b[1].h=6;
    tick("invalid",1,VERIFY);
}
} // namespace test
int main(){
    try{
        test::Run run;
        test::grid(run);
        auto grid_n=run.n;
        test::traces(run);
        run.csv.close();
        std::ofstream js("summary.json");
        js.exceptions(std::ios::failbit|std::ios::badbit);
        js<<"{\n  \"module\": \"care\",\n  \"schema\": 1,\n  \"physical_confirmation\": false,"
          <<"\n  \"grid_rows\": "<<grid_n<<",\n  \"trace_rows\": "<<run.n-grid_n
          <<",\n  \"rows\": "<<run.n<<",\n  \"rows_without_private_progress\": "<<run.stops
          <<",\n  \"acknowledged_support_rows\": "<<run.served<<",\n  \"external_request_rows\": "<<run.calls
          <<",\n  \"completion_rows\": "<<run.done<<",\n  \"failed_rows\": "<<run.bad
          <<",\n  \"pass\": "<<(run.bad?"false":"true")<<"\n}\n";
        js.close();
        return run.bad?1:0;
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
}
