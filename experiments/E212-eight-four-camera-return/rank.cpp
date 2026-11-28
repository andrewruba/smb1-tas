#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <vector>

namespace {
constexpr int cap = 40;
constexpr int pixels = 16;
constexpr int unreachable = 30000;
constexpr int speed_count = 2 * cap + 1;

struct Move {
    int speed;
    int fraction;
    int advance;
};

std::vector<Move> relaxed_moves(int speed, int fraction) {
    std::array<bool, speed_count> allowed{};
    const auto allow = [&](int next) { allowed[next + cap] = true; };
    for (int change = -2; change <= 2; ++change)
        allow(std::clamp(speed + change, -cap, cap));
    if (speed > 24) allow(24);
    if (speed < -24) allow(-24);
    if (speed >= -10 && speed <= 10)
        for (int next = -2; next <= 2; ++next) allow(next);

    std::vector<Move> moves;
    for (int next = -cap; next <= cap; ++next) {
        if (!allowed[next + cap]) continue;
        const int total = fraction + next;
        moves.push_back({next, (total % pixels + pixels) % pixels, std::max(0, total / pixels)});
    }
    return moves;
}
}  // namespace

int main(int argc, char** argv) {
    if (argc != 4) return 1;
    const int horizon = std::stoi(argv[1]);
    const int max_owed = std::stoi(argv[2]);
    if (horizon < 0 || horizon > 100 || max_owed < 0 || max_owed > 120) return 1;
    const auto index = [](int owed, int speed, int fraction) {
        return (owed * speed_count + speed + cap) * pixels + fraction;
    };
    const int size = (max_owed + 1) * speed_count * pixels;
    std::vector<int16_t> previous(size, unreachable), next(size);
    std::fill_n(previous.begin(), speed_count * pixels, 0);
    std::array<std::vector<Move>, speed_count * pixels> moves;
    for (int speed = -cap; speed <= cap; ++speed)
        for (int fraction = 0; fraction < pixels; ++fraction)
            moves[index(0, speed, fraction)] = relaxed_moves(speed, fraction);

    std::ofstream file(argv[3], std::ios::binary);
    std::vector<char> encoded(2 * size);
    for (int frame = 0; frame <= horizon; ++frame) {
        for (int i = 0; i < size; ++i) {
            const auto value = static_cast<uint16_t>(previous[i]);
            encoded[2 * i] = static_cast<char>(value & 255);
            encoded[2 * i + 1] = static_cast<char>(value >> 8);
        }
        file.write(encoded.data(), encoded.size());
        if (frame == horizon) break;
        for (int owed = 0; owed <= max_owed; ++owed) {
            for (int speed = -cap; speed <= cap; ++speed) {
                for (int fraction = 0; fraction < pixels; ++fraction) {
                    int best = unreachable;
                    for (const auto& move : moves[index(0, speed, fraction)]) {
                        const int remaining = std::max(0, owed - move.advance);
                        const int tail = previous[index(remaining, move.speed, move.fraction)];
                        if (tail != unreachable) best = std::min(best, move.speed + tail);
                    }
                    next[index(owed, speed, fraction)] = best;
                }
            }
        }
        previous.swap(next);
    }
    if (!file) {
        std::cerr << "Unable to write ranking table\n";
        return 1;
    }
}
