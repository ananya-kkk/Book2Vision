import re
from typing import List , Dict
class TextCleaner:
    def __init__(self):
        self.header_footer_patterns = [
            r'Page \d+',
            r'\d+ of \d+',
            r'Chapter \d+',
            r'\d+\s*$',  # Page numbers at end of line
            r'^\s*\d+\s*$',  # Standalone page numbers'
        ]

    def _remove_header_footer(self , text: str)->str:
        lines = text.split('\n')
        cleaned_lines = []

        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                cleaned_lines.append(line)
                continue
        
        is_header_footer = False
        for pattern in self.header_footer_patterns:
            if re.search(pattern , line_stripped , re.IGNORECASE):
                is_header_footer = True
                break
        if len(line_stripped)<3 and line_stripped.isdigit():
            is_header_footer = True
        if not is_header_footer:
            cleaned_lines.append(line_stripped)

        return '\n'.join(cleaned_lines)

    def _fix_broken_sentences(self , text: str)->str:
        lines = text.split('\n')
        fixed_lines = []
        i =0
        while i < len(lines):
            current_line = lines[i].strip()
            if not current_line:
                fixed_lines.append('')
                i+=1
                continue

            ends_with_puntuation = current_line[-1] in '.!?;:'
            if not ends_with_puntuation and i +1<len(lines):
                next_line = lines[i+1].strip()
                if next_line and next_line[0].islower():
                    current_line = current_line + ' '+ next_line
                    i +=2
                    fixed_lines.append(current_line)
                    continue
            
            fixed_lines.append(current_line)
            i += 1
        
        return '\n'.join(fixed_lines)

    def _normalize_whitespaces(self , text: str)->str:
        text = text.replace('\t ', ' ')
        text = re.sub(r' +' , ' ', text)
        text = re.sub(r'\s+([,.!?;:])', r'\1', text)
        text = re.sub(r'([,.!?;:])\s+', r'\1 ', text)

        lines = text.split('\n')
        lines = [line.rstrip() for line in lines]
        
        return '\n'.join(lines)

    def fix_punctuation(self , text: str)->str:
        text = re.sub(r'\.{4,}' , '...' , text)
        text = re.sub(r'([.!?;:])([A-Za-z])', r'\1 \2', text)
        text = re.sub(r'[.!?;:]\1+', r'\1', text)

    def _remove_extra_linebreaks(self , text: str)->str:
        text = re.sub(fr'\n{3,}', 'n\n', text)
        lines = text.split('\n')

        result =[]
        i = 0
        while i < len(lines):
            current = lines[i].strip()
            
            if not current:
                # Keep empty lines (paragraph breaks)
                result.append('')
                i += 1
                continue
            
            # If current line doesn't end with punctuation
            # and next line exists and starts with lowercase
            if i + 1 < len(lines):
                next_line = lines[i + 1].strip()
                
                if (current and not current[-1] in '.!?;:' 
                    and next_line and next_line[0].islower()):
                    # Merge lines
                    result.append(current + ' ' + next_line)
                    i += 2
                    continue
            
            result.append(current)
            i += 1
        
        return '\n'.join(result)
    def clean_pages(self, pages: List[Dict[str, any]]) -> List[Dict[str, any]]:
        """
        Clean text for multiple pages.
        
        Args:
            pages: List of page dictionaries with 'page_number' and 'content'
            
        Returns:
            List of page dictionaries with cleaned content
        """
        cleaned_pages = []
        
        for page in pages:
            cleaned_page = {
                "page_number": page["page_number"],
                "content": self.clean_text(page["content"]),
                "original_length": len(page["content"]),
                "cleaned_length": len(self.clean_text(page["content"]))
            }
            cleaned_pages.append(cleaned_page)
        
        return cleaned_pages


# Convenience function for direct use
def clean_text(text: str) -> str:
    """
    Convenience function to clean text without instantiating TextCleaner.
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    cleaner = TextCleaner()
    return cleaner.clean_text(text)

def clean_text(self, text: str) -> str:
        """
        Main cleaning pipeline for text extracted from PDF.
        
        Args:
            text: Raw text extracted from PDF page
            
        Returns:
            Cleaned and normalized text
        """
        if not text or not text.strip():
            return ""
        
        # Step 1: Remove headers and footers
        text = self._remove_headers_footers(text)
        
        # Step 2: Fix broken sentences
        text = self._fix_broken_sentences(text)
        
        # Step 3: Normalize whitespace
        text = self._normalize_whitespace(text)
        
        # Step 4: Fix punctuation
        text = self._fix_punctuation(text)
        
        # Step 5: Remove extra line breaks
        text = self._remove_extra_linebreaks(text)
        
        return text.strip()
    






        

    
