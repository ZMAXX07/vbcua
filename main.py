import os
import uvicorn
from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Initialize logging first
from backend.core.logging import logger
from backend.core.config import settings
from backend.core.exceptions import register_exception_handlers
from backend.database import init_db

# Load environment variables
load_dotenv()

# Initialize FastAPI App
app = FastAPI(
    title="VBCUA API",
    description="Voice-Based Concept Understanding Analyser API backend",
    version="1.0.0"
)

# 1. Register CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Register global exception handlers
register_exception_handlers(app)

# 3. Database initialization, Seeding, and AI model loading
@app.on_event("startup")
def startup_event():
    logger.info("Initializing database...")
    init_db()
    
    # Seed default reference concepts if empty
    from backend.database import SessionLocal
    from backend.models import ReferenceConcept
    
    db = SessionLocal()
    try:
        default_concepts = [
            {
                "title": "Machine Learning",
                "description": "Core algorithms that allow computers to learn and make predictions from data.",
                "keywords": "supervised,unsupervised,regression,classification,algorithms"
            },
            {
                "title": "Cloud Computing",
                "description": "Delivery of computing services over the internet to offer faster innovation and flexible resources.",
                "keywords": "aws,azure,gcp,serverless,saas,paas,iaas"
            },
            {
                "title": "Artificial Intelligence",
                "description": "Simulation of human intelligence processes by machines, especially computer systems.",
                "keywords": "nlp,computervision,robotics,heuristics,rationality"
            },
            {
                "title": "Deep Learning",
                "description": "A subset of machine learning based on artificial neural networks with representation learning.",
                "keywords": "cnn,rnn,transformers,backpropagation,gradient,neuralnetwork"
            },
            {
                "title": "Data Science",
                "description": "Interdisciplinary field that uses scientific methods, processes, and systems to extract knowledge from data.",
                "keywords": "pandas,numpy,statistics,visualization,dataanalysis"
            }
        ]
        
        for concept_data in default_concepts:
            existing = db.query(ReferenceConcept).filter(ReferenceConcept.title == concept_data["title"]).first()
            if not existing:
                db_concept = ReferenceConcept(
                    title=concept_data["title"],
                    description=concept_data["description"],
                    keywords=concept_data["keywords"]
                )
                db.add(db_concept)
        db.commit()
        logger.info("Database successfully initialized and seeded.")
    except Exception as e:
        logger.error(f"Error seeding database: {e}")
    finally:
        db.close()

    # Load ML models eagerly on startup in a background thread to prevent blocking Render's port scan
    logger.info("Initializing background thread to eagerly load ML Models on startup...")
    import threading
    import time
    def load_models_async():
        # Delay model loading by 5 seconds to ensure server binds to port first
        time.sleep(5)
        try:
            from services.semantic import get_semantic_model
            from services.transcription import get_whisper_model
            # Warmup models
            get_semantic_model()
            get_whisper_model()
            logger.info("Background thread: All ML models successfully warmed up and loaded in memory.")
        except Exception as e:
            logger.error(f"Background thread: Failed to eagerly load ML models: {e}. Lazy loading will be used.")

    threading.Thread(target=load_models_async, daemon=True).start()

# 4. Import and register routes under API v1 namespace
from backend.routes import auth, users, concepts, audio, ai, reports

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(auth.router)
api_v1_router.include_router(users.router)
api_v1_router.include_router(concepts.router)
api_v1_router.include_router(audio.router)
api_v1_router.include_router(ai.router)
api_v1_router.include_router(reports.router)

app.include_router(api_v1_router)

# Root route
@app.get("/")
async def root():
    return {
        "status": "success",
        "message": "Voice-Based Concept Understanding Analyser (VBCUA) API is running.",
        "version": "1.0.0",
        "docs_url": "/docs"
    }

if __name__ == "__main__":
    # Ensure binding to 0.0.0.0 by default for Render compatibility
    host = os.getenv("API_HOST", "0.0.0.0")
    # Read the dynamic PORT environment variable provided by Render, fallback to settings.API_PORT
    port = int(os.getenv("PORT", settings.API_PORT))
    # Disable reload mode in production
    is_production = os.getenv("ENV_MODE", "development") == "production"
    reload_mode = not is_production
    
    logger.info(f"Starting server on {host}:{port} (reload={reload_mode}, mode={os.getenv('ENV_MODE', 'development')})")
    uvicorn.run("main:app", host=host, port=port, reload=reload_mode)
