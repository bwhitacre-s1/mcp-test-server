"""
Test MCP Server — simulates a generic record-store system.
Designed to generate realistic MCP traffic for AI monitoring tools.
"""

import uuid
from datetime import datetime
from typing import Any
from fastmcp import FastMCP

# ── In-memory data store ──────────────────────────────────────────────────────

RECORDS: dict[str, dict] = {
    "rec_001": {
        "id": "rec_001",
        "type": "contact",
        "name": "Alice Johnson",
        "email": "alice.johnson@example.com",
        "status": "active",
        "tags": ["vip", "enterprise"],
        "created_at": "2024-01-15T09:00:00Z",
        "updated_at": "2024-03-10T14:22:00Z",
    },
    "rec_002": {
        "id": "rec_002",
        "type": "contact",
        "name": "Bob Martinez",
        "email": "bob.martinez@example.com",
        "status": "inactive",
        "tags": ["small-business"],
        "created_at": "2024-02-01T11:30:00Z",
        "updated_at": "2024-02-28T08:45:00Z",
    },
    "rec_003": {
        "id": "rec_003",
        "type": "project",
        "name": "Q2 Infrastructure Upgrade",
        "owner": "alice.johnson@example.com",
        "status": "in-progress",
        "tags": ["infrastructure", "priority"],
        "created_at": "2024-03-01T10:00:00Z",
        "updated_at": "2024-03-20T16:00:00Z",
    },
    "rec_004": {
        "id": "rec_004",
        "type": "ticket",
        "name": "Login page slow load",
        "reporter": "bob.martinez@example.com",
        "status": "open",
        "tags": ["bug", "performance"],
        "created_at": "2024-03-18T13:10:00Z",
        "updated_at": "2024-03-18T13:10:00Z",
    },
    "rec_005": {
        "id": "rec_005",
        "type": "contact",
        "name": "Carol White",
        "email": "carol.white@example.com",
        "status": "active",
        "tags": ["enterprise", "partner"],
        "created_at": "2024-01-20T08:00:00Z",
        "updated_at": "2024-03-05T11:00:00Z",
    },
}

# ── Server ────────────────────────────────────────────────────────────────────

mcp = FastMCP(
    "test-record-store",
    instructions=(
        "A generic record store for testing. "
        "Supports contacts, projects, and tickets. "
        "Use list_records to browse, get_record to fetch one, "
        "search_records to query, and create/update/delete to mutate."
    ),
)

# ── Tools ─────────────────────────────────────────────────────────────────────


@mcp.tool()
def list_records(
    record_type: str | None = None,
    status: str | None = None,
    limit: int = 20,
) -> dict[str, Any]:
    """
    List records in the store, optionally filtered by type or status.

    Args:
        record_type: Filter by type — 'contact', 'project', or 'ticket'.
        status: Filter by status — e.g. 'active', 'inactive', 'open', 'in-progress'.
        limit: Maximum number of records to return (default 20, max 100).
    """
    limit = min(limit, 100)
    results = list(RECORDS.values())

    if record_type:
        results = [r for r in results if r.get("type") == record_type]
    if status:
        results = [r for r in results if r.get("status") == status]

    results = results[:limit]
    return {
        "records": results,
        "total": len(results),
        "filters_applied": {"record_type": record_type, "status": status},
    }


@mcp.tool()
def get_record(record_id: str) -> dict[str, Any]:
    """
    Fetch a single record by its ID.

    Args:
        record_id: The record's unique identifier (e.g. 'rec_001').
    """
    record = RECORDS.get(record_id)
    if not record:
        return {"error": f"Record '{record_id}' not found.", "found": False}
    return {"record": record, "found": True}


@mcp.tool()
def search_records(
    query: str,
    record_type: str | None = None,
) -> dict[str, Any]:
    """
    Search records by name, email, tags, or owner using a text query.

    Args:
        query: Search string to match against record fields.
        record_type: Optionally restrict search to a specific type.
    """
    q = query.lower()
    results = []

    for record in RECORDS.values():
        if record_type and record.get("type") != record_type:
            continue
        searchable = " ".join(
            str(v).lower()
            for k, v in record.items()
            if k not in ("id", "created_at", "updated_at")
            and not isinstance(v, list)
        )
        tags_str = " ".join(record.get("tags", []))
        if q in searchable or q in tags_str:
            results.append(record)

    return {
        "query": query,
        "results": results,
        "total": len(results),
    }


@mcp.tool()
def create_record(
    record_type: str,
    name: str,
    fields: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Create a new record in the store.

    Args:
        record_type: Type of record — 'contact', 'project', or 'ticket'.
        name: Display name for the record.
        fields: Optional dict of additional fields (e.g. email, status, tags, owner).
    """
    valid_types = {"contact", "project", "ticket"}
    if record_type not in valid_types:
        return {
            "error": f"Invalid record_type '{record_type}'. Must be one of: {sorted(valid_types)}",
            "created": False,
        }

    new_id = f"rec_{uuid.uuid4().hex[:6]}"
    now = datetime.utcnow().isoformat() + "Z"

    record: dict[str, Any] = {
        "id": new_id,
        "type": record_type,
        "name": name,
        "status": "active",
        "tags": [],
        "created_at": now,
        "updated_at": now,
    }

    if fields:
        # Merge extra fields, but protect reserved keys
        protected = {"id", "type", "created_at"}
        for k, v in fields.items():
            if k not in protected:
                record[k] = v

    RECORDS[new_id] = record
    return {"record": record, "created": True}


@mcp.tool()
def update_record(
    record_id: str,
    fields: dict[str, Any],
) -> dict[str, Any]:
    """
    Update one or more fields on an existing record.

    Args:
        record_id: ID of the record to update.
        fields: Dict of fields to update. Cannot change 'id' or 'type'.
    """
    record = RECORDS.get(record_id)
    if not record:
        return {"error": f"Record '{record_id}' not found.", "updated": False}

    protected = {"id", "type", "created_at"}
    changed: dict[str, Any] = {}

    for k, v in fields.items():
        if k in protected:
            continue
        old = record.get(k)
        record[k] = v
        changed[k] = {"from": old, "to": v}

    record["updated_at"] = datetime.utcnow().isoformat() + "Z"
    RECORDS[record_id] = record

    return {
        "record": record,
        "changes": changed,
        "updated": True,
    }


@mcp.tool()
def delete_record(record_id: str) -> dict[str, Any]:
    """
    Delete a record by ID. This action is permanent within the session.

    Args:
        record_id: ID of the record to delete.
    """
    record = RECORDS.pop(record_id, None)
    if not record:
        return {"error": f"Record '{record_id}' not found.", "deleted": False}

    return {
        "deleted_record": record,
        "deleted": True,
        "message": f"Record '{record_id}' ({record['name']}) permanently deleted.",
    }


# ── Entrypoint ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 8000))
    mcp.run(transport="streamable-http", host="0.0.0.0", port=port, path="/mcp")
