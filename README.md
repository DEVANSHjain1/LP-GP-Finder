# LP-GP Finder: AI-Powered Investment Firm Discovery Engine

LP-GP Finder is a highly concurrent, event-driven system designed to automate the discovery and validation of investment firms at scale. It leverages a multi-stage AI and web scraping pipeline to process and enrich firm data, handling significant volumes of web data to identify viable investment opportunities.

# 2. System Architecture & Data Flow

```mermaid
graph TD
    A[API Gateway: FastAPI] --> B{AI Discovery Workflow};
    B --> C[1. AI Search Service: Generate Firm Candidates];
    C --> D[2. Web Service: Google Search for Websites];
    D --> E[3. Web Service: Scrape Website Content];
    E --> F{4. AI Validation & Enrichment};
    F -- "Efficient Strategy" --> G["Process Content (Single Pass)"];
    F -- "Thorough Strategy" --> H[Validate Website Legitimacy];
    H --> I[Extract Firm Details];
    I --> J[Find Contacts];
    G --> K[Assemble Final Data];
    J --> K;
    K --> L[5. DB Service: Supabase];
```

**Lifecycle of a Discovery Request:**

1.  **Ingress:** A POST request hits the `/find-investors` endpoint on the FastAPI-based API gateway, specifying criteria like `entityType`, `sector`, and `geo`.
2.  **AI-Powered Candidate Generation:** The `ai_search_service` queries a generative AI model (e.g., Google Gemini) to produce a list of potential investment firm names that match the initial criteria.
3.  **Web Presence Discovery:** For each candidate firm, the `web_service` performs a targeted Google search to find potential corporate websites.
4.  **Deep Scraping & Content Aggregation:** The system scrapes the HTML content from the most promising URLs.
5.  **AI-Driven Validation & Data Extraction:**
    *   The scraped content is processed by the `ai_search_service` using one of two strategies:
        *   **Efficient:** A single, complex AI prompt validates the firm's legitimacy, extracts key details (investment strategy, sectors, etc.), and identifies contacts in one pass.
        *   **Thorough:** A multi-step AI chain first validates the website's relevance, then runs separate, targeted AI queries to extract firm details and contact information.
    *   This dual-strategy approach allows for a trade-off between speed and accuracy.
6.  **Data Persistence:** The validated and enriched data, including firm details and contacts, is structured and saved to the Supabase PostgreSQL database via the `db_service`.

# 3. System Design Principles & Trade-offs

*   **Scalability & Concurrency:**
    *   **Asynchronous Processing:** The entire application is built on an async-first architecture using FastAPI, allowing it to handle I/O-bound tasks (like web scraping and AI API calls) concurrently without blocking the main thread.
    *   **Horizontal Scaling:** The stateless nature of the core application logic allows for horizontal scaling of the service (e.g., running multiple Docker containers) to handle increased request volume.
*   **Fault Tolerance & Reliability:**
    *   **Graceful Degradation:** The system is designed to be resilient to failures in individual stages of the pipeline. For example, if a website scrape fails or an AI validation check does not pass, the system logs the failure and moves on to the next candidate firm without crashing the entire workflow.
    *   **Targeted Retries (Implicit):** The workflow implicitly retries by attempting to process multiple websites for a single firm if the initial URLs are invalid or do not yield useful content.
*   **Data Consistency & Idempotency:**
    *   **Idempotency Checks:** Before processing a new firm, the `db_service.firm_exists` check prevents the system from performing redundant, resource-intensive work on firms that have already been discovered and validated. This is checked against both firm name and website URL.
    *   **Database Choice (Supabase/PostgreSQL):** The use of a relational database (PostgreSQL) ensures ACID compliance for core data, maintaining data integrity during write operations. The Supabase platform provides a managed, scalable solution.

# 4. Tech Stack

*   **Backend Core:**
    *   **Python 3.11+:** Modern, high-performance Python.
    *   **FastAPI:** For building high-performance, async APIs with automatic data validation.
    *   **Uvicorn:** ASGI server for running the FastAPI application.
*   **Orchestration & Async:**
    *   **Asyncio:** The foundation for all concurrent operations within the application.
*   **Data Storage:**
    *   **Supabase (PostgreSQL):** Managed relational database for structured, reliable data storage.
*   **AI & Data Processing:**
    *   **Google Gemini:** The core generative AI for candidate generation, validation, and data extraction.
    *   **Pandas & lxml:** Used for data manipulation and parsing HTML content.
*   **Infrastructure & DevOps:**
    *   **Docker:** For containerizing the application for consistent deployments.
    *   **python-dotenv:** Manages environment variables for local development.

# 5. API Contracts & Data Models

**Endpoint:** `POST /find-investors`

**Request Body:**

```json
{
  "entityType": "Venture Capital",
  "subType": "Early Stage",
  "sector": "Artificial Intelligence",
  "geo": "United States"
}
```

**Response Body (Success):**

```json
{
  "message": "Workflow complete. Added 1 new firms.",
  "newFirms": [
    {
      "firmName": "AI Innovators Fund",
      "website": "https://www.aiinnovators.com",
      "entityType": "Venture Capital",
      "subType": "Early Stage",
      "address": "123 AI Lane, Silicon Valley, CA",
      "country": "United States",
      "companyLinkedIn": "https://www.linkedin.com/company/ai-innovators",
      "about": "Investing in the next generation of AI.",
      "investmentStrategy": "Seed and Series A investments in AI-native companies.",
      "sector": "Artificial Intelligence",
      "sectorDetails": "Generative AI, AI Infrastructure",
      "stage": "Early Stage",
      "source": "AI Discovery (efficient)",
      "contacts": "[{\"name\": \"Jane Doe\", \"title\": \"Partner\", \"email\": \"jane.doe@aiinnovators.com\"}]"
    }
  ]
}
```

**Core Database Schema (`firms` table):**

The database schema mirrors the structure of the `newFirms` object in the API response, with fields like `firmName`, `website`, `entityType`, `investmentStrategy`, and a JSONB or TEXT field for `contacts`.

# 6. Deployment & CI/CD Strategy

*   **Deployment:** The application is designed to be deployed as a Docker container. This container can be run on any cloud provider that supports Docker (e.g., Google Cloud Run, AWS Fargate, or a Kubernetes cluster).
*   **CI/CD Pipeline (Conceptual):**
    1.  **Lint & Test:** On every push to the main branch, a CI pipeline would run a linter (e.g., Ruff) and execute any unit/integration tests.
    2.  **Docker Build & Push:** If tests pass, a new Docker image is built and pushed to a container registry (e.g., Docker Hub, GCR).
    3.  **Deployment:** The new image is then deployed to the hosting environment, replacing the old version.

# 7. Local Setup & Run Instructions

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd final_live
    ```

2.  **Create and configure the environment:**
    *   Create a `.env` file in the project root.
    *   Add the following environment variables, replacing the placeholder values:
        ```
        GOOGLE_API_KEY=your_google_api_key
        GOOGLE_CSE_ID=your_google_custom_search_engine_id
        SUPABASE_URL=your_supabase_project_url
        SUPABASE_KEY=your_supabase_api_key
        PROCESSING_STRATEGY=efficient # or "thorough"
        DEBUG_FIRM_LIMIT=10 # Optional: limits the number of firms to process per run
        ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Run the application:**
    ```bash
    uvicorn main:app --reload
    ```

5.  **Send a request to the API:**
    Use an API client like Postman or `curl` to send a POST request to `http://127.0.0.1:8000/find-investors` with the required JSON payload.
