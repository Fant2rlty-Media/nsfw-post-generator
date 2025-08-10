import os
import json
import requests
from typing import Dict, Any, Optional, List

# This file provides the integration point for connecting to LLMs
# Using OpenRouter API

class ModelIntegration:
    def __init__(self, model_name: str = None, use_mock: bool = False, api_provider: str = "openrouter",
                 api_key: str = None, custom_api_url: str = None):
        """
        Initialize the model integration.
        
        Args:
            model_name: Name of the model to use.
            use_mock: If True, will use mock responses instead of calling the API.
            api_provider: The API provider ("openrouter" or "custom").
            api_key: API key for authentication.
            custom_api_url: Custom API URL for non-OpenRouter providers.
        """
        self.model_name = model_name or "cognitivecomputations/dolphin-mistral-24b-venice-edition:free"
        self.mock_mode = use_mock
        self.api_provider = api_provider
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
        
        # Set API base URL based on provider
        if api_provider == "openrouter":
            self.api_base = "https://openrouter.ai/api/v1/chat/completions"
        elif api_provider == "custom" and custom_api_url:
            self.api_base = custom_api_url
        else:
            self.api_base = "https://openrouter.ai/api/v1/chat/completions"

        if not self.api_key and not self.mock_mode:
            print("Warning: No API key provided. Using mock mode.")
            self.mock_mode = True
    
    def update_config(self, model_name: str = None, api_provider: str = None,
                     api_key: str = None, custom_api_url: str = None):
        """
        Update the model configuration dynamically.
        """
        if model_name:
            self.model_name = model_name
        if api_provider:
            self.api_provider = api_provider
        if api_key:
            self.api_key = api_key
        if custom_api_url and api_provider == "custom":
            self.api_base = custom_api_url
        elif api_provider == "openrouter":
            self.api_base = "https://openrouter.ai/api/v1/chat/completions"
            
        # Update mock mode based on API key availability
        if not self.api_key:
            self.mock_mode = True
        else:
            self.mock_mode = False
    
    def generate_content(self, prompt: str, platform: str, length: str, temperature: float = 0.7, writing_style: str = "") -> str:
        """
        Generate content based on the given parameters.
        
        Args:
            prompt: The content prompt
            platform: The target platform (reddit, twitter, blog, etc.)
            length: The desired length (short, medium, long, maximum)
            temperature: Creativity parameter (0.0 to 1.0)
            writing_style: Optional writing style instructions
            
        Returns:
            The generated content text
        """
        if self.mock_mode:
            return self._generate_mock_content(prompt, platform, length)
        else:
            return self._generate_with_openrouter(prompt, platform, length, temperature, writing_style)
    
    # Keep the old method for backward compatibility
    def generate_story(self, prompt: str, genre: str, length: str, temperature: float = 0.7, writing_style: str = "") -> str:
        """Legacy method - redirects to generate_content"""
        return self.generate_content(prompt, genre, length, temperature, writing_style)
    
    def continue_content(self, prompt: str, platform: str, length: str, temperature: float = 0.7, writing_style: str = "", continue_from: str = "") -> str:
        """
        Continue existing content based on the given parameters.
        
        Args:
            prompt: The original content prompt
            platform: The target platform (reddit, twitter, blog, etc.)
            length: The desired length (short, medium, long, maximum)
            temperature: Creativity parameter (0.0 to 1.0)
            writing_style: Optional writing style instructions
            continue_from: The existing content to continue from
            
        Returns:
            The continued content text
        """
        if self.mock_mode:
            return self._continue_mock_content(prompt, platform, length, continue_from)
        else:
            return self._continue_with_openrouter(prompt, platform, length, temperature, writing_style, continue_from)
    
    def _generate_with_openrouter(self, prompt: str, platform: str, length: str, temperature: float, writing_style: str = "") -> str:
        """
        Generate content using the OpenRouter API.
        """
        # Map length to approximate token counts
        length_to_tokens = {
            "short": 512,
            "medium": 1024,
            "long": 2048,
            "maximum": 4096  # Maximum model output
        }
        max_tokens = length_to_tokens.get(length, 1024)
        
        # Create platform-specific system prompts
        platform_prompts = {
            "reddit": "You are an expert content creator for Reddit. Write engaging, conversational content that fits Reddit's community style. Use appropriate formatting and tone for the platform.",
            "twitter": "You are an expert Twitter content creator. Write concise, engaging content suitable for Twitter. Keep it punchy and shareable. If the content is long, structure it as a thread.",
            "blog": "You are an expert blog writer. Create well-structured, informative, and engaging blog content with proper flow and readability.",
            "instagram": "You are an expert Instagram content creator. Write visually appealing, engaging content perfect for Instagram posts. Include relevant context for visual storytelling.",
            "linkedin": "You are an expert LinkedIn content creator. Write professional, insightful content appropriate for a business networking platform.",
            "facebook": "You are an expert Facebook content creator. Write engaging, social content that encourages interaction and sharing.",
            "general": "You are an expert content writer. Create high-quality, engaging content based on the given prompt."
        }
        
        system_content = platform_prompts.get(platform, platform_prompts["general"])
        system_content += f" Write {length} content based on the following prompt."
        
        # Add writing style instructions if provided
        if writing_style.strip():
            system_content += f"\n\nWriting Style Instructions: {writing_style.strip()}"
        
        system_message = {
            "role": "system",
            "content": system_content
        }
        user_message = {
            "role": "user",
            "content": prompt
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model_name,
            "messages": [system_message, user_message],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False
        }
        
        try:
            response = requests.post(self.api_base, headers=headers, json=data)
            response.raise_for_status()  # Raise an exception for HTTP errors
            
            response_json = response.json()
            story = response_json['choices'][0]['message']['content']
            return story
        except requests.exceptions.RequestException as e:
            print(f"Error calling OpenRouter API: {e}")
            return f"Error generating story: {e}"
    
    def _continue_with_openrouter(self, prompt: str, platform: str, length: str, temperature: float, writing_style: str, continue_from: str) -> str:
        """
        Continue content using the OpenRouter API.
        """
        # Map length to approximate token counts
        length_to_tokens = {
            "short": 512,
            "medium": 1024,
            "long": 2048,
            "maximum": 4096
        }
        max_tokens = length_to_tokens.get(length, 1024)
        
        # Create platform-specific system prompts
        platform_prompts = {
            "reddit": "You are an expert content creator for Reddit. Continue the story in an engaging, conversational style that fits Reddit's community. Maintain consistency with the previous content.",
            "twitter": "You are an expert Twitter content creator. Continue the story concisely and engagingly, suitable for Twitter. Keep it punchy and shareable.",
            "blog": "You are an expert blog writer. Continue the story with well-structured, informative, and engaging content. Maintain the narrative flow.",
            "instagram": "You are an expert Instagram content creator. Continue the story in a visually appealing, engaging way. Keep the tone consistent.",
            "linkedin": "You are an expert LinkedIn content creator. Continue the story professionally and insightfully, appropriate for a business networking platform.",
            "facebook": "You are an expert Facebook content creator. Continue the story in an engaging, social way that encourages interaction.",
            "general": "You are an expert content writer. Continue the story with high-quality, engaging content while maintaining consistency."
        }
        
        system_content = platform_prompts.get(platform, platform_prompts["general"])
        system_content += f" Continue the {length} story based on the following prompt and existing content."
        
        # Add writing style instructions if provided
        if writing_style.strip():
            system_content += f"\n\nWriting Style Instructions: {writing_style.strip()}"
        
        system_message = {
            "role": "system",
            "content": system_content
        }
        
        user_message = {
            "role": "user",
            "content": f"Original prompt: {prompt}\n\nExisting content to continue from: {continue_from}\n\nPlease continue this story naturally."
        }
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        data = {
            "model": self.model_name,
            "messages": [system_message, user_message],
            "temperature": temperature,
            "max_tokens": max_tokens,
            "stream": False
        }
        
        try:
            response = requests.post(self.api_base, headers=headers, json=data)
            response.raise_for_status()  # Raise an exception for HTTP errors
            
            response_json = response.json()
            story = response_json['choices'][0]['message']['content']
            return story
        except requests.exceptions.RequestException as e:
            print(f"Error calling OpenRouter API: {e}")
            return f"Error continuing story: {e}"
    
    def _generate_mock_content(self, prompt: str, platform: str, length: str) -> str:
        """
        Generate mock content for testing purposes.
        """
        platform_content = {
            'reddit': f"**Hey Reddit!** Just wanted to share this amazing experience: {prompt}\n\nSo this happened to me recently and I thought you'd all appreciate it. The whole situation was incredible and I'm still processing it.\n\nWhat do you think? Has anyone else experienced something similar?\n\nEDIT: Thanks for all the responses! You're all amazing.\n\nTL;DR: {prompt} and it was unforgettable.",
            
            'twitter': f"Just experienced something incredible: {prompt} 🔥\n\nStill can't believe it happened. Life is full of surprises!\n\n#Amazing #Life #Experiences",
            
            'blog': f"# An Unforgettable Experience\n\nToday I want to share with you an incredible story about {prompt}. This experience has completely changed my perspective on life.\n\n## The Beginning\n\nIt all started when I least expected it. The circumstances were perfect, and everything aligned in the most beautiful way.\n\n## What Happened\n\nThe experience itself was beyond words. Every moment was filled with intensity and passion that I had never felt before.\n\n## Reflection\n\nLooking back, I realize how transformative this experience has been. It's moments like these that remind us why life is so precious.\n\n*What experiences have shaped your life? Share your stories in the comments below.*",
            
            'instagram': f"✨ Just had the most incredible experience ✨\n\n{prompt}\n\nSometimes life surprises you in the most beautiful ways. Grateful for every moment 🙏\n\n#Blessed #Life #Amazing #Grateful #Experience #Beautiful",
            
            'linkedin': f"Professional Growth Through Personal Experiences\n\nI recently had an experience that taught me valuable lessons about {prompt}. This situation highlighted the importance of being open to new opportunities and embracing unexpected moments.\n\nKey takeaways:\n• Embrace the unexpected\n• Stay open to new experiences\n• Learn from every situation\n\nWhat experiences have shaped your professional journey? I'd love to hear your thoughts.\n\n#ProfessionalGrowth #Leadership #Experience #Learning",
            
            'facebook': f"Friends, I had to share this amazing experience with you all! 🌟\n\n{prompt}\n\nLife has a way of surprising us when we least expect it. Feeling so grateful for this incredible moment and wanted to spread some positivity!\n\nHope you're all having an amazing day! Drop a ❤️ if you've had a similar experience!\n\n#Grateful #Amazing #Life #Friends #Blessed",
            
            'general': f"An incredible experience unfolded when {prompt}. The moment was filled with intensity and beauty that words can barely capture.\n\nEvery detail was perfect, from the setting to the emotions that flowed through every second. It's experiences like these that remind us of the magic that exists in everyday life.\n\nThe memory will stay with me forever, a testament to the unexpected joys that life can bring when we're open to them."
        }
        
        content = platform_content.get(platform, platform_content['general'])
        
        # Adjust length
        if length == 'short':
            sentences = content.split('. ')
            if len(sentences) > 3:
                content = '. '.join(sentences[:3]) + '.'
        elif length == 'long':
            content += f"\n\nThe experience continued to unfold in ways I never imagined. Each moment brought new discoveries and deeper connections. Looking back, I realize how this single event has changed my entire perspective on life and relationships."
        elif length == 'maximum':
            content += f"\n\nThe experience continued to unfold in ways I never imagined. Each moment brought new discoveries and deeper connections. Looking back, I realize how this single event has changed my entire perspective on life and relationships.\n\nAs the day progressed, more incredible things happened. The intensity only grew stronger, and I found myself completely immersed in the moment. Every sensation was heightened, every emotion amplified.\n\nThis experience has taught me so much about myself and what I'm capable of. It's opened doors I never knew existed and shown me possibilities I never considered. The impact will last a lifetime."
        
        return content
    
    def _continue_mock_content(self, prompt: str, platform: str, length: str, continue_from: str) -> str:
        """
        Generate mock continued content for testing purposes.
        """
        continuations = {
            'reddit': f"\n\nContinuing from where I left off... The situation just kept getting more intense. I couldn't believe what was happening next.\n\nThe community response has been incredible. What are your thoughts on how this unfolded?\n\nI'll definitely be posting more updates as they come!",
            
            'twitter': f"\n\n(Thread continues...) The story doesn't end there! What happened next was even more surprising.\n\nTo be continued... 🔥 #StoryTime #Thread",
            
            'blog': f"\n\n## What Happened Next\n\nThe story took an unexpected turn that I never could have predicted. Here's what unfolded in the following moments...\n\n### The Unexpected Development\n\nAs the situation evolved, new elements emerged that changed everything...",
            
            'instagram': f"\n\n✨ The story continues! ✨\n\nCan you believe what happened next? The plot twist was incredible!\n\nSwipe for more... 📸 #StoryContinued #PlotTwist",
            
            'linkedin': f"\n\n## Continued Insights\n\nThis experience continued to provide valuable lessons. The next phase revealed even more about...",
            
            'facebook': f"\n\nFriends, the story just keeps getting better! You won't believe what happened next.\n\nKeep reading... 🙏✨ #StoryContinued #Amazing",
            
            'general': f"\n\nThe story continued to unfold in unexpected ways. Each moment brought new discoveries and deeper insights into what was happening."
        }
        
        continuation = continuations.get(platform, continuations['general'])
        
        # Adjust length
        if length == 'short':
            sentences = continuation.split('. ')
            if len(sentences) > 2:
                continuation = '. '.join(sentences[:2]) + '.'
        elif length == 'long' or length == 'maximum':
            continuation += f"\n\nThe continuation revealed even more depth and complexity. Every detail added to the richness of the narrative, creating a truly immersive experience that captivated readers and kept them engaged throughout the entire journey."
        
        return continuation