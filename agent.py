import os
from anthropic import Anthropic

def _fallback_content(topic, keywords, platform, tone, language):
    # A useful local fallback so the app can be tested without an API key.
    return {
        "title": topic,
        "platform": platform,
        "caption": f"🍽️ Let's explore {topic}! Follow these simple tips and enjoy creating something delicious. Save this post and share it with a friend!",
        "body": f"Topic: {topic}\n\nKey points / ingredients:\n{keywords or 'Add the key ingredients or points here.'}\n\nSteps:\n1. Prepare the ingredients.\n2. Follow the recipe or instructions carefully.\n3. Check the result and make adjustments to taste.\n4. Serve or share your result.",
        "hashtags": "#FoodLovers #Cooking #RecipeIdeas #Homemade #ContentCreation",
        "image_prompt": f"Create a high-quality, appetizing social-media food photograph about {topic}. Natural lighting, editorial food photography, no text, vertical 4:5 composition.",
        "video_script": f"Scene 1: Show the finished result for {topic}.\nScene 2: Introduce the ingredients and preparation.\nScene 3: Show the key steps in close-up.\nScene 4: Reveal the finished result and invite viewers to save the post.",
        "voice_script": f"Today, let's learn about {topic}. Get your ingredients ready, follow each step, and enjoy the result. Save this recipe and share it with someone who loves cooking."
    }

def generate_content(topic, keywords="", platform="Instagram", tone="Friendly", language="English"):
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return _fallback_content(topic, keywords, platform, tone, language)

    client = Anthropic(api_key=api_key)
    prompt = f"""
Create a complete social media content package.
Topic: {topic}
Keywords: {keywords}
Platform: {platform}
Tone: {tone}
Language: {language}

For a cooking topic, provide an accurate recipe with ingredients, quantities, preparation time,
cooking time, and numbered steps. Do not invent unsafe food handling advice.
Return ONLY valid JSON with these exact keys:
title, caption, body, hashtags, image_prompt, video_script, voice_script.
Keep caption suitable for {platform}. Make body detailed and useful.
"""
    response = client.messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-3-5-haiku-latest"),
        max_tokens=1800,
        messages=[{"role": "user", "content": prompt}]
    )
    raw = "".join(block.text for block in response.content if getattr(block, "type", "") == "text")
    import json
    # Extract JSON if the model wraps it in code fences or explanatory text.
    start, end = raw.find("{"), raw.rfind("}")
    if start < 0 or end < start:
        raise ValueError("The AI response did not contain valid JSON. Try again.")
    data = json.loads(raw[start:end + 1])
    data["platform"] = platform
    required = ["title", "caption", "body", "hashtags", "image_prompt", "video_script", "voice_script"]
    for key in required:
        data.setdefault(key, "")
    return data
