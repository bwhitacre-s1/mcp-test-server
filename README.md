# MCP Test Server

A remote MCP server that simulates a generic record store (contacts, projects, tickets).  
Built for generating realistic MCP traffic that AI monitoring tools can inspect.

## Tools

| Tool | Action | Description |
|---|---|---|
| `list_records` | Read | List all records, filter by type or status |
| `get_record` | Read | Fetch a single record by ID |
| `search_records` | Query | Full-text search across record fields |
| `create_record` | Write | Create a new contact / project / ticket |
| `update_record` | Write | Update fields on an existing record |
| `delete_record` | Write | Permanently delete a record |

Seed data includes 5 records across all three types so there's something to query immediately.

---

## Local development

```bash
pip install -r requirements.txt
python server.py
# Server runs at http://localhost:8000/mcp
```

---

## Deploy to Render (free tier)

1. Push this folder to a GitHub repo.
2. Go to [render.com](https://render.com) → **New → Web Service** → connect your repo.
3. Render will auto-detect `render.yaml` and configure everything.
4. Your server URL will be: `https://<your-app-name>.onrender.com/mcp`

> **Note:** Render free tier spins down after 15 min of inactivity.  
> First request after sleep takes ~30s. Fine for testing.

---

## Connect to Cursor

Add to your `~/.cursor/mcp.json` (or `.cursor/mcp.json` in your project):

```json
{
  "mcpServers": {
    "test-record-store": {
      "url": "https://<your-app-name>.onrender.com/mcp"
    }
  }
}
```

## Connect to Windsurf

Add to `~/.codeium/windsurf/mcp_config.json`:

```json
{
  "mcpServers": {
    "test-record-store": {
      "serverUrl": "https://<your-app-name>.onrender.com/mcp"
    }
  }
}
```

Replace `<your-app-name>` with your actual Render service name.

---

## Sample traffic to trigger for monitoring

```
# Reads
list_records()
list_records(record_type="contact")
get_record(record_id="rec_001")
search_records(query="enterprise")

# Writes
create_record(record_type="ticket", name="Test issue", fields={"status": "open", "tags": ["test"]})
update_record(record_id="rec_002", fields={"status": "active"})
delete_record(record_id="rec_004")
```
