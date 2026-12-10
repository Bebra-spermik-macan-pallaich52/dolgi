import asyncpg
from fastapi import HTTPException


async def list_categories(pool):
    rows = await pool.fetch("SELECT id, name, description, parent_id FROM categories ORDER BY id")
    return [dict(row) for row in rows]


async def get_category(pool, category_id):
    row = await pool.fetchrow(
        "SELECT id, name, description, parent_id FROM categories WHERE id = $1", category_id
    )
    if row is None:
        raise HTTPException(404, "Категория не найдена")
    return dict(row)


async def find_categories(pool, name):
    rows = await pool.fetch(
        """
        SELECT id, name, description, parent_id FROM categories
        WHERE strpos(lower(name), lower($1)) > 0
        ORDER BY id
        """,
        name,
    )
    return [dict(row) for row in rows]


async def create_category(pool, data):
    try:
        row = await pool.fetchrow(
            """
            INSERT INTO categories (name, description, parent_id) VALUES ($1, $2, $3)
            RETURNING id, name, description, parent_id
            """,
            data.name,
            data.description,
            data.parent_id,
        )
    except asyncpg.ForeignKeyViolationError:
        raise HTTPException(404, "Родительская категория не найдена") from None
    return dict(row)
