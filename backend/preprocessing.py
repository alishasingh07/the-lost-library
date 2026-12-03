STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "but", "by", "for", "from",
    "has", "have", "he", "her", "his", "i", "if", "in", "into", "is", "it",
    "its", "me", "my", "no", "not", "of", "on", "or", "our", "she", "so",
    "that", "the", "their", "them", "then", "there", "these", "they", "this",
    "to", "was", "we", "were", "what", "which", "who", "will", "with", "you",
}

def clean_text(text):
    text = text.lower()
    cleaned = []
    for char in text:
        if ("a" <= char <= "z") or ("0" <= char <= "9"):
            cleaned.append(char)
        else:
            cleaned.append(" ")
    return "".join(cleaned)

def stem(word):
    if len(word) > 3 and word.endswith("s") and not word.endswith(("ss", "us", "is")):
        return word[:-1]
    return word

def tokenize(text):
    return [stem(word) for word in clean_text(text).split()]
