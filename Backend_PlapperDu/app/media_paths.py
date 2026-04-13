from pathlib import Path
import uuid


def _uuid_filename(filename: str) -> str:
    ext = Path(filename).suffix.lower()
    return f"{uuid.uuid4().hex}{ext}"


def _id_or_unassigned(value) -> str:
    return str(value) if value else "unassigned"


def user_avatar_upload_path(instance, filename: str) -> str:
    user_id = _id_or_unassigned(getattr(instance, "pk", None))
    return f"user/avatars/{user_id}/{_uuid_filename(filename)}"


def child_avatar_upload_path(instance, filename: str) -> str:
    child_id = _id_or_unassigned(getattr(instance, "pk", None))
    return f"user/children/avatars/{child_id}/{_uuid_filename(filename)}"


def diary_image_upload_path(instance, filename: str) -> str:
    author_id = _id_or_unassigned(getattr(instance, "author_id", None))
    child_id = _id_or_unassigned(getattr(instance, "child_id", None))
    return f"user/diary/{author_id}/child_{child_id}/{_uuid_filename(filename)}"


def challenge_icon_upload_path(instance, filename: str) -> str:
    challenge_id = _id_or_unassigned(getattr(instance, "pk", None))
    return f"curated/challenges/icons/{challenge_id}/{_uuid_filename(filename)}"


def learning_module_thumbnail_upload_path(instance, filename: str) -> str:
    module_id = _id_or_unassigned(getattr(instance, "pk", None))
    return f"curated/content/modules/{module_id}/thumbnails/{_uuid_filename(filename)}"


def module_block_upload_path(instance, filename: str) -> str:
    step_id = _id_or_unassigned(getattr(instance, "step_id", None))
    module_id = _id_or_unassigned(getattr(getattr(instance, "step", None), "module_id", None))
    return f"curated/content/modules/{module_id}/steps/{step_id}/blocks/{_uuid_filename(filename)}"


def quiz_question_video_upload_path(instance, filename: str) -> str:
    question_id = _id_or_unassigned(getattr(instance, "pk", None))
    return f"curated/content/quiz/{question_id}/videos/{_uuid_filename(filename)}"


def quiz_option_a_video_upload_path(instance, filename: str) -> str:
    question_id = _id_or_unassigned(getattr(instance, "pk", None))
    return f"curated/content/quiz/{question_id}/options/a/{_uuid_filename(filename)}"


def quiz_option_b_video_upload_path(instance, filename: str) -> str:
    question_id = _id_or_unassigned(getattr(instance, "pk", None))
    return f"curated/content/quiz/{question_id}/options/b/{_uuid_filename(filename)}"


def quiz_option_c_video_upload_path(instance, filename: str) -> str:
    question_id = _id_or_unassigned(getattr(instance, "pk", None))
    return f"curated/content/quiz/{question_id}/options/c/{_uuid_filename(filename)}"


def quiz_option_d_video_upload_path(instance, filename: str) -> str:
    question_id = _id_or_unassigned(getattr(instance, "pk", None))
    return f"curated/content/quiz/{question_id}/options/d/{_uuid_filename(filename)}"


def tutorial_image_upload_path(instance, filename: str) -> str:
    screen_id = _id_or_unassigned(getattr(instance, "screen_id", None))
    return f"curated/tutorial/images/{screen_id}/{_uuid_filename(filename)}"


def milestone_icon_upload_path(instance, filename: str) -> str:
    milestone_id = _id_or_unassigned(getattr(instance, "pk", None))
    return f"curated/gamification/milestones/{milestone_id}/{_uuid_filename(filename)}"
