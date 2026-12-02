"""Readable scientific prose;preserve code,URLs,formulas and identifiers."""
import re

def readable(text):
    protected=[]
    def protect(match):
        protected.append(match.group());return chr(0xE000+len(protected)-1)
    patterns=[r'```[\s\S]*?```',r'`[^`\n]*`',r'\[[^\]]*\]\([^\n)]*\)',r'https?://[^\s)]+',r'\\\[[\s\S]*?\\\]',r'\\\([\s\S]*?\\\)',r'\d{4}-\d{2}-\d{2}T[\d:.+-]+',r'(?<![\d.])\d+(?:\.\d+)?[eE][+-]?\d+',r'\b[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+\b',r'\b(?=[A-Za-z0-9]*[a-z])(?:[A-Z][a-z]?\d*){2,}\b']
    text=re.sub('|'.join('(?:'+p+')' for p in patterns),protect,text)
    text=re.sub(r'([A-Za-z])(?=\d)',r'\1 ',text)
    text=re.sub(r'(\d)(?=[A-Za-z])',r'\1 ',text)
    text=re.sub(r'(?<=[,;])(?=[A-Za-z])',' ',text)
    text=re.sub(r'(?<=:)(?=\S)',' ',text)
    text=re.sub(r'(?<=\.)(?=[A-Z][a-z])',' ',text)
    text=re.sub(r'\bCP\s+(\d+)\s*([AB])?\b',lambda m:'CP'+m.group(1)+(m.group(2) or ''),text)
    text=re.sub(r'\bH ([01])\b',r'H\1',text)
    text=re.sub(r'\bN ([1-4])\b',r'N\1',text)
    text=re.sub(r'\bTask([A-E])\b',r'Task \1',text)
    for i,value in enumerate(protected):text=text.replace(chr(0xE000+i),value)
    return text
