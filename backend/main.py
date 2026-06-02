from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from database import get_db
from datetime import datetime
import sqlite3
import os

app = FastAPI(title="清远旅游 API", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== Models ==========
class CommentCreate(BaseModel):
    attraction_id: int
    author: str = "匿名游客"
    content: str

class ContactCreate(BaseModel):
    name: str
    email: str = ""
    message: str

class AttractionUpdate(BaseModel):
    name: str = None
    rating: str = None
    location: str = None
    description: str = None
    highlights: str = None
    price: str = None
    duration: str = None
    category: str = None
    image_gradient: str = None
    sort_order: int = None

# ========== Stats ==========
@app.get("/api/stats")
def get_stats():
    db = get_db()
    try:
        row = db.execute("SELECT page_views FROM site_stats LIMIT 1").fetchone()
        views = row["page_views"] if row else 0
        db.execute("UPDATE site_stats SET page_views = page_views + 1")
        db.commit()
        attractions = db.execute("SELECT COUNT(*) as cnt FROM attractions").fetchone()["cnt"]
        comments = db.execute("SELECT COUNT(*) as cnt FROM comments").fetchone()["cnt"]
        return {
            "page_views": views + 1,
            "attraction_count": attractions,
            "comment_count": comments
        }
    finally:
        db.close()

# ========== Attractions ==========
@app.get("/api/attractions")
def list_attractions(category: str = None, search: str = None):
    db = get_db()
    try:
        query = "SELECT * FROM attractions WHERE 1=1"
        params = []
        if category:
            query += " AND category = ?"
            params.append(category)
        if search:
            query += " AND (name LIKE ? OR description LIKE ? OR location LIKE ?)"
            params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
        query += " ORDER BY sort_order, id"
        rows = db.execute(query, params).fetchall()
        return [dict(r) for r in rows]
    finally:
        db.close()

@app.get("/api/attractions/{attraction_id}")
def get_attraction(attraction_id: int):
    db = get_db()
    try:
        row = db.execute("SELECT * FROM attractions WHERE id = ?", (attraction_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="景点不存在")
        comments = db.execute(
            "SELECT * FROM comments WHERE attraction_id = ? ORDER BY created_at DESC",
            (attraction_id,)
        ).fetchall()
        result = dict(row)
        result["comments"] = [dict(c) for c in comments]
        return result
    finally:
        db.close()

@app.get("/api/categories")
def list_categories():
    db = get_db()
    try:
        rows = db.execute("SELECT DISTINCT category FROM attractions ORDER BY category").fetchall()
        return [r["category"] for r in rows]
    finally:
        db.close()

# ========== Comments ==========
@app.post("/api/comments")
def add_comment(comment: CommentCreate):
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO comments (attraction_id, author, content) VALUES (?,?,?)",
            (comment.attraction_id, comment.author, comment.content)
        )
        db.commit()
        return {"id": cur.lastrowid, "message": "评论发布成功"}
    finally:
        db.close()

# ========== Contact ==========
@app.post("/api/contact")
def submit_contact(contact: ContactCreate):
    db = get_db()
    try:
        cur = db.execute(
            "INSERT INTO contact_messages (name, email, message) VALUES (?,?,?)",
            (contact.name, contact.email, contact.message)
        )
        db.commit()
        return {"id": cur.lastrowid, "message": "留言提交成功，感谢您的反馈！"}
    finally:
        db.close()

# ========== Routes ==========
@app.get("/api/routes")
def list_routes():
    db = get_db()
    try:
        rows = db.execute("SELECT * FROM routes ORDER BY sort_order").fetchall()
        return [dict(r) for r in rows]
    finally:
        db.close()

# ========== Admin API ==========
@app.put("/api/admin/attractions/{attraction_id}")
def update_attraction(attraction_id: int, data: AttractionUpdate):
    db = get_db()
    try:
        existing = db.execute("SELECT * FROM attractions WHERE id = ?", (attraction_id,)).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="景点不存在")
        fields = {k: v for k, v in data.dict().items() if v is not None}
        if fields:
            fields["updated_at"] = datetime.now().isoformat()
            sets = ", ".join(f"{k} = ?" for k in fields)
            vals = list(fields.values()) + [attraction_id]
            db.execute(f"UPDATE attractions SET {sets} WHERE id = ?", vals)
            db.commit()
        return {"message": "更新成功"}
    finally:
        db.close()

@app.delete("/api/admin/comments/{comment_id}")
def delete_comment(comment_id: int):
    db = get_db()
    try:
        db.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
        db.commit()
        return {"message": "评论已删除"}
    finally:
        db.close()

@app.get("/api/admin/messages")
def list_messages():
    db = get_db()
    try:
        rows = db.execute("SELECT * FROM contact_messages ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]
    finally:
        db.close()

@app.get("/api/admin/stats")
def admin_stats():
    db = get_db()
    try:
        return {
            "attractions": db.execute("SELECT COUNT(*) as cnt FROM attractions").fetchone()["cnt"],
            "comments": db.execute("SELECT COUNT(*) as cnt FROM comments").fetchone()["cnt"],
            "messages": db.execute("SELECT COUNT(*) as cnt FROM contact_messages WHERE replied=0").fetchone()["cnt"],
            "page_views": db.execute("SELECT page_views FROM site_stats LIMIT 1").fetchone()["page_views"],
        }
    finally:
        db.close()

@app.get("/api/health")
def root():
    return {"message": "清远旅游 API", "docs": "/docs", "version": "1.0"}

# Serve frontend static files (must be last)
frontend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")
