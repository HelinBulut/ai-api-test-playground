# AI-Assisted API Test Playground

This project is a small but practical QA-focused API testing project built with FastAPI and Python.

The goal of this project is to combine:
- API development
- manual testing mindset
- test automation
- AI-assisted QA support

## Project Purpose

This project was created to practice and demonstrate:
- building a simple REST API
- validating request/response behavior
- thinking like a QA engineer
- writing automated API tests with pytest
- adding a small AI-powered helper for testing support

## Features

- Create tasks
- List tasks
- Get task details
- Delete tasks
- Health check endpoint
- AI-assisted test suggestion feature *(planned / optional depending on stage)*

## Technologies Used

- Python
- FastAPI
- Uvicorn
- Pytest
- Requests

## Project Structure

```bash
ai-api-test-playground/
│
├── app/
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── ai_helper.py
│
├── tests/
│   └── test_api.py
│
├── docs/
│   └── test_plan.md
│
├── requirements.txt
├── README.md
└── .gitignore