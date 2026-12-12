import hashlib

EXPERIMENT_ID = "button_design_v1"


def assign_variant(user_id):
    key = f"{EXPERIMENT_ID}:{user_id}"
    hash_value = hashlib.sha256(key.encode()).hexdigest()
    bucket = int(hash_value, 16) % 100

    if bucket < 50:
        return "A"
    return "B"
