// R013 original isolated C++20 prototype. No original Px/Zero_Core source included.
// Only record validation and logical acknowledgement bookkeeping; no device/OS actuation.
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <optional>
#include <string>
#include <vector>

enum class Unit { celsius, kelvin };
struct Temperature {
    bool present;
    double value;
    Unit unit;
    std::uint64_t observed_ns, generation;
};
struct Reading {
    bool valid;
    std::optional<double> celsius;
    std::string reason;
    bool authorizes_operation = false;
};
// Measurement plausibility fixtures, not component operating-temperature limits.
struct ThermalPolicy {
    double min_c = -100.0, max_c = 150.0;
    std::uint64_t max_age_ns = 100;
};
Reading validate(const Temperature& t, std::uint64_t now,
                 std::uint64_t generation, ThermalPolicy p = {}) {
    if (!std::isfinite(p.min_c) || !std::isfinite(p.max_c) ||
        p.min_c > p.max_c || p.max_age_ns == 0)
        return {false, {}, "invalid_policy"};
    if (!t.present) return {false, {}, "missing"};
    if (t.unit != Unit::celsius) return {false, {}, "wrong_unit"};
    if (!std::isfinite(t.value)) return {false, {}, "nonfinite"};
    if (t.value < p.min_c || t.value > p.max_c)
        return {false, {}, "outside_measurement_range"};
    if (t.generation != generation) return {false, {}, "wrong_generation"};
    if (t.observed_ns > now) return {false, {}, "future_observation"};
    if (now - t.observed_ns > p.max_age_ns) return {false, {}, "stale_observation"};
    return {true, t.value, "valid_measurement"};
}

enum class PauseState { awaiting, confirmed, timeout_latched };
const char* name(PauseState s) {
    switch (s) {
        case PauseState::awaiting: return "awaiting";
        case PauseState::confirmed: return "confirmed";
        case PauseState::timeout_latched: return "timeout_latched";
    }
    return "invalid";
}
struct Ack {
    std::string worker;
    std::uint64_t generation, transition, completed_ns;
    std::uint64_t last_operation_end_ns, in_flight;
    bool admission_closed;
};
class PauseTracker {
    std::string worker_;
    std::uint64_t generation_, transition_, requested_, timeout_, last_now_;
    PauseState state_ = PauseState::awaiting;
public:
    std::string last_reason = "awaiting";
    PauseTracker(std::string worker, std::uint64_t generation,
                 std::uint64_t transition, std::uint64_t requested,
                 std::uint64_t timeout)
        : worker_(std::move(worker)), generation_(generation), transition_(transition),
          requested_(requested), timeout_(timeout), last_now_(requested) {
        if (worker_.empty() || generation == 0 || transition == 0 || timeout == 0) {
            state_ = PauseState::timeout_latched; last_reason = "invalid_request";
        }
    }
    PauseState state() const { return state_; }
    // Strict receipt deadline: equality belongs to timeout. No absolute deadline addition.
    void poll(std::uint64_t now) {
        if (state_ != PauseState::awaiting) return;
        if (now < last_now_) {
            state_ = PauseState::timeout_latched; last_reason = "clock_regression"; return;
        }
        last_now_ = now;
        if (now - requested_ >= timeout_) {
            state_ = PauseState::timeout_latched; last_reason = "deadline_expired";
        }
    }
    bool accept(const Ack& ack, std::uint64_t received_ns) {
        poll(received_ns); // Expiration wins before any received ACK can change state.
        if (state_ != PauseState::awaiting) return false;
        if (ack.worker != worker_) { last_reason = "wrong_worker"; return false; }
        if (ack.generation != generation_) { last_reason = "wrong_generation"; return false; }
        if (ack.transition != transition_) { last_reason = "wrong_transition"; return false; }
        if (ack.completed_ns < requested_ || ack.completed_ns > received_ns) {
            last_reason = "invalid_ack_time"; return false;
        }
        if (ack.last_operation_end_ns > ack.completed_ns) {
            last_reason = "operation_not_completed_at_ack"; return false;
        }
        if (ack.in_flight != 0 || !ack.admission_closed) {
            last_reason = "not_quiescent"; return false;
        }
        state_ = PauseState::confirmed; last_reason = "worker_report_confirmed"; return true;
    }
    bool authorizes_operation() const { return false; }
};

struct TemperatureCase {
    const char* id;
    Temperature input;
    std::uint64_t now, expected_generation;
    bool expected_valid;
    const char* expected_reason;
    std::optional<double> expected_value;
};
int main() {
    std::cout << std::setprecision(17);
    const double nan = std::nan("");
    const double inf = INFINITY;
    std::vector<TemperatureCase> temps {
        {"minus_40_preserved", {true,-40,Unit::celsius,1000,3},1050,3,true,"valid_measurement",-40},
        {"zero_is_present", {true,0,Unit::celsius,1000,3},1050,3,true,"valid_measurement",0},
        {"missing_is_not_zero", {false,0,Unit::celsius,1000,3},1050,3,false,"missing",{}},
        {"nan_rejected", {true,nan,Unit::celsius,1000,3},1050,3,false,"nonfinite",{}},
        {"positive_inf_rejected", {true,inf,Unit::celsius,1000,3},1050,3,false,"nonfinite",{}},
        {"negative_inf_rejected", {true,-inf,Unit::celsius,1000,3},1050,3,false,"nonfinite",{}},
        {"stale_rejected", {true,-40,Unit::celsius,949,3},1050,3,false,"stale_observation",{}},
        {"age_boundary_valid", {true,-40,Unit::celsius,950,3},1050,3,true,"valid_measurement",-40},
        {"future_rejected", {true,-40,Unit::celsius,1051,3},1050,3,false,"future_observation",{}},
        {"generation_rejected", {true,-40,Unit::celsius,1000,2},1050,3,false,"wrong_generation",{}},
        {"kelvin_not_silently_celsius", {true,233.15,Unit::kelvin,1000,3},1050,3,false,"wrong_unit",{}},
        {"too_cold_for_fixture", {true,-101,Unit::celsius,1000,3},1050,3,false,"outside_measurement_range",{}},
        {"too_hot_for_fixture", {true,151,Unit::celsius,1000,3},1050,3,false,"outside_measurement_range",{}},
        {"range_lower_boundary", {true,-100,Unit::celsius,1000,3},1050,3,true,"valid_measurement",-100},
        {"range_upper_boundary", {true,150,Unit::celsius,1000,3},1050,3,true,"valid_measurement",150}
    };
    int total = 0, failed = 0;
    for (const auto& c : temps) {
        const auto result = validate(c.input,c.now,c.expected_generation);
        const bool pass = result.valid == c.expected_valid && result.reason == c.expected_reason &&
            result.celsius == c.expected_value && !result.authorizes_operation;
        ++total; failed += !pass;
        std::cout << "{\"kind\":\"temperature\",\"id\":\"" << c.id
                  << "\",\"valid\":" << (result.valid?"true":"false")
                  << ",\"reason\":\"" << result.reason << "\",\"celsius\":";
        if(result.celsius) std::cout << *result.celsius; else std::cout << "null";
        std::cout << ",\"authorizes_operation\":false,\"pass\":" << (pass?"true":"false") << "}\n";
    }
    auto ack = [] { return Ack{"worker_A",3,9,1050,1049,0,true}; };
    auto check = [&](const char* id, PauseTracker& tracker, bool accepted,
                     PauseState expected, const char* expected_reason, bool expected_accept) {
        const bool pass = accepted == expected_accept && tracker.state() == expected &&
            tracker.last_reason == expected_reason && !tracker.authorizes_operation();
        ++total; failed += !pass;
        std::cout << "{\"kind\":\"ack\",\"id\":\"" << id << "\",\"accepted\":"
                  << (accepted?"true":"false") << ",\"state\":\"" << name(tracker.state())
                  << "\",\"reason\":\"" << tracker.last_reason
                  << "\",\"authorizes_operation\":false,\"pass\":" << (pass?"true":"false") << "}\n";
    };
    { PauseTracker p("worker_A",3,9,1000,100); check("timely",p,p.accept(ack(),1051),PauseState::confirmed,"worker_report_confirmed",true); }
    { PauseTracker p("worker_A",3,9,1000,100); check("late_without_boundary_poll",p,p.accept(ack(),1101),PauseState::timeout_latched,"deadline_expired",false); }
    { PauseTracker p("worker_A",3,9,1000,100); check("exact_deadline_rejected",p,p.accept(ack(),1100),PauseState::timeout_latched,"deadline_expired",false); }
    { PauseTracker p("worker_A",3,9,1000,100); auto a=ack();a.generation=2;check("wrong_generation",p,p.accept(a,1051),PauseState::awaiting,"wrong_generation",false); }
    { PauseTracker p("worker_A",3,9,1000,100); auto a=ack();a.worker="worker_B";check("wrong_worker",p,p.accept(a,1051),PauseState::awaiting,"wrong_worker",false); }
    { PauseTracker p("worker_A",3,9,1000,100); auto a=ack();a.transition=8;check("wrong_transition",p,p.accept(a,1051),PauseState::awaiting,"wrong_transition",false); }
    { PauseTracker p("worker_A",3,9,1000,100); p.poll(1100);check("missing_ack",p,false,PauseState::timeout_latched,"deadline_expired",false); }
    { PauseTracker p("worker_A",3,9,1000,100); p.poll(1100);check("late_ack_does_not_clear_latch",p,p.accept(ack(),1101),PauseState::timeout_latched,"deadline_expired",false); }
    { PauseTracker p("worker_A",3,9,1000,100); auto a=ack();a.completed_ns=1052;check("future_ack",p,p.accept(a,1051),PauseState::awaiting,"invalid_ack_time",false); }
    { PauseTracker p("worker_A",3,9,1000,100); auto a=ack();a.completed_ns=999;check("pre_request_ack",p,p.accept(a,1051),PauseState::awaiting,"invalid_ack_time",false); }
    { PauseTracker p("worker_A",3,9,1000,100); auto a=ack();a.in_flight=1;check("operation_crosses_pause",p,p.accept(a,1051),PauseState::awaiting,"not_quiescent",false); }
    { PauseTracker p("worker_A",3,9,1000,100); auto a=ack();a.admission_closed=false;check("admission_still_open",p,p.accept(a,1051),PauseState::awaiting,"not_quiescent",false); }
    { PauseTracker p("worker_A",3,9,1000,100); p.poll(1050);check("clock_regression_latches",p,p.accept(ack(),1049),PauseState::timeout_latched,"clock_regression",false); }
    { PauseTracker p("worker_A",3,9,1000,100); p.accept(ack(),1051);p.poll(1200);check("completed_confirmation_retained",p,false,PauseState::confirmed,"worker_report_confirmed",false); }
    { PauseTracker p("worker_A",3,9,1000,100); auto a=ack();a.last_operation_end_ns=1051;check("work_ends_after_ack",p,p.accept(a,1051),PauseState::awaiting,"operation_not_completed_at_ack",false); }
    std::cout << "{\"kind\":\"summary\",\"checks\":" << total << ",\"failed\":" << failed
              << ",\"received_code_executed\":false,\"hardware_accessed\":false,\"integrated_into_Px_Zero_Core\":false}\n";
    return failed == 0 ? 0 : 1;
}
