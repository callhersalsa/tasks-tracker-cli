import json
import sys
import os
from datetime import datetime

FILENAME = "tasks.json"

def load_tasks():
    if not os.path.exists(FILENAME):
        return []
    with open(FILENAME, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []

def save_tasks(task):
    with open(FILENAME, "w", encoding="utf-8") as f:
        json.dump(task, f, indent=4)

def add_task(description):
    tasks = load_tasks()
    task_id = len(tasks) + 1
    task = {
        "id": task_id,
        "description": description,
        "status": "todo",
        "createdAt": datetime.now().isoformat(),
        "updatedAt": None
    }

    tasks.append(task)
    save_tasks(tasks)
    
    return f"Task added successfully: {task_id}, {description}"

def update_task(task_id, description=None):
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            if description:
                task["description"] = description
            task["updatedAt"] = datetime.now().isoformat()
            save_tasks(tasks)
            return f"Task updated successfully: {task_id}, {description}"
    return f"Error! Task not found: {task_id}"

def delete_task(task_id):
    tasks = load_tasks()
    deleted_tasks = [task for task in tasks if task["id"] != task_id]
    if len(deleted_tasks) == len(tasks):
        return f"Error! Task not found: {task_id}"
    save_tasks(deleted_tasks)
    return f"Task deleted successfully: {task_id}"

def mark_in_progress(task_id):
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task["status"] = "in-progress"
            task["updatedAt"] = datetime.now().isoformat()
            save_tasks(tasks)
            return f"Task marked as in-progress: {task_id}"
    return f"Error! Task not found: {task_id}"

def mark_done(task_id):
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task["status"] = "done"
            task["updatedAt"] = datetime.now().isoformat()
            save_tasks(tasks)
            return f"Task marked as done: {task_id}"
    return f"Error! Task not found: {task_id}"

def list_tasks(status=None):
    tasks = load_tasks()
    if not tasks:
        return "No tasks found. Add your first task using the 'add' command."
    
    if status:
        tasks = [task for task in tasks if task["status"] == status]
        if not tasks:
            return f"No tasks found with status: {status}"
    
    result = "ID | Description | Status | Created At | Updated At\n"
    result += "-" * 60 + "\n"
    for task in tasks:
        result += f"{task['id']} | {task['description']} | {task['status']} | {task['createdAt']} | {task['updatedAt']}\n"
    return result

def print_help():
    print("""
Task Tracker CLI - Usage Guide
----------------------------------
python task.py add "[description]"   - Add a new task
python task.py update <id> "[description]" - Update task description
python task.py delete <id>           - Delete a task
python task.py mark-in-progress <id> - Mark a task as in-progress
python task.py mark-done <id>        - Mark a task as done
python task.py list                  - List all tasks
python task.py list [status]         - Filter tasks (todo, in-progress, done)
python task.py --help                  - Show this help message
""")

def main():
    if len(sys.argv) < 2:
        print("Usage: python task.py <command> [arguments]")
        return
    
    command = sys.argv[1]
    
    if command == "add":
        if len(sys.argv) < 3:
            print("Usage: python task.py add <description>")
            return
        description = " ".join(sys.argv[2:])
        print(add_task(description))
    
    elif command == "update":
        if len(sys.argv) < 4:
            print("Usage: python task.py update <id> <description>")
            return
        try:
            task_id = int(sys.argv[2])
        except ValueError:
            print("Error! Task ID must be an integer.")
            return
        description = " ".join(sys.argv[3:])
        print(update_task(task_id, description))
    
    elif command == "delete":
        if len(sys.argv) < 3:
            print("Usage: python task.py delete <id>")
            return
        try:
            task_id = int(sys.argv[2])
        except ValueError:
            print("Error! Task ID must be an integer.")
            return
        print(delete_task(task_id))
    
    elif command == "mark-in-progress":
        if len(sys.argv) < 3:
            print("Usage: python task.py mark-in-progress <id>")
            return
        try:
            task_id = int(sys.argv[2])
        except ValueError:
            print("Error! Task ID must be an integer.")
            return
        print(mark_in_progress(task_id))
    
    elif command == "mark-done":
        if len(sys.argv) < 3:
            print("Usage: python task.py mark-done <id>")
            return
        try:
            task_id = int(sys.argv[2])
        except ValueError:
            print("Error! Task ID must be an integer.")
            return
        print(mark_done(task_id))
    
    elif command == "list":
        status = None
        if len(sys.argv) >= 3:
            status = sys.argv[2]
            if status not in ["todo", "in-progress", "done"]:
                print("Error! Invalid status. Use 'todo', 'in-progress', or 'done'.")
                return
        result = list_tasks(status)
        if result:
            print(result)
            return
    
    elif command in ["--help", "-h", "help"]:
        print_help()
        return
        
    else:
        print(f"Unknown command: {command}")

if __name__ == "__main__":
    main()