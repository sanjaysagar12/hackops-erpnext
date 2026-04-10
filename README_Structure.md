1. Project Title
Procurement Automation with LLM Scoring in ERPNext

2. Problem Statement
Manual procurement processes in ERPNext are time-consuming and error-prone, especially when evaluating vendor replies to RFQs. There is a need to automate the collection, parsing, and scoring of vendor responses (including PDF attachments) using advanced LLMs to streamline procurement, reduce human bias, and improve efficiency.

3. Solution Approach
This project automates the procurement workflow in ERPNext by:
- Fetching vendor replies from Gmail (including PDF attachments)
- Parsing and extracting relevant data from emails and PDFs
- Using Gemini LLM to score vendor responses based on configurable criteria
- Logging results and scores for transparency and auditability
- Providing robust error handling and logging for debugging

4. Key Features
- Automated email fetching and PDF extraction
- LLM-based scoring of vendor replies (Gemini API)
- JSON-based logging of procurement events and scores
- Secure handling of secrets via .env and .gitignore
- Modular Python scripts for easy maintenance

5. Project Structure
```
erpnext/
├── frappe-bench/
│   ├── apps/
│   │   ├── erpnext/
│   │   └── frappe/
│   ├── archived/
│   ├── config/
│   ├── env/
│   ├── logs/
│   └── sites/
├── procurement_reply_job.py
├── email_reader.py
├── procurement_email_logs.json
├── .env (not committed)
├── .gitignore
├── README.md
├── README_Structure.md
```

6. Setup Instructions
1. Clone the repository:
   ```
   git clone https://github.com/sanjaysagar12/hackops-erpnext.git
   ```
2. Install dependencies (Python 3.12+ recommended):
   ```
   cd erpnext
   python -m venv venv
   venv\Scripts\activate  # On Windows
   pip install -r requirements.txt
   ```
3. Create a `.env` file at the repo root with the following keys:
   ```
   GEMINI_API_KEY=your_gemini_api_key
   EMAIL=your_gmail_address
   APP_PASSWORD=your_gmail_app_password
   ```
4. Ensure ERPNext and Frappe are set up in `frappe-bench/apps/` as per standard documentation.
5. Run the scheduled job or scripts as needed.

7. Usage Instructions
- To fetch and score vendor replies, run:
  ```
  python procurement_reply_job.py
  ```
- Check `procurement_email_logs.json` for results, scores, and errors.
- For debugging, review log fields such as `llm_error` if scoring fails.

8. Author
- Name: sanjay sagar
- Email: sanjaysagar.dev@gmail.com
- GitHub: https://github.com/sanjaysagar12/hackops-erpnext

9. License
GNU GENERAL PUBLIC LICENSE
Version 3, 29 June 2007