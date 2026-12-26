import os
from openai import OpenAI
import requests

# ---------------------------------------------------------
# CONFIGURATION
# ---------------------------------------------------------
# Paste your OpenAI Key here (or set it as an environment variable)
if not os.getenv("OPENAI_API_KEY"): raise RuntimeError("Set OPENAI_API_KEY in the environment")

client = OpenAI()

# ---------------------------------------------------------
# INPUT: The Content from your PDF
# ---------------------------------------------------------
pdf_content = """
TRIAL OF THE AGES!!! THE PEOPLE VS. JESUS CHRIST.
Breaking News! Jesus Christ has just been apprehended by the Feds.
Charges: Failure to honor Sabbath, blasphemy, and 1st degree MURDER.
Prosecutor: Mr. Satan. Defense: H.S. Truth.
Judge: Honorable Judge Jehovah.
Witness List: Noah, Abraham, Moses, Judas Iscariot.
Media Coverage: Brand New Day Productions.
"""

# ---------------------------------------------------------
# PHASE 1: The Scriptwriter (GPT-4o)
# ---------------------------------------------------------
def generate_script(source_text):
    print("✍️  Agent is writing the script...")
    
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[
            {"role": "system", "content": "You are a sensationalist news producer. Write a 45-second 'Breaking News' script based on the input text. It should be dramatic, urgent, and shocking. Do not include scene directions like [Fade in], just the spoken text."},
            {"role": "user", "content": f"Source Material: {source_text}"}
        ]
    )
    
    script = response.choices[0].message.content
    
    # Save to file
    with open("breaking_news_script.txt", "w") as f:
        f.write(script)
        
    print("✅ Script saved to 'breaking_news_script.txt'")
    return script

# ---------------------------------------------------------
# PHASE 2: The Set Designer (DALL-E 3)
# ---------------------------------------------------------
def generate_background():
    print("🎨 Agent is designing the studio...")
    
    prompt = """
    A professional TV news broadcast background. 
    On the left, a sleek modern news desk. 
    On the right, a large 'Picture-in-Picture' graphic screen showing a dramatic 
    courtroom sketch of a biblical trial with celestial lighting. 
    The graphic has the text 'TRIAL OF THE AGES' in bold red letters.
    Photorealistic, 4k, broadcast news style.
    """
    
    response = client.images.generate(
        model="dall-e-3",
        prompt=prompt,
        size="1024x1024",
        quality="hd",
        n=1,
    )
    
    image_url = response.data[0].url
    
    # Download the image
    img_data = requests.get(image_url).content
    with open("newsroom_background.png", "wb") as handler:
        handler.write(img_data)
        
    print("✅ Background saved to 'newsroom_background.png'")

# ---------------------------------------------------------
# EXECUTION
# ---------------------------------------------------------
if __name__ == "__main__":
    print("🚀 Starting Trial of the Ages Agent...")
    
    # 1. Write Script
    script = generate_script(pdf_content)
    print(f"\n--- PREVIEW SCRIPT ---\n{script}\n----------------------\n")
    
    # 2. Create Visuals
    generate_background()
    
    print("\n🎉 PHASE 1 COMPLETE!")
    print("Next Step: Upload 'breaking_news_script.txt' and 'newsroom_background.png' to HeyGen.")