import hashlib

EXPERIMENT_ID = "cta_design_v2"

USER_IDS = [f"U{i:02d}" for i in range(1, 11)]


def get_hash(user_id):
    key = f"{EXPERIMENT_ID}:{user_id}"
    return hashlib.sha256(key.encode()).hexdigest()


# 해시값을 기준으로 사용자를 정렬하고 균등 배정
sorted_users = sorted(USER_IDS, key=get_hash)

ASSIGNMENTS = {
    user_id: "A" if index < 5 else "B"
    for index, user_id in enumerate(sorted_users)
}


def assign_variant(user_id):
    return ASSIGNMENTS[user_id]
