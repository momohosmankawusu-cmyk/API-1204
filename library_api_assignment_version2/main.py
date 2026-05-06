"""
Smart Campus Library API - Version 2
Object-Oriented Programming 2 Individual Assignment
Built with Python FastAPI.

Run:
    pip install fastapi uvicorn
    uvicorn main:app --reload
Open:
    http://127.0.0.1:8000/docs
"""

from datetime import date, timedelta
from typing import List, Optional
import asyncio

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Smart Campus Library API",
    description="A FastAPI service for searching, reserving, borrowing and returning library books.",
    version="2.0.0",
)

library_lock = asyncio.Lock()


class Book(BaseModel):
    id: int
    title: str
    author: str
    category: str
    total_copies: int
    available_copies: int


class Member(BaseModel):
    id: int
    full_name: str
    programme: str


class ReservationRequest(BaseModel):
    member_id: int = Field(..., example=101)
    book_id: int = Field(..., example=3)


class BorrowRequest(BaseModel):
    member_id: int = Field(..., example=101)
    book_id: int = Field(..., example=1)
    days: int = Field(7, ge=1, le=30, example=7)


class ReturnRequest(BaseModel):
    member_id: int = Field(..., example=101)
    book_id: int = Field(..., example=1)


class Loan(BaseModel):
    member_id: int
    book_id: int
    borrowed_on: date
    due_date: date
    returned: bool = False


books: List[Book] = [
    Book(id=1, title="Python for Beginners", author="Aminata Conteh", category="Programming", total_copies=4, available_copies=4),
    Book(id=2, title="Object-Oriented Programming Concepts", author="Michael Brown", category="Software Engineering", total_copies=2, available_copies=2),
    Book(id=3, title="Database Systems Made Simple", author="Fatima Kamara", category="Database", total_copies=3, available_copies=3),
    Book(id=4, title="Networking Fundamentals", author="Daniel Johnson", category="Networking", total_copies=2, available_copies=2),
    Book(id=5, title="Research Skills for ICT Students", author="Mariama Jalloh", category="Academic Writing", total_copies=5, available_copies=5),
]

members: List[Member] = [
    Member(id=101, full_name="Mohamed Kamara", programme="BSc Information Technology"),
    Member(id=102, full_name="Zainab Koroma", programme="BSc Software Engineering"),
    Member(id=103, full_name="Ibrahim Sesay", programme="BSc Cyber Security"),
]

loans: List[Loan] = []
reservations: List[dict] = []


def find_book(book_id: int) -> Book:
    for book in books:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")


def find_member(member_id: int) -> Member:
    for member in members:
        if member.id == member_id:
            return member
    raise HTTPException(status_code=404, detail="Library member not found")


@app.get("/", tags=["Home"])
async def home() -> dict:
    return {
        "message": "Welcome to the Smart Campus Library API",
        "documentation": "Open /docs to test all endpoints"
    }


@app.get("/catalogue", response_model=List[Book], tags=["Books"])
async def view_catalogue() -> List[Book]:
    """Return all books in the library catalogue."""
    return books


@app.get("/catalogue/search", response_model=List[Book], tags=["Books"])
async def search_catalogue(query: str, category: Optional[str] = None) -> List[Book]:
    """Search books by title, author, or category."""
    query_lower = query.lower()
    results = []
    for book in books:
        matches_query = (
            query_lower in book.title.lower()
            or query_lower in book.author.lower()
            or query_lower in book.category.lower()
        )
        matches_category = True if category is None else category.lower() == book.category.lower()
        if matches_query and matches_category:
            results.append(book)
    return results


@app.get("/members", response_model=List[Member], tags=["Members"])
async def list_members() -> List[Member]:
    """Return registered library members."""
    return members


@app.post("/books/reserve", tags=["Library Actions"])
async def reserve_book(request: ReservationRequest) -> dict:
    """Reserve a book for a member when at least one copy exists in the library."""
    async with library_lock:
        book = find_book(request.book_id)
        member = find_member(request.member_id)

        existing_reservation = any(
            item["member_id"] == request.member_id and item["book_id"] == request.book_id
            for item in reservations
        )
        if existing_reservation:
            raise HTTPException(status_code=400, detail="This member has already reserved this book")

        reservations.append({
            "member_id": member.id,
            "member_name": member.full_name,
            "book_id": book.id,
            "book_title": book.title,
            "reserved_on": str(date.today()),
        })
        return {
            "message": "Book reserved successfully",
            "member": member.full_name,
            "book": book.title,
        }


@app.post("/books/checkout", tags=["Library Actions"])
async def checkout_book(request: BorrowRequest) -> dict:
    """Borrow a book and reduce the available copy count."""
    async with library_lock:
        book = find_book(request.book_id)
        member = find_member(request.member_id)

        if book.available_copies <= 0:
            raise HTTPException(status_code=400, detail="No available copies for this book")

        already_borrowed = any(
            loan.member_id == request.member_id and loan.book_id == request.book_id and not loan.returned
            for loan in loans
        )
        if already_borrowed:
            raise HTTPException(status_code=400, detail="Member already has this book")

        book.available_copies -= 1
        due = date.today() + timedelta(days=request.days)
        loans.append(
            Loan(
                member_id=member.id,
                book_id=book.id,
                borrowed_on=date.today(),
                due_date=due,
                returned=False,
            )
        )
        return {
            "message": "Book checked out successfully",
            "member": member.full_name,
            "book": book.title,
            "due_date": str(due),
        }


@app.post("/books/checkin", tags=["Library Actions"])
async def checkin_book(request: ReturnRequest) -> dict:
    """Return a borrowed book and increase the available copy count."""
    async with library_lock:
        book = find_book(request.book_id)
        member = find_member(request.member_id)

        for loan in loans:
            if loan.member_id == member.id and loan.book_id == book.id and not loan.returned:
                loan.returned = True
                book.available_copies += 1
                return {
                    "message": "Book returned successfully",
                    "member": member.full_name,
                    "book": book.title,
                    "returned_on": str(date.today()),
                }

        raise HTTPException(status_code=404, detail="Active loan record not found")


@app.get("/loans/active", tags=["Loans"])
async def active_loans() -> List[dict]:
    """Show all books that are currently borrowed and not yet returned."""
    active = []
    for loan in loans:
        if not loan.returned:
            book = find_book(loan.book_id)
            member = find_member(loan.member_id)
            active.append({
                "member": member.full_name,
                "book": book.title,
                "borrowed_on": str(loan.borrowed_on),
                "due_date": str(loan.due_date),
            })
    return active


@app.get("/loans/overdue", tags=["Loans"])
async def overdue_loans() -> List[dict]:
    """Show overdue books and calculate a simple daily fine."""
    today = date.today()
    overdue = []
    for loan in loans:
        if not loan.returned and loan.due_date < today:
            book = find_book(loan.book_id)
            member = find_member(loan.member_id)
            days_late = (today - loan.due_date).days
            overdue.append({
                "member": member.full_name,
                "book": book.title,
                "days_overdue": days_late,
                "fine_leones": days_late * 5000,
            })
    return overdue
