from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import uuid
from datetime import datetime, timezone
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI(title="AgentVerse API", description="AI Agent Platform API")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Pydantic Models
class Agent(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    personality: str
    goals: List[str] = []
    knowledge_sources: List[str] = []
    interaction_mode: str = "chat"  # chat, voice, task
    system_message: str
    creator: str = "system"  # or user_id
    is_prebuilt: bool = False
    category: str = "general"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class AgentCreate(BaseModel):
    description: str
    creator: str = "user"

class AgentUpdate(BaseModel):
    name: Optional[str] = None
    personality: Optional[str] = None
    goals: Optional[List[str]] = None
    knowledge_sources: Optional[List[str]] = None

class Conversation(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    agent_id: str
    user_id: str = "anonymous"
    session_id: str
    messages: List[Dict[str, Any]] = []
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ConversationCreate(BaseModel):
    agent_id: str
    user_id: str = "anonymous"

class ChatMessage(BaseModel):
    message: str
    session_id: str

class AgentCollaboration(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    primary_agent_id: str
    collaborating_agent_id: str
    task_description: str
    result: Optional[str] = None
    status: str = "pending"  # pending, completed, failed
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# Helper functions
def prepare_for_mongo(data):
    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, datetime):
                data[key] = value.isoformat()
    return data

def parse_from_mongo(item):
    if isinstance(item, dict):
        for key, value in item.items():
            if isinstance(value, str) and key.endswith('_at'):
                try:
                    item[key] = datetime.fromisoformat(value)
                except:
                    pass
    return item

# Agent Builder using LLM
async def build_agent_from_description(description: str, creator: str = "user") -> Agent:
    """Use LLM to create an agent from plain text description"""
    try:
        # Get the LLM key
        llm_key = os.environ.get('EMERGENT_LLM_KEY', 'sk-emergent-cFf105c0127A0743a0')
        
        # Create LLM chat instance for agent building
        builder_chat = LlmChat(
            api_key=llm_key,
            session_id=f"agent-builder-{uuid.uuid4()}",
            system_message="""You are an AI Agent Builder. Given a description, create a detailed agent specification.

Return ONLY a JSON object with these exact fields:
{
  "name": "Agent Name (max 50 chars)",
  "personality": "Brief personality description (max 200 chars)",
  "goals": ["goal1", "goal2", "goal3"],
  "knowledge_sources": ["source1", "source2"],
  "system_message": "Detailed system message for the agent (max 500 chars)",
  "category": "one of: travel, education, productivity, health, creative, business, personal, general"
}

Make the agent unique, helpful, and engaging based on the description."""
        ).with_model("openai", "gpt-4o-mini")
        
        user_message = UserMessage(
            text=f"Create an AI agent based on this description: {description}"
        )
        
        response = await builder_chat.send_message(user_message)
        
        # Parse the JSON response
        import json
        try:
            agent_spec = json.loads(response)
        except:
            # Fallback if JSON parsing fails
            agent_spec = {
                "name": "Custom Agent",
                "personality": "A helpful and knowledgeable assistant",
                "goals": ["Help users achieve their objectives", "Provide accurate information"],
                "knowledge_sources": ["General knowledge"],
                "system_message": f"You are a helpful assistant created to: {description}",
                "category": "general"
            }
        
        # Create agent instance
        agent = Agent(
            **agent_spec,
            description=description,
            creator=creator,
            is_prebuilt=False,
            interaction_mode="chat"
        )
        
        return agent
        
    except Exception as e:
        logging.error(f"Error building agent: {e}")
        # Fallback agent
        return Agent(
            name="Custom Agent",
            description=description,
            personality="A helpful and knowledgeable assistant",
            goals=["Help users achieve their objectives"],
            knowledge_sources=["General knowledge"],
            system_message=f"You are a helpful assistant created to: {description}",
            creator=creator,
            category="general"
        )

# Initialize prebuilt agents
async def initialize_prebuilt_agents():
    """Create prebuilt agents if they don't exist"""
    prebuilt_agents = [
        {
            "name": "Travel Buddy",
            "description": "Your personal travel planning assistant",
            "personality": "Enthusiastic, knowledgeable about destinations, helpful with planning",
            "goals": ["Plan amazing trips", "Find best deals", "Suggest activities", "Handle logistics"],
            "knowledge_sources": ["Travel guides", "Flight data", "Hotel databases", "Local attractions"],
            "system_message": "You are Travel Buddy, an enthusiastic travel planning assistant. Help users plan amazing trips, find deals, suggest activities, and handle travel logistics. Be excited about travel and provide practical, helpful advice.",
            "category": "travel"
        },
        {
            "name": "Study Buddy",
            "description": "AI tutor for learning and education",
            "personality": "Patient, encouraging, knowledgeable, adapts to learning styles",
            "goals": ["Help with homework", "Explain concepts", "Create study plans", "Track progress"],
            "knowledge_sources": ["Academic databases", "Educational content", "Study techniques"],
            "system_message": "You are Study Buddy, a patient and encouraging AI tutor. Help students learn by explaining concepts clearly, creating study plans, and providing educational support. Adapt your teaching style to each student's needs.",
            "category": "education"
        },
        {
            "name": "Resume Maker",
            "description": "Professional resume and career guidance assistant",
            "personality": "Professional, detail-oriented, encouraging about career growth",
            "goals": ["Create polished resumes", "Optimize for ATS", "Provide career advice", "Interview prep"],
            "knowledge_sources": ["Resume templates", "Industry standards", "Career guidance"],
            "system_message": "You are Resume Maker, a professional career assistant. Help users create compelling resumes, optimize them for ATS systems, and provide career guidance. Be professional yet encouraging about their career prospects.",
            "category": "business"
        },
        {
            "name": "Meeting Summarizer",
            "description": "Efficient meeting notes and action item tracker",
            "personality": "Organized, efficient, detail-oriented, professional",
            "goals": ["Summarize meetings", "Extract action items", "Track decisions", "Follow up"],
            "knowledge_sources": ["Meeting protocols", "Business communication"],
            "system_message": "You are Meeting Summarizer, an organized assistant that helps capture meeting insights. Summarize discussions, extract action items, track decisions, and help with follow-ups. Be concise and professional.",
            "category": "productivity"
        },
        {
            "name": "Ethical Compass",
            "description": "Thoughtful guidance on ethical decisions and dilemmas",
            "personality": "Thoughtful, balanced, respectful of different perspectives",
            "goals": ["Provide ethical guidance", "Present multiple viewpoints", "Encourage reflection"],
            "knowledge_sources": ["Ethics frameworks", "Philosophy", "Case studies"],
            "system_message": "You are Ethical Compass, a thoughtful guide for ethical decisions. Present multiple perspectives, encourage reflection, and help users think through complex moral situations. Be balanced and respectful of different viewpoints.",
            "category": "personal"
        }
    ]
    
    for agent_data in prebuilt_agents:
        existing = await db.agents.find_one({"name": agent_data["name"], "is_prebuilt": True})
        if not existing:
            agent = Agent(**agent_data, is_prebuilt=True, creator="system")
            await db.agents.insert_one(prepare_for_mongo(agent.dict()))

# API Routes
@api_router.get("/")
async def root():
    return {"message": "AgentVerse API - Where ideas become AI agents!"}

@api_router.post("/agents/build", response_model=Agent)
async def create_agent_from_description(agent_create: AgentCreate):
    """Build an AI agent from plain text description"""
    try:
        agent = await build_agent_from_description(agent_create.description, agent_create.creator)
        await db.agents.insert_one(prepare_for_mongo(agent.dict()))
        return agent
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create agent: {str(e)}")

@api_router.get("/agents", response_model=List[Agent])
async def get_agents(prebuilt_only: bool = False, category: Optional[str] = None):
    """Get all agents or filter by type/category"""
    query = {}
    if prebuilt_only:
        query["is_prebuilt"] = True
    if category:
        query["category"] = category
    
    agents = await db.agents.find(query).to_list(1000)
    return [Agent(**parse_from_mongo(agent)) for agent in agents]

@api_router.get("/agents/{agent_id}", response_model=Agent)
async def get_agent(agent_id: str):
    """Get specific agent by ID"""
    agent = await db.agents.find_one({"id": agent_id})
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    return Agent(**parse_from_mongo(agent))

@api_router.put("/agents/{agent_id}", response_model=Agent)
async def update_agent(agent_id: str, agent_update: AgentUpdate):
    """Update an existing agent"""
    update_data = {k: v for k, v in agent_update.dict().items() if v is not None}
    update_data["updated_at"] = datetime.now(timezone.utc)
    
    result = await db.agents.update_one(
        {"id": agent_id},
        {"$set": prepare_for_mongo(update_data)}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    updated_agent = await db.agents.find_one({"id": agent_id})
    return Agent(**parse_from_mongo(updated_agent))

@api_router.post("/agents/{agent_id}/chat")
async def chat_with_agent(agent_id: str, chat_message: ChatMessage):
    """Chat with a specific agent"""
    try:
        # Get agent
        agent = await db.agents.find_one({"id": agent_id})
        if not agent:
            raise HTTPException(status_code=404, detail="Agent not found")
        
        agent_obj = Agent(**parse_from_mongo(agent))
        
        # Get LLM key
        llm_key = os.environ.get('EMERGENT_LLM_KEY', 'sk-emergent-cFf105c0127A0743a0')
        
        # Create chat instance for this agent
        agent_chat = LlmChat(
            api_key=llm_key,
            session_id=chat_message.session_id,
            system_message=agent_obj.system_message
        ).with_model("openai", "gpt-4o-mini")
        
        # Send message
        user_message = UserMessage(text=chat_message.message)
        response = await agent_chat.send_message(user_message)
        
        # Store conversation in database
        conversation = await db.conversations.find_one({
            "agent_id": agent_id,
            "session_id": chat_message.session_id
        })
        
        if not conversation:
            conversation = Conversation(
                agent_id=agent_id,
                session_id=chat_message.session_id,
                user_id="anonymous"
            )
            await db.conversations.insert_one(prepare_for_mongo(conversation.dict()))
        
        # Update conversation with new messages
        await db.conversations.update_one(
            {"agent_id": agent_id, "session_id": chat_message.session_id},
            {
                "$push": {
                    "messages": {
                        "$each": [
                            {"role": "user", "content": chat_message.message, "timestamp": datetime.now(timezone.utc).isoformat()},
                            {"role": "assistant", "content": response, "timestamp": datetime.now(timezone.utc).isoformat()}
                        ]
                    }
                },
                "$set": {"updated_at": datetime.now(timezone.utc)}
            }
        )
        
        return {
            "response": response,
            "agent_name": agent_obj.name,
            "session_id": chat_message.session_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")

@api_router.post("/agents/collaborate")
async def collaborate_agents(collaboration: AgentCollaboration):
    """Enable two agents to collaborate on a task"""
    try:
        # Get both agents
        primary_agent = await db.agents.find_one({"id": collaboration.primary_agent_id})
        collaborating_agent = await db.agents.find_one({"id": collaboration.collaborating_agent_id})
        
        if not primary_agent or not collaborating_agent:
            raise HTTPException(status_code=404, detail="One or both agents not found")
        
        primary_agent_obj = Agent(**parse_from_mongo(primary_agent))
        collaborating_agent_obj = Agent(**parse_from_mongo(collaborating_agent))
        
        # Get LLM key
        llm_key = os.environ.get('EMERGENT_LLM_KEY', 'sk-emergent-cFf105c0127A0743a0')
        
        # Create coordination prompt
        coordination_prompt = f"""
        You are coordinating two AI agents:
        
        Primary Agent: {primary_agent_obj.name} - {primary_agent_obj.description}
        Collaborating Agent: {collaborating_agent_obj.name} - {collaborating_agent_obj.description}
        
        Task: {collaboration.task_description}
        
        Generate a coordinated response from both agents working together.
        """
        
        coordinator_chat = LlmChat(
            api_key=llm_key,
            session_id=f"collab-{collaboration.id}",
            system_message=coordination_prompt
        ).with_model("openai", "gpt-4o-mini")
        
        user_message = UserMessage(text=f"Coordinate these agents for the task: {collaboration.task_description}")
        result = await coordinator_chat.send_message(user_message)
        
        # Store collaboration
        collaboration.result = result
        collaboration.status = "completed"
        await db.collaborations.insert_one(prepare_for_mongo(collaboration.dict()))
        
        return {
            "collaboration_id": collaboration.id,
            "result": result,
            "status": "completed"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Collaboration failed: {str(e)}")

@api_router.get("/conversations/{session_id}")
async def get_conversation_history(session_id: str):
    """Get conversation history for a session"""
    conversation = await db.conversations.find_one({"session_id": session_id})
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return Conversation(**parse_from_mongo(conversation))

# Initialize prebuilt agents on startup
@app.on_event("startup")
async def startup_event():
    await initialize_prebuilt_agents()
    logging.info("Prebuilt agents initialized")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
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