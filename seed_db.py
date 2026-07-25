import sqlite3
from datetime import datetime, timedelta

def seed_database():
    conn = sqlite3.connect('facetracer.db')
    c = conn.cursor()
    
    # 1. Insert Missing Persons ( राहुल, अनन्या, प्रकाश )
    persons = [
        (
            101, "Rahul Sharma", 22, "Male", "Shivajinagar Station, Pune", 
            "+91 9876543210", "Wearing blue jacket, black jeans. Height 5ft 9in.",
            None, "/uploads/rahul.jpg", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            "High", 92, "Active", "Pune", 1, "FACETRACER-CASE-RAHUL-101"
        ),
        (
            102, "Ananya Deshmukh", 16, "Female", "Dadar West Market, Mumbai", 
            "+91 9822334455", "Student, red handbag, black hair.",
            None, "/uploads/ananya.jpg", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            "High", 96, "Active", "Mumbai", 1, "FACETRACER-CASE-ANANYA-102"
        ),
        (
            103, "Prakash Patil", 68, "Male", "CBS Bus Stand, Nashik", 
            "+91 9123456789", "Elderly person, spectacle frames, grey shirt.",
            None, "/uploads/prakash.jpg", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"),
            "Medium", 78, "Under Investigation", "Nashik", 1, "FACETRACER-CASE-PRAKASH-103"
        )
    ]
    
    for p in persons:
        # Check if exists
        c.execute("SELECT id FROM missing_persons WHERE id = ?", (p[0],))
        if c.fetchone() is None:
            print(f"Seeding missing person: {p[1]}")
            c.execute("""
                INSERT INTO missing_persons (
                    id, name, age, gender, last_seen_location, 
                    contact_number, description, face_encoding, image_url, 
                    registered_at, priority, risk_score, status, city, face_count, qr_code
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, p)
            
            # Insert audit logs for the seeded person
            reg_time = datetime.utcnow()
            logs = [
                (
                    None, p[0], "Case Registered", "Investigating Officer",
                    f"Case #{p[0]} registered for {p[1]} ({p[2]}y, {p[3]}) at {p[4]}.",
                    "app_registration", (reg_time - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M:%S")
                ),
                (
                    None, p[0], "Face Encoding Extracted", "AI Core Module",
                    f"Normalized 64-D vector encoding generated. 1 face detected.",
                    "face", (reg_time - timedelta(minutes=90)).strftime("%Y-%m-%d %H:%M:%S")
                ),
                (
                    None, p[0], "AI Risk Matrix Assigned", "AI Predictive Model",
                    f"Priority level set to [{p[10]}] with {p[11]}% risk score.",
                    "analytics", (reg_time - timedelta(minutes=45)).strftime("%Y-%m-%d %H:%M:%S")
                )
            ]
            c.executemany("""
                INSERT INTO audit_logs (
                    id, case_id, action, actor, details, icon, timestamp
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, logs)
            
    conn.commit()
    conn.close()
    print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed_database()
