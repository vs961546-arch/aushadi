from database import db


def get_user_by_email(email):
    return db.fetch_one(
        "SELECT user_id, name, email, password_hash, role FROM users WHERE email = %s",
        (email,),
    )


def get_user_by_id(user_id):
    return db.fetch_one(
        "SELECT user_id, name, email, role, created_at FROM users WHERE user_id = %s",
        (user_id,),
    )


def create_user(name, email, password_hash):
    return db.execute(
        "INSERT INTO users (name, email, password_hash, role) VALUES (%s, %s, %s, 'user')",
        (name, email, password_hash),
    )


def list_medicines():
    return db.fetch_all(
        """SELECT medicine_id, brand_name, generic_name, composition, strength,
                  dosage_form, manufacturer, price, uses, warnings, precautions, source_reference
           FROM medicines ORDER BY brand_name"""
    )


def get_medicine(medicine_id):
    return db.fetch_one(
        """SELECT medicine_id, brand_name, generic_name, composition, strength,
                  dosage_form, manufacturer, price, uses, warnings, precautions, source_reference
           FROM medicines WHERE medicine_id = %s""",
        (medicine_id,),
    )


def find_medicine_by_name(name):
    term = "%" + name.strip() + "%"
    return db.fetch_all(
        """SELECT medicine_id, brand_name, generic_name, composition, strength,
                  dosage_form, manufacturer, price, uses, warnings, precautions, source_reference
           FROM medicines WHERE brand_name LIKE %s OR generic_name LIKE %s
              OR composition LIKE %s ORDER BY brand_name LIMIT 25""",
        (term, term, term),
    )


def save_search(user_id, medicine_id, extracted_text):
    return db.execute(
        """INSERT INTO search_history (user_id, medicine_id, extracted_text)
           VALUES (%s, %s, %s)""",
        (user_id, medicine_id, extracted_text),
    )


def save_chat(user_id, medicine_id, user_message, bot_response):
    return db.execute(
        """INSERT INTO chat_history (user_id, medicine_id, user_message, bot_response)
           VALUES (%s, %s, %s, %s)""",
        (user_id, medicine_id, user_message, bot_response),
    )


def get_user_search_history(user_id, limit=50):
    return db.fetch_all(
        """SELECT sh.search_id, sh.extracted_text, sh.searched_at, m.medicine_id,
                  m.brand_name, m.generic_name, m.strength
           FROM search_history sh LEFT JOIN medicines m ON m.medicine_id = sh.medicine_id
           WHERE sh.user_id = %s ORDER BY sh.searched_at DESC LIMIT %s""",
        (user_id, limit),
    )


def get_user_chat_history(user_id, limit=50):
    return db.fetch_all(
        """SELECT ch.chat_id, ch.user_message, ch.bot_response, ch.created_at,
                  ch.medicine_id, m.brand_name
           FROM chat_history ch LEFT JOIN medicines m ON m.medicine_id = ch.medicine_id
           WHERE ch.user_id = %s ORDER BY ch.created_at DESC LIMIT %s""",
        (user_id, limit),
    )


def admin_summary():
    row = db.fetch_one(
        """SELECT (SELECT COUNT(*) FROM medicines) AS total_medicines,
                  (SELECT COUNT(*) FROM users) AS total_users,
                  (SELECT COUNT(*) FROM search_history) AS total_searches"""
    )
    return row or {}


def create_medicine(fields):
    return db.execute(
        """INSERT INTO medicines
           (brand_name, generic_name, composition, strength, dosage_form,
            manufacturer, price, uses, warnings, precautions, source_reference)
           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
        tuple(fields[key] for key in (
            "brand_name", "generic_name", "composition", "strength", "dosage_form",
            "manufacturer", "price", "uses", "warnings", "precautions", "source_reference",
        )),
    )


def update_medicine(medicine_id, fields):
    db.execute(
        """UPDATE medicines SET brand_name=%s, generic_name=%s, composition=%s,
           strength=%s, dosage_form=%s, manufacturer=%s, price=%s, uses=%s, warnings=%s,
           precautions=%s, source_reference=%s WHERE medicine_id=%s""",
        tuple(fields[key] for key in (
            "brand_name", "generic_name", "composition", "strength", "dosage_form",
            "manufacturer", "price", "uses", "warnings", "precautions", "source_reference",
        )) + (medicine_id,),
    )


def delete_medicine(medicine_id):
    db.execute("DELETE FROM medicines WHERE medicine_id = %s", (medicine_id,))


def create_feedback(user_id, message, rating):
    return db.execute(
        "INSERT INTO feedback (user_id, message, rating) VALUES (%s, %s, %s)",
        (user_id, message, rating),
    )


def list_feedback(limit=50):
    return db.fetch_all(
        """SELECT f.feedback_id, f.message, f.rating, f.created_at, u.name, u.email
           FROM feedback f JOIN users u ON u.user_id = f.user_id
           ORDER BY f.created_at DESC LIMIT %s""",
        (limit,),
    )

