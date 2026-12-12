import os


def is_enabled(flag_name):
    return os.getenv(flag_name, "false").lower() == "true"


def get_feature_flags(user_id, role):
    beta_users = os.getenv("BETA_USERS", "user02").split(",")
    beta_users = [user.strip() for user in beta_users]

    return {
        "NEW_UI": is_enabled("NEW_UI"),
        "BETA_FEATURE": (
            is_enabled("BETA_FEATURE") and user_id in beta_users
        ),
        "ADMIN_DASHBOARD": (
            is_enabled("ADMIN_DASHBOARD") and role == "admin"
        ),
    }
