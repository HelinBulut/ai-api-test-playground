from typing import Literal, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator

app = FastAPI()

tasks = []
next_id = 1


class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: str
    status: Literal["todo", "in_progress", "done"]

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Title cannot be empty")
        return value


class TestSuggestionRequest(BaseModel):
    endpoint_name: str
    method: str
    fields: List[str]
    validations: List[str]

    @field_validator("endpoint_name")
    @classmethod
    def endpoint_name_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("endpoint_name cannot be empty")
        return value

    @field_validator("method")
    @classmethod
    def method_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("method cannot be empty")
        return value


@app.get("/")
def read_root():
    return {"message": "API is running"}


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/tasks")
def create_task(task: TaskCreate):
    global next_id

    new_task = {
        "id": next_id,
        "title": task.title,
        "description": task.description,
        "status": task.status
    }

    tasks.append(new_task)
    next_id += 1

    return new_task


@app.get("/tasks")
def get_tasks():
    return tasks


@app.get("/tasks/{task_id}")
def get_task_by_id(task_id: int):
    for task in tasks:
        if task["id"] == task_id:
            return task

    raise HTTPException(status_code=404, detail="Task not found")


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    for index, task in enumerate(tasks):
        if task["id"] == task_id:
            deleted_task = tasks.pop(index)
            return {
                "message": "Task deleted successfully",
                "deleted_task": deleted_task
            }

    raise HTTPException(status_code=404, detail="Task not found")


@app.post("/ai/test-suggestions")
def generate_test_suggestions(request: TestSuggestionRequest):
    positive_cases = []
    negative_cases = []
    edge_cases = []

    method_upper = request.method.upper()

    positive_cases.append(
        f"Send a valid {method_upper} request to {request.endpoint_name} with all required fields. Expect success response."
    )

    if request.fields:
        positive_cases.append(
            f"Verify response body contains expected fields for {request.endpoint_name}."
        )

    for validation in request.validations:
        validation_lower = validation.lower()

        if "required" in validation_lower:
            field_name = validation.split(" ")[0]
            negative_cases.append(
                f"Send request without {field_name}. Expect validation error."
            )
            negative_cases.append(
                f"Send empty {field_name}. Expect validation error."
            )

            edge_cases.append(
                f"Send {field_name} with only spaces. Expect validation error."
            )

        if "one of" in validation_lower or "must be one of" in validation_lower:
            field_name = validation.split(" ")[0]
            negative_cases.append(
                f"Send invalid value for {field_name}. Expect 422 or validation error."
            )

        if "min" in validation_lower:
            edge_cases.append(
                f"Test boundary value just below minimum constraint for related field."
            )

        if "max" in validation_lower:
            edge_cases.append(
                f"Test boundary value just above maximum constraint for related field."
            )

    for field in request.fields:
        edge_cases.append(
            f"Send very long value for {field} to test size boundaries."
        )

    return {
        "endpoint_name": request.endpoint_name,
        "method": method_upper,
        "positive_cases": positive_cases,
        "negative_cases": negative_cases,
        "edge_cases": edge_cases
    }