import os

from ab_test import assign_variant


def is_enabled(flag_name):
    return os.getenv(flag_name, "false").lower() == "true"


def get_feature_flags(user_id):
    variant = assign_variant(user_id)

    return {
        "IMPROVED_CTA": (
            is_enabled("IMPROVED_CTA") and variant == "B"
        )
    }
