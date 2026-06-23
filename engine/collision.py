import math


def point_distance(ax, ay, bx, by):
    return math.hypot(ax - bx, ay - by)


def segment_point_distance(a, b, p):
    ax, ay = a
    bx, by = b
    px, py = p
    dx = bx - ax
    dy = by - ay
    length_sq = dx * dx + dy * dy

    if length_sq == 0:
        return point_distance(ax, ay, px, py)

    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length_sq))
    closest_x = ax + t * dx
    closest_y = ay + t * dy
    return point_distance(closest_x, closest_y, px, py)


def trail_hits_circle(trail, center, radius, max_segment_length=190):
    if not trail:
        return False

    if point_distance(trail[-1][0], trail[-1][1], center[0], center[1]) <= radius:
        return True

    for index in range(1, len(trail)):
        segment_length = point_distance(
            trail[index - 1][0],
            trail[index - 1][1],
            trail[index][0],
            trail[index][1],
        )
        if segment_length > max_segment_length:
            continue
        if segment_point_distance(trail[index - 1], trail[index], center) <= radius:
            return True
    return False
