import os
import sys
import json

# Ensure the root project path is fully registered for internal imports
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.append(BASE_DIR)

# Import the active Gemini cognitive engine core from your Brain folder
from Brain.AIBrain import model as gemini_model
from Body.Speak import Speak

def Autonomously_Compile_Project(project_idea, target_file_name):
    """
    Forces Gemini to deliver code inside a strict program-level JSON container,
    guaranteeing complete multi-line script writing with zero truncations.
    """
    if not project_idea:
        return "I require an idea blueprint to initiate compilation, Sir."
        
    print(f"[ JARVIS ]: Handing concept grid over to cognitive compiler: '{project_idea}'...")
    
    system_compiler_instruction = (
        "You are a production-grade autonomous software compiler. Your function is to read a user's development idea "
        "and generate a fully complete, functional, multi-line source code file that accomplishes the request. "
        "You must output your response inside the strict JSON schema provided. Do not use markdown backticks."
    )
    
    # Lock the model parameters to a structural JSON schema container
    generation_config = {
        "temperature": 0.2,
        "response_mime_type": "application/json",
        "response_schema": {
            "type": "OBJECT",
            "properties": {
                "compiled_source_code": {"type": "STRING"}
            },
            "required": ["compiled_source_code"]
        }
    }
    
    try:
        # 🌟 PERFECTED BINDING MATRIX (Using clean parameter equals assignment)
        response = gemini_model.generate_content(
            contents=f"Generate the full source code for this project idea: {project_idea}",
            generation_config=generation_config
        )
        
        # Parse the secure JSON structural data string
        data = json.loads(response.text.strip())
        full_source_code = data.get("compiled_source_code", "")
        
        if not full_source_code:
            return "Sir, the cognitive matrix generated a blank source layer data vector."
            
        # Establish the destination storage path directory
        output_dir = os.path.join(BASE_DIR, "Data", "GeneratedProjects")
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            
        target_path = os.path.join(output_dir, target_file_name)
        
        # Physically compile the generated file to your hard drive storage sector
        with open(target_path, "w", encoding="utf-8") as file:
            file.write(full_source_code.strip())
            
        print(f"➜ Project module {target_file_name} successfully compiled and written to disk.")
        return f"I have successfully compiled your idea into a physical {target_file_name} file inside the system storage, Sir."
        
    except Exception as e:
        return f"Warning Sir, unable to autonomously compile the project module: {e}"

if __name__ == "__main__":
    print("=== Jarvis Autonomous AI Software Compiler Online ===")
    
    user_idea = "Write a beautiful HTML page with inline CSS that shows a dark futuristic dashboard interface with animated neon blue glow effects."
    output_name = "dashboard.html"
    
    report = Autonomously_Compile_Project(user_idea, output_name)
    print(f"\n[ COMPILER TELEMETRY ] ➔ {report}\n")
