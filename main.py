from config import settings
from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel
from sqlmodel import Session, select
from database import engine, users, message
from typing import List

from agno.agent import Agent
from agno.team import Team
from agno.tools.duckduckgo import DuckDuckGoTools
from agno.models.openrouter import OpenRouter
 
import os 

os.environ['OPENROUTER_API_KEY'] = settings.OPENROUTER_API_KEY
app = FastAPI()

food_agent =Agent(
    name = 'food agent',
    role = 'expert in suggesting in different kind of foods',
    description=' you are food expert ,who has great taste in food',
    model = OpenRouter(id='openrouter/free'),
    tools = [DuckDuckGoTools()],
    instructions=['suggest all kind of food , also which are affordable for coomon people'],
    markdown = True
)


cafe_agent =Agent(
    name = 'cafes',
    role = 'you have to find cafes that offers good foods',
    description = 'you have to find good cafes',
    model = OpenRouter(id = 'openrouter/free'),
    tools = [DuckDuckGoTools()],
    instructions = ['find good cafes with good ambiance and highly rated'],
    markdown = True
)

agent_team = Team(
    members = [food_agent,cafe_agent ],
    model = OpenRouter(id ='openrouter/free'),
    markdown = True
)


#-- database dependency --

def get_db():
    with Session(engine) as session:
        yield session



class UserSchema(BaseModel):
    username: str
    password: str

class ChatRequest(BaseModel):
    message: str



@app.post("/register")
def register(user: UserSchema, db: Session = Depends(get_db)):
    existing_user = db.exec(select(users).where(users.username == user.username)).first()
    if existing_user:
        raise HTTPException(status_code=400,detail="username already exists")
    new_user = users(username = user.username, password = user.password)
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {"message": "user registered successfully","user_id": new_user.u_id}

@app.post("/{username}/chat")
def Chat(username :str,request: ChatRequest, db:Session = Depends(get_db)):
    user = db.exec(select(users).where(username == username)).first()
    if not user:
        raise HTTPException(status_code=404, details="user not found")
    
    chat_history = db.exec(
        select(message)
        .where(message.u_id == users.u_id)
        .order_by(message.timestamp)
    ).all()

    formatted_history = []
    for msg in chat_history:
        formatted_history.append({'role':msg.role,'content':msg.content})

    run_response = agent_team.run(request.message,stream = False)

    ai_content = run_response.content

    db.add(message(u_id = user.u_id,role = 'user',content = request.message))

    db.add(message(u_id = user.u_id,role="assistant",content = ai_content))

    db.commit()

    return{"response":ai_content}