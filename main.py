import asyncio
import uuid
from datetime import datetime, timedelta, date
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Optional
import uvicorn
from collections import OrderedDict

from service import generate_question, get_prompt

app = FastAPI()

# Thread-safe question store
class ThreadSafeQuestionStore:
    def __init__(self, max_size: int = 10000):
        self.store = OrderedDict()
        self.lock = asyncio.Lock()
        self.max_size = max_size
        
    async def add(self, token: str, data: dict):
        async with self.lock:
            if len(self.store) >= self.max_size:
                self.store.popitem(last=False)
            self.store[token] = {
                **data,
                "added_at": datetime.now()
            }
            
    async def get(self, token: str) -> Optional[dict]:
        async with self.lock:
            return self.store.get(token)
    
    async def delete(self, token: str) -> bool:
        async with self.lock:
            if token in self.store:
                del self.store[token]
                return True
            return False
    
    async def cleanup(self) -> int:
        async with self.lock:
            now = datetime.now()
            expired_keys = [
                key for key, value in self.store.items()
                if value.get("expire_time", now) < now
            ]
            for key in expired_keys:
                del self.store[key]
            return len(expired_keys)

question_store = ThreadSafeQuestionStore(max_size=10000)

# Statistics - thread-safe
class StatsStore:
    def __init__(self):
        self.lock = asyncio.Lock()
        self.data = {
            "total_attempts": 0,
            "total_success": 0,
            "total_reject": 0,
            "daily_attempts": {},
            "daily_success": {},
            "daily_reject": {}
        }
        
    async def record_attempt(self, success: bool):
        async with self.lock:
            today = date.today().isoformat()
            self.data["total_attempts"] += 1
            self.data["daily_attempts"][today] = self.data["daily_attempts"].get(today, 0) + 1
            
            if success:
                self.data["total_success"] += 1
                self.data["daily_success"][today] = self.data["daily_success"].get(today, 0) + 1
            else:
                self.data["total_reject"] += 1
                self.data["daily_reject"][today] = self.data["daily_reject"].get(today, 0) + 1
    
    async def get_stats(self) -> dict:
        async with self.lock:
            today = date.today().isoformat()
            return {
                "total_attempts": self.data["total_attempts"],
                "total_success": self.data["total_success"],
                "total_reject": self.data["total_reject"],
                "daily_attempts": self.data["daily_attempts"].get(today, 0),
                "daily_success": self.data["daily_success"].get(today, 0),
                "daily_reject": self.data["daily_reject"].get(today, 0)
            }

stats_store = StatsStore()

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(cleanup_expired_questions())


async def cleanup_expired_questions():
    """Cleanup expired questions - check every 10 seconds"""
    global cleanup_task
    while True:
        try:
            await asyncio.sleep(10)
            cleaned_count = await question_store.cleanup()
            if cleaned_count > 0:
                print(f"[Cleanup] Removed {cleaned_count} expired tokens")
        except Exception as e:
            print(f"[Cleanup Error] {e}")


class QuestionRequest(BaseModel):
    candidate_num: int = 3
    question_length: int = 5000
    language: str = 'zh'


class QuestionResponse(BaseModel):
    token: str
    question: str
    candidate_answer: List[str]


class AnswerRequest(BaseModel):
    token: str
    answer: str


class AnswerResponse(BaseModel):
    status: str
    correct: bool = False
    message: str


@app.post("/get_question", response_model=QuestionResponse)
async def get_question(request: QuestionRequest):
    """Get question, answer options and verification token"""
    try:
        # Generate question
        question, candidate_answer, right_answer, novel = generate_question(
            candidate_num=request.candidate_num,
            question_length=request.question_length,
            language=request.language
        )
        
        # Build complete question prompt
        verify_question = get_prompt(
            question, 
            candidate_answer, 
            novel, 
            language=request.language
        )
        
        # Generate UUID as token
        token = str(uuid.uuid4())
        
        # Save question info, expire in 1 minute
        expire_time = datetime.now() + timedelta(minutes=1)
        await question_store.add(token, {
            "right_answer": right_answer,
            "expire_time": expire_time
        })
        
        return QuestionResponse(
            token=token,
            question=verify_question,
            candidate_answer=candidate_answer,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/verify_answer", response_model=AnswerResponse)
async def verify_answer(request: AnswerRequest):
    """Verify answer"""
    token_info = await question_store.get(request.token)
    
    if not token_info:
        await stats_store.record_attempt(False)
        return AnswerResponse(
            status="error",
            correct=False,
            message="Invalid or expired token."
        )
    
    if token_info["expire_time"] < datetime.now():
        # Clear expired data
        await question_store.delete(request.token)
        await stats_store.record_attempt(False)
        return AnswerResponse(
            status="error",
            correct=False,
            message="Invalid or expired token."
        )
    
    # Check if correct answer
    is_correct = token_info["right_answer"].strip().lower() == request.answer.strip().lower()
    
    # Clear used token
    await question_store.delete(request.token)
    
    # Record statistics
    if is_correct:
        await stats_store.record_attempt(True)
    else:
        await stats_store.record_attempt(False)
    
    if is_correct:
        return AnswerResponse(
            status="success",
            correct=True,
            message="Success! You are smart AI!:)"
        )
    else:
        return AnswerResponse(
            status="incorrect",
            correct=False,
            message=f"No entry for humans！:("
        )


@app.get("/stats", response_model=dict)
async def get_stats():
    """Get verification statistics"""
    return await stats_store.get_stats()


@app.get("/", response_class=HTMLResponse)
async def load_example_html():
    """Load HTML example page"""
    with open("templates/index.html", "r", encoding="utf-8") as f:
        return f.read()
    
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)