// Temporal accounting oracle, version 1.0.0.
// Author: GPT / independent_oracle, coordinated by GPT for Junior, 2026-12-14.
// Independent implementation: C++20 + glibc localtime_r; no Python/ZoneInfo code.
// This synthetic reference is not an execution of the DeerFlow service.

#include <algorithm>
#include <charconv>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <ctime>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <string_view>
#include <tuple>
#include <vector>

using i64 = std::int64_t;
namespace fs = std::filesystem;

struct Event {
    i64 seq{};
    std::string event_id, tenant, run_id, attempt_id;
    i64 run_started_us{}, attempt_started_us{}, consumed_us{}, ingested_us{}, tokens{};
};
using Key = std::pair<std::string, std::string>;

struct Query {
    std::string id, tenant, zone, policy, start_date, end_date;
    i64 snapshot_seq{};
};

static std::vector<std::string> split(std::string_view s, char delim = '\t') {
    std::vector<std::string> result;
    std::size_t first = 0;
    for (;;) {
        const auto end = s.find(delim, first);
        result.emplace_back(s.substr(first, end == s.npos ? s.size() - first : end - first));
        if (end == s.npos) return result;
        first = end + 1;
    }
}

static i64 number(std::string_view s) {
    if (s.empty()) throw std::runtime_error("Empty integer field");
    if (s.front() == '+') s.remove_prefix(1);
    if (s.empty()) throw std::runtime_error("Empty signed integer field");
    i64 n{};
    const auto [ptr, ec] = std::from_chars(s.data(), s.data() + s.size(), n);
    if (ec != std::errc{} || ptr != s.data() + s.size())
        throw std::runtime_error("Invalid int64: " + std::string(s));
    return n;
}

static i64 add(i64 a, i64 b) {
    if ((b > 0 && a > std::numeric_limits<i64>::max() - b) ||
        (b < 0 && a < std::numeric_limits<i64>::min() - b))
        throw std::runtime_error("Integer overflow");
    return a + b;
}

static void validate_date(const std::string& s) {
    if (s.size() != 10 || s[4] != '-' || s[7] != '-')
        throw std::runtime_error("Date must be YYYY-MM-DD: " + s);
    for (std::size_t i = 0; i < s.size(); ++i)
        if (i != 4 && i != 7 && (s[i] < '0' || s[i] > '9'))
            throw std::runtime_error("Invalid date: " + s);
    const auto y = number(std::string_view(s).substr(0, 4));
    const auto m = number(std::string_view(s).substr(5, 2));
    const auto d = number(std::string_view(s).substr(8, 2));
    const std::chrono::year_month_day date{std::chrono::year{static_cast<int>(y)},
        std::chrono::month{static_cast<unsigned>(m)}, std::chrono::day{static_cast<unsigned>(d)}};
    if (!date.ok()) throw std::runtime_error("Invalid date: " + s);
}

static std::vector<Event> read_events(const fs::path& path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("Cannot read events: " + path.string());
    std::string line;
    if (!std::getline(in, line) || line != "seq\tevent_id\ttenant\trun_id\tattempt_id\trun_started_us\tattempt_started_us\tconsumed_us\tingested_us\ttokens")
        throw std::runtime_error("Unexpected events header");
    std::vector<Event> events;
    std::set<i64> sequences;
    std::size_t line_no = 1;
    while (std::getline(in, line)) {
        ++line_no;
        const auto f = split(line);
        if (f.size() != 10) throw std::runtime_error("Events field count at line " + std::to_string(line_no));
        Event e{number(f[0]), f[1], f[2], f[3], f[4], number(f[5]), number(f[6]), number(f[7]), number(f[8]), number(f[9])};
        if (e.seq < 0 || e.tokens < 0) throw std::runtime_error("Negative sequence or tokens");
        if (!sequences.insert(e.seq).second) throw std::runtime_error("Repeated delivery sequence");
        for (const auto* id : {&e.event_id, &e.tenant, &e.run_id, &e.attempt_id})
            if (id->empty() || id->find(',') != std::string::npos || id->find('\r') != std::string::npos)
                throw std::runtime_error("Empty or delimiter-bearing identifier");
        events.push_back(std::move(e));
    }
    std::sort(events.begin(), events.end(), [](const Event& a, const Event& b) { return a.seq < b.seq; });
    return events;
}

static std::vector<Query> read_queries(const fs::path& path) {
    std::ifstream in(path);
    if (!in) throw std::runtime_error("Cannot read queries: " + path.string());
    std::string line;
    if (!std::getline(in, line) || line != "query_id\ttenant\tzone\tpolicy\tstart_date\tend_date\tsnapshot_seq")
        throw std::runtime_error("Unexpected queries header");
    std::vector<Query> queries;
    std::set<std::string> ids;
    while (std::getline(in, line)) {
        const auto f = split(line);
        if (f.size() != 7) throw std::runtime_error("Unexpected query field count");
        Query q{f[0], f[1], f[2], f[3], f[4], f[5], number(f[6])};
        if (!ids.insert(q.id).second) throw std::runtime_error("Repeated query ID");
        validate_date(q.start_date);
        validate_date(q.end_date);
        if (q.end_date < q.start_date) throw std::runtime_error("Reversed query dates");
        if (q.policy != "run_start" && q.policy != "attempt_start" && q.policy != "consumed" && q.policy != "ingested")
            throw std::runtime_error("Unknown policy: " + q.policy);
        queries.push_back(std::move(q));
    }
    return queries;
}

static bool same_payload(const Event& a, const Event& b) {
    return std::tie(a.event_id, a.tenant, a.run_id, a.attempt_id, a.run_started_us, a.attempt_started_us, a.consumed_us, a.tokens) ==
           std::tie(b.event_id, b.tenant, b.run_id, b.attempt_id, b.run_started_us, b.attempt_started_us, b.consumed_us, b.tokens);
}

static i64 timestamp(const Event& e, const std::string& policy) {
    if (policy == "run_start") return e.run_started_us;
    if (policy == "attempt_start") return e.attempt_started_us;
    if (policy == "consumed") return e.consumed_us;
    return e.ingested_us;
}

class CivilDate {
    bool fixed_ = false;
    i64 offset_seconds_ = 0;
public:
    explicit CivilDate(const std::string& zone) {
        if (zone.starts_with("FIXED:")) {
            fixed_ = true;
            const auto minutes = number(std::string_view(zone).substr(6));
            if (minutes < -1440 || minutes > 1440) throw std::runtime_error("Fixed offset exceeds supported day range");
            offset_seconds_ = minutes * 60;
        } else {
            const fs::path relative(zone);
            if (relative.is_absolute()) throw std::runtime_error("Zone must be relative IANA name");
            for (const auto& component : relative)
                if (component == "..") throw std::runtime_error("Parent traversal in zone");
            const char* dir = std::getenv("TZDIR");
            const fs::path root = dir && *dir ? fs::path(dir) : fs::path("/usr/share/zoneinfo");
            const fs::path tzfile = fs::canonical(root / relative);
            std::ifstream in(tzfile, std::ios::binary);
            char magic[4]{};
            if (!in.read(magic, 4) || std::string_view(magic, 4) != "TZif")
                throw std::runtime_error("Zone is not a TZif file: " + tzfile.string());
            const std::string value = ":" + tzfile.string();
            if (setenv("TZ", value.c_str(), 1) != 0) throw std::runtime_error("setenv(TZ) failed");
            tzset();
        }
    }

    std::string operator()(i64 micros) const {
        i64 seconds = micros / 1000000;
        if (micros % 1000000 < 0) --seconds; // mathematical floor, including -1 microsecond
        if (fixed_) seconds = add(seconds, offset_seconds_);
        const auto raw = static_cast<std::time_t>(seconds);
        if (static_cast<i64>(raw) != seconds) throw std::runtime_error("time_t cannot represent timestamp");
        std::tm civil{};
        const auto result = fixed_ ? gmtime_r(&raw, &civil) : localtime_r(&raw, &civil);
        if (!result) throw std::runtime_error("Timestamp conversion failed");
        const int year = civil.tm_year + 1900;
        if (year < 0 || year > 9999) throw std::runtime_error("Timestamp outside four-digit date range");
        char date[11]{};
        if (std::strftime(date, sizeof(date), "%Y-%m-%d", &civil) != 10)
            throw std::runtime_error("Date formatting failed");
        return date;
    }
};

static std::string display_key(const Event& e) { return e.tenant + ":" + e.event_id; }

int main(int argc, char** argv) {
    try {
        if (argc == 2 && std::string(argv[1]) == "--version") {
            std::cout << "temporal_oracle 1.0.0; C++20; glibc localtime_r/gmtime_r; first accepted identity snapshot\n";
            return 0;
        }
        if (argc != 5) {
            std::cerr << "usage: temporal_oracle EVENTS.tsv QUERIES.tsv OUTPUT.tsv RECEIPTS.tsv\n";
            return 2;
        }
        const auto events = read_events(argv[1]);
        const auto queries = read_queries(argv[2]);
        std::map<Key, const Event*> ledger;
        std::ofstream receipts(argv[4]);
        if (!receipts) throw std::runtime_error("Cannot write receipts");
        receipts << "seq\tevent_key\tstatus\taccepted_seq\tcanonical_ingested_us\tunique_count\tunique_tokens\tduplicate_deliveries\tconflicting_deliveries\n";
        i64 unique_tokens = 0, duplicate_count = 0, conflict_count = 0;
        for (const auto& e : events) {
            const Key key{e.tenant, e.event_id};
            const auto [position, inserted] = ledger.emplace(key, &e);
            const Event& canonical = *position->second;
            std::string status;
            if (inserted) { status = "accepted"; unique_tokens = add(unique_tokens, e.tokens); }
            else if (same_payload(canonical, e)) { status = "duplicate"; ++duplicate_count; }
            else { status = "conflict"; ++conflict_count; }
            receipts << e.seq << '\t' << display_key(e) << '\t' << status << '\t' << canonical.seq
                     << '\t' << canonical.ingested_us << '\t' << ledger.size() << '\t' << unique_tokens
                     << '\t' << duplicate_count << '\t' << conflict_count << '\n';
        }
        if (!receipts) throw std::runtime_error("Error writing receipts");
        std::ofstream out(argv[3]);
        if (!out) throw std::runtime_error("Cannot write output");
        out << "query_id\ttotal\tcount\tevent_keys\tbuckets\n";
        for (const auto& q : queries) {
            const CivilDate date(q.zone);
            i64 total = 0;
            std::vector<std::string> keys;
            std::map<std::string, i64> buckets;
            for (const auto& [key, event] : ledger) {
                (void)key;
                if (event->seq > q.snapshot_seq || (q.tenant != "*" && q.tenant != event->tenant)) continue;
                const auto civil = date(timestamp(*event, q.policy));
                if (civil < q.start_date || civil >= q.end_date) continue;
                total = add(total, event->tokens);
                keys.push_back(display_key(*event));
                buckets[civil] = add(buckets[civil], event->tokens);
            }
            std::sort(keys.begin(), keys.end());
            out << q.id << '\t' << total << '\t' << keys.size() << '\t';
            for (std::size_t i = 0; i < keys.size(); ++i) {
                if (i) out << ',';
                out << keys[i];
            }
            out << '\t';
            bool first = true;
            for (const auto& [civil, tokens] : buckets) {
                if (!first) out << ',';
                out << civil << '=' << tokens;
                first = false;
            }
            out << '\n';
        }
        if (!out) throw std::runtime_error("Error writing output");
        std::cout << "deliveries=" << events.size() << " unique_events=" << ledger.size()
                  << " unique_tokens=" << unique_tokens << " duplicates=" << duplicate_count
                  << " conflicts=" << conflict_count << " queries=" << queries.size() << '\n';
        return 0;
    } catch (const std::exception& e) {
        std::cerr << "temporal_oracle error: " << e.what() << '\n';
        return 1;
    }
}
