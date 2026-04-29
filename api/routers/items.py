from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from models.database import get_connection

router = APIRouter()


class ItemCreate(BaseModel):
    name: str
    description: Optional[str] = None
    category: Optional[str] = None
    quantity: int = 1


@router.get("/")
def list_items():
    """備品一覧を取得する"""
    conn = get_connection()
    items = conn.execute("SELECT * FROM items ORDER BY name").fetchall()
    conn.close()
    return [dict(i) for i in items]


@router.post("/", status_code=201)
def create_item(item: ItemCreate):
    """備品を登録する"""
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO items (name, description, category, quantity) VALUES (?, ?, ?, ?)",
        (item.name, item.description, item.category, item.quantity),
    )
    conn.commit()
    new_id = cursor.lastrowid
    row = conn.execute("SELECT * FROM items WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return dict(row)


@router.get("/{item_id}/status")
def get_item_status(item_id: int):
    """備品の貸出状態を確認する"""
    conn = get_connection()
    item = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if not item:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")

    active_loans = conn.execute(
        "SELECT SUM(quantity) FROM loans WHERE item_id = ? AND returned_at IS NULL",
        (item_id,),
    ).fetchone()[0] or 0

    conn.close()
    item_dict = dict(item)
    item_dict["loaned_quantity"] = active_loans
    item_dict["available_quantity"] = item_dict["quantity"] - active_loans
    return item_dict


@router.delete("/{item_id}", status_code=204)
def delete_item(item_id: int):
    """備品を削除する"""
    conn = get_connection()
    item = conn.execute("SELECT id FROM items WHERE id = ?", (item_id,)).fetchone()
    if not item:
        conn.close()
        raise HTTPException(status_code=404, detail="Item not found")
    conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
