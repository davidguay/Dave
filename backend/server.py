from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Tuple
import uuid
from datetime import datetime, timedelta
import bcrypt
import jwt
from enum import Enum
import math
import re

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection with production-ready configuration
mongo_url = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
database_name = os.environ.get('DATABASE_NAME', os.environ.get('DB_NAME', 'jobcite_prod'))

client = AsyncIOMotorClient(mongo_url)
db = client[database_name]

# Health check function for MongoDB connection
async def check_mongodb_connection():
    """Check if MongoDB connection is working"""
    try:
        await client.admin.command('ping')
        print(f"✅ MongoDB connected successfully to database: {database_name}")
        return True
    except Exception as e:
        print(f"❌ MongoDB connection failed: {e}")
        return False

# Create the main app without a prefix
app = FastAPI(title="Job Cité API")

# Startup event to check MongoDB connection
@app.on_event("startup")
async def startup_event():
    await check_mongodb_connection()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# JWT Configuration - Production ready
SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "job-cite-secret-2024-fallback")
ALGORITHM = "HS256"
security = HTTPBearer()

# Enums
class UserRole(str, Enum):
    JOB_SEEKER = "job_seeker"
    EMPLOYER = "employer"

class JobType(str, Enum):
    RETAIL = "retail"
    RESTAURANT = "restaurant"
    CUSTOMER_SERVICE = "customer_service"
    GENERAL_HELPER = "general_helper"
    KITCHEN_HELPER = "kitchen_helper"
    OTHER = "other"

class SoftSkill(str, Enum):
    RELIABLE = "reliable"
    PUNCTUAL = "punctual"
    MOTIVATED = "motivated"
    TEAM_PLAYER = "team_player"
    GOOD_ATTITUDE = "good_attitude"
    QUICK_LEARNER = "quick_learner"

# Montreal Neighborhoods and Boroughs - Complete List
MONTREAL_NEIGHBORHOODS = [
    # Arrondissements principaux
    "Ville-Marie (Centre-Ville)",
    "Le Plateau-Mont-Royal", 
    "Rosemont-La Petite-Patrie",
    "Villeray-Saint-Michel-Parc-Extension",
    "Côte-des-Neiges-Notre-Dame-de-Grâce",
    "Ahuntsic-Cartierville",
    "Mercier-Hochelaga-Maisonneuve",
    "Saint-Laurent",
    "Verdun",
    "LaSalle",
    "Outremont",
    "Mont-Royal",
    "Westmount",
    "Saint-Léonard",
    "Anjou",
    "Montréal-Nord",
    "Rivière-des-Prairies-Pointe-aux-Trembles",
    "Pierrefonds-Roxboro",
    "L'Île-Bizard-Sainte-Geneviève",
    "Lachine",
    "Dorval",
    "Pointe-Claire",
    "Kirkland",
    "Beaconsfield",
    "Baie-d'Urfé",
    "Sainte-Anne-de-Bellevue",
    "Dollard-Des Ormeaux",
    "Côte-Saint-Luc",
    "Hampstead",
    "Montréal-Ouest",
    "Montréal-Est",
    
    # Quartiers populaires spécifiques
    "Vieux-Montréal",
    "Quartier Latin",
    "Mile-End",
    "Little Italy",
    "Quartier des Spectacles",
    "Griffintown",
    "Saint-Henri",
    "Pointe-Saint-Charles",
    "Hochelaga",
    "Maisonneuve",
    "Petite-Patrie",
    "Rosemont",
    "Villeray",
    "Parc-Extension",
    "Côte-des-Neiges",
    "Notre-Dame-de-Grâce (NDG)",
    "Snowdon",
    "Hampstead",
    "Town of Mount Royal (TMR)",
    
    # Autres secteurs
    "Autre"
]

# Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    email: str
    password_hash: str
    role: Optional[UserRole] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
class UserCreate(BaseModel):
    email: str
    password: str

class UserLogin(BaseModel):
    email: str
    password: str

class RoleSelection(BaseModel):
    role: UserRole

class JobSeekerProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    neighborhoods: List[str] = []
    soft_skills: List[SoftSkill] = []
    motivation_text: Optional[str] = None
    availability_days: List[str] = []  # ['monday', 'tuesday', etc.]
    availability_hours: Optional[str] = None  # 'morning', 'afternoon', 'evening', 'flexible'
    work_time_preference: Optional[str] = None  # New field for work time preference
    start_date_availability: Optional[str] = None  # New field for start date availability
    experiences: Optional[List[Dict]] = []  # New field for experiences
    created_at: datetime = Field(default_factory=datetime.utcnow)

class JobSeekerProfileCreate(BaseModel):
    first_name: str
    last_name: str
    phone: Optional[str] = None
    neighborhoods: List[str] = []
    soft_skills: List[SoftSkill] = []
    motivation_text: Optional[str] = None
    availability_days: List[str] = []
    availability_hours: Optional[str] = None
    work_time_preference: Optional[str] = None  # New field for work time preference
    start_date_availability: Optional[str] = None  # New field for start date availability
    experiences: Optional[List[Dict]] = []  # New field for experiences

class EmployerProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    company_name: str
    contact_person: str
    address: str
    phone: Optional[str] = None
    description: Optional[str] = None
    company_culture: Optional[str] = None  # New: Company culture and values
    work_environment: Optional[str] = None  # New: Work environment description
    benefits_offered: Optional[str] = None  # New: Benefits and perks
    company_size: Optional[str] = None  # New: Company size (small, medium, large)
    industry_sector: Optional[str] = None  # New: Industry/sector
    languages_required: Optional[List[str]] = []  # New: Required languages
    dress_code: Optional[str] = None  # New: Dress code/uniform requirements
    training_provided: Optional[str] = None  # New: Training and development
    created_at: datetime = Field(default_factory=datetime.utcnow)

class EmployerProfileCreate(BaseModel):
    company_name: str
    contact_person: str
    address: str
    phone: Optional[str] = None
    description: Optional[str] = None
    company_culture: Optional[str] = None
    work_environment: Optional[str] = None
    benefits_offered: Optional[str] = None
    company_size: Optional[str] = None
    industry_sector: Optional[str] = None
    languages_required: Optional[List[str]] = []
    dress_code: Optional[str] = None
    training_provided: Optional[str] = None

class Job(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    employer_id: str
    title: str
    description: str
    job_type: JobType
    neighborhood: str
    salary_range: Optional[str] = None
    hours_required: Optional[str] = None
    requirements: Optional[str] = None
    is_active: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)

class JobCreate(BaseModel):
    title: str
    description: str
    job_type: JobType
    neighborhood: str
    salary_range: Optional[str] = None
    hours_required: Optional[str] = None
    requirements: Optional[str] = None

class JobApplication(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_id: str
    job_seeker_id: str
    employer_id: str  # New: Direct reference to employer
    status: str = "pending"  # pending, reviewed, contacted, accepted, rejected
    message: Optional[str] = None
    # Candidate profile information (populated at application time)
    candidate_name: Optional[str] = None
    candidate_phone: Optional[str] = None
    candidate_neighborhoods: Optional[List[str]] = []
    candidate_soft_skills: Optional[List[str]] = []
    candidate_motivation: Optional[str] = None
    candidate_availability_days: Optional[List[str]] = []
    candidate_availability_hours: Optional[str] = None
    candidate_work_time_preference: Optional[str] = None
    candidate_start_date_availability: Optional[str] = None
    candidate_experiences: Optional[List[Dict]] = []
    # Matching score (to be calculated)
    compatibility_score: Optional[float] = None
    applied_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class JobApplicationCreate(BaseModel):
    job_id: str
    message: Optional[str] = None

class JobApplicationStatusUpdate(BaseModel):
    status: str  # pending, reviewed, contacted, accepted, rejected
    employer_notes: Optional[str] = None

class JobFavorite(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    job_seeker_id: str
    job_id: str
    created_at: datetime = Field(default_factory=datetime.utcnow)

class JobFavoriteCreate(BaseModel):
    job_id: str

# Matching Algorithm Functions
def calculate_geographic_compatibility(job_seeker_neighborhoods: List[str], job_neighborhood: str) -> float:
    """Calculate geographic compatibility score (0-1)"""
    if not job_seeker_neighborhoods or not job_neighborhood:
        return 0.0
    
    # Direct match gets maximum score
    if job_neighborhood in job_seeker_neighborhoods:
        return 1.0
    
    # Partial matches for adjacent neighborhoods
    neighborhood_proximity = {
        'Ville-Marie (Centre-Ville)': ['Vieux-Montréal', 'Quartier des Spectacles', 'Quartier Latin'],
        'Le Plateau-Mont-Royal': ['Mile-End', 'Little Italy', 'Rosemont-La Petite-Patrie'],
        'Rosemont-La Petite-Patrie': ['Le Plateau-Mont-Royal', 'Petite-Patrie', 'Villeray'],
        'Saint-Henri': ['Griffintown', 'Pointe-Saint-Charles', 'Verdun'],
        'Griffintown': ['Ville-Marie (Centre-Ville)', 'Saint-Henri', 'Vieux-Montréal']
    }
    
    for neighborhood in job_seeker_neighborhoods:
        if job_neighborhood in neighborhood_proximity.get(neighborhood, []):
            return 0.7
        if neighborhood in neighborhood_proximity.get(job_neighborhood, []):
            return 0.7
    
    return 0.3  # Still some compatibility for Montreal area

def calculate_availability_compatibility(
    job_seeker_days: List[str], 
    job_seeker_hours: str,
    job_seeker_work_time: str,
    job_requirements: Dict
) -> float:
    """Calculate availability compatibility score (0-1)"""
    score = 0.0
    
    # Days compatibility (0.4 weight)
    if job_seeker_days:
        # Assume most jobs need weekdays, give bonus for weekend availability
        weekdays = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday']
        weekends = ['saturday', 'sunday']
        
        has_weekdays = any(day in job_seeker_days for day in weekdays)
        has_weekends = any(day in job_seeker_days for day in weekends)
        
        if has_weekdays and has_weekends:
            score += 0.4  # Very flexible
        elif has_weekdays:
            score += 0.35  # Good for most jobs
        elif has_weekends:
            score += 0.25  # Good for retail/service
        else:
            score += 0.1  # Limited availability
    
    # Hours compatibility (0.3 weight)
    if job_seeker_hours:
        if job_seeker_hours == 'flexible':
            score += 0.3
        elif job_seeker_hours in ['morning', 'afternoon', 'evening']:
            score += 0.25
        else:
            score += 0.2
    
    # Work time preference compatibility (0.3 weight)
    if job_seeker_work_time:
        # Most entry-level jobs are part-time, so give higher score for part-time preference
        work_time_scores = {
            'partTime': 0.3, 'student': 0.28, 'flexibleHours': 0.25,
            'fullTime': 0.22, 'weekend': 0.2, 'evenings': 0.18, 
            'casual': 0.15, 'summer': 0.1
        }
        score += work_time_scores.get(job_seeker_work_time, 0.15)
    
    return min(score, 1.0)

def calculate_language_compatibility(job_seeker_profile: Dict, employer_languages: List[str]) -> float:
    """Calculate language compatibility score (0-1)"""
    if not employer_languages:
        return 1.0  # No language requirements
    
    # For now, assume job seekers in Montreal have basic French/English
    # In a real system, this would be part of the job seeker profile
    assumed_languages = ['french', 'english']
    
    if 'bilingual' in employer_languages:
        # Require both French and English
        return 0.8  # Assume good bilingual capability in Montreal
    
    # Check individual language requirements
    matches = sum(1 for lang in employer_languages if lang in assumed_languages)
    total_required = len(employer_languages)
    
    return matches / total_required if total_required > 0 else 1.0

def calculate_soft_skills_compatibility(job_seeker_skills: List[str], job_type: str) -> float:
    """Calculate soft skills compatibility score (0-1)"""
    if not job_seeker_skills:
        return 0.0
    
    # Define important skills for different job types
    job_type_skills = {
        'restaurant': ['reliable', 'team_player', 'quick_learner', 'good_attitude'],
        'retail': ['good_attitude', 'reliable', 'motivated', 'team_player'],
        'customer_service': ['good_attitude', 'motivated', 'reliable', 'team_player'],
        'general_helper': ['reliable', 'motivated', 'quick_learner'],
        'kitchen_helper': ['reliable', 'team_player', 'quick_learner'],
        'other': ['reliable', 'motivated', 'good_attitude']
    }
    
    important_skills = job_type_skills.get(job_type, job_type_skills['other'])
    matches = sum(1 for skill in job_seeker_skills if skill in important_skills)
    
    # Bonus for having many skills
    skill_bonus = min(len(job_seeker_skills) * 0.1, 0.3)
    base_score = matches / len(important_skills) if important_skills else 0
    
    return min(base_score + skill_bonus, 1.0)

def calculate_experience_compatibility(job_seeker_experiences: List[Dict], job_type: str) -> float:
    """Calculate experience compatibility score (0-1)"""
    if not job_seeker_experiences:
        return 0.5  # Neutral score for no experience (entry-level focus)
    
    # Keywords for different job types
    job_type_keywords = {
        'restaurant': ['restaurant', 'food', 'service', 'customer', 'hospitality', 'server', 'kitchen'],
        'retail': ['retail', 'sales', 'customer', 'store', 'shop', 'cash', 'inventory'],
        'customer_service': ['customer', 'service', 'support', 'communication', 'phone', 'help'],
        'general_helper': ['helper', 'assistant', 'support', 'maintenance', 'cleaning'],
        'kitchen_helper': ['kitchen', 'food', 'cooking', 'prep', 'restaurant', 'culinary']
    }
    
    keywords = job_type_keywords.get(job_type, [])
    if not keywords:
        return 0.6  # Default score if job type not found
    
    total_relevance = 0
    for exp in job_seeker_experiences:
        exp_text = f"{exp.get('title', '')} {exp.get('description', '')} {exp.get('type', '')}".lower()
        matches = sum(1 for keyword in keywords if keyword in exp_text)
        total_relevance += matches / len(keywords) if keywords else 0
    
    # Average relevance across experiences, with bonus for multiple relevant experiences
    avg_relevance = total_relevance / len(job_seeker_experiences)
    experience_bonus = min(len(job_seeker_experiences) * 0.1, 0.2)
    
    return min(avg_relevance + experience_bonus + 0.3, 1.0)  # +0.3 base for having any experience

def calculate_motivation_compatibility(motivation_text: str) -> float:
    """Calculate motivation compatibility score based on text analysis (0-1)"""
    if not motivation_text:
        return 0.5  # Neutral score for no motivation text
    
    # Positive motivation keywords
    positive_keywords = [
        'motivated', 'passionate', 'learn', 'grow', 'team', 'help', 'service',
        'experience', 'career', 'opportunity', 'dedicated', 'hardworking',
        'enthusiastic', 'eager', 'responsible', 'reliable', 'committed'
    ]
    
    text_lower = motivation_text.lower()
    word_count = len(text_lower.split())
    keyword_matches = sum(1 for keyword in positive_keywords if keyword in text_lower)
    
    # Base score from keyword density
    keyword_density = keyword_matches / len(positive_keywords)
    
    # Length bonus (detailed motivation shows effort)
    length_bonus = min(word_count / 50, 0.3)  # Up to 0.3 bonus for 50+ words
    
    # Quality indicators
    quality_bonus = 0
    if len(text_lower) > 100:  # Substantial text
        quality_bonus += 0.1
    if any(word in text_lower for word in ['because', 'since', 'want to', 'goal']):  # Shows reasoning
        quality_bonus += 0.1
    
    return min(keyword_density + length_bonus + quality_bonus + 0.4, 1.0)  # +0.4 base for having motivation

def calculate_overall_compatibility_score(
    job_seeker_profile: Dict, 
    job: Dict, 
    employer_profile: Dict
) -> Tuple[float, Dict[str, float]]:
    """
    Calculate overall compatibility score with weighted criteria
    Returns: (total_score, breakdown_scores)
    """
    
    # Extract data safely
    job_seeker_neighborhoods = job_seeker_profile.get('neighborhoods', [])
    job_seeker_skills = job_seeker_profile.get('soft_skills', [])
    job_seeker_days = job_seeker_profile.get('availability_days', [])
    job_seeker_hours = job_seeker_profile.get('availability_hours', '')
    job_seeker_work_time = job_seeker_profile.get('work_time_preference', '')
    job_seeker_experiences = job_seeker_profile.get('experiences', [])
    job_seeker_motivation = job_seeker_profile.get('motivation_text', '')
    
    job_neighborhood = job.get('neighborhood', '')
    job_type = job.get('job_type', '')
    employer_languages = employer_profile.get('languages_required', []) if employer_profile else []
    
    # Calculate individual scores
    geo_score = calculate_geographic_compatibility(job_seeker_neighborhoods, job_neighborhood)
    availability_score = calculate_availability_compatibility(
        job_seeker_days, job_seeker_hours, job_seeker_work_time, {}
    )
    language_score = calculate_language_compatibility(job_seeker_profile, employer_languages)
    skills_score = calculate_soft_skills_compatibility(job_seeker_skills, job_type)
    experience_score = calculate_experience_compatibility(job_seeker_experiences, job_type)
    motivation_score = calculate_motivation_compatibility(job_seeker_motivation)
    
    # Weighted total (weights must sum to 1.0)
    weights = {
        'geographic': 0.25,
        'availability': 0.20,
        'languages': 0.15,
        'soft_skills': 0.20,
        'experience': 0.10,
        'motivation': 0.10
    }
    
    breakdown = {
        'geographic': geo_score,
        'availability': availability_score,
        'languages': language_score,
        'soft_skills': skills_score,
        'experience': experience_score,
        'motivation': motivation_score
    }
    
    total_score = sum(score * weights[key] for key, score in breakdown.items())
    
    return total_score, breakdown

# Utility functions
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=7)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        user_id = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        user = await db.users.find_one({"id": user_id})
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        return User(**user)
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Authentication routes
@api_router.post("/auth/register")
async def register(user_data: UserCreate):
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create user
    user = User(
        email=user_data.email,
        password_hash=hash_password(user_data.password)
    )
    
    await db.users.insert_one(user.dict())
    
    # Create token
    access_token = create_access_token(data={"sub": user.id, "email": user.email})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {"id": user.id, "email": user.email, "role": user.role}
    }

@api_router.post("/auth/login")
async def login(user_data: UserLogin):
    user = await db.users.find_one({"email": user_data.email})
    if not user or not verify_password(user_data.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token = create_access_token(data={"sub": user["id"], "email": user["email"]})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {"id": user["id"], "email": user["email"], "role": user["role"]}
    }

@api_router.post("/auth/select-role")
async def select_role(role_data: RoleSelection, current_user: User = Depends(get_current_user)):
    await db.users.update_one(
        {"id": current_user.id},
        {"$set": {"role": role_data.role}}
    )
    
    return {"message": "Role updated successfully", "role": role_data.role}

# Profile routes
@api_router.post("/profiles/job-seeker")
async def create_job_seeker_profile(profile_data: JobSeekerProfileCreate, current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.JOB_SEEKER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Check if profile exists
    existing = await db.job_seeker_profiles.find_one({"user_id": current_user.id})
    if existing:
        raise HTTPException(status_code=400, detail="Profile already exists")
    
    profile = JobSeekerProfile(user_id=current_user.id, **profile_data.dict())
    await db.job_seeker_profiles.insert_one(profile.dict())
    
    return profile

@api_router.get("/profiles/job-seeker")
async def get_job_seeker_profile(current_user: User = Depends(get_current_user)):
    profile = await db.job_seeker_profiles.find_one({"user_id": current_user.id})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return JobSeekerProfile(**profile)

@api_router.post("/profiles/employer")
async def create_employer_profile(profile_data: EmployerProfileCreate, current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.EMPLOYER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    existing = await db.employer_profiles.find_one({"user_id": current_user.id})
    if existing:
        raise HTTPException(status_code=400, detail="Profile already exists")
    
    profile = EmployerProfile(user_id=current_user.id, **profile_data.dict())
    await db.employer_profiles.insert_one(profile.dict())
    
    return profile

@api_router.get("/profiles/employer")
async def get_employer_profile(current_user: User = Depends(get_current_user)):
    profile = await db.employer_profiles.find_one({"user_id": current_user.id})
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return EmployerProfile(**profile)

# Job routes
@api_router.post("/jobs")
async def create_job(job_data: JobCreate, current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.EMPLOYER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get employer profile
    employer = await db.employer_profiles.find_one({"user_id": current_user.id})
    if not employer:
        raise HTTPException(status_code=400, detail="Employer profile required")
    
    job = Job(employer_id=employer["id"], **job_data.dict())
    await db.jobs.insert_one(job.dict())
    
    return job

@api_router.get("/jobs")
async def get_jobs(neighborhood: Optional[str] = None, job_type: Optional[str] = None):
    query = {"is_active": True}
    if neighborhood:
        query["neighborhood"] = neighborhood
    if job_type:
        query["job_type"] = job_type
    
    jobs = await db.jobs.find(query).sort("created_at", -1).to_list(100)
    
    # Enrich with employer info
    enriched_jobs = []
    for job in jobs:
        # Remove MongoDB ObjectId
        if '_id' in job:
            del job['_id']
            
        employer = await db.employer_profiles.find_one({"id": job["employer_id"]})
        if employer:
            job["company_name"] = employer["company_name"]
            job["company_address"] = employer["address"]
            job["company_description"] = employer.get("description")
            job["company_culture"] = employer.get("company_culture")
            job["work_environment"] = employer.get("work_environment")
            job["benefits_offered"] = employer.get("benefits_offered")
            job["company_size"] = employer.get("company_size")
            job["industry_sector"] = employer.get("industry_sector")
            job["languages_required"] = employer.get("languages_required", [])
            job["dress_code"] = employer.get("dress_code")
            job["training_provided"] = employer.get("training_provided")
        
        enriched_jobs.append(job)
    
    return enriched_jobs

@api_router.get("/jobs/{job_id}")
async def get_job(job_id: str):
    job = await db.jobs.find_one({"id": job_id, "is_active": True})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Remove MongoDB ObjectId
    if '_id' in job:
        del job['_id']
        
    # Get employer info
    employer = await db.employer_profiles.find_one({"id": job["employer_id"]})
    if employer:
        job["company_name"] = employer["company_name"]
        job["company_address"] = employer["address"]
        job["company_description"] = employer.get("description")
        job["company_culture"] = employer.get("company_culture")
        job["work_environment"] = employer.get("work_environment")
        job["benefits_offered"] = employer.get("benefits_offered")
        job["company_size"] = employer.get("company_size")
        job["industry_sector"] = employer.get("industry_sector")
        job["languages_required"] = employer.get("languages_required", [])
        job["dress_code"] = employer.get("dress_code")
        job["training_provided"] = employer.get("training_provided")
    
    return job

# Application routes
@api_router.post("/applications")
async def apply_to_job(application_data: JobApplicationCreate, current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.JOB_SEEKER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get job seeker profile
    profile = await db.job_seeker_profiles.find_one({"user_id": current_user.id})
    if not profile:
        raise HTTPException(status_code=400, detail="Job seeker profile required")
    
    # Get job details to find employer
    job = await db.jobs.find_one({"id": application_data.job_id})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Check if already applied
    existing = await db.job_applications.find_one({
        "job_id": application_data.job_id,
        "job_seeker_id": profile["id"]
    })
    if existing:
        raise HTTPException(status_code=400, detail="Already applied to this job")
    
    # Create enriched application with complete candidate profile
    application = JobApplication(
        job_seeker_id=profile["id"],
        employer_id=job["employer_id"],
        candidate_name=f"{profile.get('first_name', '')} {profile.get('last_name', '')}".strip(),
        candidate_phone=profile.get("phone"),
        candidate_neighborhoods=profile.get("neighborhoods", []),
        candidate_soft_skills=profile.get("soft_skills", []),
        candidate_motivation=profile.get("motivation_text"),
        candidate_availability_days=profile.get("availability_days", []),
        candidate_availability_hours=profile.get("availability_hours"),
        candidate_work_time_preference=profile.get("work_time_preference"),
        candidate_start_date_availability=profile.get("start_date_availability"),
        candidate_experiences=profile.get("experiences", []),
        **application_data.dict()
    )
    await db.job_applications.insert_one(application.dict())
    
    return application

@api_router.get("/applications/my-applications")
async def get_my_applications(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.JOB_SEEKER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    profile = await db.job_seeker_profiles.find_one({"user_id": current_user.id})
    if not profile:
        return []
    
    applications = await db.job_applications.find({"job_seeker_id": profile["id"]}).sort("applied_at", -1).to_list(100)
    
    # Enrich with job info and employer info
    for app in applications:
        if '_id' in app:
            del app['_id']
        
        job = await db.jobs.find_one({"id": app["job_id"]})
        if job:
            app["job_title"] = job["title"]
            app["job_description"] = job.get("description")
            app["job_neighborhood"] = job.get("neighborhood")
            app["job_type"] = job.get("job_type")
            app["salary_range"] = job.get("salary_range")
            
            # Get employer info
            employer = await db.employer_profiles.find_one({"id": job["employer_id"]})
            if employer:
                app["company_name"] = employer["company_name"]
                app["company_description"] = employer.get("description")
    
    return applications

# Job Favorites routes
@api_router.post("/favorites")
async def add_job_to_favorites(favorite_data: JobFavoriteCreate, current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.JOB_SEEKER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get job seeker profile
    profile = await db.job_seeker_profiles.find_one({"user_id": current_user.id})
    if not profile:
        raise HTTPException(status_code=400, detail="Job seeker profile required")
    
    # Check if job exists
    job = await db.jobs.find_one({"id": favorite_data.job_id})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Check if already in favorites
    existing = await db.job_favorites.find_one({
        "job_seeker_id": profile["id"],
        "job_id": favorite_data.job_id
    })
    if existing:
        raise HTTPException(status_code=400, detail="Job already in favorites")
    
    favorite = JobFavorite(
        job_seeker_id=profile["id"],
        **favorite_data.dict()
    )
    await db.job_favorites.insert_one(favorite.dict())
    
    return {"message": "Job added to favorites", "favorite_id": favorite.id}

@api_router.delete("/favorites/{job_id}")
async def remove_job_from_favorites(job_id: str, current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.JOB_SEEKER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get job seeker profile
    profile = await db.job_seeker_profiles.find_one({"user_id": current_user.id})
    if not profile:
        raise HTTPException(status_code=400, detail="Job seeker profile required")
    
    # Remove from favorites
    result = await db.job_favorites.delete_one({
        "job_seeker_id": profile["id"],
        "job_id": job_id
    })
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Job not found in favorites")
    
    return {"message": "Job removed from favorites"}

@api_router.get("/favorites")
async def get_my_favorites(current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.JOB_SEEKER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    profile = await db.job_seeker_profiles.find_one({"user_id": current_user.id})
    if not profile:
        return []
    
    favorites = await db.job_favorites.find({"job_seeker_id": profile["id"]}).sort("created_at", -1).to_list(100)
    
    # Enrich with job and employer info
    enriched_favorites = []
    for fav in favorites:
        if '_id' in fav:
            del fav['_id']
        
        job = await db.jobs.find_one({"id": fav["job_id"]})
        if job:
            # Remove MongoDB ObjectId from job
            if '_id' in job:
                del job['_id']
            
            # Add favorite metadata
            job["favorited_at"] = fav["created_at"]
            job["favorite_id"] = fav["id"]
            
            # Enrich with employer info
            employer = await db.employer_profiles.find_one({"id": job["employer_id"]})
            if employer:
                job["company_name"] = employer["company_name"]
                job["company_address"] = employer["address"]
                job["company_description"] = employer.get("description")
                job["company_culture"] = employer.get("company_culture")
                job["benefits_offered"] = employer.get("benefits_offered")
                job["company_size"] = employer.get("company_size")
                job["industry_sector"] = employer.get("industry_sector")
            
            # Check if already applied
            existing_application = await db.job_applications.find_one({
                "job_seeker_id": profile["id"],
                "job_id": job["id"]
            })
            job["already_applied"] = existing_application is not None
            if existing_application:
                job["application_status"] = existing_application.get("status", "pending")
            
            enriched_favorites.append(job)
    
    return enriched_favorites

@api_router.get("/favorites/check/{job_id}")
async def check_if_job_is_favorite(job_id: str, current_user: User = Depends(get_current_user)):
    if current_user.role != UserRole.JOB_SEEKER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    profile = await db.job_seeker_profiles.find_one({"user_id": current_user.id})
    if not profile:
        return {"is_favorite": False}
    
    favorite = await db.job_favorites.find_one({
        "job_seeker_id": profile["id"],
        "job_id": job_id
    })
    
    return {"is_favorite": favorite is not None}

@api_router.get("/applications/employer")
async def get_employer_applications(current_user: User = Depends(get_current_user)):
    """Get all applications for jobs posted by this employer"""
    if current_user.role != UserRole.EMPLOYER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get employer profile
    employer = await db.employer_profiles.find_one({"user_id": current_user.id})
    if not employer:
        raise HTTPException(status_code=400, detail="Employer profile required")
    
    # Get all applications for this employer's jobs
    applications = await db.job_applications.find({"employer_id": employer["id"]}).sort("applied_at", -1).to_list(200)
    
    # Enrich with job information
    enriched_applications = []
    for app in applications:
        # Remove MongoDB ObjectId
        if '_id' in app:
            del app['_id']
            
        job = await db.jobs.find_one({"id": app["job_id"]})
        if job:
            app["job_title"] = job["title"]
            app["job_type"] = job["job_type"]
            app["job_neighborhood"] = job["neighborhood"]
        
        enriched_applications.append(app)
    
    return enriched_applications

@api_router.put("/applications/{application_id}/status")
async def update_application_status(
    application_id: str, 
    status_update: JobApplicationStatusUpdate, 
    current_user: User = Depends(get_current_user)
):
    """Update application status (employer only)"""
    if current_user.role != UserRole.EMPLOYER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get employer profile
    employer = await db.employer_profiles.find_one({"user_id": current_user.id})
    if not employer:
        raise HTTPException(status_code=400, detail="Employer profile required")
    
    # Find application and verify it belongs to this employer
    application = await db.job_applications.find_one({"id": application_id})
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")
    
    if application["employer_id"] != employer["id"]:
        raise HTTPException(status_code=403, detail="Not authorized to update this application")
    
    # Update application status
    await db.job_applications.update_one(
        {"id": application_id},
        {
            "$set": {
                "status": status_update.status,
                "updated_at": datetime.utcnow(),
                **({"employer_notes": status_update.employer_notes} if status_update.employer_notes else {})
            }
        }
    )
    
    return {"message": "Application status updated successfully", "status": status_update.status}

@api_router.get("/applications/stats")
async def get_application_stats(current_user: User = Depends(get_current_user)):
    """Get application statistics for employer dashboard"""
    if current_user.role != UserRole.EMPLOYER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get employer profile
    employer = await db.employer_profiles.find_one({"user_id": current_user.id})
    if not employer:
        return {"total": 0, "pending": 0, "reviewed": 0, "contacted": 0, "accepted": 0, "rejected": 0}
    
    # Get application counts by status
    pipeline = [
        {"$match": {"employer_id": employer["id"]}},
        {"$group": {"_id": "$status", "count": {"$sum": 1}}}
    ]
    
    stats = {}
    async for result in db.job_applications.aggregate(pipeline):
        stats[result["_id"]] = result["count"]
    
    return {
        "total": sum(stats.values()),
        "pending": stats.get("pending", 0),
        "reviewed": stats.get("reviewed", 0),
        "contacted": stats.get("contacted", 0),
        "accepted": stats.get("accepted", 0),
        "rejected": stats.get("rejected", 0)
    }

# Matching and Suggestions routes
@api_router.get("/matching/suggestions/jobs/{job_seeker_user_id}")
async def get_job_suggestions_for_seeker(
    job_seeker_user_id: str, 
    limit: int = 10,
    current_user: User = Depends(get_current_user)
):
    """Get job suggestions for a specific job seeker based on compatibility scoring"""
    if current_user.role != UserRole.JOB_SEEKER or current_user.id != job_seeker_user_id:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get job seeker profile
    job_seeker_profile = await db.job_seeker_profiles.find_one({"user_id": job_seeker_user_id})
    if not job_seeker_profile:
        raise HTTPException(status_code=404, detail="Job seeker profile not found")
    
    # Get all active jobs
    jobs = await db.jobs.find({"is_active": True}).to_list(200)
    
    job_suggestions = []
    for job in jobs:
        # Remove MongoDB ObjectId
        if '_id' in job:
            del job['_id']
            
        # Get employer profile for language requirements
        employer = await db.employer_profiles.find_one({"id": job["employer_id"]})
        
        # Calculate compatibility score
        compatibility_score, score_breakdown = calculate_overall_compatibility_score(
            job_seeker_profile, job, employer
        )
        
        # Enrich job with employer info and compatibility
        if employer:
            job["company_name"] = employer["company_name"]
            job["company_address"] = employer["address"]
            job["company_description"] = employer.get("description")
            job["company_culture"] = employer.get("company_culture")
            job["benefits_offered"] = employer.get("benefits_offered")
            job["company_size"] = employer.get("company_size")
            job["industry_sector"] = employer.get("industry_sector")
        
        job["compatibility_score"] = round(compatibility_score, 3)
        job["score_breakdown"] = score_breakdown
        job["match_percentage"] = round(compatibility_score * 100)
        
        job_suggestions.append(job)
    
    # Sort by compatibility score (highest first) and limit results
    job_suggestions.sort(key=lambda x: x["compatibility_score"], reverse=True)
    return job_suggestions[:limit]

@api_router.get("/matching/suggestions/candidates/{job_id}")
async def get_candidate_suggestions_for_job(
    job_id: str, 
    limit: int = 20,
    current_user: User = Depends(get_current_user)
):
    """Get candidate suggestions for a specific job based on compatibility scoring"""
    if current_user.role != UserRole.EMPLOYER:
        raise HTTPException(status_code=403, detail="Access denied")
    
    # Get employer profile to verify ownership
    employer = await db.employer_profiles.find_one({"user_id": current_user.id})
    if not employer:
        raise HTTPException(status_code=400, detail="Employer profile required")
    
    # Get job and verify ownership
    job = await db.jobs.find_one({"id": job_id})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    if job["employer_id"] != employer["id"]:
        raise HTTPException(status_code=403, detail="Access denied - not your job")
    
    # Get all job seeker profiles
    job_seekers = await db.job_seeker_profiles.find({}).to_list(500)
    
    # Get existing applications for this job to exclude already applied candidates
    existing_applications = await db.job_applications.find({"job_id": job_id}).to_list(1000)
    applied_seeker_ids = {app["job_seeker_id"] for app in existing_applications}
    
    candidate_suggestions = []
    for seeker in job_seekers:
        # Skip candidates who already applied
        if seeker["id"] in applied_seeker_ids:
            continue
            
        # Remove MongoDB ObjectId
        if '_id' in seeker:
            del seeker['_id']
        
        # Calculate compatibility score
        compatibility_score, score_breakdown = calculate_overall_compatibility_score(
            seeker, job, employer
        )
        
        # Add matching info to candidate
        candidate = {
            "job_seeker_id": seeker["id"],
            "candidate_name": f"{seeker.get('first_name', '')} {seeker.get('last_name', '')}".strip(),
            "candidate_phone": seeker.get("phone"),
            "candidate_neighborhoods": seeker.get("neighborhoods", []),
            "candidate_soft_skills": seeker.get("soft_skills", []),
            "candidate_motivation": seeker.get("motivation_text"),
            "candidate_availability_days": seeker.get("availability_days", []),
            "candidate_availability_hours": seeker.get("availability_hours"),
            "candidate_work_time_preference": seeker.get("work_time_preference"),
            "candidate_start_date_availability": seeker.get("start_date_availability"),
            "candidate_experiences": seeker.get("experiences", []),
            "compatibility_score": round(compatibility_score, 3),
            "score_breakdown": score_breakdown,
            "match_percentage": round(compatibility_score * 100),
            "recommendation_reason": generate_recommendation_reason(score_breakdown, compatibility_score)
        }
        
        candidate_suggestions.append(candidate)
    
    # Sort by compatibility score (highest first) and limit results
    candidate_suggestions.sort(key=lambda x: x["compatibility_score"], reverse=True)
    return candidate_suggestions[:limit]

@api_router.get("/matching/score/{job_id}/{job_seeker_id}")
async def get_specific_compatibility_score(
    job_id: str, 
    job_seeker_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get detailed compatibility score between a specific job and job seeker"""
    # Get job
    job = await db.jobs.find_one({"id": job_id})
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Get job seeker profile
    job_seeker = await db.job_seeker_profiles.find_one({"id": job_seeker_id})
    if not job_seeker:
        raise HTTPException(status_code=404, detail="Job seeker not found")
    
    # Get employer profile
    employer = await db.employer_profiles.find_one({"id": job["employer_id"]})
    
    # Calculate detailed compatibility
    compatibility_score, score_breakdown = calculate_overall_compatibility_score(
        job_seeker, job, employer
    )
    
    return {
        "job_id": job_id,
        "job_seeker_id": job_seeker_id,
        "job_title": job.get("title"),
        "candidate_name": f"{job_seeker.get('first_name', '')} {job_seeker.get('last_name', '')}".strip(),
        "compatibility_score": round(compatibility_score, 3),
        "match_percentage": round(compatibility_score * 100),
        "score_breakdown": score_breakdown,
        "recommendation": generate_recommendation_reason(score_breakdown, compatibility_score)
    }

def generate_recommendation_reason(score_breakdown: Dict[str, float], total_score: float) -> str:
    """Generate a human-readable recommendation reason based on scores"""
    strengths = []
    
    if score_breakdown.get('geographic', 0) > 0.8:
        strengths.append("excellente localisation")
    elif score_breakdown.get('geographic', 0) > 0.6:
        strengths.append("bonne localisation")
    
    if score_breakdown.get('soft_skills', 0) > 0.8:
        strengths.append("qualités personnelles excellentes")
    elif score_breakdown.get('soft_skills', 0) > 0.6:
        strengths.append("bonnes qualités personnelles")
    
    if score_breakdown.get('availability', 0) > 0.8:
        strengths.append("très disponible")
    elif score_breakdown.get('availability', 0) > 0.6:
        strengths.append("bonne disponibilité")
    
    if score_breakdown.get('motivation', 0) > 0.8:
        strengths.append("très motivé(e)")
    elif score_breakdown.get('motivation', 0) > 0.6:
        strengths.append("bien motivé(e)")
    
    if score_breakdown.get('experience', 0) > 0.7:
        strengths.append("expériences pertinentes")
    
    if total_score > 0.8:
        return f"Candidat excellent : {', '.join(strengths[:3])}"
    elif total_score > 0.6:
        return f"Bon candidat : {', '.join(strengths[:2])}"
    elif total_score > 0.4:
        return f"Candidat potentiel : {', '.join(strengths[:1]) if strengths else 'profil intéressant'}"
    else:
        return "Compatibilité limitée"

# Data routes
@api_router.get("/data/neighborhoods")
async def get_neighborhoods():
    return MONTREAL_NEIGHBORHOODS

@api_router.get("/data/job-types")
async def get_job_types():
    return [{"value": jt.value, "label": jt.value.replace("_", " ").title()} for jt in JobType]

@api_router.get("/data/soft-skills")
async def get_soft_skills():
    # Return bilingual soft skills with proper French terms
    return [
        {"value": "reliable", "label_fr": "Fiable", "label_en": "Reliable"},
        {"value": "punctual", "label_fr": "Ponctuel(le)", "label_en": "Punctual"},
        {"value": "motivated", "label_fr": "Motivé(e)", "label_en": "Motivated"},
        {"value": "team_player", "label_fr": "Esprit d'équipe", "label_en": "Team Player"},
        {"value": "good_attitude", "label_fr": "Bonne attitude", "label_en": "Good Attitude"},
        {"value": "quick_learner", "label_fr": "Apprentissage rapide", "label_en": "Quick Learner"}
    ]

@api_router.get("/data/company-sizes")
async def get_company_sizes():
    return [
        {"value": "startup", "label_fr": "Start-up (1-10 employés)", "label_en": "Startup (1-10 employees)"},
        {"value": "small", "label_fr": "Petite entreprise (11-50 employés)", "label_en": "Small business (11-50 employees)"},
        {"value": "medium", "label_fr": "Moyenne entreprise (51-200 employés)", "label_en": "Medium business (51-200 employees)"},
        {"value": "large", "label_fr": "Grande entreprise (200+ employés)", "label_en": "Large business (200+ employees)"},
        {"value": "franchise", "label_fr": "Franchise", "label_en": "Franchise"}
    ]

@api_router.get("/data/industry-sectors")
async def get_industry_sectors():
    return [
        {"value": "retail", "label_fr": "Commerce de détail", "label_en": "Retail"},
        {"value": "food_service", "label_fr": "Restauration", "label_en": "Food Service"},
        {"value": "hospitality", "label_fr": "Hôtellerie", "label_en": "Hospitality"},
        {"value": "customer_service", "label_fr": "Service à la clientèle", "label_en": "Customer Service"},
        {"value": "logistics", "label_fr": "Logistique", "label_en": "Logistics"},
        {"value": "health_care", "label_fr": "Soins de santé", "label_en": "Health Care"},
        {"value": "education", "label_fr": "Éducation", "label_en": "Education"},
        {"value": "technology", "label_fr": "Technologie", "label_en": "Technology"},
        {"value": "manufacturing", "label_fr": "Fabrication", "label_en": "Manufacturing"},
        {"value": "other", "label_fr": "Autre", "label_en": "Other"}
    ]

@api_router.get("/data/languages")
async def get_languages():
    return [
        {"value": "french", "label_fr": "Français", "label_en": "French"},
        {"value": "english", "label_fr": "Anglais", "label_en": "English"},
        {"value": "bilingual", "label_fr": "Bilingue (FR/EN)", "label_en": "Bilingual (FR/EN)"},
        {"value": "spanish", "label_fr": "Espagnol", "label_en": "Spanish"},
        {"value": "italian", "label_fr": "Italien", "label_en": "Italian"},
        {"value": "arabic", "label_fr": "Arabe", "label_en": "Arabic"},
        {"value": "other", "label_fr": "Autre", "label_en": "Other"}
    ]

@api_router.get("/data/application-statuses")
async def get_application_statuses():
    return [
        {"value": "pending", "label_fr": "En attente", "label_en": "Pending", "color": "gray"},
        {"value": "reviewed", "label_fr": "Examiné", "label_en": "Reviewed", "color": "blue"},
        {"value": "contacted", "label_fr": "Contacté", "label_en": "Contacted", "color": "yellow"},
        {"value": "accepted", "label_fr": "Accepté", "label_en": "Accepted", "color": "green"},
        {"value": "rejected", "label_fr": "Refusé", "label_en": "Rejected", "color": "red"}
    ]

# Health check endpoint for deployment
@app.get("/health")
async def health_check():
    """Health check endpoint for deployment monitoring"""
    try:
        # Check MongoDB connection
        await client.admin.command('ping')
        mongodb_status = "healthy"
    except Exception as e:
        mongodb_status = f"unhealthy: {str(e)}"
    
    return {
        "status": "healthy" if mongodb_status == "healthy" else "unhealthy",
        "mongodb": mongodb_status,
        "database": database_name,
        "service": "Job Cité API"
    }

# Health check
@api_router.get("/health")
async def health_check():
    return {"status": "healthy", "service": "Job Cité API"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()