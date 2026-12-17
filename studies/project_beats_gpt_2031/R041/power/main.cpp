// GPT.2031 | Synthetic power, recovery and support supervisor | C++20.
// No hardware I/O. Every constant is an experiment fixture, not a device limit.
#include <array>
#include <fstream>
#include <iostream>
#include <sstream>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

namespace {
using std::string;
using std::vector;
enum Site { SAFE, UNSAFE, UNKNOWN_SITE };
enum Peer { CLEAR, NEED, UNKNOWN_PEER };
enum Action { REST_ALERT, ADVANCE, ASSIST, HOLD_QUERY, PROTECTED_STOP };
constexpr std::array<const char*,5> name={"REST_ALERT","ADVANCE","ASSIST","HOLD_QUERY","PROTECTED_STOP"};
constexpr std::array<const char*,3> site_name={"SAFE","UNSAFE","UNKNOWN"};
constexpr std::array<const char*,3> peer_name={"CLEAR","NEED","UNKNOWN"};
struct Load { int main_w, heat_w, debt; };
constexpr std::array<Load,4> loads={{{6,4,-3},{70,47,1},{64,40,2},{20,14,1}}};
struct State { int main_j=42000, alert_j=3000, theta_mk=4000, debt=0, delay=0; };
struct Slot {
    Site site=SAFE; Peer peer=CLEAR;
    bool onward=true, contact=true, hold=true, link=true;
    int bound=1, actual=1;
};
struct Scenario { string id; State initial; vector<Slot> script; int expected=-1; };
struct Decision { int mask=0, score=1000000, first=PROTECTED_STOP; };
struct Stats {
    int epochs=0, applied=0, closed=0, stops=0, denied=0, open_debt=0;
    int rests=0, advances=0, assists=0, relays=0, queries=0, deferred=0;
};
struct Run { int first; string status; };
constexpr int unreachable=1000000;
void check(bool ok, const string& label) { if (!ok) throw std::runtime_error(label); }
int pos(int n) { return n<0 ? 0 : n; }
State step(State x, int action, int d) {
    auto u=loads.at(action);
    return {x.main_j-60*(u.main_w+6*d), x.alert_j-60*(2+d),
            x.theta_mk-x.theta_mk/10+25*(u.heat_w+2+6*d),
            pos(x.debt+u.debt), action==REST_ALERT ? 0 : x.delay+(x.debt>=4)};
}
// Flags are simultaneous and preserve all failed tests. Eligibility is separate from viability.
int guard(const Slot& e, int a, State next) {
    int rejected=0;
    if (a==REST_ALERT && e.site!=SAFE) rejected|=1;
    if (a==ADVANCE && !e.onward) rejected|=2;
    if (a<=ADVANCE && e.peer!=CLEAR) rejected|=4;
    if (a==ASSIST && (e.peer!=NEED || !e.contact)) rejected|=8;
    if (a==HOLD_QUERY && (e.peer==CLEAR || !e.hold || !e.link)) rejected|=16;
    if (next.main_j<1200) rejected|=32;
    if (next.alert_j<900) rejected|=64;
    if (next.theta_mk>10000) rejected|=128;
    if (next.debt>6) rejected|=256;
    if (next.delay>2) rejected|=512;
    return rejected;
}
int preferred(const Slot& e, State x) {
    if (e.peer==NEED) return e.contact ? ASSIST : HOLD_QUERY;
    if (e.peer==UNKNOWN_PEER) return HOLD_QUERY;
    return x.debt>=4 || !e.onward ? REST_ALERT : ADVANCE;
}
// Backwards finite-horizon search on the monotone upper disturbance corner.
// Earlier direct help dominates all individual motion/rest preferences.
Decision plan(const vector<Slot>& v, int t, State x) {
    int n=int(v.size());
    if (t==n) return {0, x.debt<=3 ? 0 : unreachable, PROTECTED_STOP};
    const auto& e=v[t];
    Decision answer;
    for (int a=0;a<4;++a) {
        auto next=step(x,a,e.bound);
        if (guard(e,a,next)) continue;
        auto tail=plan(v,t+1,next);
        if (tail.score==unreachable) continue;
        int priority=(e.peer==NEED && a==HOLD_QUERY) ? (1<<(2*n-t-1)) : 0;
        int preference=(e.peer==CLEAR && a!=preferred(e,x)) ? (1<<(n-t-1)) : 0;
        int score=priority+preference+tail.score;
        answer.mask|=1<<a;
        if (score<answer.score) {answer.score=score;answer.first=a;}
    }
    return answer;
}
// Second implementation, no calls to step(), guard(), preferred() or plan().
// Flat enumeration of command words and discrete disturbance histories.
// Independent electrical costs expressed in joules and thermal update as a ceiling.
Decision oracle(const vector<Slot>& v,int t,State s) {
    int r=int(v.size())-t;
    Decision answer;
    auto best=std::tuple{2<<r,2<<r,5};
    for (int word=0;word<(1<<(2*r));++word) {
        bool valid=true;
        int aid=0,choice=0;
        for (int path=0;path<(1<<r) && valid;++path) {
            int E=s.main_j,R=s.alert_j,T=s.theta_mk,D=s.debt,L=s.delay;
            aid=choice=0;
            for (int j=0;j<r;++j) {
                int a=(word>>(2*j))&3;
                const auto& e=v[t+j];
                bool allow=false;
                if (e.peer==CLEAR) allow=(a==0 && e.site==SAFE) || (a==1 && e.onward);
                if (e.peer==NEED) allow=(a==2 && e.contact) || (a==3 && e.hold && e.link);
                if (e.peer==UNKNOWN_PEER) allow=(a==3 && e.link && e.hold);
                if (!allow) { valid=false; break; }
                int d=((path>>j)&1)*e.bound;
                aid=2*aid+(e.peer==NEED && a!=2);
                bool want_motion=e.onward && D<4;
                choice=2*choice+(e.peer==CLEAR && ((a==1)!=want_motion));
                constexpr int energy[]={360,4200,3840,1200};
                constexpr int rise[]={150,1225,1050,400};
                E-=energy[a]+360*d;
                R-=120+60*d;
                T=(9*T+9)/10+rise[a]+150*d;
                if (a==0) {D=D>3?D-3:0;L=0;}
                else {if (D>=4) ++L; D+=a==2?2:1;}
                if (E<1200 || R<900 || T>10000 || D>6 || L>2) {valid=false;break;}
            }
            if (D>3) valid=false;
        }
        if (!valid) continue;
        int first=word&3;
        auto key=std::tuple{aid,choice,first};
        answer.mask|=1<<first;
        if (key<best) {
            best=key;
            answer.first=first;
            answer.score=aid*(1<<int(v.size()))+choice;
        }
    }
    return answer;
}
vector<Scenario> fixtures() {
    Slot safe, transit{UNSAFE}, unknown{UNKNOWN_SITE}, need{SAFE,NEED};
    Slot query{SAFE,UNKNOWN_PEER}, isolated{UNKNOWN_SITE,UNKNOWN_PEER,true,false,true,false};
    Slot relay{UNSAFE,NEED,true,false,true,true};
    Slot alone{SAFE,NEED,true,false,false,false};
    Slot nominal{SAFE,CLEAR,true,true,true,true,0,0};
    Slot still{SAFE,CLEAR,false};
    State due{42000,3000,4000,4,0};
    vector<Scenario> z={
        {"cross_before_rest",due,{transit,transit,safe},ADVANCE},
        {"rest_before_cross",due,{safe,transit,transit},REST_ALERT},
        {"unknown_not_safe",due,{unknown,safe},ADVANCE},
        {"max_deferral",{42000,3000,4000,4,2},{transit,safe},PROTECTED_STOP},
        {"debt_limit",{42000,3000,4000,6,0},{transit,safe},PROTECTED_STOP},
        {"terminal_debt",{42000,3000,4000,3,0},{transit},PROTECTED_STOP},
        {"pre_cool",{42000,3000,9400,1,0},{safe,transit,safe},REST_ALERT},
        {"pre_save",{6480,1260,4000,0,0},{safe,transit},REST_ALERT},
        {"future_aid",{8040,1440,4000,3,0},{safe,need,safe},REST_ALERT},
        {"help_before_progress",{}, {need,safe},ASSIST},
        {"assist_would_overdraw",{42000,3000,4000,5,0},{need,safe},HOLD_QUERY},
        {"relay_only",{}, {relay,safe},HOLD_QUERY},
        {"uncertain_peer",{}, {query,safe},HOLD_QUERY},
        {"lost_link",{}, {isolated,safe},PROTECTED_STOP},
        {"no_aid_path",{}, {alone,safe},PROTECTED_STOP},
        {"floor_exact",{1920,1080,4000,4,0},{still},REST_ALERT},
        {"floor_minus_1J",{1919,1080,4000,4,0},{still},PROTECTED_STOP},
        {"alert_minus_1J",{1920,1079,4000,4,0},{still},PROTECTED_STOP},
        {"heat_exact",{5760,1080,9583,0,0},{transit},ADVANCE},
        {"heat_plus_1mK",{5760,1080,9584,0,0},{transit},PROTECTED_STOP},
        {"nominal_only",{1560,1020,4000,0,0},{nominal},REST_ALERT},
        {"five_slots",{50000,2300,1500,1,0},{safe,query,safe,need,safe},ADVANCE}
    };
    int index=0;
    for (int d:{0,3,4,5}) for (int t:{2000,9000,9800}) for (int energy:{8500,32000})
    for (int uncertainty:{0,1}) for (int sequence:{0,1,2,3}) {
        vector<Slot> v={safe,transit,safe};
        if (sequence==1) v={transit,safe,need};
        if (sequence==2) v={unknown,query,safe};
        if (sequence==3) v={safe,need,still};
        for(int i=0;i<3;++i) {
            v[i].bound=uncertainty;
            v[i].actual=uncertainty*((sequence+i)%2);
        }
        z.push_back({"grid_"+std::to_string(index++),{energy,1600,t,d,0},v});
    }
    return z;
}
void csv(std::ostream& out,const vector<string>& row) {
    for(size_t i=0;i<row.size();++i) out<<(i?",":"")<<row[i];
    out<<'\n';
}
const vector<string> header={
    "case_id","policy","epoch","rest_site","peer","onward","contact","hold","link","d_bound","d_actual",
    "main_J","alert_J","theta_mK","debt","delay","candidate","main_min_J","alert_min_J","theta_max_mK",
    "debt_next","delay_next","reject_bits","viable","plan_mask","oracle_mask","plan_score","oracle_score",
    "plan_first","oracle_first","request","selected","outcome","applied","main_after_J","alert_after_J",
    "theta_after_mK","debt_after","delay_after"
};
Run run_case(std::ostream& out, const Scenario& c, bool robust, Stats& stats, int& rows, int& mismatches) {
    State x=c.initial;
    bool stopped=false;
    string status;
    int first=PROTECTED_STOP;
    auto num=[](int a){return std::to_string(a);};
    for(int t=0;t<int(c.script.size());++t) {
        auto e=c.script[t];
        vector<string> common={c.id,robust?"robust":"greedy",num(t),site_name[e.site],peer_name[e.peer],
            num(e.onward),num(e.contact),num(e.hold),num(e.link),num(e.bound),num(e.actual)};
        if(stopped) {
            common.resize(header.size()); common[32]="NOT_REACHED";
            csv(out,common); ++rows; continue;
        }
        ++stats.epochs;
        check(e.bound>=0 && e.bound<=1 && e.actual>=0 && e.actual<=e.bound,"fixture domain");
        auto p=plan(c.script,t,x);
        auto o=oracle(c.script,t,x);
        if (std::tie(p.first,p.mask,p.score)!=std::tie(o.first,o.mask,o.score)) ++mismatches;
        int request=robust?p.first:preferred(e,x);
        if (t==0) first=request;
        bool applied=request!=PROTECTED_STOP && guard(e,request,step(x,request,e.bound))==0;
        State after=x;
        if (applied) {
            after=step(x,request,e.actual);
            check(!guard(e,request,after),"actual violates interlock");
            ++stats.applied;
            stats.rests+=request==REST_ALERT;
            stats.advances+=request==ADVANCE;
            stats.assists+=request==ASSIST;
            stats.relays+=request==HOLD_QUERY && e.peer==NEED;
            stats.queries+=request==HOLD_QUERY && e.peer==UNKNOWN_PEER;
            stats.deferred+=request!=REST_ALERT && x.debt>=4;
            status="CONTINUE";
            if(t+1==int(c.script.size())) {
                if(after.debt<=3) {status="CLOSED";++stats.closed;}
                else {status="OPEN_DEBT";++stats.open_debt;}
            }
        } else {
            stopped=true;
            if(request==PROTECTED_STOP) {status="NO_CERTIFIED_PLAN";++stats.stops;}
            else {status="REQUEST_BLOCKED";++stats.denied;}
        }
        common.insert(common.end(),{num(x.main_j),num(x.alert_j),num(x.theta_mk),num(x.debt),num(x.delay)});
        for(int a=0;a<4;++a) {
            auto y=step(x,a,e.bound);
            auto line=common;
            line.insert(line.end(),{name[a],num(y.main_j),num(y.alert_j),num(y.theta_mk),num(y.debt),num(y.delay),
                num(guard(e,a,y)),num((p.mask>>a)&1),num(p.mask),num(o.mask),p.mask?num(p.score):"",
                o.mask?num(o.score):"",name[p.first],name[o.first],name[request],num(a==request),
                status,num(applied && a==request)});
            if(applied && a==request) line.insert(line.end(),{num(after.main_j),num(after.alert_j),
                num(after.theta_mk),num(after.debt),num(after.delay)});
            else line.resize(line.size()+5);
            check(line.size()==header.size(),"CSV width");
            csv(out,line); ++rows;
        }
        x=after;
    }
    return {first,status};
}
void write_stats(std::ostream& out,const Stats& a) {
    out << "{\"decisions\":"<<a.epochs<<",\"applied\":"<<a.applied<<",\"closed\":"<<a.closed
        <<",\"no_certified_plan\":"<<a.stops<<",\"request_blocked\":"<<a.denied
        <<",\"open_debt\":"<<a.open_debt<<",\"rest\":"<<a.rests<<",\"advance\":"<<a.advances
        <<",\"direct_assist\":"<<a.assists<<",\"relay\":"<<a.relays
        <<",\"query\":"<<a.queries<<",\"deferrals\":"<<a.deferred<<"}";
}
}
int main() try {
    std::ofstream raw("raw.csv"), summary("summary.json");
    raw.exceptions(std::ios::failbit|std::ios::badbit);
    summary.exceptions(std::ios::failbit|std::ios::badbit);
    csv(raw,header);
    auto cases=fixtures();
    Stats robust,greedy;
    int rows=0,mismatches=0,curated=0,errors=0,saved=0,only_greedy=0;
    for(const auto& c:cases) {
        check(!c.script.empty() && c.script.size()<=5,"horizon outside 1..5");
        Run a=run_case(raw,c,true,robust,rows,mismatches);
        Run b=run_case(raw,c,false,greedy,rows,mismatches);
        if(c.expected>=0) {++curated; errors+=a.first!=c.expected;}
        if(a.first!=PROTECTED_STOP) errors+=a.status!="CLOSED";
        saved+=a.status=="CLOSED" && b.status!="CLOSED";
        only_greedy+=a.status!="CLOSED" && b.status=="CLOSED";
    }
    errors+=robust.denied+robust.open_debt;
    bool ok=!errors && !mismatches && saved>0;
    summary<<"{\n  \"module\":\"power\",\"model\":\"synthetic_v1\",\"physical_confirmation\":false,"
      <<"\"dt_s\":60,\"epoch_definition\":\"script_slot\",\n  \"scenarios\":"<<cases.size()
      <<",\"curated\":"<<curated<<",\"grid\":"<<cases.size()-curated<<",\"raw_rows\":"<<rows
      <<",\n  \"robust\":"; write_stats(summary,robust);
    summary<<",\n  \"greedy\":";write_stats(summary,greedy);
    summary<<",\n  \"robust_only_closed\":"<<saved<<",\"greedy_only_closed\":"<<only_greedy
      <<",\"oracle_checks\":"<<robust.epochs+greedy.epochs<<",\"oracle_mismatches\":"<<mismatches
      <<",\"invariant_errors\":"<<errors<<",\"pass\":"<<(ok?"true":"false")<<"\n}\n";
    raw.close();summary.close();
    std::cout<<"power cases="<<cases.size()<<" oracle_checks="<<robust.epochs+greedy.epochs
             <<" mismatches="<<mismatches<<" errors="<<errors<<"\n";
    return ok ? 0 : 1;
} catch(const std::exception& e) { std::cerr<<e.what()<<"\n"; return 2; }
