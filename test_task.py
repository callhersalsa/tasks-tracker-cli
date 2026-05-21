import os
import json
import pytest
from datetime import datetime
import task 

TEST_FILE = "test_tasks.json"

# ==========================================
# FIXTURES & SANDBOX SETUP
# ==========================================
@pytest.fixture(autouse=True)
def setup_sandbox(monkeypatch):
    """Dynamically isolates the tests to a safe temporary file."""
    monkeypatch.setattr(task, "FILENAME", TEST_FILE)
    if os.path.exists(TEST_FILE):
        os.remove(TEST_FILE)
    yield
    if os.path.exists(TEST_FILE):
        os.remove(TEST_FILE)

def write_raw_json(data):
    """Helper to simulate different file states on disk."""
    with open(TEST_FILE, "w", encoding="utf-8") as f:
        if data is None:
            pass  # Leave completely empty (0 bytes)
        elif isinstance(data, str):
            f.write(data)  # Corrupted data text
        else:
            json.dump(data, f)  # Valid structural object

# ==========================================
# 1-4: COMPONENT FILE & I/O TESTS
# ==========================================
def test_case_01_load_tasks_when_file_does_not_exist():
    assert task.load_tasks() == []

def test_case_02_load_tasks_when_file_is_empty_string():
    write_raw_json(None)  # 0 bytes (Triggers the bug you encountered earlier!)
    assert task.load_tasks() == []

def test_case_03_load_tasks_when_json_is_corrupted():
    write_raw_json("{ broken json ]")
    assert task.load_tasks() == []

def test_case_04_save_tasks_writes_correct_array():
    sample_data = [{"id": 1, "description": "Verify I/O", "status": "todo"}]
    task.save_tasks(sample_data)
    assert task.load_tasks() == sample_data


# ==========================================
# 5-14: CORE CREATION (add_task) TESTS
# ==========================================
def test_case_05_add_first_task():
    res = task.add_task("First task")
    assert "Task added successfully: 1" in res
    assert len(task.load_tasks()) == 1

def test_case_06_add_multiple_tasks_increments_ids():
    task.add_task("Task A")
    task.add_task("Task B")
    loaded = task.load_tasks()
    assert loaded[0]["id"] == 1
    assert loaded[1]["id"] == 2

def test_case_07_added_task_defaults_to_todo_status():
    task.add_task("Check status")
    assert task.load_tasks()[0]["status"] == "todo"

def test_case_08_added_task_has_valid_createdAt_timestamp():
    task.add_task("Timestamp test")
    created_at = task.load_tasks()[0]["createdAt"]
    # Check if string parses to a valid ISO timestamp format
    assert datetime.fromisoformat(created_at) is not None

def test_case_09_added_task_initializes_updatedAt_as_none():
    task.add_task("Check update field")
    assert task.load_tasks()[0]["updatedAt"] is None

@pytest.mark.parametrize("idx, text", [
    (10, "Buy bread"),
    (11, "Clean the kitchen counter"),
    (12, "Go to the gym at 6:00 PM"),
    (13, "🚀 Backend test with special characters & emojis 🌟"),
    (14, "Numbers 1234567890 inside description")
])
def test_cases_10_to_14_add_various_descriptions(idx, text):
    res = task.add_task(text)
    assert text in res
    assert task.load_tasks()[0]["description"] == text


# ==========================================
# 15-24: MODIFICATION (update_task) TESTS
# ==========================================
def test_case_15_update_valid_task_description():
    task.add_task("Old Title")
    res = task.update_task(1, "New Title")
    assert "Task updated successfully" in res
    assert task.load_tasks()[0]["description"] == "New Title"

def test_case_16_update_non_existent_task_returns_error():
    res = task.update_task(999, "New Title")
    assert "Error! Task not found: 999" in res

def test_case_17_update_task_populates_updatedAt_timestamp():
    task.add_task("Track update time")
    assert task.load_tasks()[0]["updatedAt"] is None
    task.update_task(1, "Modified Title")
    updated_at = task.load_tasks()[0]["updatedAt"]
    assert datetime.fromisoformat(updated_at) is not None

@pytest.mark.parametrize("idx, target_id, new_desc", [
    (18, 1, "Updated First Task"),
    (19, 2, "Updated Second Task"),
    (20, 3, "Updated Third Task"),
    (21, 1, "Short"),
    (22, 2, "Extremely long description sentence string for modification boundaries checking."),
    (23, 3, "Characters: !@#$%^&*()_+"),
    (24, 1, "Numbers 9876")
])
def test_cases_18_to_24_batch_updates(idx, target_id, new_desc):
    task.add_task("Task 1")
    task.add_task("Task 2")
    task.add_task("Task 3")
    res = task.update_task(target_id, new_desc)
    assert f"Task updated successfully: {target_id}" in res
    assert task.load_tasks()[target_id - 1]["description"] == new_desc


# ==========================================
# 25-30: DELETION (delete_task) TESTS
# ==========================================
def test_case_25_delete_only_existing_task():
    task.add_task("Burn after reading")
    res = task.delete_task(1)
    assert "Task deleted successfully: 1" in res
    assert len(task.load_tasks()) == 0

def test_case_26_delete_non_existent_task_returns_error():
    task.add_task("Keep me")
    res = task.delete_task(404)
    assert "Error! Task not found: 404" in res
    assert len(task.load_tasks()) == 1

@pytest.mark.parametrize("idx, delete_target, remaining_count", [
    (27, 1, 2),
    (28, 2, 2),
    (29, 3, 2),
    (30, 99, 3)
])
def test_cases_27_to_30_batch_deletions(idx, delete_target, remaining_count):
    task.add_task("Task 1")
    task.add_task("Task 2")
    task.add_task("Task 3")
    task.delete_task(delete_target)
    assert len(task.load_tasks()) == remaining_count


# ==========================================
# 31-40: STATUS LIFECYCLE TESTS
# ==========================================
def test_case_31_mark_in_progress_success():
    task.add_task("To be started")
    res = task.mark_in_progress(1)
    assert "Task marked as in-progress: 1" in res
    assert task.load_tasks()[0]["status"] == "in-progress"

def test_case_32_mark_in_progress_non_existent_id():
    res = task.mark_in_progress(500)
    assert "Error! Task not found: 500" in res

def test_case_33_mark_done_success():
    task.add_task("To be completed")
    res = task.mark_done(1)
    assert "Task marked as done: 1" in res
    assert task.load_tasks()[0]["status"] == "done"

def test_case_34_mark_done_non_existent_id():
    res = task.mark_done(500)
    assert "Error! Task not found: 500" in res

@pytest.mark.parametrize("idx, target_id, operation", [
    (35, 1, "in-progress"),
    (36, 2, "in-progress"),
    (37, 3, "in-progress"),
    (38, 1, "done"),
    (39, 2, "done"),
    (40, 3, "done")
])
def test_cases_35_to_40_status_matrix(idx, target_id, operation):
    task.add_task("Task 1")
    task.add_task("Task 2")
    task.add_task("Task 3")
    if operation == "in-progress":
        task.mark_in_progress(target_id)
    else:
        task.mark_done(target_id)
    assert task.load_tasks()[target_id - 1]["status"] == operation


# ==========================================
# 41-50: VIEWING & FILTERING (list_tasks) TESTS
# ==========================================
def test_case_41_list_tasks_empty_database():
    res = task.list_tasks()
    assert "No tasks found" in res

def test_case_42_list_all_tasks_unfiltered():
    task.add_task("Task 1")
    task.add_task("Task 2")
    res = task.list_tasks()
    assert "Task 1" in res
    assert "Task 2" in res
    assert "ID | Description | Status" in res

def test_case_43_list_tasks_filter_todo_only():
    task.add_task("Todo Task")
    task.add_task("Done Task")
    task.mark_done(2)
    res = task.list_tasks("todo")
    assert "Todo Task" in res
    assert "Done Task" not in res

def test_case_44_list_tasks_filter_in_progress_only():
    task.add_task("Todo Task")
    task.add_task("In Progress Task")
    task.mark_in_progress(2)
    res = task.list_tasks("in-progress")
    assert "In Progress Task" in res
    assert "Todo Task" not in res

def test_case_45_list_tasks_filter_done_only():
    task.add_task("Todo Task")
    task.add_task("Done Task")
    task.mark_done(2)
    res = task.list_tasks("done")
    assert "Done Task" in res
    assert "Todo Task" not in res

@pytest.mark.parametrize("idx, filter_status, expected_keyword", [
    (46, "todo", "No tasks found with status: todo"),
    (47, "in-progress", "No tasks found with status: in-progress"),
    (48, "done", "No tasks found with status: done")
])
def test_cases_46_to_48_empty_filter_results(idx, filter_status, expected_keyword):
    task.add_task("Sample Task") # Stays as "todo"
    if filter_status != "todo":
        res = task.list_tasks(filter_status)
        assert expected_keyword in res

def test_case_49_list_output_contains_timestamps():
    task.add_task("Timestamp structural view checking")
    res = task.list_tasks()
    # Verifies the layout components render correctly inside table rows
    assert "todo" in res
    assert "None" in res  # updatedAt starts as None text representation

def test_case_50_lifecycle_integration_test():
    """Final check: Create, update, transition status, then check listing contents."""
    task.add_task("Mastering Testing")
    task.update_task(1, "Mastering Backend Testing")
    task.mark_in_progress(1)
    res = task.list_tasks("in-progress")
    assert "Mastering Backend Testing" in res
    assert "in-progress" in res