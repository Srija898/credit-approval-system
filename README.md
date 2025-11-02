# Credit Approval System - Ready to Run

This is a ready-to-run Dockerized Django + DRF backend for the Credit Approval System assignment.

How to run:
1. Place your provided `customer_data.xlsx` and `loan_data.xlsx` in the `data/` folder (already included sample files).
2. Build and run with Docker Compose:
   ```
   docker-compose up --build
   ```
3. Trigger ingestion (optional, ingestion can be triggered manually):
   ```
   docker-compose exec web python manage.py ingest_initial_data --customers=/code/data/customer_data.xlsx --loans=/code/data/loan_data.xlsx
   ```

APIs:
- POST /register
- POST /check-eligibility
- POST /create-loan
- GET /view-loan/<loan_id>
- GET /view-loans/<customer_id>

See project files for implementation details.