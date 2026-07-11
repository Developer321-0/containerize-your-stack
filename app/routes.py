from flask import Blueprint, current_app, jsonify, request

bp = Blueprint("tasks", __name__, url_prefix="/tasks")


def _service():
    return current_app.config["task_service"]


@bp.post("")
def create_task():
    body = request.get_json(silent=True) or {}
    title = body.get("title", "")
    try:
        task = _service().create_task(title)
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify(task), 201


@bp.get("")
def list_tasks():
    return jsonify(_service().list_tasks())


@bp.get("/<int:task_id>")
def get_task(task_id: int):
    task = _service().get_task(task_id)
    if task is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(task)


@bp.delete("/<int:task_id>")
def delete_task(task_id: int):
    deleted = _service().delete_task(task_id)
    if not deleted:
        return jsonify({"error": "not found"}), 404
    return "", 204
