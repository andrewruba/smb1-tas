#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <set>
#include <string>
#include <tuple>
#include <unordered_set>
#include <vector>

using namespace std;
struct MovementState {
    int x = 640, y = 80, vx = 0, x_force = 0, cached_speed = 0, facing = 1, moving = 0, running_flag = 0,
        timer = 0, state = 0, vy = 0, y_force = 0, y_fraction = 0, gravity = 0, fall_force = 40, prev = 0,
        collision_mask = 3, jumped = 0;
};
struct PackedState {
    uint64_t a = 0, b = 0;
    bool operator==(const PackedState &) const = default;
};
struct Hash {
    size_t operator()(PackedState k) const {
        uint64_t x = k.a ^ (k.b * 0x9e3779b97f4a7c15ULL);
        x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
        x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
        return x ^ (x >> 31);
    }
};
PackedState pack(MovementState s) {
    PackedState k;
    auto store = [](uint64_t &word, int &offset, int value, int bits) {
        word |= (uint64_t(value) & ((1ULL << bits) - 1)) << offset;
        offset += bits;
    };
    int n = 0;
    store(k.a, n, s.x, 12);
    store(k.a, n, s.y + 32, 9);
    store(k.a, n, s.vx + 40, 7);
    store(k.a, n, s.x_force, 8);
    store(k.a, n, s.cached_speed, 6);
    store(k.a, n, s.facing, 2);
    store(k.a, n, s.moving, 2);
    store(k.a, n, s.running_flag, 1);
    store(k.a, n, s.timer, 4);
    store(k.a, n, s.state, 2);
    store(k.a, n, s.vy + 8, 5);
    n = 0;
    store(k.b, n, s.y_force, 8);
    store(k.b, n, s.y_fraction, 8);
    store(k.b, n, s.gravity, 8);
    store(k.b, n, s.fall_force, 8);
    store(k.b, n, s.prev, 1);
    store(k.b, n, s.collision_mask, 2);
    store(k.b, n, s.jumped, 1);
    return k;
}
MovementState unpack(PackedState k) {
    MovementState s;
    auto load = [](uint64_t word, int &offset, int bits) {
        int v = (word >> offset) & ((1ULL << bits) - 1);
        offset += bits;
        return v;
    };
    int n = 0;
    s.x = load(k.a, n, 12);
    s.y = load(k.a, n, 9) - 32;
    s.vx = load(k.a, n, 7) - 40;
    s.x_force = load(k.a, n, 8);
    s.cached_speed = load(k.a, n, 6);
    s.facing = load(k.a, n, 2);
    s.moving = load(k.a, n, 2);
    s.running_flag = load(k.a, n, 1);
    s.timer = load(k.a, n, 4);
    s.state = load(k.a, n, 2);
    s.vy = load(k.a, n, 5) - 8;
    n = 0;
    s.y_force = load(k.b, n, 8);
    s.y_fraction = load(k.b, n, 8);
    s.gravity = load(k.b, n, 8);
    s.fall_force = load(k.b, n, 8);
    s.prev = load(k.b, n, 1);
    s.collision_mask = load(k.b, n, 2);
    s.jumped = load(k.b, n, 1);
    return s;
}
bool solid(int x, int y) {
    if (x < 0 || x >= 176)
        return false;
    if (y >= 32 && y < 48)
        return true;
    if (y < 112 || y > 223)
        return false;
    int east = min(96, 48 + 16 * ((y - 112) / 16));
    return x < east;
}
int div_floor_256(int n) { return n >= 0 ? n / 256 : -((-n + 255) / 256); }

MovementState step(MovementState s, int pad, uint64_t *roof = nullptr) {
    bool ground = s.state == 0, A = (pad & 128) != 0;
    int lr = pad & 3;
    if (ground && (pad & 4) && lr)
        lr = 0;
    bool launch = ground && A && !s.prev;
    if (launch) {
        s.state = 1;
        s.y_force = s.y_fraction = 0;
        s.jumped = 1;
        if (s.cached_speed >= 25) {
            s.vy = -5;
            s.gravity = 40;
            s.fall_force = 144;
        } else if (s.cached_speed >= 16) {
            s.vy = -4;
            s.gravity = 30;
            s.fall_force = 96;
        } else {
            s.vy = -4;
            s.gravity = 32;
            s.fall_force = 112;
        }
    }
    ground = s.state == 0;
    s.timer = max(0, s.timer - 1);
    bool groundRun = ground && lr == s.moving;
    bool running = (groundRun && ((pad & 64) || s.timer)) || (!ground && s.cached_speed >= 25);
    if (groundRun && (pad & 64))
        s.timer = 10;
    int lim = running ? 40 : 24, friction = running                                    ? 228
                                            : (s.running_flag || s.cached_speed >= 33) ? 208
                                                                                       : 152;
    if (s.facing != s.moving)
        friction *= 2;
    if (ground) {
        if (s.cached_speed >= 28)
            s.running_flag = 1;
        else if (pad & 127) {
            if ((pad & 3) == s.moving)
                s.running_flag = 0;
            else if (s.cached_speed < 11) {
                s.moving = s.facing;
                s.vx = s.x_force = 0;
            }
        }
        if (lr)
            s.facing = lr;
    }
    if (ground || lr) {
        int active = lr & s.collision_mask;
        if (active || s.vx) {
            bool plus = active ? (active & 1) != 0 : s.vx < 0;
            int total = s.x_force + (plus ? friction : -friction), delta = div_floor_256(total);
            s.x_force = total - 256 * delta;
            s.vx = plus ? min(lim, s.vx + delta) : max(-lim, s.vx + delta);
        }
        s.cached_speed = abs(s.vx);
    }
    s.x += s.vx;
    if (s.vx)
        s.moving = s.vx > 0 ? 1 : 2;
    if (!ground) {
        if (s.state == 2 || s.vy >= 0 || !((s.prev && A) || launch))
            s.gravity = s.fall_force;
        int total = s.y_fraction + s.y_force;
        s.y += s.vy + total / 256;
        s.y_fraction = total % 256;
        total = s.y_force + s.gravity;
        s.vy += total / 256;
        s.y_force = total % 256;
        if (s.vy >= 4 && s.y_force >= 128) {
            s.vy = 4;
            s.y_force = 0;
        }
    }
    s.prev = A;
    if (ground)
        s.state = 2;
    // Background collision is active on player page 1 only.
    if (s.y < 0 || s.y > 255)
        return s;
    s.collision_mask = 3;
    if (s.y >= 207)
        return s;
    int px = s.x / 16;
    auto impede = [&](int direction) {
        if (direction == 1) {
            if (s.vx >= 0) {
                s.x -= 16;
                s.vx = 0;
            }
            s.collision_mask &= 2;
        } else {
            if (s.vx <= 0) {
                s.x += 16;
                s.vx = 0;
            }
            s.collision_mask &= 1;
        }
    };
    if (s.y >= 16 && s.vy < 0 && (s.y & 15) >= 4 && solid(px + 8, s.y + 18)) {
        if (roof && s.y + 18 < 48)
            ++*roof;
        s.vy = 1;
    }
    if (s.y < 207 && s.vy >= 0 && (solid(px + 3, s.y + 32) || solid(px + 12, s.y + 32))) {
        if ((s.y & 15) >= 5) {
            impede(s.moving);
            return s;
        }
        s.y &= 240;
        s.vy = s.y_force = 0;
        s.state = 0;
    }
    // Small Mario's two samples share Y+24 on each side.
    // The lower sample remains eligible starting at player Y8.
    if (s.y >= 8 && s.y < 208) {
        if (solid(px + 2, s.y + 24))
            impede(2);
        else if (solid(px + 13, s.y + 24))
            impede(1);
    }
    return s;
}

bool validate(const string &path) {
    ifstream input(path);
    MovementState expected;
    bool prev = false;
    int pad, frame, checks = 0, bad = 0;
    while (input >> frame >> pad) {
        MovementState s;
        input >> s.x >> s.y >> s.vx >> s.x_force >> s.cached_speed >> s.facing >> s.moving >>
            s.running_flag >> s.timer >> s.state >> s.vy >> s.y_force >> s.y_fraction >> s.gravity >>
            s.fall_force >> s.prev >> s.collision_mask;
        if (prev) {
            MovementState p = step(expected, pad);
            p.jumped = 0;
            if (pack(p) != pack(s)) {
                if (bad < 5) {
                    auto show = [](MovementState a) {
                        for (int n : {a.x, a.y, a.vx, a.x_force, a.cached_speed, a.facing, a.moving,
                                      a.running_flag, a.timer, a.state, a.vy, a.y_force, a.y_fraction,
                                      a.gravity, a.fall_force, a.prev, a.collision_mask})
                            cerr << n << ',';
                    };
                    cerr << path << " " << frame << " expected ";
                    show(p);
                    cerr << " observed ";
                    show(s);
                    cerr << '\n';
                }
                bad++;
            }
            checks++;
        }
        expected = s;
        prev = true;
    }
    cout << path << " validated_updates " << checks << " differing " << bad << endl;
    return checks > 0 && bad == 0;
}

int main(int argc, char **argv) {
    const bool include_first_two = argc > 1 && string(argv[1]) == "--all-starts";
    for (int i = include_first_two ? 2 : 1; i < argc; i++)
        if (!validate(argv[i]))
            return 2;
    const int start = 15223, finish = 15263, target = 1480;
    int optimistic[41][41] = {};
    for (int n = 1; n <= 40; n++)
        for (int v = 0; v <= 40; v++) {
            int v2 = min(40, v + 2);
            optimistic[n][v] = max(v2 + optimistic[n - 1][v2], 16 + optimistic[n - 1][0]);
        }
    std::vector<int> grounded, air;
    std::set<tuple<int, int, bool, bool, bool>> seen;
    for (int A : {0, 128})
        for (int B : {0, 64})
            for (int U : {0, 8})
                for (int D : {0, 4})
                    for (int lr = 0; lr < 4; lr++) {
                        int pad = A + B + U + D + lr;
                        auto key = tuple{lr, D ? 0 : lr, (pad & 127) != 0, B != 0, A != 0};
                        if (seen.insert(key).second)
                            grounded.push_back(pad);
                    }
    for (int A : {0, 128})
        for (int lr = 0; lr < 4; lr++)
            air.push_back(A + lr);
    unordered_set<PackedState, Hash> layer{pack(MovementState())}, next;
    int peak = 0;
    uint64_t transitions = 0, roof = 0;
    for (int f = start + 1; f <= finish; f++) {
        next.clear();
        next.reserve(layer.size() * 2);
        int optimisticBest = 0, physicalBest = 0;
        int accepted = 0, nogap = 0;
        for (PackedState k : layer) {
            MovementState s = unpack(k);
            auto &pads = s.state == 0 ? grounded : air;
            for (int pad : pads) {
                if (!include_first_two && f < 15226 && s.state == 0 && (pad & 128) && !s.prev)
                    continue;
                MovementState p = step(s, pad, &roof);
                transitions++;
                if (p.x < 0) {
                    // A left screen clamp at X0 cannot create a leader at this late point.
                    if (optimistic[finish - f][max(0, p.vx)] >= target) {
                        cerr << "reachable left clamp needs explicit transition at " << f << endl;
                        return 4;
                    }
                    continue;
                }
                int ub = p.x + optimistic[finish - f][max(0, p.vx)];
                optimisticBest = max(optimisticBest, ub);
                physicalBest = max(physicalBest, p.x);
                if (ub < target)
                    continue;
                if (next.insert(pack(p)).second) {
                    accepted += p.jumped;
                    nogap += !p.jumped;
                }
            }
        }
        cout << f << " retained " << next.size() << " jumped " << accepted << " unjumped " << nogap
             << " physical_max_in_expansion " << physicalBest / 16.0 << " optimistic_max_in_expansion "
             << optimisticBest / 16.0 << " transitions " << transitions << endl;
        peak = max(peak, int(next.size()));
        if (next.size() > 2600000 || transitions > 220000000) {
            cerr << "arithmetic ceiling reached; no proof" << endl;
            return 3;
        }
        layer.swap(next);
        if (layer.empty())
            break;
    }
    cout << "final " << layer.size() << " peak " << peak << " transitions " << transitions
         << " roof_head_contacts " << roof << endl;
}
