# PawPal AI Care Planner - System Architecture

## System Diagram

```mermaid
graph TD
    subgraph "User Interface"
        UI["🖥️ Streamlit UI<br/>- Add pets<br/>- Create tasks<br/>- Set care focus<br/>- Review plans"]
    end

    subgraph "Input Layer"
        Owner["👤 Owner/Pet Data<br/>- Pet metadata<br/>- Health records<br/>- Tasks"]
        Input["⏱️ Planning Input<br/>- Available minutes<br/>- Care focus"]
    end

    subgraph "Processing Layer"
        Agent["🤖 CarePlanningAgent<br/>- Classify tasks<br/>- Score by priority<br/>- Apply focus bonus<br/>- Detect conflicts"]
        Retriever["📚 PetCareRetriever<br/>- Query knowledge base<br/>- Rank guidance<br/>- Score results"]
        LLM["🧠 OpenAIClient<br/>- Revise plan<br/>- Generate insights<br/>- Fallback if unavailable"]
    end

    subgraph "Data Management"
        KB["📖 Pet Care KB<br/>- Medication safety<br/>- Feeding guidance<br/>- Exercise tips<br/>- Grooming advice"]
        Storage["💾 Data Persistence<br/>- Save tasks<br/>- Save health records<br/>- Save expenses<br/>- Load from JSON"]
    end

    subgraph "Output & Verification"
        Result["📋 AI Care Plan<br/>- Ranked tasks<br/>- Explanations<br/>- Warnings<br/>- Confidence score<br/>- Retrieved guidance<br/>- Revision notes"]
        HumanReview["👥 Human Review<br/>- Read explanations<br/>- Check warnings<br/>- Verify confidence<br/>- Adjust if needed"]
    end

    subgraph "Testing & Evaluation"
        UnitTests["🧪 Unit Tests<br/>- Task classification<br/>- Scoring logic<br/>- Focus behavior<br/>- Conflict detection"]
        IntegrationTests["🔗 Integration Tests<br/>- Plan generation<br/>- Retrieval quality<br/>- LLM fallback<br/>- Data persistence"]
        TestResults["✅ Test Reports<br/>- Pass/fail status<br/>- Coverage metrics<br/>- Reliability checks"]
    end

    subgraph "Feedback Loop"
        Feedback["🔄 Feedback<br/>- User adjustments<br/>- Task updates<br/>- Health changes<br/>- New data"]
    end

    UI -->|Inputs pet/task data| Owner
    Owner -->|Provides context| Input
    Input -->|Available mins<br/>Care focus| Agent
    
    Agent -->|Query task<br/>descriptions| Retriever
    Retriever -->|Search| KB
    KB -->|Return guidance| Retriever
    Retriever -->|Scored docs| Agent
    
    Agent -->|Scored tasks<br/>& context| LLM
    LLM -->|Revision notes<br/>insights| Result
    
    Owner -->|Load/save| Storage
    Retriever -->|Query| Storage
    Storage -->|Persist| Result
    
    Agent -->|Generate plan| Result
    Result -->|Display| UI
    
    Result -->|Manual review| HumanReview
    HumanReview -->|Adjust/confirm| UI
    
    UnitTests -->|Validate| Agent
    UnitTests -->|Validate| Retriever
    UnitTests -->|Validate| LLM
    IntegrationTests -->|End-to-end| Result
    IntegrationTests -->|Test storage| Storage
    
    TestResults -->|Pass ≥ 90%| Result
    
    HumanReview -->|Update tasks| Feedback
    UI -->|Execute plan| Feedback
    Feedback -->|New data| Owner

    style UI fill:#e1f5ff
    style Agent fill:#fff3e0
    style Retriever fill:#f3e5f5
    style LLM fill:#fce4ec
    style Result fill:#e8f5e9
    style HumanReview fill:#fff9c4
    style UnitTests fill:#ede7f6
    style IntegrationTests fill:#ede7f6
    style Storage fill:#eceff1
```

## Component Overview

### **User Interface**
- **Streamlit UI**: Web-based interface for pet owners
  - Add/manage pets with full metadata
  - Create and schedule care tasks
  - Set daily care focus priority
  - Review AI-generated care plans

### **Input Layer**
- **Owner/Pet Data**: All pet information, health records, and existing tasks
- **Planning Input**: Time available for care + preferred focus area

### **Processing Layer**
- **CarePlanningAgent**: 
  - Classifies tasks by category (medicine, feeding, walking, grooming, health, general)
  - Scores tasks based on priority and retrieved guidance
  - Applies focus-specific bonuses
  - Detects scheduling conflicts
  
- **PetCareRetriever**: 
  - Queries pet care knowledge base
  - Ranks results by relevance
  - Returns scored guidance documents

- **OpenAIClient**: 
  - Optional LLM for intelligent plan revision
  - Gracefully falls back to heuristic planning if unavailable

### **Data Management**
- **Pet Care KB**: JSON-based knowledge base with domain guidance
- **Data Persistence**: Serializes/deserializes all entities to JSON files

### **Output & Verification**
- **AI Care Plan**: 
  - Ranked task list
  - Reasoning for each task
  - Scheduling warnings
  - Confidence score (0.1 - 0.95)
  - Retrieved background guidance
  - LLM revision insights

- **Human Review**: 
  - User reads plan explanations
  - Checks for conflicts/warnings
  - Verifies confidence is acceptable
  - Can adjust tasks before execution

### **Testing & Evaluation**
- **Unit Tests**: Validate individual components
  - Task classification accuracy
  - Scoring logic
  - Focus-based weighting
  - Conflict detection
  
- **Integration Tests**: End-to-end validation
  - Full plan generation flow
  - Retrieval quality
  - LLM fallback behavior
  - Data persistence

- **Test Results**: Coverage metrics and reliability measurements

### **Feedback Loop**
- User adjustments from review feed back into the system
- New task completions and health updates improve future plans
- Continuous learning from user corrections

## Data Flow

```
1. User Input
   ↓
2. Agent receives: available_minutes, care_focus
   ↓
3. For each task:
   a. Classify task category
   b. Retrieve relevant guidance
   c. Score task (priority + focus + guidance)
   ↓
4. Sort and pack tasks into available time
   ↓
5. Check for conflicts
   ↓
6. Send to LLM for revision (if configured)
   ↓
7. Generate explanations & confidence score
   ↓
8. Display plan to user
   ↓
9. Human reviews and confirms/adjusts
   ↓
10. Execute plan, collect feedback
```

## Human & AI Interaction

| Level | Role | Purpose |
|-------|------|---------|
| **Input** | Human | Specify constraints (time, care focus) |
| **Processing** | AI | Analyze, rank, optimize tasks |
| **Verification** | Human | Review reasoning, validate warnings |
| **Execution** | Human | Execute plan, update pet data |
| **Testing** | Automated | Validate component reliability |
| **Learning** | System | Feedback loop improves future plans |

## Key Design Principles

1. **Transparency**: Every task has an explanation for why it was chosen
2. **Reliability**: 7 unit tests + integration tests ensure consistent behavior
3. **Fallback Safety**: System works with or without OpenAI LLM
4. **Human-Centered**: All plans are reviewed by humans before execution
5. **Persistence**: All data is saved locally to JSON files
