import re
from typing import List, Dict, Any

class VisualSummarizer:
    def __init__(self) -> None:
        # Categories of visually descriptive keywords
        self.visual_keywords: Dict[str, List[str]] = {
            "subjects": [
                "person",
                "man",
                "woman",
                "child",
                "boy",
                "girl",
                "people",
                "crowd",
                "figure",
                "character",
                "animal",
                "creature",
                "being",
            ],
            "settings": [
                "room",
                "house",
                "street",
                "city",
                "forest",
                "beach",
                "mountain",
                "sky",
                "garden",
                "building",
                "landscape",
                "environment",
                "place",
                "location",
                "scene",
            ],
            "actions": [
                "walking",
                "running",
                "standing",
                "sitting",
                "looking",
                "watching",
                "holding",
                "carrying",
                "moving",
                "approaching",
                "leaving",
                "entering",
                "climbing",
                "falling",
            ],
            "descriptions": [
                "dark",
                "bright",
                "dim",
                "shadowy",
                "illuminated",
                "colorful",
                "gray",
                "red",
                "blue",
                "green",
                "large",
                "small",
                "tall",
                "short",
                "old",
                "young",
                "ancient",
                "modern",
                "beautiful",
                "ugly",
                "serene",
                "chaotic",
            ],
        }

    def summarize_page(self, text: str, max_length: int = 150) -> str:
        """
        Generate a short, visually-focused summary for a single page of text.
        """
        if not text or not text.strip():
            return "No visual content to describe."

        visual_sentences = self._extract_visual_sentences(text)
        return self._build_summary(visual_sentences, max_length)

    def _extract_visual_sentences(self, text: str) -> List[str]:
        """
        Find sentences that contain visually descriptive content and rank them.
        """
        sentences = self._split_into_sentences(text)
        scored: List[tuple[str, int]] = []

        for sentence in sentences:
            score = self._calculate_visual_score(sentence)
            if score > 0:
                scored.append((sentence, score))

        # Sort by score descending and return just the sentences
        scored.sort(key=lambda x: x[1], reverse=True)
        return [sent for sent, _ in scored]

    def _calculate_visual_score(self, sentence: str) -> int:
        """
        Heuristic score of how visually descriptive a sentence is.
        """
        sentence_lower = sentence.lower()
        score = 0

        # Keyword matches per category
        for _category, keywords in self.visual_keywords.items():
            for keyword in keywords:
                if keyword in sentence_lower:
                    score += 1

        # Phrases that often indicate visual description
        if re.search(r"(looks like|appears|seems|resembles)", sentence_lower):
            score += 1

        # Bonus for sensory/visual verbs
        sensory_words = ["see", "saw", "seen", "visible", "appears", "shows"]
        for word in sensory_words:
            if word in sentence_lower:
                score += 1

        return score

    def _split_into_sentences(self, text: str) -> List[str]:
        """
        Very simple sentence splitter based on punctuation.
        """
        # Simple sentence splitting on common punctuation
        sentences = re.split(r"[.!?]+", text)

        # Clean and filter sentences
        sentences = [s.strip() for s in sentences if s.strip()]

        return sentences

    def _build_summary(self, sentences: List[str], max_length: int) -> str:
        """
        Build a summary from ranked sentences while respecting max_length.
        """
        if not sentences:
            return "No visual content available."

        summary_parts: List[str] = []
        current_length = 0

        for sentence in sentences:
            sentence = sentence.strip()

            # Add period if missing
            if sentence and sentence[-1] not in ".!?":
                sentence += "."

            # Check if adding this sentence exceeds limit
            if current_length + len(sentence) + 1 > max_length:
                break

            summary_parts.append(sentence)
            current_length += len(sentence) + 1  # +1 for space

        # If no sentences fit, take first sentence and truncate
        if not summary_parts and sentences:
            first_sentence = sentences[0].strip()
            if len(first_sentence) > max_length:
                return first_sentence[: max_length - 3] + "..."
            return first_sentence

        summary = " ".join(summary_parts)

        # Ensure summary doesn't exceed max_length
        if len(summary) > max_length:
            summary = summary[: max_length - 3] + "..."

        return summary

    def summarize_pages(self, pages: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Summarize multiple pages.

        Args:
            pages: List of page dictionaries with cleaned content

        Returns:
            List of pages with summaries added
        """
        summarized_pages = []
        
        for page in pages:
            page_with_summary = page.copy()
            page_with_summary['summary'] = self.summarize_page(page['content'])
            summarized_pages.append(page_with_summary)
        
        return summarized_pages


# Convenience function for direct use
def summarize_text(text: str, max_length: int = 150) -> str:
    """
    Convenience function to summarize text without instantiating VisualSummarizer.
    
    Args:
        text: Text to summarize
        max_length: Maximum summary length
        
    Returns:
        Visual summary
    """
    summarizer = VisualSummarizer()
    return summarizer.summarize_page(text, max_length)




