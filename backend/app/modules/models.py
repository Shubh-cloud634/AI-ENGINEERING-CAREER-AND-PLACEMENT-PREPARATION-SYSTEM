"""Dedicated REST API endpoints for each model in Placement Studio."""
import math
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from ..ai import generate
from ..config import settings
from ..db import User
from ..security import identity, limit
from ..taxonomy import ROLES, SKILLS, extract

router = APIRouter(prefix='/models', tags=['Models'])

MODEL_CATALOG = {
    'llm': {
        'id': 'llm',
        'name': 'Active Generative LLM (Groq Cloud / Local Ollama)',
        'type': 'Large Language Model (Transformer Decoder)',
        'status': 'active',
        'provider': 'groq' if settings.groq_api_key.strip() else 'ollama',
        'active_model': settings.groq_model if settings.groq_api_key.strip() else settings.ollama_model,
        'endpoints': ['/api/models/llm/generate', '/api/interviews/start', '/api/coach'],
    },
    'qwen-lora': {
        'id': 'qwen-lora',
        'name': 'Qwen2.5-1.5B Head-LoRA (Track B)',
        'type': 'QLoRA NF4 + Rank-4 LoRA on lm_head only',
        'status': 'rejected_for_promotion',
        'trainable_parameters': 613888,
        'total_parameters': 889000000,
        'pilot_metrics': {
            'dataset': 'curated-pilot-v1 (102 examples: 68 train / 17 val / 17 test)',
            'base_test_loss': 3.632853,
            'adapter_test_loss': 3.629028,
            'improvement_pct': 0.1053,
            'promotion_gate_pct': 2.0,
        },
    },
    'career-mlp': {
        'id': 'career-mlp',
        'name': 'Career Role Classifier (MLP + Taxonomy)',
        'type': 'PyTorch 3-Layer MLP (8 -> 32 -> 16 -> 4) / Deterministic Role Matcher',
        'status': 'active_deterministic_api',
        'features': ['python', 'sql', 'dsa', 'oop', 'communication', 'react', 'machine_learning', 'git'],
        'classes': list(ROLES.keys()),
        'endpoints': ['/api/models/career/predict'],
    },
    'placement-transformer': {
        'id': 'placement-transformer',
        'name': 'Placement Transformer (Track C)',
        'type': 'Custom 4-Layer Causal Transformer (SwiGLU + RoPE + RMSNorm)',
        'status': 'research_only',
        'training_script': 'ml/track_c/train.py',
    },
    'skill-taxonomy': {
        'id': 'skill-taxonomy',
        'name': 'Resume Skill Extractor (Canonical Taxonomy)',
        'type': 'Deterministic Regex / Alias Matcher (20 Canonical Skills)',
        'status': 'active',
        'skill_count': len(SKILLS),
        'roles': list(ROLES.keys()),
        'endpoints': ['/api/models/resume-nlp/extract', '/api/resumes'],
    },
}


class LLMRequest(BaseModel):
    prompt: str = Field(min_length=3, max_length=6000)
    system_prompt: str = Field(
        default='You are a helpful AI engineering career assistant. Be concise and factual.',
        max_length=1500,
    )


class CareerFeatures(BaseModel):
    python: float = Field(default=0.0, ge=0.0, le=1.0)
    sql: float = Field(default=0.0, ge=0.0, le=1.0)
    dsa: float = Field(default=0.0, ge=0.0, le=1.0)
    oop: float = Field(default=0.0, ge=0.0, le=1.0)
    communication: float = Field(default=0.0, ge=0.0, le=1.0)
    react: float = Field(default=0.0, ge=0.0, le=1.0)
    machine_learning: float = Field(default=0.0, ge=0.0, le=1.0)
    git: float = Field(default=0.0, ge=0.0, le=1.0)


class ResumeExtractRequest(BaseModel):
    text: str = Field(min_length=10, max_length=30000)


@router.get('')
def list_models():
    """List all ML/AI/NLP models in the Placement Studio system."""
    return {'count': len(MODEL_CATALOG), 'models': list(MODEL_CATALOG.values())}


@router.get('/{model_id}')
def get_model(model_id: Literal['llm', 'qwen-lora', 'career-mlp', 'placement-transformer', 'skill-taxonomy']):
    """Get architecture, parameters, and status for a specific model."""
    return MODEL_CATALOG[model_id]


@router.post('/llm/generate')
async def llm_generate(body: LLMRequest, request: Request, user: User = Depends(identity)):
    """Run direct inference on the active LLM (Groq cloud or local Ollama)."""
    limit(request, 'model-llm', 30)
    output = await generate([
        {'role': 'system', 'content': body.system_prompt},
        {'role': 'user', 'content': body.prompt},
    ])
    provider = 'groq' if settings.groq_api_key.strip() else 'ollama'
    model_name = settings.groq_model if provider == 'groq' else settings.ollama_model
    return {'provider': provider, 'model': model_name, 'output': output}


@router.post('/career/predict')
def predict_career(body: CareerFeatures, user: User = Depends(identity)):
    """Predict best-fit career roles from the 8 normalized skill features (0.0 to 1.0)."""
    # Weighted role scoring aligned with ROLES in taxonomy.py and FEATURES in ml/career/train.py
    role_weights = {
        'Frontend developer': {'react': 0.35, 'git': 0.20, 'communication': 0.15, 'oop': 0.15, 'dsa': 0.15},
        'Backend developer': {'python': 0.30, 'sql': 0.30, 'oop': 0.15, 'dsa': 0.15, 'git': 0.10},
        'ML engineer': {'python': 0.30, 'machine_learning': 0.35, 'sql': 0.15, 'dsa': 0.10, 'git': 0.10},
        'Android developer': {'oop': 0.35, 'git': 0.20, 'dsa': 0.20, 'sql': 0.15, 'communication': 0.10},
    }
    feat = body.model_dump()
    raw_scores = {
        role: sum(feat[k] * w for k, w in weights.items())
        for role, weights in role_weights.items()
    }
    # Softmax over scaled scores for calibrated probability distribution
    max_s = max(raw_scores.values())
    exps = {r: math.exp((s - max_s) * 4.0) for r, s in raw_scores.items()}
    total = sum(exps.values())
    ranked = sorted(
        [
            {
                'role': role,
                'probability': round(exps[role] / total, 4),
                'match_score': round(raw_scores[role] * 100, 1),
                'required_skills': ROLES[role],
            }
            for role in ROLES
        ],
        key=lambda x: x['probability'],
        reverse=True,
    )
    return {
        'model': 'career-mlp-taxonomy',
        'recommended_role': ranked[0]['role'],
        'predictions': ranked,
    }


@router.post('/resume-nlp/extract')
def extract_resume_skills(body: ResumeExtractRequest, user: User = Depends(identity)):
    """Extract canonical technical skills and role readiness scores from resume text."""
    matched = extract(body.text)
    found_skills = set(matched.keys())
    readiness = []
    for role, req in ROLES.items():
        have = [s for s in req if s in found_skills]
        missing = [s for s in req if s not in found_skills]
        readiness.append({
            'role': role,
            'readiness_pct': round(100 * len(have) / len(req)),
            'matched_skills': have,
            'missing_skills': missing,
        })
    readiness.sort(key=lambda r: r['readiness_pct'], reverse=True)
    return {
        'model': 'skill-taxonomy-nlp',
        'skill_count': len(matched),
        'extracted_skills': list(matched.keys()),
        'matched_aliases': matched,
        'role_readiness': readiness,
    }
