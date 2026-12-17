// GPT.2031: deterministic synthetic sentinel and observation simulator.
// No controller branch reads an event identifier or scoring label.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using std::string;
using i64 = std::int64_t;
constexpr int N=160, P=8, WATCH=16, AUDIT=64, DWELL=8, DEADLINE=8;
// Integer nJ per 1 ms slot. Synthetic inputs, no hardware claim.
constexpr int BASE=100, LOW=70, LATCH=15, POLL=160, OFF=8, WARM=180000,
              ACTIVE=90000, START=50000;
struct Span {
    int a=0, b=0;
    bool has(int t) const { return a<=t && t<b; }
};
struct Case {
    string name;
    std::vector<Span> events;
    Span noise{}, no_link{}, stuck{}, blind{}, hallucination{}, peer{};
    int boot=6;
};
enum Mode { periodic, guarded, hot };
const std::array<string,3> modes{"periodic","guarded","always_on"};
enum Phase { off=0, warm=1, active=2 };
enum Reason { low_alarm=1, heartbeat=2, audit=4, peer=8, missing=16, high_alarm=32 };
struct Input { bool low_pin, link_ok, high_ok, high_pin, help; };
struct Row {
    int poll=0, latch=-1, packet=-1, age=-1, reason=0, wake=0,
        started=0, phase=off, frame=-1, pause=0, held=0;
    i64 energy=0;
    bool operator==(const Row&) const = default;
};
using Inputs=std::array<Input,N>;
using Rows=std::array<Row,N>;
void check(bool ok, const string &why) { if(!ok) throw std::logic_error(why); }
string maybe(int v) { return v<0 ? "NA" : std::to_string(v); }
string num(int v) { return v<0 ? "null" : std::to_string(v); }
int truth(const Case &c, int t) {
    for (int i=0;i<int(c.events.size());++i) if(c.events[i].has(t)) return i+1;
    return 0;
}
Inputs plant(const Case &c) {
    Inputs x{};
    for (int t=0;t<N;++t) {
        const bool risk=truth(c,t)>0;
        x[t]={(risk||c.noise.has(t))&&!c.stuck.has(t),!c.no_link.has(t),
              !c.blind.has(t),risk||c.hallucination.has(t),c.peer.has(t)};
    }
    return x;
}
// Online implementation. Negative values encode unavailable observations.
Rows simulate(Mode m,int boot,const Inputs &x) {
    Rows out{};
    int last=-1,ready=0,stop=(m==hot?N:0);
    bool latch=false, held=false;
    for(int t=0;t<N;++t) {
        const auto &s=x[t]; auto &a=out[t];
        if (m!=hot) {
            a.poll=(t%P==0);
            if (m==guarded) { latch |= s.low_pin; a.latch=latch; }
            if(a.poll && s.link_ok) {
                last=t; a.packet=(m==guarded?latch:s.low_pin);
                latch=false;
                if(a.packet==1) a.reason|=low_alarm;
            }
            if(last>=0) a.age=t-last;
            if(m==guarded) {
                if(last<0 || a.age>=WATCH) a.reason|=heartbeat;
                if(t>0 && t%AUDIT==0) a.reason|=audit;
            }
        }
        if(s.help) a.reason|=peer;
        a.wake=(a.reason!=0);
        if(a.wake) {
            if(t>=stop) { a.started=1; ready=t+boot; }
            stop=std::max(stop,std::max(ready,t)+DWELL);
        }
        if(t<stop) {
            if(t<ready) a.phase=warm;
            else {
                a.phase=active;
                if (!s.high_ok) a.reason|=missing;
                else {
                    a.frame=s.high_pin;
                    if(a.frame==1) {
                        a.reason|=high_alarm;
                        stop=std::max(stop,t+DWELL);
                    }
                }
            }
        }
        a.pause=(a.reason & ~audit)!=0;
        held|=a.pause; a.held=held;
        a.energy=BASE+(m!=hot?LOW:0)+(m==guarded?LATCH:0)+a.poll*POLL+
                 a.started*START+(a.phase==warm?WARM:(a.phase==active?ACTIVE:OFF));
    }
    return out;
}
// Independent batch oracle. Reconstruct packet windows from the physical pin
// trace, then close active intervals under alarms using explicit slot marking.
Rows oracle(Mode m,int boot,const Inputs &x) {
    Rows r{};
    for(int t=0;t<N;++t) {
        auto &a=r[t];
        if(m!=hot) {
            a.poll=t%P==0;
            int p=t-1;
            while(p>=0 && (p%P!=0 || !x[p].link_ok)) --p;
            if(m==guarded)
                a.latch=std::any_of(x.begin()+p+1,x.begin()+t+1,[](Input s){return s.low_pin;});
            if(a.poll && x[t].link_ok) {
                p=t; a.packet=(m==guarded?a.latch:int(x[t].low_pin));
                if(a.packet>0) a.reason+=low_alarm;
            }
            if(p>=0) a.age=t-p;
            if(m==guarded && (p<0 || p<=t-WATCH)) a.reason+=heartbeat;
            if(m==guarded && (t==64||t==128)) a.reason+=audit;
        }
        if(x[t].help) a.reason+=peer;
        a.wake=a.reason>0;
        if(m==hot) a.phase=active;
    }
    bool seen=false;
    for(int t=0;t<N;++t) {
        Row &a=r[t];
        auto mark=[&](int begin,int count,Phase phase) {
            for(int j=begin;j<std::min(N,begin+count);++j) r[j].phase=phase;
        };
        if(a.wake && a.phase==off) { a.started=1; mark(t,boot,warm); mark(t+boot,DWELL,active); }
        if(a.phase==active) {
            if(x[t].high_ok) {
                a.frame=x[t].high_pin;
                if(a.frame>0) a.reason+=high_alarm;
            } else a.reason+=missing;
            if(a.wake || a.frame>0) mark(t,DWELL,active);
        }
        a.pause=(a.reason!=0 && a.reason!=audit);
        if(a.pause) seen=true;
        a.held=seen;
        const int sensor_cost[3]={70,85,0};
        const int camera_cost[3]={8,180000,90000};
        a.energy=100+sensor_cost[m]+camera_cost[a.phase]+160*a.poll+50000*a.started;
    }
    return r;
}
struct Metrics {
    i64 energy=0;
    int polls=0, starts=0, warm_ms=0, active_ms=0, alarms=0, false_low=0,
        false_high=0, missing_frames=0, watch_ms=0, pauses=0, held_ms=0,
        seen=0, late_only=0, timely=0, confirmed=0, events=0;
};
Metrics score(std::ostream &raw,std::ostream &js,const Case &c, Mode m) {
    const Inputs x=plant(c);
    const Rows rows=simulate(m,c.boot,x), ref=oracle(m,c.boot,x);
    const string label=c.name+"/"+modes[m];
    Metrics z{};
    z.events=int(c.events.size());
    std::vector<int> signal(z.events,-1), frame(z.events,-1);
    int last=-1;
    for(int t=0;t<N;++t) {
        const auto &a=rows[t];
        check(a==ref[t],"oracle disagreement "+label+" t="+std::to_string(t));
        int attributed=0;
        if(a.packet==1) {
            ++z.alarms;
            for(int k=(m==guarded?last+1:t);k<=t;++k) {
                const int i=truth(c,k)-1;
                if(i>=0 && x[k].low_pin) {
                    attributed|=1<<i;
                    if(signal[i]<0) signal[i]=t;
                }
            }
            if(attributed==0) ++z.false_low;
        }
        if(a.packet>=0) last=t;
        const int id=truth(c,t);
        if(a.frame==1) {
            if(id==0) ++z.false_high;
            else if(frame[id-1]<0) frame[id-1]=t;
        }
        z.polls+=a.poll; z.starts+=a.started; z.warm_ms+=a.phase==warm;
        z.active_ms+=a.phase==active; z.energy+=a.energy;
        z.missing_frames+=(a.reason & missing)!=0; z.watch_ms+=(a.reason & heartbeat)!=0;
        z.pauses+=a.pause; z.held_ms+=a.held;
        raw<<c.name<<','<<modes[m]<<','<<t<<','<<id<<','<<c.noise.has(t)<<','
           <<c.no_link.has(t)<<','<<c.stuck.has(t)<<','<<c.blind.has(t)<<','
           <<c.hallucination.has(t)<<','<<x[t].help<<','<<c.boot<<','
           <<x[t].low_pin<<','<<x[t].high_pin<<','<<a.poll<<','<<maybe(a.latch)<<','
           <<maybe(a.packet)<<','<<maybe(a.age)<<','<<a.wake<<','<<a.started<<','
           <<a.phase<<','<<maybe(a.frame)<<','<<a.reason<<','<<a.pause<<','<<a.held<<','
           <<attributed<<','<<a.energy<<','<<z.energy<<'\n';
    }
    js<<"    {\"case\":\""<<c.name<<"\",\"profile\":\""<<modes[m]<<"\",\"events\":[";
    for(int i=0;i<z.events;++i) {
        const auto e=c.events[i];
        int first=signal[i];
        if(frame[i]>=0 && (first<0 || frame[i]<first)) first=frame[i];
        const bool in_time=first>=0 && first<e.b && first-e.a<=DEADLINE;
        z.seen+=first>=0; z.late_only+=first>=e.b; z.timely+=in_time; z.confirmed+=frame[i]>=0;
        if(i) js<<',';
        js<<"{\"on_ms\":"<<e.a<<",\"off_ms\":"<<e.b
          <<",\"low_delay_ms\":"<<num(signal[i]-e.a)<<",\"high_delay_ms\":"<<num(frame[i]-e.a)
          <<",\"first_delay_ms\":"<<num(first-e.a)<<",\"timely\":"<<(in_time?"true":"false")
          <<",\"already_held_at_entry\":"<<(e.a>0 && rows[e.a-1].held?"true":"false")<<'}';
    }
    js<<"],\"seen\":"<<z.seen<<",\"missed\":"<<z.events-z.seen
      <<",\"post_only\":"<<z.late_only<<",\"timely\":"<<z.timely<<",\"confirmed\":"<<z.confirmed
      <<",\"polls\":"<<z.polls<<",\"cold_starts\":"<<z.starts<<",\"warm_ms\":"<<z.warm_ms
      <<",\"active_ms\":"<<z.active_ms<<",\"low_alert_packets\":"<<z.alarms
      <<",\"false_low_packets\":"<<z.false_low<<",\"false_high_frames\":"<<z.false_high
      <<",\"missing_frames\":"<<z.missing_frames<<",\"watchdog_ms\":"<<z.watch_ms
      <<",\"pause_request_ms\":"<<z.pauses<<",\"hold_latched_ms\":"<<z.held_ms
      <<",\"energy_nJ\":"<<z.energy<<'}';
    return z;
}
} // namespace
int main() try {
    std::vector<Case> cases;
    for(int p=0;p<P;++p) cases.push_back({"pulse_"+std::to_string(p),{{32+p,35+p}}});
    cases.push_back({"quiet",{}});
    cases.push_back({"persistent",{{37,75}}});
    cases.push_back({"slow_boot",{{35,64}},{},{},{},{},{},{},34});
    cases.push_back({"lost_heartbeat",{{28,55}},{},{16,104}});
    cases.push_back({"stuck_long",{{52,80}},{},{},{16,104}});
    cases.push_back({"stuck_short",{{35,43}},{},{},{16,104}});
    cases.push_back({"nuisance",{},{31,35}});
    cases.push_back({"missing_high",{{37,61}},{},{},{},{28,96}});
    cases.push_back({"false_high",{},{},{},{},{},{70,72}});
    cases.push_back({"peer_request",{},{},{},{},{},{},{34,35}});
    cases.push_back({"coalesced",{{33,35},{38,40}}});
    cases.push_back({"dual_fault",{{49,83}},{},{},{16,104},{42,105}});
    std::ofstream raw("raw.csv"),js("summary.json");
    raw.exceptions(std::ios::badbit|std::ios::failbit);
    js.exceptions(std::ios::badbit|std::ios::failbit);
    raw<<"case,profile,t_ms,truth_id,nuisance,link_down,stuck_low,high_unavailable,high_artifact,peer_request,boot_ms,low_pin,high_pin,poll,latch_pre_read,low_packet,packet_age_ms,wake_request,cold_start,high_phase,high_frame,reasons,pause_request,hold_latched,source_mask,slot_nJ,total_nJ\n";
    const auto n=cases.size()*modes.size()*N;
    js<<"{\n  \"model\":\"GPT2031-sense-1\",\"synthetic\":true,\"slot_ms\":1,\"horizon_ms\":"<<N
      <<",\"deadline_ms\":"<<DEADLINE<<",\"raw_rows\":"<<n<<",\n  \"runs\":[\n";
    std::array<Metrics,3> pulses{};
    bool comma=false;
    for(const auto &c: cases) for(Mode m: {periodic,guarded,hot}) {
        if(comma) js<<",\n";
        comma=true;
        const auto z=score(raw,js,c,m);
        if(c.name.starts_with("pulse_")) {
            auto &v=pulses[m]; v.seen+=z.seen; v.timely+=z.timely; v.confirmed+=z.confirmed;
            v.energy+=z.energy;
        }
        if(m==hot) check(z.energy==N*(ACTIVE+BASE),"hot budget");
        if(m==guarded) {
            if(c.name=="stuck_short") check(z.seen==0 && !z.watch_ms,"stuck short");
            if(c.name=="stuck_long") check(z.confirmed && !z.timely,"audit recovery");
            if(c.name=="slow_boot") check(z.timely && !z.confirmed,"cold latency");
            if(c.name=="lost_heartbeat") check(z.watch_ms==80 && z.confirmed,"watchdog");
            if(c.name=="missing_high") check(z.missing_frames && !z.confirmed,"missing high");
            if(c.name=="dual_fault") check(!z.seen && z.missing_frames && z.held_ms,"dual fault");
            if(c.name=="nuisance") check(z.false_low==2 && !z.false_high,"nuisance");
            if(c.name=="false_high") check(z.false_high==2,"spurious confirmation");
            if(c.name=="coalesced") check(z.seen==2 && z.alarms==1,"latch merges sources");
            if(c.name=="peer_request") check(z.held_ms==N-34,"peer bypass");
        }
    }
    check(pulses[periodic].seen==3 && pulses[guarded].seen==8 &&
          pulses[guarded].timely==3 && pulses[guarded].confirmed==0 &&
          pulses[hot].confirmed==8,"analytic pulse sweep");
    js<<"\n  ],\n  \"phase_sweep\":[";
    for(Mode m: {periodic,guarded,hot}) {
        const auto &v=pulses[m];
        if(m!=periodic) js<<',';
        js<<"{\"profile\":\""<<modes[m]<<"\",\"events\":8,\"seen\":"<<v.seen
          <<",\"timely\":"<<v.timely<<",\"confirmed\":"<<v.confirmed<<",\"energy_nJ\":"<<v.energy<<'}';
    }
    js<<"],\n  \"oracle_slot_matches\":"<<n<<",\"tests\":\"pass\"\n}\n";
    raw.close(); js.close();
    std::cout<<"sense: "<<n<<" oracle matches across "<<cases.size()<<" cases x 3 profiles\n";
    return 0;
} catch(const std::exception &e) {
    std::cerr<<"sense test failed: "<<e.what()<<'\n'; return 1;
}
