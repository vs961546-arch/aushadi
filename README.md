# Aushadhi – AI-Based Medicine Identifier and Information System

Aushadhi is a local Flask web application that reads text from medicine-package images with OpenCV and EasyOCR, then ranks possible matches against a MySQL medicine catalogue. It also provides account-based search/chat history and a database-backed assistant.

> **Medical safety:** This is an informational student project, not a medical device or clinical decision tool. OCR and matching can be wrong. Never use it to identify a pill from appearance, diagnose a condition, choose a medicine, or decide a dose. Confirm the package and ask a doctor or pharmacist. The assistant does not prescribe, diagnose, or tell users to start or stop medicines.

## 1. Problem statement

Medicine labels can be difficult to read or search manually. Aushadhi demonstrates how OCR text can help locate relevant catalogue records while keeping the match tentative and showing the extracted text for human verification.

## 2. Objectives

- Extract visible words and strength text from a medicine-package image.
- Compare the extracted text with records in a MySQL catalogue.
- Display multiple possible matches without claiming OCR proves identity.
- Present only information available in a record, including its source reference.
- Add user accounts, administrator-managed records, and local history.

## 3. Features

- Image upload, preview, file validation, OpenCV preprocessing, and English CPU OCR.
- Exact, partial, and fuzzy text matching with a strength-aware ranking adjustment.
- Manual medicine search and database record detail pages.
- Database-retrieval assistant with treatment-question refusal and safe fallback.
- Registration/login with Werkzeug password hashing, signed Flask sessions, and CSRF protection.
- Account search/chat history, admin-only medicine CRUD, and user feedback.
- Upload limits and safe, random upload names; uploaded images are removed after OCR.

The application intentionally includes **no medicine sample records**. Do not populate clinical claims from invented or unverified examples.

## 4. Technology stack

Python 3.12, Flask, Flask-WTF, MySQL 8.0, `mysql-connector-python`, OpenCV, Pillow, EasyOCR (CPU), RapidFuzz, HTML, CSS, JavaScript, and Bootstrap 5.

EasyOCR uses a text-recognition model, not an image-classification model. Aushadhi does not use CNN/MobileNet/YOLO medicine classifiers and does not train a dataset. The first EasyOCR run may download its pretrained OCR weights; an internet connection is needed once unless the weights are already cached.

## 5. System architecture

```mermaid
flowchart LR
    Browser[Browser UI] --> Flask[Flask application and blueprints]
    Flask --> Auth[Authentication and access control]
    Flask --> OCR[OpenCV preprocessing and EasyOCR]
    OCR --> Match[Text matching and strength ranking]
    Match --> Repo[Parameterized repository queries]
    Auth --> Repo
    Flask --> Bot[Safety checks and retrieval chatbot]
    Bot --> Repo
    Repo --> MySQL[(MySQL 8 database)]
```

### Medicine identification flow

```mermaid
flowchart TD
    A[Choose package image] --> B{Allowed image type and size?}
    B -- No --> E[Show validation error]
    B -- Yes --> C[Validate image content]
    C --> D[Resize, improve contrast, denoise]
    D --> F[EasyOCR extracts lines and OCR confidence]
    F --> G[Clean text; preserve numbers and strengths]
    G --> H[Rank catalogue candidates]
    H --> I[Show OCR text and possible matches]
    I --> J[User verifies package, strength, and source]
```

OCR confidence measures text recognition only. The catalogue similarity score is also only a ranking aid; neither score is medicine-identification certainty.

## 6. Folder structure

```text
app.py, config.py, requirements.txt
database/   db.py, repository.py, matching.py, schema.sql, sample_data.sql
ocr/        preprocessing.py, medicine_ocr.py
chatbot/    chatbot.py, retrieval.py, safety.py
routes/     auth.py, medicine.py, chatbot.py, admin.py, security.py
templates/  responsive pages and error templates
static/     CSS and page JavaScript
uploads/    temporary image storage (ignored by Git)
tests/      unit and route tests
```

## 7. Installation

Use Python **3.12** on Windows. The OCR stack includes sizeable CPU libraries; Python 3.14 is not a supported environment for the project pins.

From PowerShell in the project folder:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell prevents venv activation, run commands explicitly as `.\.venv\Scripts\python.exe ...`.

## 8. MySQL setup

1. Install/start MySQL Server 8.0 and open MySQL Workbench.
2. Open `database/schema.sql` and execute it. It creates the `aushadhi` database and all five tables.
3. `database/sample_data.sql` deliberately inserts no invented medical information.
4. Register your account in the web app. To make that account the initial administrator, execute this once in Workbench, replacing the email:

   ```sql
   USE aushadhi;
   UPDATE users SET role = 'admin' WHERE email = 'your-admin-email@example.com';
   ```

There is no public admin registration path. Keep database access private; do not make an account admin from the web client.

## 9. Environment configuration

Copy the example and edit the local copy. Do not commit `.env`:

```powershell
Copy-Item .env.example .env
```

Set `SECRET_KEY` to a long random value and configure `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, and `MYSQL_DATABASE`. `MYSQL_PASSWORD` is read from the process environment; on Windows, set it as a user environment variable or for the PowerShell session that starts Flask rather than storing it in a project file. Upload limit defaults to 5 MiB. Never put credentials in frontend files or commit them.

## 10. Run the application

```powershell
.\.venv\Scripts\python.exe app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000). `/health` confirms that Flask is running; it does not assert that MySQL is connected. Routes that need MySQL log the failure and show a useful error when the database is unavailable.

## 11. OCR explanation

`ocr/preprocessing.py` bounds image dimensions, converts to grayscale, applies CLAHE contrast enhancement, and denoises. `ocr/medicine_ocr.py` initializes a cached English-only EasyOCR reader with `gpu=False`. OCR output contains text lines and recognizer confidence values. Candidate extraction retains numeric and strength information; empty/unreadable content does not turn into a guessed medicine.

The reader is created only on the first actual scan. Image readability, image dimensions, file extension, and image content are validated before OCR. Model startup/download can take time on a CPU-only laptop.

## 12. Medicine matching explanation

`database/matching.py` normalizes case and punctuation, compares brand/generic/composition/strength with exact, partial, and RapidFuzz similarity, then ranks possible candidates. A conflicting strength lowers the ranking. The result is not a probability and does not establish product identity. The interface shows the recognized text and asks the user to verify all candidates.

## 13. Chatbot explanation

The assistant uses selected medicine context or matches a medicine name in the question, then returns only fields present in that MySQL record. Unknown facts are called unavailable; no LLM or paid API is used. Medication-taking, treatment, interaction, and dose requests receive a safe referral response. Each response identifies the informational limitation. Signed-in exchanges are saved to chat history.

## 14. Database design

### DFD (context / level 0)

```mermaid
flowchart LR
    User[User] -->|image, query, account data| System((Aushadhi))
    System -->|OCR text, candidate records, safe response| User
    Admin[Administrator] -->|verified catalogue edits| System
    System -->|dashboard, feedback, statistics| Admin
    System <--> DB[(users, medicines, search_history, chat_history, feedback)]
```

### ER diagram

```mermaid
erDiagram
    USERS ||--o{ SEARCH_HISTORY : creates
    MEDICINES o|--o{ SEARCH_HISTORY : matched_as
    USERS ||--o{ CHAT_HISTORY : creates
    MEDICINES o|--o{ CHAT_HISTORY : context
    USERS ||--o{ FEEDBACK : submits
    USERS {
      bigint user_id PK
      varchar name
      varchar email UK
      varchar password_hash
      enum role
      timestamp created_at
    }
    MEDICINES {
      bigint medicine_id PK
      varchar brand_name
      varchar generic_name
      text composition
      varchar strength
      varchar dosage_form
      varchar manufacturer
      text uses
      text warnings
      text precautions
      varchar source_reference
    }
    SEARCH_HISTORY {
      bigint search_id PK
      bigint user_id FK
      bigint medicine_id FK
      text extracted_text
      timestamp searched_at
    }
    CHAT_HISTORY {
      bigint chat_id PK
      bigint user_id FK
      bigint medicine_id FK
      varchar user_message
      text bot_response
      timestamp created_at
    }
    FEEDBACK {
      bigint feedback_id PK
      bigint user_id FK
      varchar message
      tinyint rating
      timestamp created_at
    }
```

Database calls use prepared/parameterized SQL. Passwords are stored as Werkzeug hashes, never as plaintext. Deleting a medicine leaves history intact with a null medicine reference.

## 15. Testing

Run the local automated tests:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Tests cover normalization and strength ranking, safe chatbot responses, OCR text/processing helpers with generated local images, public routes, password hashing, session login, and admin access control. Database CRUD integration requires a configured MySQL server; no external medicine dataset is included.

## 16. Limitations

- Package text can be blurry, obscured, multilingual, or incorrectly recognized.
- Fuzzy text matching can return incorrect or incomplete catalogue candidates.
- A database with no sourced records cannot identify medicines.
- No clinical verification or external drug-interaction service is provided.
- No real-world OCR accuracy claim is made; results depend on image quality and OCR model.
- This project is an educational prototype and is not suitable for clinical use.

## 17. Future scope

Add a reviewed catalogue import workflow with provenance and versioning, accessibility/usability testing, more language support with explicit user selection, privacy retention controls, and evaluation against consented, labeled packaging photos. Any future medical feature must receive appropriate clinical, privacy, and regulatory review.
