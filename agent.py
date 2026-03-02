import os
from typing import Annotated, TypedDict
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

load_dotenv()

# --- 1. THE STATE ---
class InterviewState(TypedDict):
    messages: Annotated[list, add_messages]
    current_question: str  # NEW: The clipboard now remembers the specific question asked!
    evaluation: dict

# --- 2. THE AI BRAINS ---
llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.7)

class CandidateEvaluation(BaseModel):
    score: int = Field(description="A score from 1 to 10.")
    feedback: str = Field(description="A strict, one-sentence reason for the score.")
    hire_recommendation: bool = Field(description="True if highly competent, False otherwise.")

grader_llm = llm.with_structured_output(CandidateEvaluation)

# --- 3. THE ACTORS ---
def interviewer_node(state: InterviewState):
    system_prompt = SystemMessage(content="You are an AI technical recruiter. Ask the candidate ONE short question about Python. If they answer, ask a new one.")
    
    conversation = [system_prompt] + state["messages"]
    response = llm.invoke(conversation)
    
    # NEW: We save the AI's response into 'current_question' so the Grader knows what to grade next time!
    return {"messages": [response], "current_question": response.content}

def grader_node(state: InterviewState):
    candidate_answer = state["messages"][-1].content
    
    # NEW: The Grader now reads the exact question from the clipboard to get context
    question_asked = state.get("current_question", "No question was asked.")
    
    prompt = f"The interview question was: '{question_asked}'. The candidate answered: '{candidate_answer}'. Evaluate this."
    eval_result = grader_llm.invoke([HumanMessage(content=prompt)])
    
    return {"evaluation": eval_result.dict()}

# --- NEW: THE ROUTER (Decision Maker) ---
def route_to_grader(state: InterviewState):
    # If the clipboard doesn't have a 'current_question' saved yet, it means the interview just started.
    if not state.get("current_question"):
        return "interviewer" # Skip grading
    
    # If we DID ask a question previously, we need to grade the user's new message!
    return "grader"

# --- 4. THE FLOWCHART ---
builder = StateGraph(InterviewState)

builder.add_node("interviewer", interviewer_node)
builder.add_node("grader", grader_node)

# NEW: The flowchart now starts with our Router decision!
builder.add_conditional_edges(START, route_to_grader)

# If the Router sends us to the Grader, we must go to the Interviewer next to keep the chat going.
builder.add_edge("grader", "interviewer")

builder.add_edge("interviewer", END)

ai_recruiter_graph = builder.compile()