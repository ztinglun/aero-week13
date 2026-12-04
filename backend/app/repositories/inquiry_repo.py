from datetime import datetime
from typing import List, Optional
from app.db import USE_POSTGRES, MEMORY_STORE, get_db_connection


def fetch_inquiries(owner=None) -> List[dict]:
    if USE_POSTGRES:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT i.id, i.customer_name, i.company, i.email,
                           i.product_id, p.name AS product_name,
                           i.quantity, i.estimated_total, i.notes,
                           i.status, i.admin_reply,
                           TO_CHAR(i.created_at, 'YYYY-MM-DD HH24:MI:SS') AS created_at
                    FROM inquiries i
                    LEFT JOIN products p ON p.id = i.product_id
                    WHERE (%s::text IS NULL OR i.owner_key = %s)
                    ORDER BY i.id DESC
                    """, (owner, owner)
                )
                return list(cur.fetchall())

    return [r for r in reversed(MEMORY_STORE["inquiries"]) if owner is None or r.get("owner_key") == owner]


def insert_inquiry(data: dict) -> dict:
    if USE_POSTGRES:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT price, is_active FROM products WHERE id=%s FOR SHARE", (data["product_id"],))
                product = cur.fetchone()
                set_total(data, product)
                cur.execute(
                    """
                    INSERT INTO inquiries
                        (customer_name, company, email, product_id, quantity, estimated_total, notes, owner_key)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id, customer_name, company, email, product_id,
                              quantity, estimated_total, notes, status, admin_reply,
                              TO_CHAR(created_at, 'YYYY-MM-DD HH24:MI:SS') AS created_at
                    """,
                    (
                        data["customer_name"],
                        data["company"],
                        data["email"],
                        data["product_id"],
                        data["quantity"],
                        data["estimated_total"],
                        data["notes"],
                        data["owner_key"],
                    ),
                )
                row = cur.fetchone()
                cur.execute("SELECT name FROM products WHERE id = %s", (data["product_id"],))
                prod = cur.fetchone()
                row["product_name"] = prod["name"] if prod else data["product_id"]
                return row

    product_name = data["product_id"]
    for p in MEMORY_STORE["products"]:
        if p["id"] == data["product_id"]:
            product_name = p["name"]
            break

    set_total(data, next((p for p in MEMORY_STORE["products"] if p["id"] == data["product_id"]), None))
    new_row = {
        "owner_key": data["owner_key"],
        "id": MEMORY_STORE["next_inquiry_id"],
        "customer_name": data["customer_name"],
        "company": data["company"],
        "email": data["email"],
        "product_id": data["product_id"],
        "product_name": product_name,
        "quantity": data["quantity"],
        "estimated_total": data["estimated_total"],
        "notes": data["notes"],
        "status": "待處理",
        "admin_reply": "",
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    MEMORY_STORE["next_inquiry_id"] += 1
    MEMORY_STORE["inquiries"].append(new_row)
    return new_row


def update_inquiry_reply(inquiry_id: int, status: str, admin_reply: str) -> Optional[dict]:
    if USE_POSTGRES:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    UPDATE inquiries
                    SET status = %s, admin_reply = %s
                    WHERE id = %s
                    RETURNING id, customer_name, company, email, product_id,
                              quantity, estimated_total, notes, status, admin_reply,
                              TO_CHAR(created_at, 'YYYY-MM-DD HH24:MI:SS') AS created_at
                    """,
                    (status, admin_reply, inquiry_id),
                )
                row = cur.fetchone()
                if not row:
                    return None
                cur.execute("SELECT name FROM products WHERE id = %s", (row["product_id"],))
                prod = cur.fetchone()
                row["product_name"] = prod["name"] if prod else row["product_id"]
                return row

    for row in MEMORY_STORE["inquiries"]:
        if row["id"] == inquiry_id:
            row["status"] = status
            row["admin_reply"] = admin_reply
            return row
    return None

def set_total(data, product):
    if not product or not product["is_active"] or product["price"] is None:
        raise ValueError("此商品已下架，請重新選擇")
    data["estimated_total"] = int(product["price"]) * data["quantity"] + 150
