from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from pathlib import Path
import logging
import json
from datetime import datetime

from workflows import create_workflow
from models.base import AgentState

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="System Engineering Workflow API",
    description="AI-powered system engineering workflow with SysML diagram generation",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Store active workflow sessions
active_sessions: Dict[str, AgentState] = {}


# Pydantic models for API
class WorkflowRequest(BaseModel):
    """Request to start a workflow"""

    user_input: str = Field(..., description="User's system description or request")
    context: Optional[Dict[str, Any]] = Field(
        default=None, description="Additional context"
    )
    session_id: Optional[str] = Field(
        default=None, description="Session ID for continuing existing workflow"
    )


class WorkflowResponse(BaseModel):
    """Response from workflow execution"""

    session_id: str
    status: str
    messages: List[Dict[str, Any]]
    requirements_count: int
    diagrams_count: int
    validation_status: Optional[str] = None
    errors: List[str]


class RequirementRequest(BaseModel):
    """Request to add or update requirements"""

    requirements: List[Dict[str, Any]]
    session_id: str


class DiagramRequest(BaseModel):
    """Request to generate a diagram"""

    diagram_type: str = Field(..., description="Type of diagram to generate")
    description: str = Field(..., description="Description or context for diagram")
    session_id: str


class ValidationRequest(BaseModel):
    """Request to validate artifacts"""

    session_id: str
    validate_requirements: bool = True
    validate_architecture: bool = True
    validate_diagrams: bool = True


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "System Engineering Workflow API",
        "version": "1.0.0",
        "endpoints": {
            "workflow": "/api/workflow",
            "requirements": "/api/requirements",
            "architecture": "/api/architecture",
            "diagrams": "/api/diagrams",
            "validation": "/api/validation",
            "websocket": "/ws/{session_id}",
        },
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.post("/api/workflow/start", response_model=WorkflowResponse)
async def start_workflow(request: WorkflowRequest):
    """Start a new workflow or continue existing one"""
    try:
        # Generate session ID if not provided
        session_id = request.session_id or datetime.now().isoformat()

        # Create workflow
        workflow = create_workflow()

        # Run workflow
        logger.info(f"Starting workflow for session {session_id}")
        final_state = await workflow.run(request.user_input, request.context or {})

        # Store session state
        active_sessions[session_id] = final_state

        # Get validation status
        validation_status = None
        if final_state.validation_results:
            latest_validation = final_state.validation_results[-1]
            validation_status = (
                latest_validation.get("validation_summary", {})
                .get("overall_status", "unknown")
            )

        return WorkflowResponse(
            session_id=session_id,
            status="completed",
            messages=final_state.messages,
            requirements_count=len(final_state.current_requirements),
            diagrams_count=len(final_state.diagrams),
            validation_status=validation_status,
            errors=final_state.errors,
        )

    except Exception as e:
        logger.error(f"Workflow execution failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/workflow/{session_id}")
async def get_workflow_state(session_id: str):
    """Get the current state of a workflow session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    state = active_sessions[session_id]

    return {
        "session_id": session_id,
        "messages": state.messages,
        "requirements": state.current_requirements,
        "diagrams": state.diagrams,
        "validation_results": state.validation_results,
        "context": state.context,
        "errors": state.errors,
    }


@app.post("/api/requirements")
async def add_requirements(request: RequirementRequest):
    """Add or update requirements for a session"""
    if request.session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    state = active_sessions[request.session_id]
    state.current_requirements.extend(request.requirements)

    return {
        "status": "success",
        "requirements_count": len(state.current_requirements),
    }


@app.get("/api/requirements/{session_id}")
async def get_requirements(session_id: str):
    """Get requirements for a session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    state = active_sessions[session_id]
    return {"requirements": state.current_requirements}


@app.get("/api/architecture/{session_id}")
async def get_architecture(session_id: str):
    """Get architecture design for a session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    state = active_sessions[session_id]
    return {
        "architecture": state.context.get("architecture", {}),
        "blocks": state.context.get("blocks", []),
        "design_decisions": state.context.get("design_decisions", []),
    }


@app.post("/api/diagrams/generate")
async def generate_diagram(request: DiagramRequest):
    """Generate a diagram"""
    if request.session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        workflow = create_workflow()
        state = active_sessions[request.session_id]

        # Add diagram generation request to messages
        state.messages.append(
            {
                "role": "user",
                "content": f"Generate a {request.diagram_type} diagram: {request.description}",
            }
        )

        # Set context for direct diagram generation
        state.context["direct_workflow"] = True
        state.current_agent = None  # Let orchestrator decide

        # Run workflow
        final_state = await workflow.run(state.messages[-1]["content"], state.context)

        # Update session state
        active_sessions[request.session_id] = final_state

        return {
            "status": "success",
            "diagrams": final_state.diagrams,
        }

    except Exception as e:
        logger.error(f"Diagram generation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/diagrams/{session_id}")
async def get_diagrams(session_id: str):
    """Get all diagrams for a session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    state = active_sessions[session_id]
    return {"diagrams": state.diagrams}


@app.get("/api/diagrams/{session_id}/{diagram_index}/image")
async def get_diagram_image(session_id: str, diagram_index: int):
    """Get diagram image file"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    state = active_sessions[session_id]

    if diagram_index >= len(state.diagrams):
        raise HTTPException(status_code=404, detail="Diagram not found")

    diagram = state.diagrams[diagram_index]
    diagram_path = diagram.get("path")

    if not diagram_path or not Path(diagram_path).exists():
        raise HTTPException(status_code=404, detail="Diagram file not found")

    return FileResponse(diagram_path)


@app.post("/api/validation")
async def validate_artifacts(request: ValidationRequest):
    """Validate requirements, architecture, and diagrams"""
    if request.session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    try:
        workflow = create_workflow()
        state = active_sessions[request.session_id]

        # Add validation request
        state.messages.append(
            {"role": "user", "content": "Validate the current design"}
        )

        # Run validation
        state.context["direct_workflow"] = True
        final_state = await workflow.validator.process(state)

        # Update session state
        active_sessions[request.session_id] = final_state

        return {
            "status": "success",
            "validation_results": final_state.validation_results,
        }

    except Exception as e:
        logger.error(f"Validation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/validation/{session_id}")
async def get_validation_results(session_id: str):
    """Get validation results for a session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    state = active_sessions[session_id]
    return {"validation_results": state.validation_results}


@app.delete("/api/session/{session_id}")
async def delete_session(session_id: str):
    """Delete a workflow session"""
    if session_id not in active_sessions:
        raise HTTPException(status_code=404, detail="Session not found")

    del active_sessions[session_id]
    return {"status": "success", "message": "Session deleted"}


@app.get("/api/sessions")
async def list_sessions():
    """List all active sessions"""
    sessions = []
    for session_id, state in active_sessions.items():
        sessions.append(
            {
                "session_id": session_id,
                "workflow_id": state.workflow_id,
                "messages_count": len(state.messages),
                "requirements_count": len(state.current_requirements),
                "diagrams_count": len(state.diagrams),
                "has_errors": len(state.errors) > 0,
            }
        )

    return {"sessions": sessions}


# WebSocket endpoint for real-time updates
@app.websocket("/ws/{session_id}")
async def websocket_endpoint(websocket: WebSocket, session_id: str):
    """WebSocket endpoint for real-time workflow updates"""
    await websocket.accept()
    logger.info(f"WebSocket connection established for session {session_id}")

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_text()
            request_data = json.loads(data)

            user_input = request_data.get("message", "")
            context = request_data.get("context", {})

            # Create workflow
            workflow = create_workflow()

            # Stream workflow execution
            async for state_update in workflow.run_streaming(user_input, context):
                # Send updates to client
                await websocket.send_json(
                    {
                        "type": "state_update",
                        "data": {
                            "messages": state_update.get("messages", []),
                            "current_agent": (
                                state_update.get("current_agent").value
                                if state_update.get("current_agent")
                                else None
                            ),
                            "errors": state_update.get("errors", []),
                        },
                    }
                )

            # Store final state
            if session_id in active_sessions:
                # Merge with existing state
                existing_state = active_sessions[session_id]
                # Update logic here
            else:
                # Create new state
                pass

            # Send completion message
            await websocket.send_json({"type": "workflow_complete", "session_id": session_id})

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected for session {session_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        await websocket.send_json({"type": "error", "message": str(e)})


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
