
from pathlib import Path
import cv2
import mediapipe as mp

from mediapipe.tasks import python
from mediapipe.tasks.python import vision


def analyze_body_image(image_path, output_path):
    """Detect body landmarks and calculate relative pixel proportions."""

    image = cv2.imread(str(image_path))

    if image is None:
        raise ValueError("The person image could not be opened.")

    height, width = image.shape[:2]

    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

    # Load MediaPipe Tasks model
    project_root = Path(__file__).resolve().parent.parent
    model_path = project_root / "models" / "pose_landmarker_lite.task"

    if not model_path.exists():
        raise FileNotFoundError(
            "Body detection model not found in the models folder."
        )

    base_options = python.BaseOptions(
        model_asset_path=str(model_path)
    )

    options = vision.PoseLandmarkerOptions(
        base_options=base_options,
        running_mode=vision.RunningMode.IMAGE,
        num_poses=1,
        min_pose_detection_confidence=0.5,
        min_pose_presence_confidence=0.5
    )

    with vision.PoseLandmarker.create_from_options(options) as detector:

        mp_image = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=rgb_image
        )

        result = detector.detect(mp_image)

    if not result.pose_landmarks:
        raise ValueError(
            "No clear body pose was detected. Upload a front-facing "
            "photo with your head, shoulders and legs visible."
        )

    landmarks = result.pose_landmarks[0]

    def point(index):
        landmark = landmarks[index]

        visibility = getattr(landmark, "visibility", 1.0)

        if visibility is not None and visibility < 0.35:
            return None

        return (
            landmark.x * width,
            landmark.y * height
        )

    left_shoulder = point(11)
    right_shoulder = point(12)
    left_hip = point(23)
    right_hip = point(24)

    if not all((
        left_shoulder,
        right_shoulder,
        left_hip,
        right_hip
    )):
        raise ValueError(
            "Shoulders and hips were not clearly visible. "
            "Please upload a front-facing photo."
        )

    def distance(a, b):
        return (
            (a[0] - b[0]) ** 2 +
            (a[1] - b[1]) ** 2
        ) ** 0.5

    shoulder_width = distance(
        left_shoulder,
        right_shoulder
    )

    hip_width = distance(
        left_hip,
        right_hip
    )

    shoulder_mid = (
        (left_shoulder[0] + right_shoulder[0]) / 2,
        (left_shoulder[1] + right_shoulder[1]) / 2
    )

    hip_mid = (
        (left_hip[0] + right_hip[0]) / 2,
        (left_hip[1] + right_hip[1]) / 2
    )

    torso_length = distance(shoulder_mid, hip_mid)

    if torso_length <= 0:
        raise ValueError(
            "Could not calculate body proportions."
        )

    # Draw body landmarks and basic skeleton preview
    annotated = image.copy()

    connections = [
        (11, 12),
        (11, 13), (13, 15),
        (12, 14), (14, 16),
        (11, 23), (12, 24),
        (23, 24),
        (23, 25), (25, 27),
        (24, 26), (26, 28)
    ]

    for start, end in connections:
        p1 = point(start)
        p2 = point(end)

        if p1 and p2:
            cv2.line(
                annotated,
                tuple(map(int, p1)),
                tuple(map(int, p2)),
                (0, 255, 0),
                2
            )

    for landmark in landmarks:
        x = int(landmark.x * width)
        y = int(landmark.y * height)

        if 0 <= x < width and 0 <= y < height:
            cv2.circle(
                annotated,
                (x, y),
                4,
                (0, 0, 255),
                -1
            )

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    if not cv2.imwrite(str(output_path), annotated):
        raise ValueError(
            "Could not save the body-analysis preview."
        )

    return {
        "shoulder_width_px": round(shoulder_width, 1),
        "hip_width_px": round(hip_width, 1),
        "torso_length_px": round(torso_length, 1),
        "shoulder_to_torso_ratio": round(
            shoulder_width / torso_length, 2
        ),
        "hip_to_torso_ratio": round(
            hip_width / torso_length, 2
        ),
        "preview_filename": output_path.name,
        "note": (
            "These are relative measurements in pixels, "
            "not centimetres or exact clothing sizes."
        )
    }
