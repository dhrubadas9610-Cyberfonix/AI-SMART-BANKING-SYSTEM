from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class BiometricProfile:
    user_id: str
    phone_number: str
    face_embedding: list[float]
    iris_template: str
    palm_line_template: str


def cosine_similarity(vec_a: list[float], vec_b: list[float]) -> float:
    """Calculate cosine similarity between two biometric feature vectors."""
    if not vec_a or not vec_b or len(vec_a) != len(vec_b):
        return 0.0
    dot_product = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = sum(a * a for a in vec_a) ** 0.5
    norm_b = sum(b * b for b in vec_b) ** 0.5
    if norm_a == 0.0 or norm_b == 0.0:
        return 0.0
    return dot_product / (norm_a * norm_b)


def send_high_alert(phone_number: str, alert_message: str) -> None:
    """Trigger SMS / Push / Security webhook alert to the account owner."""
    # Integrate Twilio, Firebase Cloud Messaging (FCM), or security alert API here
    print(f"[HIGH ALERT -> {phone_number}]: {alert_message}")


def authenticate_user(
    target_account: BiometricProfile,
    scanned_user_id: str,
    scanned_face_embedding: list[float],
    scanned_iris_template: str,
    scanned_palm_line_template: str,
    is_live_face: bool,
    face_threshold: float = 0.92,
) -> dict:
    """
    High-security multi-biometric login with strict account binding.
    Triggers a high alert on the target account owner's phone if verification fails.
    """
    face_score = cosine_similarity(target_account.face_embedding, scanned_face_embedding)
    face_matched = is_live_face and (face_score >= face_threshold)
    iris_matched = scanned_iris_template == target_account.iris_template
    palm_matched = scanned_palm_line_template == target_account.palm_line_template

    # Strict rule: only the owner's own face & biometrics can unlock the owner's account
    owner_identity_matched = (scanned_user_id == target_account.user_id) and face_matched

    if owner_identity_matched and iris_matched and palm_matched:
        return {
            "status": "SUCCESS",
            "message": f"Account unlocked for {target_account.user_id}.",
            "face_similarity_score": round(face_score, 4),
        }

    reasons = []
    if scanned_user_id != target_account.user_id:
        reasons.append("user_id_mismatch")
    if not is_live_face:
        reasons.append("liveness_check_failed")
    if face_score < face_threshold:
        reasons.append(f"face_mismatch(score={face_score:.2f})")
    if not iris_matched:
        reasons.append("iris_scan_mismatch")
    if not palm_matched:
        reasons.append("palm_line_mismatch")

    alert_text = (
        f"HIGH ALERT: Unauthorized biometric login attempt on account "
        f"'{target_account.user_id}'! Reasons: {', '.join(reasons)}."
    )
    send_high_alert(target_account.phone_number, alert_text)

    return {
        "status": "ACCESS_DENIED",
        "message": "Biometric verification failed. High alert sent to account owner.",
        "reasons": reasons,
    }


# --- Example Usage ---
if __name__ == "__main__":
    friend_account = BiometricProfile(
        user_id="friend_rahul_01",
        phone_number="+919800000001",
        face_embedding=[0.91, 0.12, 0.85, 0.44],
        iris_template="IRIS_HASH_RAHUL_991",
        palm_line_template="PALM_LINES_HASH_RAHUL_774",
    )

    # Attempt 1: Your face trying to access your friend's account
    result = authenticate_user(
        target_account=friend_account,
        scanned_user_id="friend_rahul_01",
        scanned_face_embedding=[0.91, 0.12, 0.85, 0.44],
        scanned_iris_template="IRIS_HASH_RAHUL_991",
        scanned_palm_line_template="PALM_LINES_HASH_RAHUL_774",
        is_live_face=True,
    )
    print("Result:", result)