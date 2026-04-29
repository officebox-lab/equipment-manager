"""
Equipment Manager MCP Server
Claude から備品管理APIを直接操作できるMCPサーバー
"""
import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("equipment-manager")

BASE_URL = "http://localhost:8000"


def _get(path: str) -> dict:
    r = httpx.get(f"{BASE_URL}{path}", timeout=10)
    r.raise_for_status()
    return r.json()


def _post(path: str, body: dict) -> dict:
    r = httpx.post(f"{BASE_URL}{path}", json=body, timeout=10)
    r.raise_for_status()
    return r.json()


def _patch(path: str) -> dict:
    r = httpx.patch(f"{BASE_URL}{path}", timeout=10)
    r.raise_for_status()
    return r.json()


# --- Items ---

@mcp.tool()
def list_items() -> list:
    """備品の一覧を取得する"""
    return _get("/items")


@mcp.tool()
def get_item_status(item_id: int) -> dict:
    """指定した備品の在庫・貸出状態を確認する"""
    return _get(f"/items/{item_id}/status")


@mcp.tool()
def create_item(name: str, category: str = "", description: str = "", quantity: int = 1) -> dict:
    """新しい備品を登録する"""
    return _post("/items", {
        "name": name,
        "category": category or None,
        "description": description or None,
        "quantity": quantity,
    })


# --- Loans ---

@mcp.tool()
def borrow_item(item_id: int, borrower_name: str, quantity: int = 1,
                borrower_email: str = "", due_date: str = "", note: str = "") -> dict:
    """備品を借りる（貸出登録）。due_date は YYYY-MM-DD 形式"""
    return _post("/loans", {
        "item_id": item_id,
        "borrower_name": borrower_name,
        "quantity": quantity,
        "borrower_email": borrower_email or None,
        "due_date": due_date or None,
        "note": note or None,
    })


@mcp.tool()
def return_item(loan_id: int) -> dict:
    """備品を返却する"""
    return _patch(f"/loans/{loan_id}/return")


@mcp.tool()
def list_active_loans() -> list:
    """現在貸出中の備品一覧を取得する"""
    return _get("/loans/active")


@mcp.tool()
def loan_history(item_id: int = 0) -> list:
    """貸出履歴を取得する。item_id を指定すると特定備品の履歴のみ返す"""
    path = f"/loans/history?item_id={item_id}" if item_id else "/loans/history"
    return _get(path)


if __name__ == "__main__":
    mcp.run(transport="stdio")
