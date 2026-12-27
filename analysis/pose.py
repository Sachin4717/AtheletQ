"""Real pose measurement with MediaPipe, and comparison with the reference clips."""
import json
import math
from functools import lru_cache
from pathlib import Path
from statistics import median

from django.conf import settings

JOINTS = ("shoulder", "elbow", "hip", "spine")
# MediaPipe landmark ids (left, right) for the three points of each angle.
ANGLES = {
    "shoulder": [(13, 11, 23), (14, 12, 24)],
    "elbow": [(11, 13, 15), (12, 14, 16)],
    "hip": [(11, 23, 25), (12, 24, 26)],
}
MIN_FRAMES = 5
CACHE = Path(__file__).with_name("reference_poses.json")


class PoseError(ValueError):
    """The video cannot be measured; the message is shown to the user."""


def _angle(a, b, c):
    u = (a.x - b.x, a.y - b.y, a.z - b.z)
    v = (c.x - b.x, c.y - b.y, c.z - b.z)
    size = math.hypot(*u) * math.hypot(*v)
    if not size:
        return None
    return math.degrees(math.acos(max(-1, min(1, sum(i * j for i, j in zip(u, v)) / size))))


def _lean(p):
    """Angle of the torso away from vertical (world y points down)."""
    x, y, z = (((getattr(p[11], k) + getattr(p[12], k)) - (getattr(p[23], k) + getattr(p[24], k))) / 2 for k in "xyz")
    return math.degrees(math.atan2(math.hypot(x, z), -y))


def _seen(points, ids):
    return all(points[i].visibility > 0.5 for i in ids)


def measure(path):
    """Return ({joint: [p10, median, p90] or None}, frames for the skeleton overlay)."""
    import cv2
    import mediapipe as mp

    capture = cv2.VideoCapture(str(path))
    fps = capture.get(cv2.CAP_PROP_FPS)
    fps = fps if 1 <= fps <= 120 else 30  # browser WebM often reports nonsense
    step = max(1, round(fps / 10))
    values = {joint: [] for joint in JOINTS}
    frames, index = [], 0
    with mp.solutions.pose.Pose(model_complexity=1) as model:
        while index < fps * 60:  # first minute only
            ok, image = capture.read()
            if not ok:
                break
            index += 1
            if (index - 1) % step:
                continue
            seconds = capture.get(cv2.CAP_PROP_POS_MSEC) / 1000
            scale = min(1, 640 / max(image.shape[:2]))
            image = cv2.resize(image, None, fx=scale, fy=scale)
            found = model.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            if not found.pose_landmarks:
                frames.append([round(seconds, 2), []])
                continue
            world = found.pose_world_landmarks.landmark
            seen = found.pose_landmarks.landmark
            frames.append([round(seconds, 2), [
                [round(p.x, 3), round(p.y, 3), int(p.visibility > 0.5)] for p in seen
            ]])
            for joint, sides in ANGLES.items():
                angles = [_angle(*(world[i] for i in ids)) for ids in sides if _seen(seen, ids)]
                angles = [a for a in angles if a is not None]
                if angles:
                    values[joint].append(sum(angles) / len(angles))
            if _seen(seen, (11, 12, 23, 24)):
                values["spine"].append(_lean(world))
    capture.release()

    def summary(data):
        if len(data) < MIN_FRAMES:
            return None
        data = sorted(data)
        return [round(data[int((len(data) - 1) * q)], 1) for q in (0.1, 0.5, 0.9)]

    return {joint: summary(values[joint]) for joint in JOINTS}, frames


@lru_cache(maxsize=1)
def references():
    """Angles of the eight bundled clips, measured once and cached on disk."""
    if CACHE.exists():
        return json.loads(CACHE.read_text())
    folder = settings.BASE_DIR / "static" / "videos"
    data = {str(n): measure(folder / f"ref{n}.mp4")[0] for n in range(1, 9)}
    CACHE.write_text(json.dumps(data))
    return data


def _differences(user, reference):
    return {j: sum(abs(a - b) for a, b in zip(user[j], reference[j])) / 3 for j in JOINTS}


def compare(user, number, closest=False):
    """Degrees of difference per joint, and the reference clip used."""
    missing = [j for j in JOINTS if not user[j]]
    if missing:
        raise PoseError(
            f"Could not see your {', '.join(missing)} clearly enough. "
            "Record with your whole body, head to knees at least, in good light."
        )
    clips = references()
    # Fill joints hidden in a clip with the median of the other clips.
    fallback = {j: [median(c[j][i] for c in clips.values() if c[j]) for i in range(3)] for j in JOINTS}
    full = {n: {j: c[j] or fallback[j] for j in JOINTS} for n, c in clips.items()}
    if closest:
        number = int(min(full, key=lambda n: sum(_differences(user, full[n]).values())))
    return _differences(user, full[str(number)]), number
