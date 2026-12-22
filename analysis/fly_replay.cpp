// Sparse, fixed-step replay for the public Shiu et al. v630 example.
// Independent implementation of the published equations. No Brian dependency.
// The caller transmits only the clamped input events, never the output spikes.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
using Index = std::int32_t;
using Size = std::size_t;
using List = std::vector<Index>;
constexpr Index delay = 18, refractory = 22;  // ticks of 0.1 ms
constexpr double threshold = 7.0;             // mV above rest
constexpr double unit = 0.275;                // mV per contact
constexpr Index max_ticks = 10000;

void require(bool condition) {
    if (!condition) throw std::runtime_error("Unexpected model input");
}

template<class T> void receive(std::istream& in, T* p, Size count) {
    if (count) in.read(reinterpret_cast<char*>(p), count * sizeof(T));
    require(bool(in));
}
template<class T> void send(std::ostream& out, const T* p, Size count) {
    if (count) out.write(reinterpret_cast<const char*>(p), count * sizeof(T));
    require(bool(out));
}

struct Circuit {
    Index n;
    List offsets, targets, signed_contacts;
    std::vector<bool> fixed;

    explicit Circuit(std::istream& in) {
        Index head[3];
        receive(in, head, 3);
        n = head[0];
        const Index edges = head[1], inputs = head[2];
        require(n > 0 && n <= 200000 && edges >= 0 && edges < 50000000 && inputs >= 0 && inputs <= n);
        offsets.resize(n+1);
        targets.resize(edges);
        signed_contacts.resize(edges);
        receive(in, offsets.data(), n+1);
        receive(in, targets.data(), edges);
        receive(in, signed_contacts.data(), edges);
        require(offsets.front() == 0 && offsets.back() == edges && std::is_sorted(offsets.begin(), offsets.end()));
        for (Index i : targets) require(i >= 0 && i < n);
        for (Index w : signed_contacts) require(w >= -100000 && w <= 100000);
        fixed.resize(n, false);
        List ids(inputs);
        receive(in, ids.data(), inputs);
        for (Index i : ids) {
            require(i >= 0 && i < n && !fixed[i]);
            fixed[i] = true;
        }
    }
};

struct Kernel {
    std::array<double, max_ticks+1> a{}, b{};
    Kernel() {
        for (Index j = 0; j <= max_ticks; ++j) {
            a[j] = std::exp(-0.1*j/20.);
            b[j] = std::exp(-0.1*j/5.);
        }
    }
} kernel;

struct Cell {
    double u = 0, g = 0;
    Index last = -1;    // voltage and drive stored just after this tick
    Index ready = 0;    // next tick on which input can be accepted
    void advance(Index tick) {
        const Index j = tick - last;
        const double a = kernel.a[j], b = kernel.b[j];
        u = a*u + (a-b)*g/3.;
        g *= b;
        last = tick;
    }
    bool can_fire() const {
        // The no-input solution is a^j (u + g/3) - b^j g/3.
        // For g <= 0 it cannot rise above max(0,u). For g > 0 the
        // positive part of u+g/3 is an upper bound at every later tick.
        return g > 0 && u + g/3. >= threshold - 1e-10;
    }
};

struct Memory {
    std::vector<Cell> cells;
    std::array<List, delay> pending;
    explicit Memory(Index n) : cells(n) {}

    // A temporary snapshot is local to a single process and compiler.
    // Field-by-field storage avoids writing uninitialised padding.
    void save(std::ostream& out, Index tick) const {
        send(out, &tick, 1);
        for (const auto& x : cells) {
            send(out, &x.u, 1);
            send(out, &x.g, 1);
            send(out, &x.last, 1);
            send(out, &x.ready, 1);
        }
        for (const auto& v : pending) {
            Index n = static_cast<Index>(v.size());
            send(out, &n, 1);
            send(out, v.data(), v.size());
        }
    }

    void restore(std::istream& in, Index tick, Index omit) {
        Index saved;
        receive(in, &saved, 1);
        require(saved == tick);
        for (auto& x : cells) {
            receive(in, &x.u, 1);
            receive(in, &x.g, 1);
            receive(in, &x.last, 1);
            receive(in, &x.ready, 1);
            require(x.last >= -1 && x.last < tick);
            // Apply omissions to the physical values at the same instant.
            if (omit & 3) x.advance(tick-1);
            if (omit & 1) x.u = 0;
            if (omit & 2) x.g = 0;
            if (omit & 4) x.ready = tick;
        }
        for (auto& v : pending) {
            Index n;
            receive(in, &n, 1);
            require(n >= 0 && Size(n) <= cells.size());
            v.resize(n);
            receive(in, v.data(), n);
            for (Index id : v) require(id >= 0 && Size(id) < cells.size());
            if (omit & 8) v.clear();
        }
    }
};

struct Run {
    const Circuit& graph;
    Memory mem;
    std::vector<std::int64_t> add;
    std::vector<bool> marked, active;
    List candidates, touched, emitted, output;
    Index minimum, mute, remove_edge;
    double gain;
    explicit Run(const Circuit& net, Index cutoff, Index silent, Index edge, double scale)
        : graph(net), mem(net.n), add(net.n,0), marked(net.n,false), active(net.n,false),
          minimum(cutoff), mute(silent), remove_edge(edge), gain(scale) {}

    void resume(const char* file, Index tick, Index omit) {
        {
            std::ofstream out(file, std::ios::binary | std::ios::trunc);
            mem.save(out, tick);
            out.close();
            require(bool(out));
        }
        mem = Memory(graph.n);
        candidates.clear();
        std::fill(active.begin(), active.end(), false);
        std::ifstream in(file, std::ios::binary);
        mem.restore(in, tick, omit);
        for (Index i = 0; i < graph.n; ++i) {
            if (mem.cells[i].can_fire()) {
                candidates.push_back(i);
                active[i] = true;
            }
        }
    }

    void threshold_step(Index tick) {
        Size count = 0;
        for (Index i : candidates) {
            auto& cell = mem.cells[i];
            cell.advance(tick);
            if (cell.u > threshold) {
                emitted.push_back(i);
                cell.u = cell.g = 0;
                cell.ready = tick + refractory;
            }
            active[i] = cell.can_fire();
            if (active[i]) candidates[count++] = i;
        }
        candidates.resize(count);
    }

    void deliver(Index tick) {
        auto& arriving = mem.pending[tick % delay];
        touched.clear();
        for (Index source : arriving) {
            if (source == mute) continue;
            for (Index k = graph.offsets[source]; k < graph.offsets[source+1]; ++k) {
                Index i = graph.targets[k], w = graph.signed_contacts[k];
                if (graph.fixed[i] || std::abs(w) < minimum || k == remove_edge) continue;
                if (mem.cells[i].ready > tick) continue;
                if (!marked[i]) {
                    touched.push_back(i);
                    marked[i] = true;
                }
                add[i] += w;
            }
        }
        for (Index i : touched) {
            auto& cell = mem.cells[i];
            cell.advance(tick);
            cell.g += unit * gain * add[i];
            if (!active[i] && cell.can_fire()) {
                active[i] = true;
                candidates.push_back(i);
            }
            add[i] = 0;
            marked[i] = false;
        }
        arriving.swap(emitted);
    }

    void simulate(const List& forced, Index duration, Index split, Index omit, const char* file) {
        Size at = 0;
        for (Index tick = 0; tick < duration; ++tick) {
            if (tick == split) resume(file, tick, omit);
            emitted.clear();
            while (at < forced.size() && forced[at] == tick) {
                Index id = forced[at+1];
                require(id >= 0 && id < graph.n && graph.fixed[id]);
                emitted.push_back(id);
                at += 2;
            }
            threshold_step(tick);
            for (Index i : emitted) {
                output.push_back(tick);
                output.push_back(i);
            }
            deliver(tick);
        }
        require(at == forced.size());
    }
};
} // namespace

int main(int argc, char** argv) {
    try {
        require(argc == 2);
        std::ios_base::sync_with_stdio(false);
        std::cin.tie(nullptr);
        Circuit graph(std::cin);
        while (std::cin.peek() != std::char_traits<char>::eof()) {
            Index p[9];
            receive(std::cin, p, 9);
            require(p[7] > 0 && p[8] > 0);
            const Index n = p[0], ticks = p[1], split = p[2], omit = p[3];
            require(n >= 0 && n < 1000000 && ticks > 0 && ticks <= max_ticks);
            require(split >= -1 && split < ticks && omit >= 0 && omit <= 15);
            List forced(2*n);
            receive(std::cin, forced.data(), forced.size());
            Run run(graph, p[4], p[5], p[6], double(p[7])/p[8]);
            run.simulate(forced, ticks, split, omit, argv[1]);
            Index count = static_cast<Index>(run.output.size()/2);
            send(std::cout, &count, 1);
            send(std::cout, run.output.data(), run.output.size());
            std::cout.flush();
        }
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
    return 0;
}
