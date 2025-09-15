import os, time
import dspy
import json
from datetime import datetime

# Configure DSPy with OpenRouter API key
API_KEY = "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"

# Initialize OpenRouter client with DSPy LM (uses LiteLLM)
openrouter_client = dspy.LM(
    model='openrouter/gpt-oss-120b',  # OpenRouter gpt-oss-120b model
    api_key=API_KEY,
    api_base='https://openrouter.ai/api/v1/',
    model_type='chat',
    temperature=0.7,
    max_tokens=1000
)

# Configure DSPy to use the OpenRouter client
dspy.settings.configure(lm=openrouter_client)

FRAMES_DIR = '/tmp/frames'
ANALYSIS_DIR = '/tmp/analysis'
seen = set()
analysis_log = []

# Create analysis directory
os.makedirs(ANALYSIS_DIR, exist_ok=True)

print("🤖 DSPy Navigation Analyzer started")
print(f"Model: openrouter/gpt-oss-120b")
print(f"Monitoring frames: {FRAMES_DIR}")
print(f"Analysis logs: {ANALYSIS_DIR}")
print("=" * 50)

def analyze_frame(frame_path, frame_number):
    """Analyze a single frame and return structured analysis"""
    try:
        # Enhanced prompt for navigation analysis
        prompt = f"""
        Analyze this desktop screenshot from a web browser navigation session. 
        Frame #{frame_number} - Path: {frame_path}
        
        Please provide a detailed analysis including:
        1. Current website/URL visible
        2. Page content and layout
        3. Navigation elements (buttons, links, menus)
        4. User interaction opportunities
        5. Overall navigation context
        6. Any notable changes from previous frames
        
        Be specific about what you can see in the browser window.
        """
        
        response = openrouter_client(prompt)
        
        analysis = {
            'frame_number': frame_number,
            'frame_path': frame_path,
            'timestamp': datetime.now().isoformat(),
            'analysis': response,
            'file_size': os.path.getsize(frame_path)
        }
        
        return analysis
        
    except Exception as e:
        print(f"❌ Error analyzing frame {frame_number}: {e}")
        return {
            'frame_number': frame_number,
            'frame_path': frame_path,
            'timestamp': datetime.now().isoformat(),
            'analysis': f"Error: {str(e)}",
            'file_size': os.path.getsize(frame_path) if os.path.exists(frame_path) else 0
        }

def save_analysis(analysis):
    """Save analysis to file and log"""
    analysis_log.append(analysis)
    
    # Save individual frame analysis
    frame_file = os.path.join(ANALYSIS_DIR, f"frame_{analysis['frame_number']:06d}.json")
    with open(frame_file, 'w') as f:
        json.dump(analysis, f, indent=2)
    
    # Save complete log
    log_file = os.path.join(ANALYSIS_DIR, 'navigation_analysis.json')
    with open(log_file, 'w') as f:
        json.dump(analysis_log, f, indent=2)
    
    print(f"📊 Frame {analysis['frame_number']:06d}: {analysis['analysis'][:100]}...")

def print_summary():
    """Print navigation summary"""
    if not analysis_log:
        return
    
    print("\n" + "=" * 50)
    print("🎯 NAVIGATION SUMMARY")
    print("=" * 50)
    
    for i, analysis in enumerate(analysis_log[-5:], 1):  # Show last 5 frames
        print(f"\n📸 Frame {analysis['frame_number']:06d}:")
        print(f"   Time: {analysis['timestamp']}")
        print(f"   Analysis: {analysis['analysis'][:200]}...")
    
    print(f"\n📈 Total frames analyzed: {len(analysis_log)}")
    print(f"📁 Analysis saved to: {ANALYSIS_DIR}")

# Main analysis loop
frame_counter = 0
while True:
    try:
        files = sorted([f for f in os.listdir(FRAMES_DIR) if f.endswith('.jpg')])
        new_files = [f for f in files if f not in seen]
        
        for f in new_files:
            seen.add(f)
            frame_counter += 1
            path = os.path.join(FRAMES_DIR, f)
            
            print(f"🔍 Processing frame {frame_counter:06d}: {f}")
            
            # Analyze the frame
            analysis = analyze_frame(path, frame_counter)
            save_analysis(analysis)
            
            # Print summary every 5 frames
            if frame_counter % 5 == 0:
                print_summary()
        
        time.sleep(0.5)  # Check more frequently during navigation
        
    except KeyboardInterrupt:
        print("\n🛑 Analysis stopped by user")
        print_summary()
        break
    except Exception as e:
        print(f"❌ Error in main loop: {e}")
        time.sleep(1)
