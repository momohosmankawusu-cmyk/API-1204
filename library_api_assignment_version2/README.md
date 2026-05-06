# Smart Campus Library API

This project is a Python FastAPI application for a simple campus library system. It allows students to view books, search the catalogue, reserve books, borrow books, return books, and check active or overdue loans.

## Features

- View all books in the catalogue
- Search by title, author, or category
- Register borrowing using a checkout endpoint
- Return borrowed books using a check-in endpoint
- Reserve books
- View active loans
- View overdue loans and calculate simple fines
- Uses async endpoints and type annotations

## Technologies Used

- Python
- FastAPI
- Uvicorn
- Pydantic

## How to Run

1. Install the required packages:

```bash
pip install fastapi uvicorn
```

2. Start the server:

```bash
uvicorn main:app --reload
```

3. Open the API documentation:

```text
http://127.0.0.1:8000/docs
```

## Main Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/catalogue` | View all books |
| GET | `/catalogue/search?query=python` | Search books |
| GET | `/members` | View registered members |
| POST | `/books/reserve` | Reserve a book |
| POST | `/books/checkout` | Borrow a book |
| POST | `/books/checkin` | Return a book |
| GET | `/loans/active` | View currently borrowed books |
| GET | `/loans/overdue` | View overdue books |

## Example Borrow Request

```json
{
  "member_id": 101,
  "book_id": 1,
  "days": 7
}
```

## Author

Student Name: ____________________  
Module: Object-Oriented Programming 2  
Semester: 04
