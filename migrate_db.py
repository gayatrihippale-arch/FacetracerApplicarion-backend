import sqlite3

def run_migration():
    conn = sqlite3.connect('facetracer.db')
    c = conn.cursor()
    
    # Check current columns
    c.execute("PRAGMA table_info(missing_persons)")
    columns = [col[1] for col in c.fetchall()]
    
    # Columns to add
    cols_to_add = [
        ("priority", "VARCHAR DEFAULT 'Medium'"),
        ("risk_score", "INTEGER DEFAULT 50"),
        ("status", "VARCHAR DEFAULT 'Active'"),
        ("city", "VARCHAR DEFAULT 'Pune'"),
        ("face_count", "INTEGER DEFAULT 1"),
        ("qr_code", "VARCHAR")
    ]
    
    for col_name, col_def in cols_to_add:
        if col_name not in columns:
            print(f"Adding column {col_name}...")
            c.execute(f"ALTER TABLE missing_persons ADD COLUMN {col_name} {col_def}")
            
    conn.commit()
    conn.close()
    print("Migration completed successfully!")

if __name__ == '__main__':
    run_migration()
