# Coventry University Publications Search Engine (Task 1)

This project is a **vertical search engine**, designed to search and display publications authored or co-authored by members of Coventry University’s **School of Economics, Finance, and Accounting**.  
It was developed as **Task 1** for the *Intelligent Information Retrieval (ST7071CEM)* assignment and demonstrates:  
- A **crawler** to extract publication data.  
- A **TF-IDF based search engine** with FastAPI.  
- A **React (Vite) frontend** for user-friendly exploration.  

---

## Features
- **Polite web crawler**: Selenium-based, with cookie acceptance, pagination, and delay between requests.
- **Data extraction**: Fallback strategies for extracting authors, dates, and abstracts using selectors and JSON-LD.
- **Indexing & Search**: TF-IDF (1–3 n-grams, English stopwords) and cosine similarity scoring.
- **Advanced filters**: Filter search results by `author` or `year`.
- **REST API**: FastAPI endpoints for `/search`, `/stats`, `/authors`, `/publications`, `/reindex`.
- **Interactive Frontend**: Built with React (Vite), includes advanced filters, highlights, and statistics.
- **One-command launcher**: `run.sh` starts backend and frontend servers simultaneously.

---

## Repository Structure

```
ASSIGNMENT-INFORMATION-RETRIVAL-BASANTA/
└─ Task 1/
   ├─ data/
   │  ├─ crawl_metadata.json         # Optional: crawl metadata
   │  ├─ publications_links.json     # Listing URLs from PurePortal
   │  └─ publications.json           # Full publication dataset
   │
   ├─ frontend/
   │  ├─ public/                     # Static files
   │  └─ src/
   │     ├─ assets/
   │     ├─ components/
   │     ├─ WorkingPrototype.jsx     # Main React interface
   │     └─ WorkingPrototype.css     # Frontend styles
   │  ├─ index.html
   │  ├─ main.jsx
   │  ├─ package.json
   │  └─ vite.config.js
   │
   ├─ crawler.py                     # Selenium crawler
   ├─ search_engine_backend.py       # FastAPI backend
   ├─ run.sh                         # Launcher script
   ├─ requirements.txt               # Python dependencies
   ├─ backend.log                    # Backend logs
   ├─ frontend.log                   # Frontend logs
   └─ README.md                      # Project documentation
```

---

## Prerequisites

- **Python 3.10+**
- **Node.js 18+** with npm
- **Google Chrome** (for Selenium)  
- `pip` for Python package installation  

> The crawler automatically downloads the correct ChromeDriver via `webdriver_manager`.

---

## Installation & Setup

### 1. Clone the Repository
```bash
git clone <repo-link>
cd ASSIGNMENT-INFORMATION-RETRIVAL-BASANTA/Task\ 1
```

### 2. Install Python Dependencies
```bash
pip3 install -r requirements.txt
```

### 3. (Optional) Run Crawler
```bash
python3 crawler.py --outdir data --max-pages 50 --workers 8 --delay 0.35
```
- Crawls up to 50 listing pages with 8 workers and polite delay.  
- Outputs `publications_links.json` and `publications.json` in `data/`.

### 4. Start Backend (FastAPI)
```bash
python3 -m uvicorn search_engine_backend:app --host 0.0.0.0 --port 8000
```
- API Docs: `http://localhost:8000/docs`

### 5. Start Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev
```
- Open `http://localhost:5173` to view the frontend.

---

## One-Command Launch
```bash
bash run.sh
```
This installs missing dependencies and starts both backend and frontend.

---

## API Endpoints

Base URL: `http://localhost:8000`

| Endpoint           | Description                                   |
|--------------------|-----------------------------------------------|
| `GET /`            | API overview and available endpoints          |
| `GET /search`      | Search publications by query, author, or year |
| `GET /stats`       | Get publication statistics                   |
| `GET /publications`| Paginated list of all publications           |
| `GET /authors`     | List of all authors                          |
| `GET /reindex`     | Reload data and rebuild TF-IDF index         |

Example:
```http
GET /search?q=machine+learning&limit=5
```
Response:
```json
{
  "query": "machine learning",
  "total_results": 5,
  "results": [
    {
      "title": "Example Title",
      "authors": ["Smith, J."],
      "link": "https://example.com",
      "published_date": "2023-05-10",
      "abstract": "This is a sample abstract.",
      "author_profiles": [{"name": "Smith, J.", "profile_link": "https://..."}],
      "score": 0.87
    }
  ],
  "search_time": 0.042
}
```

---

## Architecture

```mermaid
flowchart TD
    A[PurePortal Website] -->|Scrape with Selenium| B[Crawler.py]
    B -->|JSON Data| C[Data Folder]
    C -->|Load JSON| D[FastAPI Backend]
    D -->|TF-IDF Indexing| D
    D -->|REST API| E[Frontend (React)]
    E -->|Search Queries| D
    E -->|Display Results| User[User Interface]
```

---

## How It Works

1. **Crawler**:
   - Visits PurePortal listing pages, extracts links.
   - Scrapes detail pages for title, authors, abstract, and date.
   - Outputs data as JSON.

2. **Backend**:
   - Loads JSON data and builds TF-IDF inverted index.
   - Provides REST endpoints for search, statistics, and reindexing.

3. **Frontend**:
   - React app with search box, filters, and results view.
   - Queries the backend API and displays ranked results.

---

## Assignment Rubric Mapping

| Requirement                | Implementation |
|---------------------------|----------------|
| Crawler (25%)             | Multi-selector, polite scraping |
| Inverted Index (15%)      | TF-IDF vectorization with cosine similarity |
| Query Processor (25%)     | Ranking, filtering, and scoring |
| Usability (10%)           | React interface with filters and highlights |

---

## Troubleshooting

| Issue                     | Solution |
|--------------------------|----------|
| ChromeDriver errors      | Ensure Chrome installed; `webdriver_manager` handles versions. |
| Backend CORS issues      | Confirm `API_BASE_URL` in frontend points to backend. |
| Empty results            | Verify `data/publications.json` exists or run `/reindex`. |
| Port conflicts           | Change ports in `uvicorn` or `vite.config.js`. |

---

## Ethics and Usage

- For academic use only.  
- Polite scraping practices are implemented (delays, limited concurrency).

---

## License

This project is part of coursework. Do not redistribute without permission.
