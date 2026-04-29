from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from models.database import get_connection

router = APIRouter()


class LoanCreate(BaseModel):
    item_id: int
    borrower_name: str
    borrower_email: Optional[str] = None
    quantity: int = 1
    due_date: Optional[str] = None
    note: Optional[str] = None


@router.get("/active")
def list_active_loans():
    """現在貸出中の一覧を取得する"""
    conn = get_connection()
    rows = conn.execute("""
        SELECT l.*, i.name AS item_name, i.category
        FROM loans l
        JOIN items i ON l.item_id = i.id
        WHERE l.returned_at IS NULL
        ORDER BY l.loaned_at DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


@router.post("/", status_code=201)
def create_loan(loan: LoanCreate):
    """備品を借りる（貸出登録）"""
    conn = get_connection()

    item = conn.execute("SELECT * FROM items WHERE id = ?", (loan.item_id,)).fetchone()
    if not item:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")

    active = conn.execute(
        "SELECT COALESCE(SUM(quantity), 0) FROM loans WHERE item_id = ? AND returned_at IS NULL",
        (loan.item_id,),
    ).fetchone()[0]

    if active + loan.quantity > item["quantity"]:
        conn.close()
        raise HTTPException(status_code=400, detail="Not enough items available")

    cursor = conn.execute(
        """INSERT INTO loans (item_id, borrower_name, borrower_email, quantity, due_date, note)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (loan.item_id, loan.borrower_name, loan.borrower_email,
         loan.quantity, loan.due_date, loan.note),
    )
    conn.commit()
    new_id = cursor.lastrowid
    row = conn.execute("SELECT * FROM loans WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return dict(row)


@router.patch("/{loan_id}/return")
def return_item(loan_id: int):
    """備品を返却する"""
    conn = get_connection()
    loan = conn.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
    if not loan:
        conn.close()
        raise HTTPException(status_code=404, detail="Loan not found")
    if loan["returned_at"]:
        conn.close()
        raise HTTPException(status_code=400, detail="Already returned")

    conn.execute(
        "UPDATE loans SET returned_at = CURRENT_TIMESTAMP WHERE id = ?",
        (loan_id,),
    )
    conn.commit()
    row = conn.execute("SELECT * FROM loans WHERE id = ?", (loan_id,)).fetchone()
    conn.close()
    return dict(row)


@router.get("/history")
def loan_history(item_id: Optional[int] = None):
    """貸出履歴を取得する"""
    conn = get_connection()
    if item_id:
        rows = conn.execute("""
            SELECT l.*, i.name AS item_name FROM loans l
            JOIN items i ON l.item_id = i.id
            WHERE l.item_id = ? ORDER BY l.loaned_at DESC
        """, (item_id,)).fetchall()
    else:
        rows = conn.execute("""
            SELECT l.*, i.name AS item_name FROM loans l
            JOIN items i ON l.item_id = i.id
            ORDER BY l.loaned_at DESC LIMIT 100
        """).fetchall()
    conn.close()
    return [dict(r) for r in rows]
