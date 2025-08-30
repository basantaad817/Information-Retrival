#!/usr/bin/env python3
import json
import re
import os
from typing import List, Dict, Optional, Any
from datetime import datetime
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import logging

# -----------------------------------------------------------------------------
# Backend for Coventry University Publications Search Engine (Task 1)
# - Loads publications JSON (crawler output)
# - Builds TF-IDF index over title/authors/abstract/date
# - Exposes /search, /stats, /publications, /authors, /reindex
#
# Design intent:
# - Keep dependencies minimal, startup fast
# - Use simple TF-IDF + cosine for baseline ranking
# - Provide light filters by author and year
# - Keep API responses stable for the React frontend
# -----------------------------------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Coventry University Publications Search Engine")

# CORS: dev-friendly; consider tightening in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "*"],  # SAFETY: restrict "*" in prod
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------- Pydantic models --------------------------------
class Publication(BaseModel):
    title: str
    authors: List[str]
    link: str
    published_date: str
    abstract: str
    author_profiles: Optional[List[Dict[str, str]]] = []  # NOTE: populated at query time
    score: Optional[float] = None                         # NOTE: set by /search only

class SearchResult(BaseModel):
    query: str
    total_results: int
    results: List[Publication]
    search_time: float

# ----------------------------- Search Engine ---------------------------------
class SearchEngine:
    """
    In-memory TF-IDF search over publications.

    Data layout in ./data (by default):
      - publications.json OR publications_full.json
      - author_profiles.json (mapping { "Author Name": "profile_url", ... })
      - dept_members.json (list[str])  # informational for stats

    Indexing fields:
      title + authors (joined) + abstract + published_date
    """
    def __init__(self, data_path: str = "./data"):
        self.data_path = Path(data_path)
        self.publications = []      # List[dict]
        self.author_profiles = {}   # Dict[str, str]
        self.dept_members = []      # List[str]
        # Vectorizer config: conservative max_df, 1–3 grams, English stopwords
        self.tfidf_vectorizer = TfidfVectorizer(
            max_features=5000,
            stop_words='english',
            ngram_range=(1, 3),
            min_df=1,
            max_df=0.95
        )
        self.tfidf_matrix = None    # scipy.sparse matrix
        self.load_data()
        self.build_index()
    
    def load_data(self):
        """Load all data from JSON files (best-effort)."""
        try:
            publications_path = self.data_path / "publications.json"
            if publications_path.exists():
                with open(publications_path, 'r', encoding='utf-8') as f:
                    self.publications = json.load(f)
                logger.info(f"Loaded {len(self.publications)} publications")
            else:
                # EDGE: fallback to a different file name if provided
                publications_full_path = self.data_path / "publications_full.json"
                if publications_full_path.exists():
                    with open(publications_full_path, 'r', encoding='utf-8') as f:
                        self.publications = json.load(f)
                    logger.info(f"Loaded {len(self.publications)} publications from full file")
                # NOTE: if neither exists, publications stays empty; indexer will warn.

            author_profiles_path = self.data_path / "author_profiles.json"
            if author_profiles_path.exists():
                with open(author_profiles_path, 'r', encoding='utf-8') as f:
                    self.author_profiles = json.load(f)
                logger.info(f"Loaded {len(self.author_profiles)} author profiles")
            
            dept_members_path = self.data_path / "dept_members.json"
            if dept_members_path.exists():
                with open(dept_members_path, 'r', encoding='utf-8') as f:
                    self.dept_members = json.load(f)
                logger.info(f"Loaded {len(self.dept_members)} department members")
                
        except Exception as e:
            logger.error(f"Error loading data: {e}")
            raise
    
    def preprocess_text(self, text: str) -> str:
        """
        Normalize text for vectorization:
          - lowercase
          - remove punctuation to spaces
          - collapse whitespace
        """
        if not text:
            return ""
        text = text.lower()
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def build_index(self):
        """Fit TF-IDF on concatenated fields (title/authors/abstract/date)."""
        if not self.publications:
            logger.warning("No publications to index")
            return
        
        documents = []
        for pub in self.publications:
            # NOTE: keep field order stable; simple field-level boosting could be added by repetition
            doc_text = " ".join([
                pub.get('title', ''),
                " ".join(pub.get('authors', [])),
                pub.get('abstract', ''),
                pub.get('published_date', '')
            ])
            documents.append(self.preprocess_text(doc_text))
        
        self.tfidf_matrix = self.tfidf_vectorizer.fit_transform(documents)
        logger.info(f"Built TF-IDF index with shape {self.tfidf_matrix.shape}")
    
    def search(self, query: str, max_results: int = 20, 
               author_filter: Optional[str] = None,
               year_filter: Optional[str] = None) -> List[Dict]:
        """
        Search publications using TF-IDF cosine similarity.
        Filters:
          - author_filter: case-insensitive substring match over author names
          - year_filter: substring containment in published_date (e.g., '2024')
        """
        if not query:
            return []
        
        processed_query = self.preprocess_text(query)
        query_vector = self.tfidf_vectorizer.transform([processed_query])
        
        similarities = cosine_similarity(query_vector, self.tfidf_matrix).flatten()
        
        # Highest score first
        ranked_indices = np.argsort(similarities)[::-1]
        
        results = []
        for idx in ranked_indices:
            if len(results) >= max_results:
                break
            
            pub = self.publications[idx].copy()
            score = float(similarities[idx])
            
            if score == 0:
                continue  # PERF: skip non-matching docs early
            
            if author_filter:
                author_match = any(author_filter.lower() in author.lower() 
                                 for author in pub.get('authors', []))
                if not author_match:
                    continue
            
            if year_filter:
                # NOTE: loose contains; rely on YYYY in published_date;
                # could parse and compare strictly if needed.
                pub_date = pub.get('published_date', '')
                if year_filter not in pub_date:
                    continue
            
            pub['score'] = score
            
            # Attach author profile links if available
            author_profile_links = []
            for author in pub.get('authors', []):
                if author in self.author_profiles:
                    author_profile_links.append({
                        'name': author,
                        'profile_link': self.author_profiles[author]
                    })
            pub['author_profiles'] = author_profile_links
            
            results.append(pub)
        
        return results
    
    def get_statistics(self) -> Dict:
        """Aggregate basic corpus statistics for the UI."""
        total_authors = set()
        years = []
        
        for pub in self.publications:
            for author in pub.get('authors', []):
                total_authors.add(author)
            
            date_str = pub.get('published_date', '')
            year_match = re.search(r'\b(19|20)\d{2}\b', date_str)
            if year_match:
                years.append(year_match.group())
        
        return {
            'total_publications': len(self.publications),
            'total_unique_authors': len(total_authors),
            'total_dept_members': len(self.dept_members),
            'years_range': f"{min(years) if years else 'N/A'} - {max(years) if years else 'N/A'}",
            'indexed_at': datetime.now().isoformat()
        }

# Single engine instance for process lifetime (OK for this scale)
search_engine = SearchEngine()

# ------------------------------- Routes --------------------------------------
@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Coventry University Publications Search Engine API",
        "endpoints": {
            "/search": "Search publications",
            "/stats": "Get statistics",
            "/publications": "Get all publications",
            "/authors": "Get all authors"
        }
    }

@app.get("/search", response_model=SearchResult)
async def search_publications(
    q: str = Query(..., description="Search query"),
    limit: int = Query(20, ge=1, le=100, description="Maximum number of results"),
    author: Optional[str] = Query(None, description="Filter by author name"),
    year: Optional[str] = Query(None, description="Filter by publication year")
):
    """Search for publications; returns ranked results with optional filters."""
    start_time = datetime.now()
    
    if not q:
        # SAFETY: FastAPI already enforces required param; keep explicit check
        raise HTTPException(status_code=400, detail="Query parameter is required")
    
    results = search_engine.search(q, max_results=limit, author_filter=author, year_filter=year)
    
    search_time = (datetime.now() - start_time).total_seconds()
    
    return SearchResult(
        query=q,
        total_results=len(results),
        results=results,
        search_time=search_time
    )

@app.get("/stats")
async def get_statistics():
    """Get statistics about the indexed data."""
    return search_engine.get_statistics()

@app.get("/publications")
async def get_all_publications(
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0)
):
    """Get all publications with simple pagination."""
    end_idx = min(offset + limit, len(search_engine.publications))
    return {
        "total": len(search_engine.publications),
        "limit": limit,
        "offset": offset,
        "publications": search_engine.publications[offset:end_idx]
    }

@app.get("/authors")
async def get_all_authors():
    """Get all unique authors as a sorted list."""
    authors = set()
    for pub in search_engine.publications:
        for author in pub.get('authors', []):
            authors.add(author)
    
    return {
        "total": len(authors),
        "authors": sorted(list(authors))
    }

@app.get("/reindex")
async def reindex_data():
    """Reload data from disk and rebuild the TF-IDF index."""
    try:
        search_engine.load_data()
        search_engine.build_index()
        return {"message": "Data reindexed successfully", "stats": search_engine.get_statistics()}
    except Exception as e:
        # NOTE: surface minimal error detail to clients; logs hold full trace
        raise HTTPException(status_code=500, detail=f"Error reindexing: {str(e)}")

if __name__ == "__main__":
    # NOTE: --reload is convenient for local dev; disable in production.
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
