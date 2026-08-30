import os
import sqlite3
import urllib.parse
import re
from datetime import datetime
import requests

# SQLite database setup for Android local storage
DB_NAME = "references_database.sqlite"

def init_db(app_context_path):
    db_path = os.path.join(app_context_path, DB_NAME)
    os.makedirs(app_context_path, exist_ok=True)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS references_data (
            id TEXT PRIMARY KEY,
            topic TEXT,
            title TEXT,
            url TEXT,
            summary TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    conn.commit()
    conn.close()
    return db_path

def search_crossref_references(topic, max_results, languages, regions, app_context_path):
    db_path = init_db(app_context_path)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("SELECT url FROM references_data")
    existing_links = {row[0] for row in cursor.fetchall()}

    clean_topic = "".join([c if c.isalnum() else '_' for c in topic])
    prefix = clean_topic[:12] if clean_topic else "ref"

    cursor.execute("SELECT id FROM references_data WHERE id LIKE ?", (f"{prefix}_%",))
    existing_ids = [row[0] for row in cursor.fetchall()]
    max_num = 0
    for eid in existing_ids:
        try:
            num = int(eid.split('_')[-1])
            if num > max_num: 
                max_num = num
        except ValueError:
            pass

    # Build query parameters
    search_terms = [topic]
    if languages:
        search_terms.extend(languages)
    if regions:
        search_terms.extend(regions)
    
    full_query = " ".join(search_terms)
    url = "https://api.crossref.org/works"
    params = {
        "query": full_query,
        "rows": max_results,
        "sort": "relevance"
    }
    headers = {"User-Agent": "digNews202608/1.0 (Android; mailto:user@example.com)"}
    
    results_list = []
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=30)
        if response.status_code != 200:
            return {"status": "error", "message": "Failed to reach Crossref API."}
        
        data = response.json()
        items = data.get("message", {}).get("items", [])

        if not items:
            return {"status": "empty", "message": "No references found."}

        for item in items:
            title_list = item.get("title", [])
            title = title_list[0] if title_list else "Untitled Reference"
            title = title.replace('\n', ' ')

            doi = item.get("DOI", "")
            link = f"https://doi.org/{doi}" if doi else item.get("URL", "https://crossref.org")

            summary = item.get("abstract", "No abstract provided.")
            if summary:
                summary = re.sub('<.*?>', '', summary)

            if link in existing_links:
                continue

            max_num += 1
            record_id = f"{prefix}_{max_num}"

            cursor.execute("""
                INSERT INTO references_data (id, topic, title, url, summary)
                VALUES (?, ?, ?, ?, ?)
            """, (record_id, topic, title, link, summary))
            conn.commit()

            results_list.append({
                'id': record_id,
                'title': title,
                'url': link,
                'summary': summary
            })

        conn.close()
        return {"status": "success", "data": results_list}

    except Exception as e:
        return {"status": "error", "message": str(e)}
