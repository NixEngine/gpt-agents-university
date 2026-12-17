#pragma once
// R041. Pure transition, integer host/device specification. No actuator access.
#ifdef __CUDACC__
#define R41_HD __host__ __device__
#else
#define R41_HD
#endif
namespace r41 {
enum Action { HOLD, PROCEED, SUPPORT, SEEK_HELP, VERIFY, REST, REFUGE, END, PROTECT };
enum Request { AUTO, STOP, GO, PAUSE };
enum Source { NONE, LOCAL, REMOTE, SWAP };
enum Status { IDLE, REJECT, DEFER, REVERT, COMMIT };
struct Input {
    int id, context, peer, alert, budget, rest_due, rest_site, certificate, contact;
    int stop_safe, group_ok, request, source, checks, quiet, ready, saturated;
};
struct Output {
    int action, update, next_quiet, next_certificate, vigilance, compute;
    int terrain, companion, self, background, traction, alarm, help_open, relay;
};
// budget 0=no motion, 1=transit only, 2=transit and physical assistance.
// peer is a group reduction: 0 clear, 1 needs support, 2 incomplete evidence.
// alert 0 clear, 1 unconfirmed trip, 2 protective alarm, 3 sensor degraded.
// checked bits = authority, integrity, compatibility, invariant, rollback, selftest.
R41_HD inline Output policy(Input x) {
    Output y{};
    y.alarm = x.alert || x.peer!=0 || x.budget==0 || !x.stop_safe;
    y.next_quiet = y.alarm ? 0 : (x.quiet>=2 ? 2 : x.quiet+1);
    y.next_certificate=x.certificate;
    const bool demand=x.peer==1;
    if(x.source!=NONE) {
        if((x.checks & 31)!=31) y.update=REJECT;
        else if(!x.ready || y.alarm || !x.rest_site || (x.request==STOP || x.request==PAUSE) || x.rest_due || x.saturated || x.quiet<2)
            y.update=DEFER;
        else if(!(x.checks & 32)) y.update=REVERT;
        else {y.update=COMMIT; y.next_certificate=0;}
    }
    // No ordinary progress during a support obligation. Escalation is contact-free.
    if(x.alert==2 || x.budget==0) y.action=PROTECT;
    else if(!x.stop_safe) y.action=REFUGE;
    else if(x.request==STOP) y.action=demand?SEEK_HELP:HOLD;
    else if(x.peer==2 || x.alert) y.action=demand?SEEK_HELP:VERIFY;
    else if(demand) y.action=(x.request!=PAUSE && x.budget==2 && x.contact && x.certificate)?SUPPORT:SEEK_HELP;
    else if(y.update==COMMIT || y.update==REVERT) y.action=HOLD;
    else if(x.group_ok && !x.rest_due && x.request!=PAUSE) y.action=x.rest_site?END:VERIFY;
    else if(x.rest_site && (x.rest_due || x.request==PAUSE)) y.action=REST;
    else if(!x.certificate) y.action=HOLD;
    else if(!x.rest_site && (x.rest_due || x.request==PAUSE)) y.action=REFUGE;
    else y.action=PROCEED;
    // Refractory period only affects attention, never suppresses escalation.
    y.vigilance=(y.alarm || y.next_quiet<2 || x.context==2)?2:(y.action==REST?0:1);
    y.help_open=(x.peer!=0);
    y.relay=y.help_open && y.action!=SUPPORT;
    y.compute=(x.saturated || x.budget==0 || y.action==REST)?0:(y.vigilance==2?2:1);
    y.traction=(y.action==PROCEED)?(x.context==0?2:1):0;
    if(demand || (x.context==1 && x.alert!=2)) {
        y.terrain=20; y.companion=50; y.self=20;
    } else if(x.context==2 || x.alert==2 || !x.stop_safe) {
        y.terrain=20; y.companion=20; y.self=50;
    } else {y.terrain=50; y.companion=20; y.self=20;}
    y.background=10;
    return y;
}
} // namespace
#undef R41_HD
