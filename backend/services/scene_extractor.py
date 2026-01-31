import re
from typing import List, Dict, Tuple, Set


class SceneExtractor:
    
    
    def __init__(self):
        """Initialize scene extractor with pattern definitions."""
        # Subject patterns (who/what is in the scene)
        self.subject_patterns = [
            r'(?:a|an|the)\s+(?:young|old|tall|short)?\s*(?:man|woman|boy|girl|child|person|figure)',
            r'(?:people|crowd|group|family)',
            r'(?:animal|creature|being)',
        ]
        
        # Setting patterns (where the scene takes place)
        self.setting_patterns = [
            r'(?:in|at|on|near|by|under|over)\s+(?:a|an|the)\s+\w+',
            r'(?:room|house|building|street|city|forest|beach|mountain|garden|field)',
        ]
        
        # Action patterns (what is happening)
        self.action_patterns = [
            r'(?:walking|running|standing|sitting|lying|moving|looking|watching)',
            r'(?:holding|carrying|grabbing|reaching|touching)',
            r'(?:speaking|shouting|whispering|crying|laughing)',
        ]
        
        # Emotion/mood keywords
        self.mood_keywords = {
            'happy': ['happy', 'joyful', 'cheerful', 'delighted', 'content', 'smiling', 'laughing'],
            'sad': ['sad', 'melancholic', 'sorrowful', 'gloomy', 'depressed', 'crying', 'weeping'],
            'angry': ['angry', 'furious', 'enraged', 'hostile', 'aggressive', 'shouting'],
            'fearful': ['afraid', 'scared', 'frightened', 'terrified', 'anxious', 'nervous'],
            'peaceful': ['peaceful', 'calm', 'serene', 'tranquil', 'quiet', 'still'],
            'tense': ['tense', 'anxious', 'worried', 'stressed', 'uneasy', 'nervous'],
            'mysterious': ['mysterious', 'enigmatic', 'cryptic', 'strange', 'eerie', 'uncanny'],
            'dramatic': ['dramatic', 'intense', 'powerful', 'striking', 'vivid'],
        }
        
        # Visual elements to extract
        self.visual_element_categories = {
            'people': ['man', 'woman', 'child', 'boy', 'girl', 'person', 'people', 'figure', 'character'],
            'nature': ['tree', 'forest', 'mountain', 'river', 'sky', 'cloud', 'sun', 'moon', 'star', 
                      'flower', 'grass', 'plant', 'animal', 'bird'],
            'structures': ['house', 'building', 'room', 'door', 'window', 'wall', 'street', 'road', 
                          'bridge', 'tower', 'castle'],
            'weather': ['rain', 'snow', 'fog', 'mist', 'storm', 'wind', 'sunshine', 'lightning'],
            'lighting': ['light', 'dark', 'shadow', 'bright', 'dim', 'glow', 'shine', 'lamp', 
                        'candle', 'fire', 'streetlight'],
            'objects': ['table', 'chair', 'bed', 'book', 'bag', 'box', 'car', 'bicycle', 'phone'],
        }

    def extract_scenes(self, text: str, page_number: int) -> List[Dict[str, any]]:
        
        if not text or not text.strip():
            return []
        
        # Split text into potential scene segments (paragraphs or sentence groups)
        segments = self._segment_text(text)
        
        scenes = []
        scene_id = 1
        
        for segment in segments:
            # Analyze segment for visual content
            scene = self._analyze_segment(segment, page_number, scene_id)
            
            if scene:
                scenes.append(scene)
                scene_id += 1
        
        # If no scenes found, create one from the entire text
        if not scenes:
            scene = self._create_fallback_scene(text, page_number)
            if scene:
                scenes.append(scene)
        
        return scenes
    
    def _segment_text(self, text: str) -> List[str]:
       
        # Split by double line breaks (paragraphs)
        paragraphs = text.split('\n\n')
        
        segments = []
        for para in paragraphs:
            para = para.strip()
            if len(para) > 20:  # Minimum length for viable scene
                segments.append(para)
        
        # If no paragraphs, split by sentences and group
        if not segments:
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
            
            # Group 2-3 sentences per segment
            for i in range(0, len(sentences), 2):
                segment = '. '.join(sentences[i:i+3])
                if segment:
                    segments.append(segment)
        
        return segments
    
    def _analyze_segment(self, segment: str, page_number: int, scene_id: int) -> Dict[str, any]:
       
        # Extract components
        subjects = self._extract_subjects(segment)
        setting = self._extract_setting(segment)
        actions = self._extract_actions(segment)
        mood = self._detect_mood(segment)
        visual_elements = self._extract_visual_elements(segment)
        
        # Require at least subject OR setting to create scene
        if not subjects and not setting:
            return None
        
        # Build scene description
        description = self._build_scene_description(segment, subjects, setting, actions)
        
        scene = {
            "scene_id": f"{page_number}-{scene_id}",
            "description": description,
            "mood": mood,
            "visual_elements": visual_elements
        }
        
        return scene
    
    def _extract_subjects(self, text: str) -> List[str]:
        """Extract subjects (people, animals, objects) from text."""
        subjects = []
        text_lower = text.lower()
        
        # Look for subject patterns
        for pattern in self.subject_patterns:
            matches = re.findall(pattern, text_lower)
            subjects.extend(matches)
        
        # Extract specific subject mentions
        for category in ['people', 'nature']:
            for element in self.visual_element_categories.get(category, []):
                if element in text_lower:
                    subjects.append(element)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_subjects = []
        for subj in subjects:
            if subj not in seen:
                seen.add(subj)
                unique_subjects.append(subj)
        
        return unique_subjects[:3]  # Limit to top 3 subjects
    
    def _extract_setting(self, text: str) -> str:
        """Extract setting/environment from text."""
        text_lower = text.lower()
        
        # Look for setting patterns
        for pattern in self.setting_patterns:
            match = re.search(pattern, text_lower)
            if match:
                return match.group(0)
        
        # Look for structure keywords
        for element in self.visual_element_categories.get('structures', []):
            if element in text_lower:
                return f"in a {element}"
        
        # Look for nature keywords
        for element in self.visual_element_categories.get('nature', []):
            if element in text_lower:
                return f"in/near a {element}"
        
        return "unspecified location"
    
    def _extract_actions(self, text: str) -> List[str]:
        """Extract actions from text."""
        actions = []
        text_lower = text.lower()
        
        for pattern in self.action_patterns:
            matches = re.findall(pattern, text_lower)
            actions.extend(matches)
        
        # Remove duplicates
        actions = list(set(actions))
        return actions[:2]  # Limit to top 2 actions
    
    def _detect_mood(self, text: str) -> str:
        """Detect the mood/emotion of the scene."""
        text_lower = text.lower()
        mood_scores = {}
        
        for mood, keywords in self.mood_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text_lower)
            if score > 0:
                mood_scores[mood] = score
        
        # Return mood with highest score
        if mood_scores:
            return max(mood_scores, key=mood_scores.get)
        
        # Default moods based on context
        if any(word in text_lower for word in ['dark', 'night', 'shadow']):
            return 'mysterious'
        elif any(word in text_lower for word in ['bright', 'sunny', 'day']):
            return 'peaceful'
        else:
            return 'neutral'
    
    def _extract_visual_elements(self, text: str) -> List[str]:
        """Extract all visual elements mentioned in text."""
        visual_elements = []
        text_lower = text.lower()
        
        for category, elements in self.visual_element_categories.items():
            for element in elements:
                if element in text_lower:
                    visual_elements.append(element)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_elements = []
        for elem in visual_elements:
            if elem not in seen:
                seen.add(elem)
                unique_elements.append(elem)
        
        return unique_elements[:8]  # Limit to 8 most relevant elements
    
    def _build_scene_description(self, segment: str, subjects: List[str], 
                                 setting: str, actions: List[str]) -> str:
        
        # Use first sentence as base if it's descriptive enough
        sentences = re.split(r'[.!?]+', segment)
        first_sentence = sentences[0].strip() if sentences else segment
        
        # If first sentence is short and descriptive, use it
        if 20 <= len(first_sentence) <= 150 and (subjects or setting):
            return first_sentence
        
        # Otherwise, construct from components
        parts = []
        
        if subjects:
            subject_str = ', '.join(subjects)
            parts.append(subject_str)
        
        if actions:
            action_str = ' '.join(actions)
            parts.append(action_str)
        
        if setting:
            parts.append(setting)
        
        if parts:
            description = ' '.join(parts).capitalize()
            
            # Ensure it ends with period
            if description and description[-1] not in '.!?':
                description += '.'
            
            return description
        
        # Fallback: use first 100 chars of segment
        fallback = segment[:100].strip()
        if fallback and fallback[-1] not in '.!?':
            fallback += '...'
        
        return fallback
    
    def _create_fallback_scene(self, text: str, page_number: int) -> Dict[str, any]:
        
        # Extract any visual elements
        visual_elements = self._extract_visual_elements(text)
        
        if not visual_elements:
            return None
        
        # Use first sentence or first 100 chars
        sentences = re.split(r'[.!?]+', text)
        description = sentences[0].strip() if sentences else text[:100]
        
        if description and description[-1] not in '.!?':
            description += '.'
        
        mood = self._detect_mood(text)
        
        return {
            "scene_id": f"{page_number}-1",
            "description": description,
            "mood": mood,
            "visual_elements": visual_elements
        }
    
    def extract_scenes_from_pages(self, pages: List[Dict[str, any]]) -> List[Dict[str, any]]:
        
        pages_with_scenes = []
        
        for page in pages:
            page_with_scenes = page.copy()
            scenes = self.extract_scenes(page['content'], page['page_number'])
            page_with_scenes['scenes'] = scenes
            pages_with_scenes.append(page_with_scenes)
        
        return pages_with_scenes


# Convenience function for direct use
def extract_scenes(text: str, page_number: int = 1) -> List[Dict[str, any]]:
   
    extractor = SceneExtractor()
    return extractor.extract_scenes(text, page_number)

    